# Before/after examples for tigerbeetle cards (1 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## tigerbeetle-NNN /{p=1;print;next} /^## /{p=0} p' tigerbeetle.md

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
