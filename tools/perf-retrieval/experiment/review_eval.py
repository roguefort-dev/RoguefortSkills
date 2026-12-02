"""Score retrieval against a review-derived labelled set (review_set.py).

    python tools/perf-retrieval/experiment/review_eval.py <model> <name> [--adapter path.pt] [--universe all|synth]

Queries are the code excerpts a finished LLM review attached to each
opportunity; gold is the set of cards that review cited for it. Reported per
excerpt and per opportunity (an opportunity's excerpts pooled, best score per card).
"""
import argparse, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, first_hit_rank, fmt, load_cards, summarize
from embed import embed


def load_review(name):
    return [json.loads(l) for l in open(os.path.join(EXP, f'review-{name}.jsonl'), encoding='utf8')]


def pooled(S, rows):
    by = {}
    for i, r in enumerate(rows):
        by.setdefault(r['op'], []).append(i)
    return np.stack([S[ix].max(0) for ix in by.values()]), [sorted({g for i in ix for g in rows[i]['gold']}) for ix in by.values()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model'); ap.add_argument('name')
    a = ap.parse_args()
    cards, rows = load_cards(), load_review(a.name)
    ids = [c['id'] for c in cards]
    Q = embed(a.model, [r['code'] for r in rows], role='query', kind='code')
    for dn, texts in {'title+principle': [f"{c['title']}. {c['principle']}" for c in cards],
                      'title+principle+why': [f"{c['title']}. {c['principle']} {c['why']}" for c in cards]}.items():
        S = Q @ embed(a.model, texts, role='doc', kind='text').T
        print(fmt(f'{a.model} review:{a.name} frozen doc={dn} | per excerpt', summarize(first_hit_rank(S, ids, [r['gold'] for r in rows]))))
        P, G = pooled(S, rows)
        print(fmt(f'{a.model} review:{a.name} frozen doc={dn} | per opportunity', summarize(first_hit_rank(P, ids, G))))


if __name__ == '__main__':
    main()
