"""Probe what moves zero-shot code -> card retrieval: prompts, card text, and which part of the function is the query.

    python tools/perf-retrieval/experiment/probe.py <model>

Every ranking is over all cards; queries are the whole "query" fold. The "hunk"
queries are an oracle: they use the lines the cited commit went on to change,
which a real linter does not know. They show how much is lost by embedding a
whole function when only a few lines carry the pattern.
"""
import difflib, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from data import first_hit_rank, fmt, load_cards, load_funcs, summarize
from embed import MODELS, embed


def hunk(f, ctx):
    a = f['before'].split('\n')
    if f['after'] is None:
        return f['before']
    keep = set()
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(None, a, f['after'].split('\n'), autojunk=False).get_opcodes():
        if tag != 'equal':
            keep.update(range(max(0, i1 - ctx), min(len(a), max(i2, i1 + 1) + ctx)))
    return '\n'.join(a[i] for i in sorted(keep)) or f['before']


def windows(code, size=20, step=10):
    lines = code.split('\n')
    if len(lines) <= size:
        return [code]
    return ['\n'.join(lines[i:i + size]) for i in range(0, max(1, len(lines) - size + step), step)]


def main():
    model = sys.argv[1]
    cards = load_cards()
    ids = [c['id'] for c in cards]
    queries = [f for f in load_funcs() if f['fold'] == 'query']
    gold = [q['gold'] for q in queries]
    docs = {
        'title': [c['title'] for c in cards],
        'title+principle': [f"{c['title']}. {c['principle']}" for c in cards],
        'title+principle+why': [f"{c['title']}. {c['principle']} {c['why']}" for c in cards],
    }
    jina = model == 'jina-code'
    prompts = {'default': (None, None)}
    if jina:
        prompts = {'code2code/snippet': (None, None),
                   'code2nl': ('Find the most relevant comment given the following code snippet:\n', 'Candidate comment:\n'),
                   'none': ('', '')}

    def run(name, qtexts, dtexts, qp=None, dp=None, pool=None):
        D = embed(model, dtexts, role='doc', kind='text', prefix=dp)
        Q = embed(model, qtexts, role='query', kind='code', prefix=qp)
        S = Q @ D.T
        if pool is not None:
            S = np.stack([S[idx].max(0) for idx in pool])
        print(fmt(f'{model} | {name}', summarize(first_hit_rank(S, ids, gold))))

    full = [q['before'] for q in queries]
    best = None
    for pn, (qp, dp) in prompts.items():
        run(f'prompt={pn}, doc=title+principle', full, docs['title+principle'], qp, dp)
    qp, dp = prompts.get('code2nl', (None, None))
    for dn, d in docs.items():
        run(f'doc={dn}', full, d, qp, dp)
    d = docs['title+principle']
    for ctx in (2, 6):
        run(f'ORACLE query=changed lines +-{ctx}', [hunk(q, ctx) for q in queries], d, qp, dp)
    for size in (12, 24):
        texts, pool = [], []
        for q in queries:
            w = windows(q['before'], size, size // 2)
            pool.append(list(range(len(texts), len(texts) + len(w))))
            texts += w
        run(f'query={size}-line windows, best window', texts, d, qp, dp, pool)


if __name__ == '__main__':
    main()
