"""Fine-tune the embedding model itself (LoRA) so that "before" code lands near its card.

    python tools/perf-retrieval/experiment/finetune.py [--epochs 4] [--dilute] [--real] [--tag name]

Training pairs are synthetic only by default: each card's generic C and
TypeScript before-snippets (prompts/synth.md) against the card's prose. Every
card in the universe has pairs, so the model cannot win by learning which
cards are popular. Tests are real code it has never seen:

  commit set   labelled C functions of the "query" fold
  review set   TypeScript / Rust excerpts from a finished LLM review (if present)

Both are ranked over the synthetic universe (cards that have a synthetic
record), before and after tuning.

--dilute  wrap each snippet in unrelated real code (from the index fold), since
          real functions bury the pattern among other lines
--real    also train on the real pairs of the index fold (reported separately,
          because that again favours cards with real examples)
"""
import argparse, glob, json, os, random, sys
import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, first_hit_rank, fmt, load_cards, load_examples, load_funcs, same_commit, summarize
from synth import load_synth

NAME = 'jinaai/jina-code-embeddings-0.5b'
QP = 'Find the most relevant comment given the following code snippet:\n'
DP = 'Candidate comment:\n'


def encode(model, texts, prefix, max_len, bs=32):
    out = []
    order = sorted(range(len(texts)), key=lambda i: -len(texts[i]))
    model.eval()
    with torch.no_grad(), torch.autocast('cuda', dtype=torch.bfloat16):
        for i in range(0, len(order), bs):
            feats = model.tokenize([prefix + texts[j] for j in order[i:i + bs]])
            feats = {k: v.to('cuda') for k, v in feats.items() if torch.is_tensor(v)}
            out.append(F.normalize(model(feats)['sentence_embedding'].float(), dim=-1).cpu())
    v = torch.cat(out).numpy()
    res = np.zeros_like(v)
    res[order] = v
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--epochs', type=int, default=4)
    ap.add_argument('--bs', type=int, default=16)
    ap.add_argument('--lr', type=float, default=1e-4)
    ap.add_argument('--rank', type=int, default=16)
    ap.add_argument('--dilute', action='store_true')
    ap.add_argument('--real', action='store_true')
    ap.add_argument('--holdout-review', action='store_true', help='give the cards cited by the review set no training pairs')
    ap.add_argument('--tag', default='lora')
    a = ap.parse_args()
    random.seed(0); torch.manual_seed(0)

    from sentence_transformers import SentenceTransformer
    from peft import LoraConfig, get_peft_model
    cards, funcs, examples, synth = load_cards(), load_funcs(), load_examples(), load_synth()
    U = [c for c in cards if c['id'] in synth]
    ids = [c['id'] for c in U]; pos = {c: i for i, c in enumerate(ids)}
    prose = [f"{c['title']}. {c['principle']} {c['why']}" for c in U]
    src = {e['commit'] for e in examples}
    test = [f for f in funcs if f['fold'] == 'query' and not any(same_commit(f['commit'], s) for s in src) and any(g in pos for g in f['gold'])]
    review_files = sorted(glob.glob(os.path.join(EXP, 'review-*.jsonl')))  # any review-derived set (review_set.py)
    review = [json.loads(l) for f in review_files for l in open(f, encoding='utf8')]
    review = [r for r in review if any(g in pos for g in r['gold'])]
    filler = [f['before'] for f in funcs if f['fold'] == 'index']

    model = SentenceTransformer(NAME, device='cuda', tokenizer_kwargs={'padding_side': 'left'})
    model.max_seq_length = 768
    log = open(os.path.join(EXP, 'results.jsonl'), 'a', encoding='utf8')

    all_ids = [c['id'] for c in cards]
    all_prose = [f"{c['title']}. {c['principle']} {c['why']}" for c in cards]
    in_u = np.array([c in pos for c in all_ids])

    def evaluate(label):
        D = encode(model, all_prose, DP, 768)
        for name, rows, key in (('commit set (C)', test, 'before'), ('review set (TS/Rust)', review, 'code')):
            if not rows:
                continue
            Q = encode(model, [r[key] for r in rows], QP, 768)
            S_all = Q @ D.T
            for uni, S in ((f'{len(ids)} cards', np.where(in_u[None, :], S_all, -np.inf)), (f'all {len(all_ids)} cards', S_all)):
                s = summarize(first_hit_rank(S, all_ids, [r['gold'] for r in rows]))
                print(fmt(f'{a.tag} {label} | {name}, {uni}', s), flush=True)
                log.write(json.dumps({'name': f'{a.tag} {label} | {name}, {uni}', **s}) + chr(10)); log.flush()
                if key == 'code':
                    by = {}
                    for i, r in enumerate(rows):
                        by.setdefault(r['op'], []).append(i)
                    P = np.stack([S[ix].max(0) for ix in by.values()])
                    G = [sorted({g for i in ix for g in rows[i]['gold']}) for ix in by.values()]
                    s = summarize(first_hit_rank(P, all_ids, G))
                    print(fmt(f'{a.tag} {label} | {name} per opportunity, {uni}', s), flush=True)
                    log.write(json.dumps({'name': f'{a.tag} {label} | {name} per opportunity, {uni}', **s}) + chr(10))

    evaluate('before tuning')

    held = {g for r in review for g in r['gold']} if a.holdout_review else set()
    pairs = [(synth[c][lang], pos[c]) for c in ids for lang in ('c', 'ts') if synth[c][lang] and c not in held]
    if a.real:
        pairs += [(f['before'], pos[g]) for f in funcs if f['fold'] == 'index' for g in f['gold'] if g in pos and g not in held]
        pairs += [(e['before'], pos[e['card']]) for e in examples if e['card'] in pos and e['card'] not in held]
    print(f'{len(pairs)} training pairs over {len({p[1] for p in pairs})} cards', flush=True)

    def dilute(code):
        if not a.dilute or random.random() < 0.3:
            return code
        def piece():
            lines = random.choice(filler).split('\n')
            n = random.randint(4, 18); s = random.randint(0, max(0, len(lines) - n))
            return '\n'.join(lines[s:s + n])
        return '\n\n'.join([piece(), code, piece()][random.randint(0, 1):random.randint(2, 3)])

    model[0].auto_model = get_peft_model(model[0].auto_model, LoraConfig(r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.05,
                                                                          target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj']))
    model[0].auto_model.gradient_checkpointing_enable()
    params = [p for p in model.parameters() if p.requires_grad]
    print(f'{sum(p.numel() for p in params) / 1e6:.1f}M trainable weights', flush=True)
    opt = torch.optim.AdamW(params, lr=a.lr, weight_decay=0.01)
    steps = a.epochs * (len(pairs) // a.bs)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=steps, pct_start=0.1)
    model.max_seq_length = 384
    step = 0
    for ep in range(a.epochs):
        random.shuffle(pairs)
        model.train()
        for i in range(0, len(pairs) - a.bs + 1, a.bs):
            batch = pairs[i:i + a.bs]
            cards_in = sorted({p[1] for p in batch})
            col = {c: j for j, c in enumerate(cards_in)}
            with torch.autocast('cuda', dtype=torch.bfloat16):
                fq = {k: v.to('cuda') for k, v in model.tokenize([QP + dilute(p[0]) for p in batch]).items() if torch.is_tensor(v)}
                fd = {k: v.to('cuda') for k, v in model.tokenize([DP + prose[c] for c in cards_in]).items() if torch.is_tensor(v)}
                q = F.normalize(model(fq)['sentence_embedding'].float(), dim=-1)
                d = F.normalize(model(fd)['sentence_embedding'].float(), dim=-1)
            logits = q @ d.T / 0.05
            target = torch.tensor([col[p[1]] for p in batch], device='cuda')
            loss = F.cross_entropy(logits, target)
            opt.zero_grad(); loss.backward(); opt.step(); sched.step(); step += 1
            if step % 20 == 0:
                print(f'  step {step}/{steps} loss {loss.item():.3f}', flush=True)
        model.max_seq_length = 768
        evaluate(f'after epoch {ep + 1}')
        model.max_seq_length = 384
    os.makedirs(os.path.join(EXP, 'models'), exist_ok=True)
    model[0].auto_model.save_pretrained(os.path.join(EXP, 'models', a.tag))


if __name__ == '__main__':
    main()
