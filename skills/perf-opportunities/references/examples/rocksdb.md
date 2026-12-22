# Before/after examples for rocksdb cards (4 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## rocksdb-NNN /{p=1;print;next} /^## /{p=0} p' rocksdb.md

## rocksdb-004 — Append to a contiguous array and sort once instead of maintaining an ordered tree

### Generic form
Before:
```text
s = ordered_tree()
for x in input: s.insert(x)       // O(log n) scattered nodes per element
return s in order
```
After:
```text
v = []
for x in input: v.append(x)
sort(v); remove adjacent duplicates
return v
```

## rocksdb-006 — Merge many sorted streams with a purpose-built heap: lazy build, replace-top, cached child comparison, one K-way pass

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
h = min_heap of (head(s), s) for each stream
while h.top is not END:
    (key, s) = h.top; emit key
    h.top = (next(s), s)          // replace in place, no pop + push
    sift_down(h)                  // stops at once if s still holds the minimum
```

## rocksdb-014 — Interpolation search, chosen per block from statistics gathered at write time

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
while hi - lo > 8 and guesses are at least halving the range:
    if x <= a[lo]: return lo
    if x > a[hi-1]: return hi
    mid = lo + (x - a[lo]) * (hi-1-lo) / (a[hi-1] - a[lo])
    if a[mid] < x: lo = mid + 1 else: hi = mid
finish with binary search on [lo, hi)
// fewer probes, more work per probe: pays only if a probe is expensive
```

## rocksdb-133 — Software-pipeline batched probes: prefetch all, then probe

### Generic form
Before:
```text
for key in queries:
    sum += table.probe(key)                 // misses served one after another
```
After:
```text
for batch in queries, 16 at a time:
    for key in batch: prefetch(table.slot_address(key))
    for key in batch: sum += table.probe(key)
```
