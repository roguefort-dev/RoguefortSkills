# Before/after examples for rocksdb cards (12 cards)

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

## rocksdb-048 — Run the cheap or selective check first, and do expensive preparation only after it passes

### Generic form
Before:
```text
for i in 0..n:
    prepared = expensive(c[i])
    if prepared.ok and a[i] < x and b[i] < y:
        emit(i)
```
After:
```text
for i in 0..n:
    if a[i] < x and b[i] < y:            // cheap, selective tests first
        if expensive(c[i]).ok:
            emit(i)
```

## rocksdb-058 — Separate what you search from what you return (struct of arrays)

### Generic form
Before:
```text
entries = array of {key, payload}
for i in 0..n:
    if entries[i].key matches: use(entries[i].payload)   // payload bytes loaded too
```
After:
```text
keys = array of key;  payloads = separate region
for i in 0..n:
    if keys[i] matches: use(payloads[i])                 // only key bytes scanned
```

## rocksdb-073 — Keep the common small case on the stack or inline

### Generic form
Before:
```text
on each call:
    buffer = heap_allocate(n)
    use(buffer);  free(buffer)
```
After:
```text
on each call:
    local small[INLINE]
    buffer = small if n <= INLINE else heap_allocate(n)
    use(buffer)
    if buffer is not small: free(buffer)
```

## rocksdb-077 — Reserve when you know the size; grow in chunks when you don't

### Generic form
Before:
```text
out = empty array
for x in input: out.append(f(x))              // regrows and copies as it goes
```
After:
```text
out = empty array with capacity reserved for input.count
for x in input: out.append(f(x))              // one allocation, no copies
```

## rocksdb-088 — Compute derived values when their inputs change, not on every read

### Generic form
Before:
```text
on write(v):
    input = v
on read(i):
    rebuild(table, input)          // O(n) on every read
    return table[i]
```
After:
```text
on write(v):
    input = v
    rebuild(table, input)          // pay at change time
on read(i):
    return table[i]                // plain load
// wins only when reads far outnumber writes
```

## rocksdb-093 — Replace the LRU list with CLOCK and pack each slot's state into one atomic word

### Generic form
Before:
```text
on hit(e):
    unlink(e); push_front(list, e)       // four pointer writes per hit
on evict():
    return pop_back(list)
```
After:
```text
on hit(e):
    e.referenced = 1                     // no list, no lock
on evict():
    while slot[hand].referenced:
        slot[hand].referenced = 0
        hand = (hand + 1) mod capacity
    victim = slot[hand]; hand = (hand + 1) mod capacity
    return victim
```

## rocksdb-120 — Use hardware checksum instructions, dispatched once, with independent streams

### Generic form
Before:
```text
for each byte b: crc = table[(crc xor b) & 0xFF] xor (crc >> 8)
```
After:
```text
# at startup: use this only if the CPU has the CRC instruction
while remaining >= 3 * S:                    # S = segment size
    a = crc; b = 0; c = 0
    for i in 0..S step 8:
        a = crc_instr(a, word(p + i))
        b = crc_instr(b, word(p + S + i))
        c = crc_instr(c, word(p + 2 * S + i))
    crc = shift_crc(a, 2 * S) xor shift_crc(b, S) xor c
    p += 3 * S; remaining -= 3 * S
finish the rest with one stream
```

## rocksdb-125 — Skip resetting state that was never touched

### Generic form
Before:
```text
on reset():
    for i in 0..n: slot[i] = 0           // cost follows capacity
on first_write(i):
    slot[i] = v
```
After:
```text
on reset():
    for i in touched: slot[i] = 0        // cost follows use
    touched.count = 0
on first_write(i):
    slot[i] = v; touched.append(i)
// a plain clear is faster when a large share of slots is used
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
