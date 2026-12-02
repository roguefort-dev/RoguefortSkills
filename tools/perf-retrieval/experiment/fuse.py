"""Compare and combine document types on one footing: every ranking is over all cards in the library.

    python tools/perf-retrieval/experiment/fuse.py <model> [--view raw] [--scope any|other-file|other-project]

A card with no document of a given type gets no score from that type, so a
gold card without, say, an example counts as a miss for "example" alone. The
combined rankings fall back on the card's prose.

Queries: the "query" fold, minus every commit that is the source of a distilled example.
"""
import argparse, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, Ranker, first_hit_rank, fmt, load_cards, load_examples, load_funcs, same_commit, summarize
from embed import embed
from normalize import normalize

VIEWS = {'raw': lambda c: c, 'strip': lambda c: normalize(c, 'strip'), 'rename': lambda c: normalize(c, 'rename')}


def full(scores, ranker, card_ids):
    """Spread a (query, ranker.cards) matrix over the full card list; missing cards get -inf."""
    pos = {c: i for i, c in enumerate(card_ids)}
    out = np.full((scores.shape[0], len(card_ids)), -np.inf, dtype=np.float32)
    out[:, [pos[c] for c in ranker.cards]] = scores
    return out


def zrow(m):
    """Standardise each query's scores over the cards that have one."""
    ok = np.isfinite(m)
    mu = np.where(ok, m, 0).sum(1, keepdims=True) / np.maximum(ok.sum(1, keepdims=True), 1)
    sd = np.sqrt((np.where(ok, m - mu, 0) ** 2).sum(1, keepdims=True) / np.maximum(ok.sum(1, keepdims=True), 1)) + 1e-6
    return np.where(ok, (m - mu) / sd, -np.inf)


def build(model, view, scope, project=''):
    cards, funcs, examples = load_cards(), load_funcs(), load_examples()
    card_ids = [c['id'] for c in cards]
    src = {e['commit'] for e in examples}
    queries = [f for f in funcs if f['fold'] == 'query' and not any(same_commit(f['commit'], s) for s in src)
               and (not project or f['project'] == project)]
    index = [f for f in funcs if f['fold'] == 'index']
    V = VIEWS[view]
    Q = embed(model, [V(q['before']) for q in queries], role='query', kind='code')
    qp = np.array([q['project'] for q in queries]); qf = np.array([q['path'] for q in queries])

    def mask(sims, meta, path_key):
        if scope == 'any':
            return sims
        same = qp[:, None] == np.array([m['project'] for m in meta])[None, :]
        if scope == 'other-file':
            same &= qf[:, None] == np.array([m[path_key] for m in meta])[None, :]
        return np.where(same, -np.inf, sims)

    S = {}
    S['prose'] = Q @ embed(model, [f"{c['title']}. {c['principle']}" for c in cards], role='doc', kind='text').T
    r = Ranker([e['card'] for e in examples])
    S['signal'] = full(r.card_scores(mask(Q @ embed(model, [e['signal'] for e in examples], role='doc', kind='text').T, examples, 'file')), r, card_ids)
    S['example'] = full(r.card_scores(mask(Q @ embed(model, [V(e['before']) for e in examples], role='doc', kind='code').T, examples, 'file')), r, card_ids)
    r = Ranker([f['gold'] for f in index])
    S['knn'] = full(r.card_scores(mask(Q @ embed(model, [V(f['before']) for f in index], role='doc', kind='code').T, index, 'path')), r, card_ids)
    return card_ids, queries, S


def report(name, scores, card_ids, queries, subset=None, log=None):
    ranks = first_hit_rank(scores, card_ids, [q['gold'] for q in queries])
    if subset is not None:
        ranks = ranks[subset]
    s = summarize(ranks)
    print(fmt(name, s))
    if log:
        log.write(json.dumps({'name': name, **s}) + '\n')
    return ranks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('--view', default='raw')
    ap.add_argument('--scope', default='any')
    a = ap.parse_args()
    card_ids, queries, S = build(a.model, a.view, a.scope)
    log = open(os.path.join(EXP, 'results.jsonl'), 'a', encoding='utf8')
    tag = f'{a.model} {a.view} {a.scope}'
    print(f'{tag}: {len(queries)} queries, {len(card_ids)} cards')
    has = {k: np.array([any(np.isfinite(S[k][i, card_ids.index(g)]) for g in q['gold']) for i, q in enumerate(queries)]) for k in ('signal', 'example', 'knn')}
    for k in ('prose', 'signal', 'example', 'knn'):
        report(f'{tag} | {k}', S[k], card_ids, queries, log=log)
    Z = {k: zrow(v) for k, v in S.items()}
    neg = lambda m: np.where(np.isfinite(m), m, -1e9)
    combos = {
        'prose+signal (max z)': np.maximum(Z['prose'], neg(Z['signal'])),
        'prose+signal+example (max z)': np.maximum.reduce([Z['prose'], neg(Z['signal']), neg(Z['example'])]),
        'prose+knn (max z)': np.maximum(Z['prose'], neg(Z['knn'])),
        'all four (max z)': np.maximum.reduce([Z['prose'], neg(Z['signal']), neg(Z['example']), neg(Z['knn'])]),
        'all four (sum of available z)': sum(np.where(np.isfinite(Z[k]), Z[k], 0) for k in Z),
    }
    for name, m in combos.items():
        report(f'{tag} | {name}', m, card_ids, queries, log=log)
    print('-- only queries whose gold card has that document type --')
    for k in ('signal', 'example', 'knn'):
        report(f'{tag} | prose, on {k}-covered', S['prose'], card_ids, queries, has[k], log)
        report(f'{tag} | {k}, on {k}-covered', S[k], card_ids, queries, has[k], log)
    anyc = has['signal'] | has['knn']
    report(f'{tag} | prose, on covered by any', S['prose'], card_ids, queries, anyc, log)
    report(f'{tag} | all four (sum z), on covered by any', combos['all four (sum of available z)'], card_ids, queries, anyc, log)
    report(f'{tag} | all four (max z), on covered by any', combos['all four (max z)'], card_ids, queries, anyc, log)


if __name__ == '__main__':
    main()
