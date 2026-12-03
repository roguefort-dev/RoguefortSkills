"""Compare candidate generators at a fixed reviewer-token budget.

    python tools/perf-retrieval/experiment/pilot_compare.py <scan-name> [--verifier] [--freeze] [--config frozen-config.json]

For each method, (chunk, family) candidates are ranked, optionally re-ranked by
the shared verifier, and taken in order until the review budget is spent. A
reference finding counts as recovered when a taken candidate has its family and
its chunk overlaps the finding's lines.

Cost of a candidate = tokens(chunk) + tokens(family entry), times R, where R
calibrates reviewer overhead: R = actual tokens of the full reference review /
(source tokens + one catalog per reviewer). Budgets are fractions of the full
review's actual token count (spectral) or of its estimate (other projects).

Methods: rules, bm25, prose, signal, before, contrast, lora-before, lora-contrast,
and unions (merged before verification). Without --verifier, candidates are ranked
by the method's per-family z-scored score; rule hits rank by family order then file order.
"""
import argparse, collections, json, os, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pilot_common import PILOT, chunks, example_pairs, families, family_entry, match_matrix, ntokens, reference

FULL_REVIEW_TOKENS = {'spectral': 1_674_726}  # sum of the 8 reference reviewers' reported tokens
REVIEWERS = {'spectral': 8}
BUDGETS = (0.10, 0.25, 0.40)
REPOS = {'spectral': os.path.join('.cache', 'repos', 'spectral-studio'), 'wavetable': os.path.join('..', 'Wavetable')}


def zcols(S):
    mu, sd = S.mean(0, keepdims=True), S.std(0, keepdims=True) + 1e-6
    return (S - mu) / sd


def rule_hits(name, chs, fam_ids):
    """-> {(chunk, family_index): n_hits}. Rules are .cache/work/pilot/rules/<family>--<lang>--<n>.yml."""
    rd = os.path.join(PILOT, 'rules')
    if not os.path.isdir(rd):
        return {}
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', REPOS[name]))
    by_path = collections.defaultdict(list)
    for i, c in enumerate(chs):
        by_path[c['path'].replace('\\', '/')].append(i)
    hits = collections.Counter()
    sg = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '.cache', 'venv', 'Scripts', 'ast-grep.exe'))
    for fn in sorted(os.listdir(rd)):
        if not fn.endswith('.yml'):
            continue
        fam = fn.split('--')[0]
        if fam not in fam_ids:
            continue
        r = subprocess.run([sg, 'scan', '--rule', os.path.join(rd, fn), '--json=stream', '.'], cwd=root, capture_output=True, text=True, encoding='utf8')
        for line in r.stdout.splitlines():
            try:
                m = json.loads(line)
            except json.JSONDecodeError:
                continue
            p = m['file'].replace('\\', '/').lstrip('./')
            ln = m['range']['start']['line'] + 1
            cand = [i for i in by_path.get(p, []) if chs[i]['start'] <= ln <= chs[i]['end']]
            if cand:
                i = min(cand, key=lambda i: chs[i]['end'] - chs[i]['start'])
                hits[(i, fam_ids.index(fam))] += 1
    return hits


