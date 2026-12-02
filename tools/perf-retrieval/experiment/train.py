"""Train a small adapter on top of frozen embeddings so that code lands near the card that applies to it.

    python tools/perf-retrieval/experiment/train.py <model> [--pairs funcs,examples] [--holdout-cards 0.0]

The embedding model stays frozen. Two residual linear maps are learned, one for
code vectors and one for card-prose vectors, with a softmax over all cards in
the library as the contrastive loss. This is a few hundred thousand weights and
trains in seconds.

Training pairs: labelled functions of the "index" fold and the distilled
before-code of the examples. Test: the "query" fold, minus commits that are
example sources, ranked over all cards. Results are split by whether the gold
card was seen in training. With --holdout-cards F a fraction F of the cards is
removed from training altogether, to measure how well the adapter generalises
to cards it has no examples for.
"""
import argparse, hashlib, json, os, sys
import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP, first_hit_rank, fmt, load_cards, load_examples, load_funcs, same_commit, summarize
from embed import embed


class Adapter(torch.nn.Module):
    def __init__(self, dim, rank, drop):
        super().__init__()
        self.q1, self.q2 = torch.nn.Linear(dim, rank, bias=False), torch.nn.Linear(rank, dim, bias=False)
        self.d1, self.d2 = torch.nn.Linear(dim, rank, bias=False), torch.nn.Linear(rank, dim, bias=False)
        torch.nn.init.zeros_(self.q2.weight); torch.nn.init.zeros_(self.d2.weight)
        self.drop = torch.nn.Dropout(drop)
        self.logit_scale = torch.nn.Parameter(torch.tensor(np.log(20.0), dtype=torch.float32))

    def q(self, x):
        return F.normalize(x + self.q2(self.q1(self.drop(x))), dim=-1)

    def d(self, x):
        return F.normalize(x + self.d2(self.d1(self.drop(x))), dim=-1)


def fit(Xq, Y, D, Xdev, Ydev, rank=128, drop=0.3, wd=0.05, epochs=120, lr=2e-3, seed=0, verbose=False):
    """Xq: (n, dim) code vectors; Y: (n, n_cards) multi-hot gold; D: (n_cards, dim) card vectors."""
    torch.manual_seed(seed)
    dev = 'cuda'
    Xq, Y, D = (torch.tensor(a, dtype=torch.float32, device=dev) for a in (Xq, Y, D))
    Xdev_t = torch.tensor(Xdev, dtype=torch.float32, device=dev) if len(Xdev) else None
    m = Adapter(Xq.shape[1], rank, drop).to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=wd)
    best, best_state = -1, None
    for ep in range(epochs):
        m.train()
        perm = torch.randperm(len(Xq), device=dev)
        for i in range(0, len(perm), 256):
            b = perm[i:i + 256]
            logits = m.q(Xq[b]) @ m.d(D).T * m.logit_scale.exp().clamp(max=100)
            lp = logits.log_softmax(-1)
            loss = -(torch.logsumexp(lp.masked_fill(Y[b] == 0, -1e9), -1)).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        if Xdev_t is not None and (ep % 5 == 4 or ep == epochs - 1):
            m.eval()
            with torch.no_grad():
                S = (m.q(Xdev_t) @ m.d(D).T).cpu().numpy()
            r = first_hit_rank(S, list(range(S.shape[1])), Ydev)
            score = float((r <= 10).mean() + (r <= 50).mean())
            if verbose:
                print(f'  epoch {ep + 1}: loss {loss.item():.3f} dev r@10 {(r <= 10).mean() * 100:.1f} r@50 {(r <= 50).mean() * 100:.1f}')
            if score > best:
                best, best_state = score, {k: v.detach().clone() for k, v in m.state_dict().items()}
    if best_state is not None:
        m.load_state_dict(best_state)
    m.eval()
    return m


def apply(m, Xq, D):
    with torch.no_grad():
        return (m.q(torch.tensor(Xq, dtype=torch.float32, device='cuda')) @ m.d(torch.tensor(D, dtype=torch.float32, device='cuda')).T).cpu().numpy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('--pairs', default='funcs,examples')
    ap.add_argument('--holdout-cards', type=float, default=0.0)
    ap.add_argument('--doc', default='title+principle+why')
    ap.add_argument('--rank', type=int, default=128)
    ap.add_argument('--verbose', action='store_true')
    a = ap.parse_args()

    cards, funcs, examples = load_cards(), load_funcs(), load_examples()
    ids = [c['id'] for c in cards]; pos = {c: i for i, c in enumerate(ids)}
    doc_text = [f"{c['title']}. {c['principle']}" + (f" {c['why']}" if a.doc.endswith('why') else '') for c in cards]
    D = embed(a.model, doc_text, role='doc', kind='text')
    src = {e['commit'] for e in examples}
    test = [f for f in funcs if f['fold'] == 'query' and not any(same_commit(f['commit'], s) for s in src)]
    Xtest = embed(a.model, [f['before'] for f in test], role='query', kind='code')

    held = {c for c in ids if int(hashlib.sha1(c.encode()).hexdigest(), 16) % 1000 < a.holdout_cards * 1000}
    pairs = []  # (text, gold cards, group for the dev split)
    if 'funcs' in a.pairs:
        pairs += [(f['before'], f['gold'], f['commit']) for f in funcs if f['fold'] == 'index']
    if 'examples' in a.pairs:
        pairs += [(e['before'], [e['card']], e['commit']) for e in examples]
    pairs = [(t, [g for g in gold if g not in held], grp) for t, gold, grp in pairs]
    pairs = [p for p in pairs if p[1]]
    is_dev = np.array([int(hashlib.sha1(p[2].encode()).hexdigest(), 16) % 7 == 0 for p in pairs])
    X = embed(a.model, [p[0] for p in pairs], role='query', kind='code')
    Y = np.zeros((len(pairs), len(ids)), dtype=np.float32)
    for i, p in enumerate(pairs):
        Y[i, [pos[g] for g in p[1]]] = 1
    seen = {g for p, d in zip(pairs, is_dev) if not d for g in p[1]}
    print(f'{a.model}: {int((~is_dev).sum())} training pairs over {len(seen)} cards, {int(is_dev.sum())} dev pairs, {len(test)} test functions, {len(held)} cards held out')

    m = fit(X[~is_dev], Y[~is_dev], D, X[is_dev], [[pos[g] for g in p[1]] for p, d in zip(pairs, is_dev) if d], rank=a.rank, verbose=a.verbose)
    base, tuned = Xtest @ D.T, apply(m, Xtest, D)
    gold = [f['gold'] for f in test]
    groups = {
        'all': np.ones(len(test), bool),
        'gold card seen in training': np.array([any(g in seen for g in f['gold']) for f in test]),
        'gold card NOT seen in training': np.array([not any(g in seen for g in f['gold']) for f in test]),
        'other project than any training pair of the card': None,
    }
    log = open(os.path.join(EXP, 'results.jsonl'), 'a', encoding='utf8')
    for g, mask in groups.items():
        if mask is None:
            continue
        for label, S in (('zero-shot', base), ('adapter', tuned)):
            s = summarize(first_hit_rank(S, ids, gold)[mask])
            name = f'{a.model} {label} pairs={a.pairs} holdout={a.holdout_cards} | {g}'
            print(fmt(name, s)); log.write(json.dumps({'name': name, **s}) + '\n')
    os.makedirs(os.path.join(EXP, 'models'), exist_ok=True)
    torch.save(m.state_dict(), os.path.join(EXP, 'models', f'adapter-{a.model}.pt'))


if __name__ == '__main__':
    main()
