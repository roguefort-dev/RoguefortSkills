"""Write the pilot family catalog and split a project's scanned files into reference-review groups.

    python tools/perf-retrieval/experiment/pilot_catalog.py <scan-name> <repo-dir> [--groups 8]

Reads  .cache/work/pilot/families.json, references/examples/*.md, .cache/work/exp/scan-<name>.jsonl
Writes .cache/work/pilot/catalog.md                      family specs, member card text, one example per family
       .cache/work/pilot/reference-<name>/group-NN.txt   file lists for prompts/reference.md
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, ROOT, load_cards, load_examples

PILOT = os.path.join(ROOT, '.cache', 'work', 'pilot')


def catalog():
    fams = json.load(open(os.path.join(PILOT, 'families.json'), encoding='utf8'))
    cards = {c['id']: c for c in load_cards()}
    ex = {}
    for e in load_examples(include_unshipped=False):
        ex.setdefault(e['card'], []).append(e)
    parts = ['# Pilot technique families\n\nEach family is one kind of finding. Report a finding only when the evidence is present and the preconditions hold.\n']
    for f in fams:
        pre = '\n'.join(f'- {p}' for p in f['preconditions'])
        members = '\n'.join(f"- `{c}` {cards[c]['title']}: {cards[c]['principle']}" for c in f['cards'] + f.get('siblings', []) if c in cards)
        not_this = '\n'.join(f"- not `{n['card']}`: {n['reason']}" for n in f.get('not_this', []))
        cands = [e for c in f['cards'] + f.get('siblings', []) for e in ex.get(c, [])]
        cands.sort(key=lambda e: len(e['before']) + len(e['after']))
        exs = ''
        if cands:
            e = cands[0]
            exs = (f"\n**Example** ({e['project']} `{e['file']}`): {e['signal']}\n\nBefore:\n```{e['lang']}\n{e['before']}\n```\nAfter:\n```{e['lang']}\n{e['after']}\n```\n")
        parts.append(f"## `{f['id']}` — {f['name']}\n\n**Evidence:** {f['evidence']}\n\n**Preconditions:**\n{pre}\n\n**Change:** {f['change']}\n\n"
                     f"**Already applied looks like:** {f['already_applied']}\n\n**In Rust:** {f.get('rust')}\n\n**In TypeScript:** {f.get('typescript')}\n\n"
                     f"**Cards:**\n{members}\n\n**Not this family:**\n{not_this or '- (none listed)'}\n{exs}")
    open(os.path.join(PILOT, 'catalog.md'), 'w', encoding='utf8').write('\n'.join(parts))
    return fams


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name'); ap.add_argument('repo'); ap.add_argument('--groups', type=int, default=8)
    a = ap.parse_args()
    fams = catalog()
    scan = [json.loads(l) for l in open(os.path.join(EXP, f'scan-{a.name}.jsonl'), encoding='utf8')]
    log = json.load(open(os.path.join(EXP, f'scan-{a.name}.log.json'), encoding='utf8'))
    files = sorted({s['path'] for s in scan} | set(log.get('no_functions', [])))
    sizes = {p: os.path.getsize(os.path.join(a.repo, p)) for p in files}
    groups = [[] for _ in range(a.groups)]
    load = [0] * a.groups
    for p in sorted(files, key=lambda p: -sizes[p]):  # greedy balance by bytes
        i = load.index(min(load)); groups[i].append(p); load[i] += sizes[p]
    out = os.path.join(PILOT, f'reference-{a.name}')
    os.makedirs(out, exist_ok=True)
    for i, g in enumerate(groups, 1):
        open(os.path.join(out, f'group-{i:02d}.txt'), 'w', encoding='utf8').write('\n'.join(sorted(g)) + '\n')
    print(f'catalog: {len(fams)} families, {os.path.getsize(os.path.join(PILOT, "catalog.md")) // 1024} KB; '
          f'{len(files)} files, {sum(sizes.values()) // 1024} KB in {a.groups} groups of {min(load) // 1024}-{max(load) // 1024} KB')


if __name__ == '__main__':
    main()