def ranking(method, S, hits):
    """-> list of (chunk, family) in rank order."""
    if method == 'rules':
        return sorted(hits, key=lambda k: (k[1], k[0]))
    Z = zcols(S)
    flat = np.argsort(-Z, axis=None)
    return [divmod(int(x), S.shape[1]) for x in flat]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name'); ap.add_argument('--verifier', action='store_true')
    ap.add_argument('--pool', type=int, default=300)
    ap.add_argument('--methods', default='rules,bm25,prose,signal,before,contrast,lora-before,lora-contrast')
    ap.add_argument('--tag', default='')
    a = ap.parse_args()
    fams = families(); fam_ids = [f['id'] for f in fams]
    chs = chunks(a.name)
    ref = reference(a.name, fams)
    M = match_matrix(chs, ref, fam_ids)
    ctok = ntokens([c['code'] for c in chs]); etok = ntokens([family_entry(f) for f in fams])
    catalog_tok = int(ntokens([open(os.path.join(PILOT, 'catalog.md'), encoding='utf8').read()])[0])
    src_tok = int(ctok.sum())
    R_spec = None
    if 'spectral' in FULL_REVIEW_TOKENS:
        sc = chunks('spectral')
        R_spec = FULL_REVIEW_TOKENS['spectral'] / (int(ntokens([c['code'] for c in sc]).sum()) + REVIEWERS['spectral'] * catalog_tok)
    full = FULL_REVIEW_TOKENS.get(a.name) or R_spec * (src_tok + max(1, src_tok // 60000) * catalog_tok)
    cost = lambda i, j: (ctok[i] + etok[j]) * R_spec

    reachable = {rid for ids in M.values() for rid in ids}
    print(f'{a.name}: {len(chs)} chunks, {len(ref)} reference findings ({len(reachable)} reachable by some chunk); '
          f'full review {full / 1e3:.0f}k tokens, R={R_spec:.2f}')

    hits = rule_hits(a.name, chs, fam_ids)
    scores = {}
    for m in a.methods.split(','):
        if m == 'rules':
            scores[m] = None
            continue
        p = os.path.join(PILOT, 'scores', f'{a.name}--{m}.npy')
        if os.path.exists(p):
            scores[m] = np.load(p)
    ranks = {m: ranking(m, scores[m], hits) for m in scores}
    print(f'rules: {len(hits)} (chunk, family) hits over {len({k[1] for k in hits})} families')

    ver = None
    if a.verifier:
        from pilot_verifier import Verifier
        vdir = os.path.join(PILOT, 'models', 'verifier')
        ver = Verifier(adapter=vdir)
        pairs, _ = example_pairs(fams, exclude_projects=('spectral-studio', 'Wavetable'))
        import random
        rnd = random.Random(0)
        pair_of = {f['id']: (rnd.choice(pairs[f['id']])[:2] if pairs[f['id']] else None) for f in fams}
        cache_p = os.path.join(PILOT, 'scores', f'{a.name}--verifier-cache.json')
        vcache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}

    def vscore(cands):
        todo = [k for k in cands if f'{k[0]}:{k[1]}' not in vcache]
        if todo:
            p = ver.score([(fams[j], pair_of[fam_ids[j]], chs[i]['code']) for i, j in todo])
            for k, x in zip(todo, p):
                vcache[f'{k[0]}:{k[1]}'] = float(x)
            json.dump(vcache, open(cache_p, 'w'))
        return {k: vcache[f'{k[0]}:{k[1]}'] for k in cands}

    def run(order, budget):
        spent, got, taken = 0.0, set(), []
        for k in order:
            c = cost(*k)
            if spent + c > budget:
                continue
            spent += c; taken.append(k)
            got |= M.get(k, set())
        return got, taken, spent

    def pool_of(methods):
        seen, out = set(), []
        for m in methods:
            lst = ranks[m] if m == 'rules' else ranks[m][: a.pool]
            for k in lst:
                if k not in seen:
                    seen.add(k); out.append(k)
        return out

    # Unions use the frozen embedding representation (prose) and the trained contrast score.
    combos = [[m] for m in ranks] + [c for c in (['rules', 'bm25'], ['rules', 'prose'], ['rules', 'lora-contrast'],
                                                    ['rules', 'bm25', 'prose'], ['rules', 'bm25', 'lora-contrast']) if all(x in ranks for x in c)]
    results = []
    for combo in combos:
        name = '+'.join(combo)
        if len(combo) == 1 and not a.verifier:
            order = ranks[combo[0]]
        else:
            pool = pool_of(combo)
            if a.verifier:
                vs = vscore(pool)
                order = sorted(pool, key=lambda k: -vs[k])
            else:
                order = pool
        in_pool = {rid for k in (pool_of(combo) if len(combo) > 1 or a.verifier else ranks[combo[0]][:a.pool]) for rid in M.get(k, ())}
        row = {'method': name, 'verifier': a.verifier, 'in_pool': len(in_pool)}
        for b in BUDGETS:
            got, taken, spent = run(order, b * full)
            row[f'found@{int(b * 100)}'] = len(got)
            row[f'alerts@{int(b * 100)}'] = len(taken)
            if b == 0.25:
                row['taken25'] = [[int(i), fam_ids[j]] for i, j in taken[:200]]
        results.append(row)
        print(f"{name:28} pool-reach {len(in_pool):3}  " + '  '.join(f"@{int(b * 100)}%: {row[f'found@{int(b * 100)}']:3} found / {row[f'alerts@{int(b * 100)}']:4} alerts" for b in BUDGETS))
    out = os.path.join(PILOT, f'compare-{a.name}{"-verifier" if a.verifier else ""}{a.tag}.json')
    json.dump({'project': a.name, 'reference': len(ref), 'reachable': len(reachable), 'full_tokens': full, 'R': R_spec, 'results': results}, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main()
