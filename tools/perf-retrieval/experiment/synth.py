"""Evaluate synthetic "before" code: every card gets a signal sentence and generic C / TypeScript snippets
written by a language model from the card's prose alone (prompts/synth.md).

    python tools/perf-retrieval/experiment/synth.py <model>

Because every card in the universe has the same kinds of document, no card is
favoured for having examples. The universe is the set of cards with a synthetic
record. Queries are real labelled functions from the "query" fold (minus
commits used as distilled examples), so this measures synthetic-to-real transfer.

Part 1 ranks with frozen embeddings. Part 2 trains the small adapter on
synthetic pairs only, then on synthetic plus real pairs, and reports cards
with and without real training pairs separately.
"""
import glob, json, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, ROOT, Ranker, first_hit_rank, fmt, load_cards, load_examples, load_funcs, same_commit, summarize
from embed import embed
from fuse import zrow
from train import apply, fit


def load_synth():
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, '.cache', 'work', 'synth', 'out', '*.txt'))):
        text = open(p, encoding='utf8').read().replace('\r\n', '\n')
        for rec in re.split(r'^===== *', text, flags=re.M)[1:]:
            cid, _, body = rec.partition('\n')
            m = re.match(r'signal: ?(.*?)\n--- c\n(.*?)\n--- ts\n(.*)$', body.strip() + '\n', flags=re.S)
            if not m:
                continue
            clean = lambda s: None if s.strip().lower() in ('none', '') else s.strip('\n').replace('```', '')
            out[cid.strip()] = {'signal': m.group(1).strip(), 'c': clean(m.group(2)), 'ts': clean(m.group(3))}
    return out


def main():
    model = sys.argv[1]
    cards, funcs, examples, synth = load_cards(), load_funcs(), load_examples(), load_synth()
    U = [c for c in cards if c['id'] in synth]
    ids = [c['id'] for c in U]; pos = {c: i for i, c in enumerate(ids)}
    src = {e['commit'] for e in examples}
    test = [f for f in funcs if f['fold'] == 'query' and not any(same_commit(f['commit'], s) for s in src) and any(g in pos for g in f['gold'])]
    gold = [f['gold'] for f in test]
    print(f'{model}: universe {len(ids)} cards ({sum(1 for c in ids if synth[c]["c"])} with C code, {sum(1 for c in ids if synth[c]["ts"])} with TS code), {len(test)} test functions')
    log = open(os.path.join(EXP, 'results.jsonl'), 'a', encoding='utf8')

    def rep(name, S, mask=None):
        r = first_hit_rank(S, ids, gold)
        s = summarize(r if mask is None else r[mask])
        print(fmt(f'{model} synth | {name}', s)); log.write(json.dumps({'name': f'{model} synth | {name}', **s}) + '\n')

    Q = embed(model, [f['before'] for f in test], role='query', kind='code')
    D = embed(model, [f"{c['title']}. {c['principle']} {c['why']}" for c in U], role='doc', kind='text')
    S = {'prose': Q @ D.T, 'signal': Q @ embed(model, [synth[c]['signal'] for c in ids], role='doc', kind='text').T}
    for lang in ('c', 'ts'):
        have = [c for c in ids if synth[c][lang]]
        sims = Q @ embed(model, [synth[c][lang] for c in have], role='doc', kind='code').T
        full = np.full((len(test), len(ids)), -np.inf, dtype=np.float32)
        full[:, [pos[c] for c in have]] = sims
        S[lang] = full
    for k in S:
        rep(f'frozen, doc={k}', S[k])
    Z = {k: zrow(v) for k, v in S.items()}
    zsum = lambda ks: sum(np.where(np.isfinite(Z[k]), Z[k], 0) for k in ks) / np.maximum(sum(np.isfinite(Z[k]).astype(np.float32) for k in ks), 1)
    rep('frozen, mean z of prose+signal', zsum(['prose', 'signal']))
    rep('frozen, mean z of prose+signal+c', zsum(['prose', 'signal', 'c']))
    rep('frozen, mean z of prose+signal+c+ts', zsum(['prose', 'signal', 'c', 'ts']))

    # ---- adapter ----
    def pairs_matrix(pairs):
        X = embed(model, [p[0] for p in pairs], role='query', kind='code')
        Y = np.zeros((len(pairs), len(ids)), dtype=np.float32)
        for i, p in enumerate(pairs):
            Y[i, [pos[g] for g in p[1]]] = 1
        return X, Y

    syn_pairs = [(synth[c][lang], [c]) for c in ids for lang in ('c', 'ts') if synth[c][lang]]
    real_pairs = [(f['before'], [g for g in f['gold'] if g in pos]) for f in funcs if f['fold'] == 'index']
    real_pairs += [(e['before'], [e['card']]) for e in examples if e['card'] in pos]
    real_pairs = [p for p in real_pairs if p[1]]
    seen_real = {g for p in real_pairs for g in p[1]}
    has_real = np.array([any(g in seen_real for g in f['gold']) for f in test])
    Xs, Ys = pairs_matrix(syn_pairs); Xr, Yr = pairs_matrix(real_pairs)
    dev_idx = np.arange(len(real_pairs)) % 5 == 0
    Xdev, Ydev = Xr[dev_idx], [[pos[g] for g in p[1]] for p, d in zip(real_pairs, dev_idx) if d]
    print(f'{len(syn_pairs)} synthetic pairs, {len(real_pairs)} real pairs over {len(seen_real)} cards; {int(has_real.sum())} test functions have a gold card with real pairs, {int((~has_real).sum())} do not')

    rep('frozen prose | gold has real pairs', S['prose'], has_real)
    rep('frozen prose | gold has NO real pairs', S['prose'], ~has_real)
    runs = {
        'adapter synth-only': (Xs, Ys),
        'adapter real-only': (Xr[~dev_idx], Yr[~dev_idx]),
        'adapter synth+real': (np.concatenate([Xs, Xr[~dev_idx]]), np.concatenate([Ys, Yr[~dev_idx]])),
    }
    for name, (X, Y) in runs.items():
        m = fit(X, Y, D, Xdev, Ydev)
        T = apply(m, Q, D)
        rep(f'{name}', T)
        rep(f'{name} | gold has real pairs', T, has_real)
        rep(f'{name} | gold has NO real pairs', T, ~has_real)


if __name__ == '__main__':
    main()
