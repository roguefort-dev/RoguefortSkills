"""Test search over a real code base: rank technique cards for every function.

    python tools/perf-retrieval/experiment/scan.py <name> [--lora tag] [--top 5]

Reads  .cache/work/exp/scan-<name>.jsonl      functions (extract.py)
       .cache/work/exp/review-<name>.jsonl    optional: what a full LLM review found (review_set.py)
Writes .cache/work/exp/scan-<name>-hits.jsonl   per function: top cards with scores
       .cache/work/exp/scan-<name>-judge.tsv    a sample of (function, card) pairs for a precision check

With a review set it reports:
  - whether the search score separates functions the review flagged from the rest (AUC; 0.5 = no better than chance)
  - how often a flagged function's top-k contains a card the review cited for it
"""
import argparse, json, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, load_cards


def auc(pos, neg):
    allv = np.concatenate([pos, neg]); order = allv.argsort(); ranks = np.empty(len(allv)); ranks[order] = np.arange(1, len(allv) + 1)
    return (ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name'); ap.add_argument('--lora', default=''); ap.add_argument('--top', type=int, default=5)
    a = ap.parse_args()
    cards = load_cards(); ids = [c['id'] for c in cards]
    prose = [f"{c['title']}. {c['principle']} {c['why']}" for c in cards]
    fns = [json.loads(l) for l in open(os.path.join(EXP, f'scan-{a.name}.jsonl'), encoding='utf8')]
    code = [f['code'] for f in fns]
    if a.lora:
        import finetune as ft
        from sentence_transformers import SentenceTransformer
        from peft import LoraConfig, get_peft_model
        from safetensors.torch import load_file
        model = SentenceTransformer(ft.NAME, device='cuda', tokenizer_kwargs={'padding_side': 'left'}); model.max_seq_length = 768
        base = model[0].auto_model
        model[0].auto_model = get_peft_model(base, LoraConfig(r=16, lora_alpha=32, target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj']))
        sd = load_file(os.path.join(EXP, 'models', a.lora, 'model.safetensors'))
        missing, unexpected = base.load_state_dict(sd, strict=False)
        assert not unexpected and not missing, (missing[:3], unexpected[:3])
        D = ft.encode(model, prose, ft.DP, 768); Q = ft.encode(model, code, ft.QP, 768)
    else:
        from embed import embed
        qp, dp = 'Find the most relevant comment given the following code snippet:\n', 'Candidate comment:\n'
        D = embed('jina-code', prose, role='doc', kind='text', prefix=dp); Q = embed('jina-code', code, role='query', kind='code', prefix=qp)
    tag = a.lora or 'frozen'
    top_idx, top_val = [], []
    for i in range(0, len(Q), 2000):
        S = Q[i:i + 2000] @ D.T
        ix = np.argsort(-S, 1)[:, :50]
        top_idx.append(ix); top_val.append(np.take_along_axis(S, ix, 1))
    top_idx, top_val = np.concatenate(top_idx), np.concatenate(top_val)
    with open(os.path.join(EXP, f'scan-{a.name}-hits-{tag}.jsonl'), 'w', encoding='utf8') as out:
        for f, ix, v in zip(fns, top_idx, top_val):
            out.write(json.dumps({'path': f['path'], 'name': f['name'], 'start': f['start'], 'end': f['end'],
                                  'top': [[ids[j], round(float(s), 4)] for j, s in zip(ix[:a.top], v[:a.top])]}) + '\n')
    print(f'{tag}: {len(fns)} functions scored against {len(ids)} cards; best-card score median {np.median(top_val[:, 0]):.3f}, p90 {np.percentile(top_val[:, 0], 90):.3f}')

    rpath = os.path.join(EXP, f'review-{a.name}.jsonl')
    if os.path.exists(rpath):
        review = [json.loads(l) for l in open(rpath, encoding='utf8')]
        by = {}
        for i, f in enumerate(fns):
            by.setdefault(f['path'], []).append(i)
        gold = {}
        for r in review:
            end = r['line'] + r['code'].count('\n')
            for i in by.get(r['path'], []):
                if fns[i]['start'] <= end and r['line'] <= fns[i]['end']:
                    gold.setdefault(i, set()).update(r['gold'])
        flagged = np.zeros(len(fns), bool); flagged[list(gold)] = True
        print(f'{int(flagged.sum())} functions overlap a review finding')
        print(f'AUC of best-card score for flagged vs other functions: {auc(top_val[flagged, 0], top_val[~flagged, 0]):.3f}')
        lines = np.array([f['end'] - f['start'] + 1 for f in fns])
        print(f'AUC of function length alone: {auc(lines[flagged].astype(float), lines[~flagged].astype(float)):.3f}')
        for k in (5, 10, 20, 50):
            hit = np.mean([bool({ids[j] for j in top_idx[i, :k]} & g) for i, g in gold.items()])
            print(f'flagged functions with a review-cited card in the top {k}: {hit * 100:.1f}%')

    # Sample for a precision check: best-scoring pairs overall, and each function's top card for a random set.
    random.seed(1)
    best = np.argsort(-top_val[:, 0])
    seen_cards, strong = {}, []
    for i in best:  # at most 2 pairs per card, so one generic card does not fill the sample
        c = ids[top_idx[i, 0]]
        if seen_cards.get(c, 0) < 2:
            seen_cards[c] = seen_cards.get(c, 0) + 1; strong.append(i)
        if len(strong) == 30:
            break
    rand = random.sample(range(len(fns)), 30)
    with open(os.path.join(EXP, f'scan-{a.name}-judge-{tag}.tsv'), 'w', encoding='utf8') as out:
        for group, sel in (('top', strong), ('random', rand)):
            for i in sel:
                j = top_idx[i, 0]
                out.write('\t'.join([group, fns[i]['path'], str(fns[i]['start']), str(fns[i]['end']), fns[i]['name'], ids[j],
                                     cards[j]['title'], cards[j]['principle'].replace('\t', ' '), f'{top_val[i, 0]:.3f}']) + '\n')


if __name__ == '__main__':
    main()
