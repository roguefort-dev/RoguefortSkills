"""Train the embedding model to rank code that needs a change above code that already has it.

    python tools/perf-retrieval/experiment/pilot_train.py cv        # leave-one-project-out estimate
    python tools/perf-retrieval/experiment/pilot_train.py final     # train on all audited data, save the adapter

Base: Qwen/Qwen3-Embedding-0.6B (Apache-2.0), LoRA on the attention projections.

Training data: the audited occurrences (pilot_audit_parse.py). Each `applies`
occurrence of family F is a query whose positive is the before-side of another
F example and whose hard negative is that example's after-side; `already` and
`no` occurrences get the reverse direction. A second term asks the query to be
closer to F's before-code than to other families' before-code.

The `cv` mode holds out one project at a time (trains on the others, uses only
their pairs as examples) and reports, on the held-out project, for frozen and
trained encoders:
  before-wins   the audited before window has a higher contrast score than its own after window
  family r@1/@3 the right family ranks first / in the top 3 of 16 by contrast score, for applies occurrences
"""
import collections, json, os, random, sys
import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(__file__))
from pilot_common import PILOT, audited, example_pairs, families

NAME = 'Qwen/Qwen3-Embedding-0.6B'
CODE_Q = 'Instruct: Given a code snippet, retrieve code that has the same performance-relevant structure\nQuery:'
MAXLEN = 384


def base_model():
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(NAME, device='cuda', model_kwargs={'torch_dtype': torch.bfloat16}, tokenizer_kwargs={'padding_side': 'left'})
    m.max_seq_length = MAXLEN
    return m


