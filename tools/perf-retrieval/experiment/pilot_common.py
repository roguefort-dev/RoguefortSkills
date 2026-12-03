"""Shared data for the scanner pilot: families, example pairs, chunks, references, token costs."""
import glob, json, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, ROOT, load_cards, load_examples

PILOT = os.path.join(ROOT, '.cache', 'work', 'pilot')


def families():
    return json.load(open(os.path.join(PILOT, 'families.json'), encoding='utf8'))


def family_text(f, cards=None):
    cards = cards or {c['id']: c for c in load_cards()}
    members = ' '.join(f"{cards[c]['title']}. {cards[c]['principle']}" for c in f['cards'] + f.get('siblings', []) if c in cards)
    return f"{f['name']}. {f['evidence']} {f['change']} {members}"


def family_entry(f):
    """What a reviewer reads per candidate: the family's catalog section without the example."""
    pre = ' '.join(f['preconditions'])
    return f"{f['name']}\nEvidence: {f['evidence']}\nPreconditions: {pre}\nChange: {f['change']}\nAlready applied: {f['already_applied']}"


def audited():
    return [json.loads(l) for l in open(os.path.join(PILOT, 'audited.jsonl'), encoding='utf8')]


def example_pairs(fams, exclude_projects=()):
    """Before/after pairs per family: audited usable changes plus distilled examples of member cards.

    -> {family: [(before, after, source)]}, {family: [signal]}
    """
    aud = audited()
    by_item = {}
    for r in aud:
        if r['side'] in ('before', 'after') and r['project'] not in exclude_projects:
            by_item.setdefault((r['family'], r['item']), {})[r['side']] = r
    pairs = {f['id']: [] for f in fams}
    for (fam, item), d in by_item.items():
        if 'before' in d and 'after' in d:
            pairs[fam].append((d['before']['code'], d['after']['code'], f"audit:{item}:{d['before']['project']}"))
    signals = {f['id']: [] for f in fams}
    ex = load_examples(include_unshipped=True)
    for f in fams:
        members = set(f['cards'] + f.get('siblings', []))
        for e in ex:
            if e['card'] in members and e['project'] not in exclude_projects:
                pairs[f['id']].append((e['before'], e['after'], f"example:{e['card']}:{e['project']}"))
                signals[f['id']].append(e['signal'])
    return pairs, signals


def chunks(name):
    return [json.loads(l) for l in open(os.path.join(EXP, f'scan-{name}.jsonl'), encoding='utf8')]


def reference(name, fams):
    """-> list of {path, lo, hi, families:set, id, ...}."""
    fam_ids = {f['id'] for f in fams}
    if name == 'spectral':
        ref = json.load(open(os.path.join(PILOT, 'reference-spectral.json'), encoding='utf8'))
        out = [dict(r, families={r['family']}, id=f"r{i}") for i, r in enumerate(ref) if r['family'] in fam_ids]
        return out
    if name == 'wavetable':  # development reference: review excerpts whose cited cards belong to a pilot family
        c2f = {}
        for f in fams:
            for c in f['cards'] + f.get('siblings', []):
                c2f.setdefault(c, set()).add(f['id'])
        out = []
        for i, l in enumerate(open(os.path.join(EXP, 'review-wavetable.jsonl'), encoding='utf8')):
            r = json.loads(l)
            fs = {x for g in r['gold'] for x in c2f.get(g, ())}
            if fs:
                out.append({'path': r['path'], 'lo': r['line'], 'hi': r['line'] + r['code'].count('\n'), 'families': fs, 'id': f"op{r['op']}", 'op': r['op']})
        return out
    raise ValueError(name)


def match_matrix(chs, ref, fam_ids):
    """M[i, j] = list of reference ids that chunk i with family j would recover."""
    by_path = {}
    for r in ref:
        by_path.setdefault(r['path'], []).append(r)
    pos = {f: j for j, f in enumerate(fam_ids)}
    hits = {}
    for i, c in enumerate(chs):
        for r in by_path.get(c['path'], []):
            if c['start'] <= r['hi'] and r['lo'] <= c['end']:
                for f in r['families']:
                    hits.setdefault((i, pos[f]), set()).add(r['id'])
    return hits


_tok = None


def ntokens(texts):
    global _tok
    if _tok is None:
        from transformers import AutoTokenizer
        _tok = AutoTokenizer.from_pretrained('Qwen/Qwen3-Embedding-0.6B')
    return np.array([len(_tok(t, add_special_tokens=False)['input_ids']) for t in texts])
