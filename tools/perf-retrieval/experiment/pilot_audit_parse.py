"""Parse the audit outputs into labelled occurrences.

    python tools/perf-retrieval/experiment/pilot_audit_parse.py

Reads  .cache/work/pilot/audit/items.json and out/batch-NN.txt
Writes .cache/work/pilot/audited.jsonl, one record per labelled occurrence:
         family, label (applies | already | no), project, commit, path, function,
         code (the marked lines, with up to 3 lines of context on each side), item id, verdict, note
       and prints yield per family.

change items: usable/partial give an `applies` occurrence (marked BEFORE lines)
and an `already` occurrence (marked AFTER lines, when present; for `partial`
the after side is skipped because it still has a remaining occurrence).
candidate items: applies -> applies, already -> already, no -> no.
incidental / different / ambiguous / insufficient give nothing.
"""
import collections, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(__file__))
from data import ROOT, load_funcs

PILOT = os.path.join(ROOT, '.cache', 'work', 'pilot')
CTX = 3


def ranges(spec, n):
    out = []
    for part in re.split(r'[,;]\s*', spec or ''):
        m = re.match(r'\s*(\d+)\s*(?:-\s*(\d+))?\s*$', part)
        if m:
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            a, b = max(1, min(a, b)), min(n, max(a, b))
            if a <= b:
                out.append((a, b))
    return out


def window(code, spec):
    lines = code.split('\n')
    rs = ranges(spec, len(lines))
    if not rs:
        return None, None
    lo, hi = min(r[0] for r in rs), max(r[1] for r in rs)
    lo, hi = max(1, lo - CTX), min(len(lines), hi + CTX)
    return '\n'.join(lines[lo - 1:hi]), (lo, hi)


def main():
    items = {it['id']: it for it in json.load(open(os.path.join(PILOT, 'audit', 'items.json'), encoding='utf8'))}
    funcs = load_funcs()
    recs, seen, problems = [], set(), []
    for p in sorted(glob.glob(os.path.join(PILOT, 'audit', 'out', '*.txt'))):
        for chunk in re.split(r'^=====\s*$', open(p, encoding='utf8').read().replace('\r\n', '\n'), flags=re.M):
            if not chunk.strip():
                continue
            f = {m.group(1): m.group(2).strip() for m in re.finditer(r'^(\w+):\s*(.*)$', chunk, flags=re.M)}
            it = items.get(f.get('id'))
            if not it:
                problems.append(f'{os.path.basename(p)}: unknown id {f.get("id")}')
                continue
            seen.add(it['id'])
            fn = funcs[it['fid']]
            base = {k: it[k] for k in ('family', 'project', 'commit', 'path', 'function')} | {'item': it['id'], 'verdict': f.get('verdict', ''), 'note': f.get('note', '')}
            v = f.get('verdict', '').lower()
            if it['kind'] == 'change':
                if v in ('usable', 'partial'):
                    code, span = window(fn['before'], f.get('before'))
                    if code:
                        recs.append(base | {'label': 'applies', 'side': 'before', 'code': code, 'span': span})
                    if v == 'usable' and fn['after']:
                        code, span = window(fn['after'], f.get('after'))
                        if code:
                            recs.append(base | {'label': 'already', 'side': 'after', 'code': code, 'span': span})
            else:
                lab = {'applies': 'applies', 'already': 'already', 'no': 'no'}.get(v)
                if lab:
                    code, span = window(fn['before'], f.get('lines'))
                    if not code:  # no lines given: use the whole function, capped
                        code, span = '\n'.join(fn['before'].split('\n')[:80]), None
                    recs.append(base | {'label': lab, 'side': 'candidate', 'code': code, 'span': span, 'failing': f.get('failing', '')})
    missing = [i for i in items if i not in seen]
    with open(os.path.join(PILOT, 'audited.jsonl'), 'w', encoding='utf8') as out:
        for r in recs:
            out.write(json.dumps(r) + '\n')
    verdicts = collections.Counter((items[i]['kind'], items[i]['family']) for i in seen)
    print(f'{len(seen)} of {len(items)} items audited, {len(missing)} missing, {len(problems)} problems')
    by = collections.defaultdict(collections.Counter)
    for r in recs:
        by[r['family']][r['label']] += 1
    ch = collections.defaultdict(collections.Counter)
    for p in sorted(glob.glob(os.path.join(PILOT, 'audit', 'out', '*.txt'))):
        for m in re.finditer(r'^id:\s*(\S+)\s*\nverdict:\s*(\w+)', open(p, encoding='utf8').read().replace('\r\n', '\n'), flags=re.M):
            it = items.get(m.group(1))
            if it and it['kind'] == 'change':
                ch[it['family']][m.group(2).lower()] += 1
    print(f'{"family":28} changes: usable partial incid diff ambig | occurrences: applies already no')
    for fam in sorted(by.keys() | ch.keys()):
        c, b = ch[fam], by[fam]
        print(f'{fam:28} {sum(c.values()):3}: {c["usable"]:3} {c["partial"]:3} {c["incidental"]:3} {c["different"]:3} {c["ambiguous"]:3} | {b["applies"]:3} {b["already"]:3} {b["no"]:3}')
    tot = collections.Counter(r['label'] for r in recs)
    tch = sum(ch.values(), collections.Counter())
    print(f'total changes {sum(tch.values())}: usable {tch["usable"]}, partial {tch["partial"]}, incidental {tch["incidental"]}, different {tch["different"]}, ambiguous {tch["ambiguous"]}')
    print(f'total occurrences: {dict(tot)}')
    for p in problems[:5]:
        print(p)


if __name__ == '__main__':
    main()
