"""Retrieval experiment: can a function's code be matched to the technique card that applies to it?

    python tools/perf-retrieval/experiment/run.py <model> [--doc prose,signal,example,knn] [--query raw,strip,rename]

Queries are labelled functions from the "query" fold (the code as it stood just
before a commit that a card cites). Documents are one of:

  prose    every card's title + principle                        (5,521 cards; no leakage possible)
  signal   the one-sentence code-shape description of each distilled example
  example  the distilled before-code of each example
  knn      the raw labelled functions of the "index" fold

A query is dropped from an experiment when its commit is the source of any
document in that experiment. Scores are reported for all remaining queries and
for the "covered" ones, whose gold card has at least one document.

Each result line is also appended to .cache/work/exp/results.jsonl.
"""
import argparse, json, os, sys, time
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, Ranker, first_hit_rank, fmt, load_cards, load_examples, load_funcs, same_commit, summarize
from embed import embed
from normalize import normalize

VIEWS = {'raw': lambda c: c, 'strip': lambda c: normalize(c, 'strip'), 'rename': lambda c: normalize(c, 'rename')}


def build_docs(kind, view, cards, funcs, examples):
    """-> texts, doc_cards, source commits, kind ('text' or 'code')."""
    if kind == 'prose':
        return [f"{c['title']}. {c['principle']}" for c in cards], [c['id'] for c in cards], [], 'text', None
    if kind == 'signal':
        return [e['signal'] for e in examples], [e['card'] for e in examples], [e['commit'] for e in examples], 'text', examples
    if kind == 'example':
        return [VIEWS[view](e['before']) for e in examples], [e['card'] for e in examples], [e['commit'] for e in examples], 'code', examples
    if kind == 'knn':
        idx = [f for f in funcs if f['fold'] == 'index']
        return [VIEWS[view](f['before']) for f in idx], [f['gold'] for f in idx], [], 'code', idx
    raise ValueError(kind)


def evaluate(name, scores, card_ids, queries, log):
    """A query is "covered" when a gold card has a usable document (score above the -1 used for masking)."""
    idx = {c: i for i, c in enumerate(card_ids)}

    def cov(row, gold):
        return any(g in idx and row[idx[g]] > -0.99 for g in gold)

    ranks = first_hit_rank(scores, card_ids, [q['gold'] for q in queries])
    covered = np.array([cov(scores[i], q['gold']) for i, q in enumerate(queries)])
    groups = {'all': np.ones(len(queries), bool), 'covered': covered,
              'covered+primary': covered & np.array([q['primary'] for q in queries])}
    for g, mask in groups.items():
        s = summarize(ranks[mask])
        print(fmt(f'{name} [{g}]', s))
        log.write(json.dumps({'name': name, 'group': g, 'cards': len(card_ids), **s}) + '\n')
    # Commit level: pool the functions of one commit, a card scores its best function.
    by = {}
    for i, q in enumerate(queries):
        by.setdefault((q['project'], q['commit']), []).append(i)
    pooled, golds = [], []
    for ids in by.values():
        pooled.append(scores[ids].max(axis=0))
        golds.append(sorted({g for i in ids for g in queries[i]['gold']}))
    pooled = np.stack(pooled)
    cr = first_hit_rank(pooled, card_ids, golds)
    mask = np.array([cov(pooled[i], gs) for i, gs in enumerate(golds)])
    s = summarize(cr[mask])
    print(fmt(f'{name} [covered, per commit]', s))
    log.write(json.dumps({'name': name, 'group': 'covered-commit', 'cards': len(card_ids), **s}) + '\n')
    log.flush()
    return ranks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('--doc', default='prose,signal,example,knn')
    ap.add_argument('--query', default='raw,rename')
    ap.add_argument('--project', default='')
    args = ap.parse_args()
    cards, funcs, examples = load_cards(), load_funcs(), load_examples()
    queries_all = [f for f in funcs if f['fold'] == 'query' and (not args.project or f['project'] == args.project)]
    log = open(os.path.join(EXP, 'results.jsonl'), 'a', encoding='utf8')
    print(f'model {args.model}: {len(queries_all)} query functions, {len(examples)} distilled examples')
    for kind in args.doc.split(','):
        for view in args.query.split(','):
            dview = view if kind in ('example', 'knn') else '-'
            texts, doc_cards, src, dkind, meta = build_docs(kind, view, cards, funcs, examples)
            queries = [q for q in queries_all if not any(same_commit(q['commit'], s) for s in set(src))]
            t = time.time()
            D = embed(args.model, texts, role='doc', kind=dkind)
            Q = embed(args.model, [VIEWS[view](q['before']) for q in queries], role='query', kind='code')
            r = Ranker(doc_cards)
            sims = Q @ D.T
            scores = r.card_scores(sims)
            evaluate(f'{args.model} q={view} d={kind}', scores, r.cards, queries, log)
            if meta is not None:
                # Stricter variants: ignore documents from the query's own file, or its own project.
                qp = np.array([q['project'] for q in queries]); dp = np.array([m['project'] for m in meta])
                same_proj = qp[:, None] == dp[None, :]
                if kind == 'knn':
                    qf = np.array([q['path'] for q in queries]); df = np.array([m['path'] for m in meta])
                    evaluate(f'{args.model} q={view} d={kind} other-file', r.card_scores(np.where(same_proj & (qf[:, None] == df[None, :]), -1, sims)), r.cards, queries, log)
                evaluate(f'{args.model} q={view} d={kind} other-project', r.card_scores(np.where(same_proj, -1, sims)), r.cards, queries, log)
            print(f'  ({len(texts)} docs, {len(r.cards)} cards, {len(queries)} queries, {time.time() - t:.0f}s)')


if __name__ == '__main__':
    main()
