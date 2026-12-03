"""Build the audit batches for the pilot families (prompts/audit.md).

    python tools/perf-retrieval/experiment/pilot_audit_batches.py [--per-family 16] [--negatives 6]

Reads  .cache/work/pilot/families.json      (prompts/families.md)
       .cache/work/exp/funcs.jsonl          labelled functions from the five mined projects
Writes .cache/work/pilot/audit/items.json   every item with its metadata
       .cache/work/pilot/audit/batch-NN.md  family specs + numbered code, for one agent each

change items: functions changed by a commit cited for one of the family's core
cards, with a recorded after-version. Per family, commits are taken round-robin
across projects; within a commit, at most two functions, most-changed first.

candidate items: functions from the same corpus not cited for the family,
chosen as the most similar (frozen code embedding) to the family's changed
functions, at most one per commit. They become audited negatives (or new
positives if the auditor says the change applies).
"""
import argparse, collections, difflib, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from data import ROOT, load_funcs
from embed import embed

PILOT = os.path.join(ROOT, '.cache', 'work', 'pilot')
REPOS = {'curl': 'curl', 'liquid-dsp': 'liquid-dsp', 'Opus': 'opus', 'VOLK': 'volk', 'CMSIS-DSP': 'CMSIS-DSP'}
MAX_BATCH_BYTES, MAX_ITEMS = 110_000, 24


def numbered(code):
    return '\n'.join(f'{i + 1:4} | {l}' for i, l in enumerate(code.split('\n')))


def spec(f):
    pre = '\n'.join(f'  - {p}' for p in f['preconditions'])
    return (f"### Family `{f['id']}` — {f['name']}\n"
            f"- Evidence (before): {f['evidence']}\n- Preconditions:\n{pre}\n- Change: {f['change']}\n"
            f"- Already applied looks like: {f['already_applied']}\n- Cards: {', '.join(f['cards'])}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--per-family', type=int, default=16)
    ap.add_argument('--negatives', type=int, default=6)
    a = ap.parse_args()
    fams = json.load(open(os.path.join(PILOT, 'families.json'), encoding='utf8'))
    funcs = load_funcs()
    out_dir = os.path.join(PILOT, 'audit')
    os.makedirs(out_dir, exist_ok=True)

    V = embed('jina-code', [f['before'] for f in funcs], role='query', kind='code')
    items = []
    for fam in fams:
        members = set(fam['cards'])
        hits = [f for f in funcs if f['after'] and members & set(f['gold'])]
        by_commit = collections.defaultdict(list)
        for f in hits:
            by_commit[(f['project'], f['commit'])].append(f)
        per_project = collections.defaultdict(list)
        for (proj, _), fs in sorted(by_commit.items(), key=lambda kv: kv[0][1]):
            per_project[proj].append(sorted(fs, key=lambda f: -f['changed'])[:2])
        chosen = []
        while len(chosen) < a.per_family and any(per_project.values()):
            for proj in sorted(per_project):
                if per_project[proj] and len(chosen) < a.per_family:
                    group = per_project[proj].pop(0)
                    chosen += group[: a.per_family - len(chosen)]
        for f in chosen:
            items.append({'family': fam['id'], 'kind': 'change', 'fid': f['fid'], 'project': f['project'], 'commit': f['commit'],
                          'path': f['path'], 'function': f['function'], 'cards': sorted(members & set(f['gold']))})
        # Look-alike negatives.
        if chosen and a.negatives:
            centre = V[[f['fid'] for f in chosen]].mean(0)
            used_commits = {f['commit'] for f in hits}
            order = np.argsort(-(V @ centre))
            taken, seen = 0, set()
            for j in order:
                f = funcs[j]
                if f['commit'] in used_commits or f['commit'] in seen or members & set(f['gold']):
                    continue
                items.append({'family': fam['id'], 'kind': 'candidate', 'fid': f['fid'], 'project': f['project'], 'commit': f['commit'],
                              'path': f['path'], 'function': f['function'], 'cards': []})
                seen.add(f['commit']); taken += 1
                if taken >= a.negatives:
                    break
        print(f"{fam['id']}: {len(hits)} changed functions in {len(by_commit)} commits; {len(chosen)} change items, projects {sorted({f['project'] for f in chosen})}")

    for n, it in enumerate(items):
        it['id'] = f"a{n + 1:03d}"
    json.dump(items, open(os.path.join(out_dir, 'items.json'), 'w', encoding='utf8'), indent=1)

    famd = {f['id']: f for f in fams}
    batches, cur, size = [], [], 0
    for it in items:  # items are grouped by family already
        f = funcs[it['fid']]
        repo = os.path.join(ROOT, '.cache', 'repos', REPOS[it['project']])
        if it['kind'] == 'change':
            diff = '\n'.join(difflib.unified_diff(f['before'].split('\n'), f['after'].split('\n'), 'before', 'after', lineterm='', n=2))
            body = (f"## Item {it['id']} · change · family `{it['family']}`\n"
                    f"Repository `{repo}` · commit `{it['commit']}` · `{it['path']}` · function `{it['function']}`\n\n"
                    f"BEFORE\n```\n{numbered(f['before'])}\n```\nAFTER\n```\n{numbered(f['after'])}\n```\nDIFF\n```diff\n{diff}\n```\n")
        else:
            body = (f"## Item {it['id']} · candidate · family `{it['family']}`\n"
                    f"Repository `{repo}` · revision `{it['commit']}^` (before that commit) · `{it['path']}` · function `{it['function']}`\n\n"
                    f"```\n{numbered(f['before'])}\n```\n")
        if cur and (size + len(body) > MAX_BATCH_BYTES or len(cur) >= MAX_ITEMS):
            batches.append(cur); cur, size = [], 0
        cur.append((it, body)); size += len(body)
    if cur:
        batches.append(cur)
    for n, b in enumerate(batches, 1):
        fam_ids = list(dict.fromkeys(it['family'] for it, _ in b))
        text = '# Audit batch\n\n' + '\n'.join(spec(famd[i]) for i in fam_ids) + '\n# Items\n\n' + '\n'.join(body for _, body in b)
        open(os.path.join(out_dir, f'batch-{n:02d}.md'), 'w', encoding='utf8').write(text)
    kinds = collections.Counter(it['kind'] for it in items)
    print(f"{len(items)} items ({kinds['change']} changes, {kinds['candidate']} candidates) in {len(batches)} batches")


if __name__ == '__main__':
    main()
