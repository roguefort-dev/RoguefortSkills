"""Shared loaders and scoring for the retrieval experiment."""
import glob, json, os, re
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
EXP = os.path.join(ROOT, '.cache', 'work', 'exp')
REFS = os.path.join(ROOT, 'skills', 'perf-opportunities', 'references')


def load_cards():
    return json.load(open(os.path.join(EXP, 'cards.json'), encoding='utf8'))


def load_funcs():
    return [json.loads(l) for l in open(os.path.join(EXP, 'funcs.jsonl'), encoding='utf8') if l.strip()]


def load_examples(include_unshipped=True):
    """Distilled before/after examples: [{card, project, commit, file, function, signal, lang, before, after}]."""
    paths = sorted(glob.glob(os.path.join(REFS, 'examples', '*.md')))
    if include_unshipped:
        paths += sorted(glob.glob(os.path.join(ROOT, '.cache', 'work', 'examples-unshipped', '*.md')))
    out = []
    for p in paths:
        text = open(p, encoding='utf8').read().replace('\r\n', '\n')
        for sec in re.split(r'^## ', text, flags=re.M)[1:]:
            card = sec.split(' ', 1)[0]
            for ex in re.split(r'^### ', sec, flags=re.M)[1:]:
                head, rest = ex.split('\n', 1)
                m = re.match(r'(.+?) ([0-9a-f]{6,12}) (\d{4}-\d{2}-\d{2}) · `([^`]*)`(?: · `([^`]*)`)?', head)
                sig = re.search(r'^Signal: (.*)$', rest, flags=re.M)
                blocks = re.findall(r'^(Before|After):\n```(\w*)\n(.*?)\n```', rest, flags=re.M | re.S)
                if not m or not sig or len(blocks) < 2:
                    continue
                out.append({'card': card, 'project': m.group(1), 'commit': m.group(2), 'file': m.group(4), 'function': m.group(5) or '-',
                            'signal': sig.group(1).strip(), 'lang': blocks[0][1], 'before': blocks[0][2], 'after': blocks[1][2]})
    return out


def same_commit(a, b):
    return a.startswith(b) or b.startswith(a)


class Ranker:
    """Turn query-vs-document similarities into a ranking of card ids per query.

    doc_cards[j] is the card (or list of cards) document j stands for. A card's
    score is the best similarity over its documents.
    """

    def __init__(self, doc_cards):
        self.cards = sorted({c for d in doc_cards for c in (d if isinstance(d, list) else [d])})
        self.idx = {c: i for i, c in enumerate(self.cards)}
        self.pairs = [(j, self.idx[c]) for j, d in enumerate(doc_cards) for c in (d if isinstance(d, list) else [d])]

    def card_scores(self, sims):
        """sims: (n_query, n_doc) -> (n_query, n_card) max over each card's documents."""
        out = np.full((sims.shape[0], len(self.cards)), -np.inf, dtype=np.float32)
        dj = np.array([p[0] for p in self.pairs]); ci = np.array([p[1] for p in self.pairs])
        order = np.argsort(ci, kind='stable')
        dj, ci = dj[order], ci[order]
        starts = np.flatnonzero(np.r_[True, ci[1:] != ci[:-1]])
        out[:, ci[starts]] = np.maximum.reduceat(sims[:, dj], starts, axis=1)
        return out


def first_hit_rank(scores, card_ids, gold_sets):
    """Rank (1-based) of the best-ranked gold card per query; inf if no gold card is in the ranking."""
    idx = {c: i for i, c in enumerate(card_ids)}
    ranks = []
    for row, gold in zip(scores, gold_sets):
        gi = [idx[g] for g in gold if g in idx]
        if not gi:
            ranks.append(np.inf)
            continue
        best = row[gi].max()
        ranks.append(float((row > best).sum() + 1))
    return np.array(ranks)


def summarize(ranks, ks=(1, 5, 10, 20, 50)):
    n = len(ranks)
    if n == 0:
        return {'n': 0}
    out = {'n': n}
    for k in ks:
        out[f'r@{k}'] = round(float((ranks <= k).mean()) * 100, 1)
    out['mrr'] = round(float((1.0 / ranks).mean()), 3)
    return out


def fmt(name, s):
    if not s.get('n'):
        return f'{name:<46} n=0'
    return f'{name:<46} n={s["n"]:<5}' + ' '.join(f'{k}={s[k]:>5}' for k in s if k != 'n')
