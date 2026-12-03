"""Score every chunk of a project against every pilot family with each candidate generator.

    python tools/perf-retrieval/experiment/pilot_scores.py <scan-name> [--lora <dir>]

Writes .cache/work/pilot/scores/<name>--<method>.npy, shape (n_chunks, n_families):

  bm25            keyword retrieval: chunk identifiers against family text + example code
  prose           frozen Qwen3-Embedding: chunk vs family text
  signal          frozen: chunk vs the examples' signal sentences (max)
  before          frozen: chunk vs the examples' before-code (max)
  contrast        frozen: mean of the top-3 [cos(chunk, before_k) - cos(chunk, after_k)] over the family's pairs
  lora-before / lora-contrast   the same with the LoRA-trained encoder (--lora)

Examples from the scanned project itself are never used (none exist for the
pilot projects, but the filter is applied anyway).
"""
import argparse, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pilot_common import PILOT, chunks, example_pairs, families, family_text

CODE_Q = 'Instruct: Given a code snippet, retrieve code that has the same performance-relevant structure\nQuery:'
TEXT_Q = 'Instruct: Given a piece of source code, retrieve the description of the performance optimization that applies to it\nQuery:'


def ident_tokens(code):
    out = []
    for t in re.findall(r'[A-Za-z_][A-Za-z0-9_]*', code):
        parts = re.findall(r'[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])', t) or [t]
        out += [p.lower() for p in parts if len(p) > 1]
    return out


def topk_mean(x, k=3):
    if x.shape[1] <= k:
        return x.mean(1)
    return np.sort(x, axis=1)[:, -k:].mean(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name'); ap.add_argument('--lora', default='')
    ap.add_argument('--methods', default='bm25,prose,signal,before,contrast')
    a = ap.parse_args()
    fams = families(); fam_ids = [f['id'] for f in fams]
    chs = chunks(a.name)
    proj = {'spectral': 'spectral-studio', 'wavetable': 'Wavetable'}.get(a.name, a.name)
    pairs, signals = example_pairs(fams, exclude_projects=(proj,))
    out_dir = os.path.join(PILOT, 'scores'); os.makedirs(out_dir, exist_ok=True)
    texts = [c['code'] for c in chs]
    methods = a.methods.split(',')

    if 'bm25' in methods:
        from rank_bm25 import BM25Okapi
        docs = [ident_tokens(family_text(f) + ' ' + ' '.join(b for b, _, _ in pairs[f['id']])) for f in fams]
        bm = BM25Okapi(docs)
        S = np.stack([bm.get_scores(ident_tokens(t)) for t in texts]).astype(np.float32)
        np.save(os.path.join(out_dir, f'{a.name}--bm25.npy'), S); print('bm25', S.shape)

    def encoder():
        if a.lora:
            import pilot_train as pt
            return pt.load_encoder(a.lora)
        from embed import embed
        return lambda xs, prefix: embed('qwen3', xs, role='query', kind='code', prefix=prefix)

    emb = encoder()
    tag = 'lora-' if a.lora else ''
    if any(m in methods for m in ('prose', 'signal', 'before', 'contrast')):
        Qt = emb(texts, TEXT_Q) if 'prose' in methods or 'signal' in methods else None
        Qc = emb(texts, CODE_Q) if 'before' in methods or 'contrast' in methods else None
        res = {}
        if 'prose' in methods and not a.lora:
            D = emb([family_text(f) for f in fams], '')
            res['prose'] = Qt @ D.T
        if 'signal' in methods and not a.lora:
            S = np.full((len(chs), len(fams)), -1.0, np.float32)
            for j, f in enumerate(fams):
                if signals[f['id']]:
                    S[:, j] = (Qt @ emb(signals[f['id']], '').T).max(1)
            res['signal'] = S
        if 'before' in methods or 'contrast' in methods:
            Sb = np.full((len(chs), len(fams)), -1.0, np.float32); Sc = np.full_like(Sb, -1.0)
            for j, f in enumerate(fams):
                if not pairs[f['id']]:
                    continue
                B = emb([b for b, _, _ in pairs[f['id']]], '')
                A = emb([x for _, x, _ in pairs[f['id']]], '')
                sb, sa = Qc @ B.T, Qc @ A.T
                Sb[:, j] = sb.max(1); Sc[:, j] = topk_mean(sb - sa, 3)
            res['before'], res['contrast'] = Sb, Sc
        for m, S in res.items():
            if m in methods:
                np.save(os.path.join(out_dir, f'{a.name}--{tag}{m}.npy'), S.astype(np.float32)); print(tag + m, S.shape)


if __name__ == '__main__':
    main()
