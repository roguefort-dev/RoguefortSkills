# Before/after examples for tigerbeetle cards (5 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## tigerbeetle-NNN /{p=1;print;next} /^## /{p=0} p' tigerbeetle.md

## tigerbeetle-003 — K-way merge: from a binary heap to a cache-aligned struct-of-arrays loser tree

### Generic form
Before:
```text
while any stream has data:
    best = none
    for s in 0..k:                 // k compares per output
        if head(s) < head(best): best = s
    emit head(best); advance(best)
```
After:
```text
build tournament: loser_key[1..K], loser_id[1..K]; keep (key, id) of the winner
while key != END:
    emit key
    key = next(id); n = (K + id) / 2     // K = leaf count, power of two
    while n > 0:                         // log2(K) compares, always
        if loser_key[n] < key: swap (key, id) with (loser_key[n], loser_id[n])   // branch-free
        n = n / 2
```

## tigerbeetle-011 — Eytzinger (BFS-order) search layouts, and deleting them when a simpler scan catches up

### Generic form
Before:
```text
lo, hi = 0, n
while lo < hi:
    mid = (lo + hi) / 2
    if a[mid] < x: lo = mid + 1 else: hi = mid
return lo
```
After:
```text
// e[1..n+1] holds the sorted keys in breadth-first tree order
k = 1
while k <= n:
    prefetch e[16*k]                  // cache line four levels down
    k = 2*k + (1 if e[k] < x else 0)
k = k >> (count_trailing_ones(k) + 1)
return e[k]                           // k == 0 means no key >= x
// pays once the array outgrows the fast caches; a separate rank array loses the gain
```

## tigerbeetle-019 — Reject lookups with a min/max check before any search or I/O

### Generic form
Before:
```text
for run in runs:
    if binary_search(run, key) found: return it
return none
```
After:
```text
for run in runs:
    if key < run.min or key > run.max: continue
    if binary_search(run, key) found: return it
return none
// no benefit when every run spans the whole key range
```

## tigerbeetle-067 — Make a filter probe touch one cache line and hash once, and delete the filter when cheaper ones cover it

### Generic form
Before:
```text
for run in runs:
    if binary_search(run, key) found: return it
return none
```
After:
```text
h = hash(key)                            // once for all runs
for run in runs:
    block = run.filter[high_bits(h) * run.blocks >> 32]   // 256 bits, one cache line
    mask = for lane in 0..8: 1 << ((low_bits(h) * salt[lane]) >> 27)
    if (block & mask) != mask: continue
    if binary_search(run, key) found: return it
return none
```

## tigerbeetle-078 — Compare and zero-check whole words with OR/XOR reductions

### Generic form
Before:
```text
for i in 0..n:
    if a[i] != b[i]: return false
return true
```
After:
```text
acc = 0
for i in 0..n step 8:
    acc |= load8(a, i) xor load8(b, i)       // no branch, vectorises
fold the remaining bytes into acc
return acc == 0
// best when inputs are usually equal; early-exit words win when they differ early
```

### Opus c543ec1b 2014-01-23 · `celt/vq.c` · `extract_collapse_mask`
Signal: an inner loop doing `mask |= (a[j] != 0) << i` for every element when only "any nonzero in this block" matters.
Source: https://github.com/xiph/opus/commit/c543ec1b (BSD-3-Clause)
Before:
```c
collapse_mask = 0;
i=0; do {
   int j;
   j=0; do {
      collapse_mask |= (iy[i*N0+j]!=0)<<i;
   } while (++j<N0);
} while (++i<B);
```
After:
```c
collapse_mask = 0;
i=0; do {
   int j;
   unsigned tmp=0;
   j=0; do {
      tmp |= iy[i*N0+j];
   } while (++j<N0);
   collapse_mask |= (tmp!=0)<<i;
} while (++i<B);
```
