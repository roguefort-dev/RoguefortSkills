"""Build the evaluation data for the retrieval experiment.

    python tools/perf-retrieval/experiment/prep.py

Reads  .cache/work/testset/*.jsonl          labelled functions (build-testset.mjs)
       `node library.mjs json`              all cards
Writes .cache/work/exp/cards.json           id, title, lens, principle, why, source
       .cache/work/exp/funcs.jsonl          one record per distinct function version:
                                            fid, project, commit, path, function, before, after,
                                            gold (card ids), changed (lines changed), primary, fold

A function version is a (project, commit, path, function). `gold` is every card
that cites the commit. `primary` marks the function with the most changed lines
in its commit: the label is most trustworthy there, because a commit often
touches helper functions that do not show the technique.

`fold` splits commits in two halves ("index", "query") by a hash of the commit
id, so that no commit contributes to both sides.
"""
import difflib, glob, hashlib, json, os, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, '.cache', 'work', 'exp')


def changed_lines(before, after):
    if after is None:
        return len(before.split('\n'))
    a, b = before.split('\n'), after.split('\n')
    n = 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != 'equal':
            n += max(i2 - i1, j2 - j1)
    return n


def main():
    os.makedirs(OUT, exist_ok=True)
    lib = json.loads(subprocess.run(['node', os.path.join(ROOT, 'tools', 'perf-retrieval', 'library.mjs'), 'json'],
                                    capture_output=True, text=True, encoding='utf8', check=True).stdout)
    cards = [{k: c[k] for k in ('id', 'title', 'lens', 'principle', 'why', 'source')} for c in lib]
    json.dump(cards, open(os.path.join(OUT, 'cards.json'), 'w', encoding='utf8'))
    known = {c['id'] for c in cards}

    funcs = {}
    for path in sorted(glob.glob(os.path.join(ROOT, '.cache', 'work', 'testset', '*.jsonl'))):
        for line in open(path, encoding='utf8'):
            if not line.strip():
                continue
            r = json.loads(line)
            if r['card'] not in known:
                continue
            key = (r['project'], r['commit'], r['path'], r['function'])
            f = funcs.get(key)
            if f is None:
                f = funcs[key] = {'project': r['project'], 'commit': r['commit'], 'path': r['path'], 'function': r['function'],
                                  'before': r['before'], 'after': r['after'], 'gold': []}
            if r['card'] not in f['gold']:
                f['gold'].append(r['card'])

    by_commit = {}
    for f in funcs.values():
        f['changed'] = changed_lines(f['before'], f['after'])
        by_commit.setdefault((f['project'], f['commit']), []).append(f)
    for fs in by_commit.values():
        top = max(fs, key=lambda f: f['changed'])
        for f in fs:
            f['primary'] = f is top
            f['fold'] = 'index' if int(hashlib.sha1(f['commit'].encode()).hexdigest(), 16) % 2 == 0 else 'query'

    with open(os.path.join(OUT, 'funcs.jsonl'), 'w', encoding='utf8') as out:
        for i, f in enumerate(funcs.values()):
            out.write(json.dumps({'fid': i, **f}) + '\n')

    fl = list(funcs.values())
    print(f'{len(cards)} cards, {len(fl)} function versions from {len(by_commit)} commits')
    for p in sorted({f["project"] for f in fl}):
        sub = [f for f in fl if f['project'] == p]
        print(f'  {p}: {len(sub)} functions, {sum(f["primary"] for f in sub)} primary, '
              f'{sum(f["fold"] == "query" for f in sub)} in query fold, {len({g for f in sub for g in f["gold"]})} cards')


if __name__ == '__main__':
    main()