def add_lora(m, r=16):
    from peft import LoraConfig, get_peft_model
    m[0].auto_model = get_peft_model(m[0].auto_model, LoraConfig(r=r, lora_alpha=2 * r, lora_dropout=0.05, target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj']))
    return m


def fwd(m, texts):
    feats = {k: v.to('cuda') for k, v in m.tokenize(texts).items() if torch.is_tensor(v)}
    return F.normalize(m(feats)['sentence_embedding'].float(), dim=-1)


def encode(m, texts, prefix, bs=16):
    m.eval(); out = []
    order = sorted(range(len(texts)), key=lambda i: -len(texts[i]))
    with torch.no_grad():
        for i in range(0, len(order), bs):
            out.append(fwd(m, [prefix + texts[j] for j in order[i:i + bs]]).cpu())
    v = torch.cat(out).numpy() if out else np.zeros((0, 1024), np.float32)
    res = np.zeros_like(v); res[order] = v
    return res


def load_encoder(adapter_dir):
    """The adapter is saved through sentence-transformers as a full state dict (model.safetensors) with LoRA keys."""
    from safetensors.torch import load_file
    m = add_lora(base_model())
    base = m[0].auto_model.get_base_model() if hasattr(m[0].auto_model, 'get_base_model') else m[0].auto_model
    sd = load_file(os.path.join(os.path.abspath(adapter_dir), 'model.safetensors'))
    target = m[0].auto_model if any(k.startswith('base_model.') for k in sd) else base
    missing, unexpected = target.load_state_dict(sd, strict=False)
    lora_missing = [k for k in missing if 'lora' in k]
    assert not lora_missing and not unexpected, (lora_missing[:3], unexpected[:3])
    return lambda xs, prefix: encode(m, xs, prefix)


def contrast_scores(Q, pairs_vec, fam_ids, exclude=None):
    """Q (n, d); pairs_vec {fam: (B, A, items)} -> (n, n_fam) mean of top-3 (cos b - cos a).
    exclude[i] = item id whose own pair must not be used for query i."""
    S = np.full((len(Q), len(fam_ids)), -1.0, np.float32)
    for j, f in enumerate(fam_ids):
        if f not in pairs_vec:
            continue
        B, A, items = pairs_vec[f]
        d = Q @ B.T - Q @ A.T
        if exclude is not None:
            for i, ex in enumerate(exclude):
                if ex is not None:
                    d[i, [k for k, it in enumerate(items) if it == ex]] = -9
        k = min(3, d.shape[1])
        S[:, j] = np.sort(d, axis=1)[:, -k:].mean(1)
    return S


def make_pairs(fams, aud, projects):
    """Audited usable pairs from the given projects -> {fam: [(before, after, item)]}."""
    by = collections.defaultdict(dict)
    for r in aud:
        if r['side'] in ('before', 'after') and r['project'] in projects:
            by[(r['family'], r['item'])][r['side']] = r['code']
    out = collections.defaultdict(list)
    for (fam, item), d in by.items():
        if 'before' in d and 'after' in d:
            out[fam].append((d['before'], d['after'], item))
    return out


def train(m, fams, aud, projects, epochs=6, lr=1e-4, seed=0):
    random.seed(seed); torch.manual_seed(seed)
    fam_ids = [f['id'] for f in fams]
    pairs = make_pairs(fams, aud, projects)
    queries = [r for r in aud if r['project'] in projects]
    params = [p for p in m.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.01)
    m[0].auto_model.gradient_checkpointing_enable()
    steps = 0
    for ep in range(epochs):
        random.shuffle(queries); m.train(); tot = 0.0
        for i in range(0, len(queries), 6):
            batch = queries[i:i + 6]
            qs, docs, plan = [], [], []
            for r in batch:
                cand = [p for p in pairs.get(r['family'], []) if p[2] != r['item']]
                if not cand:
                    continue
                b, a, _ = random.choice(cand)
                others = [p for f in fam_ids if f != r['family'] for p in pairs.get(f, [])]
                o = random.choice(others)[0] if others else None
                y = 1.0 if r['label'] == 'applies' else -1.0
                qs.append(CODE_Q + r['code']); base = len(docs); docs += [b, a] + ([o] if o else [])
                plan.append((y, base, base + 1, base + 2 if o else None))
            if not qs:
                continue
            with torch.autocast('cuda', dtype=torch.bfloat16):
                q = fwd(m, qs); d = fwd(m, docs)
            loss = 0.0
            for k, (y, bi, ai, oi) in enumerate(plan):
                diff = (q[k] @ d[bi] - q[k] @ d[ai]) * 20
                loss = loss + F.softplus(-y * diff)  # direction
                if y > 0 and oi is not None:  # family: own before-code over another family's
                    loss = loss + F.softplus(-(q[k] @ d[bi] - q[k] @ d[oi]) * 20)
            loss = loss / len(plan)
            opt.zero_grad(); loss.backward(); opt.step(); tot += loss.item(); steps += 1
        print(f'  epoch {ep + 1}: mean loss {tot / max(1, len(queries) / 6):.3f}', flush=True)
    m[0].auto_model.gradient_checkpointing_disable()
    return m


def evaluate(m, fams, aud, train_projects, test_project):
    fam_ids = [f['id'] for f in fams]
    pairs = make_pairs(fams, aud, train_projects)
    pv = {}
    for f, ps in pairs.items():
        pv[f] = (encode(m, [p[0] for p in ps], ''), encode(m, [p[1] for p in ps], ''), [p[2] for p in ps])
    test = [r for r in aud if r['project'] == test_project]
    Q = encode(m, [r['code'] for r in test], CODE_Q)
    S = contrast_scores(Q, pv, fam_ids)
    fpos = {f: j for j, f in enumerate(fam_ids)}
    # before-wins on own pairs
    by = collections.defaultdict(dict)
    for i, r in enumerate(test):
        if r['side'] in ('before', 'after'):
            by[r['item']][r['side']] = (i, fpos[r['family']])
    wins = [S[d['before'][0], d['before'][1]] > S[d['after'][0], d['after'][1]] for d in by.values() if 'before' in d and 'after' in d and fam_ids[d['before'][1]] in pv]
    ranks = []
    for i, r in enumerate(test):
        if r['label'] == 'applies' and r['family'] in pv:
            ranks.append(int((S[i] > S[i, fpos[r['family']]]).sum()) + 1)
    sep_pos = [S[i, fpos[r['family']]] for i, r in enumerate(test) if r['label'] == 'applies' and r['family'] in pv]
    sep_neg = [S[i, fpos[r['family']]] for i, r in enumerate(test) if r['label'] != 'applies' and r['family'] in pv]
    return {'pairs': len(wins), 'before_wins': float(np.mean(wins)) if wins else None,
            'applies': len(ranks), 'r1': float(np.mean([x <= 1 for x in ranks])) if ranks else None,
            'r3': float(np.mean([x <= 3 for x in ranks])) if ranks else None,
            'auc': auc(sep_pos, sep_neg)}


def auc(pos, neg):
    if not pos or not neg:
        return None
    pos, neg = np.array(pos), np.array(neg)
    return float(((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()))


def main():
    mode = sys.argv[1]
    fams, aud = families(), audited()
    projects = sorted({r['project'] for r in aud})
    log = open(os.path.join(PILOT, 'train-log.jsonl'), 'a', encoding='utf8')
    if mode == 'cv':
        for test in projects:
            tr = [p for p in projects if p != test]
            n_test = sum(r['project'] == test for r in aud)
            if n_test < 6:
                continue
            m = base_model()
            fr = evaluate(m, fams, aud, tr, test)
            m = add_lora(m); m = train(m, fams, aud, tr)
            tu = evaluate(m, fams, aud, tr, test)
            print(f'held out {test} ({n_test} occurrences): frozen {fr} | trained {tu}', flush=True)
            log.write(json.dumps({'mode': 'cv', 'test': test, 'frozen': fr, 'trained': tu}) + '\n'); log.flush()
            del m; torch.cuda.empty_cache()
    elif mode == 'final':
        m = add_lora(base_model()); m = train(m, fams, aud, projects)
        out = os.path.join(PILOT, 'models', 'lora-direction')
        m[0].auto_model.save_pretrained(out)
        print('saved', out)


if __name__ == '__main__':
    main()
