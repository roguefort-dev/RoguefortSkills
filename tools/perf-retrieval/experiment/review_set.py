"""Turn a finished performance-opportunities.html report into a labelled set.

    python tools/perf-retrieval/experiment/review_set.py <report.html> <name>

A report written by the perf-opportunities skill lists, for each opportunity,
the code it is about (path:line plus an excerpt) and the technique cards cited
as evidence. That is a second kind of ground truth: code in another language
and another project, labelled by a full LLM review instead of by a commit.

Writes .cache/work/exp/review-<name>.jsonl: op, title, path, line, code, gold (card ids).
Nothing from the report leaves the machine; the file stays in the ignored cache.
"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, load_cards


def main():
    report, name = sys.argv[1], sys.argv[2]
    known = {c['id'] for c in load_cards()}
    t = open(report, encoding='utf8', errors='replace').read()
    out, missing = [], 0
    for sec in re.split(r'(?=<h3 id="op-\d+">)', t)[1:]:
        m = re.match(r'<h3 id="op-(\d+)">\d+\.\s*(.*?)</h3>', sec, flags=re.S)
        if not m:
            continue
        head, _, rest = sec.partition('<strong>Technique evidence</strong>')
        ev, _, _ = rest.partition('<strong>Proposed change</strong>')
        cited = re.findall(r'<li><code>([a-z0-9]+-\d{3})</code>', ev)
        gold = [c for c in cited if c in known]
        missing += len(cited) - len(gold)
        for path, line, code in re.findall(r'<li><code>([^<:]+):(\d+)</code><pre><code>(.*?)</code></pre>', head, flags=re.S):
            if gold:
                out.append({'op': int(m.group(1)), 'title': html.unescape(re.sub(r'<[^>]+>', '', m.group(2))), 'path': path,
                            'line': int(line), 'code': html.unescape(code), 'gold': gold})
    with open(os.path.join(EXP, f'review-{name}.jsonl'), 'w', encoding='utf8') as f:
        for r in out:
            f.write(json.dumps(r) + '\n')
    ext = {}
    for r in out:
        e = r['path'].rsplit('.', 1)[-1]
        ext[e] = ext.get(e, 0) + 1
    print(f'{name}: {len(out)} code excerpts from {len({r["op"] for r in out})} opportunities, {len({g for r in out for g in r["gold"]})} distinct cards, '
          f'{missing} cited ids not in the library; by file type {ext}')


if __name__ == '__main__':
    main()
