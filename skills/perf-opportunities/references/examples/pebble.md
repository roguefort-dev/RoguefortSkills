# Before/after examples for pebble cards (18 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## pebble-NNN /{p=1;print;next} /^## /{p=0} p' pebble.md

## pebble-006 — Normalize overlapping intervals into a sorted, disjoint array

### Generic form
Before:
```text
function f(rules, x):                // first matching rule wins; rules are half-open, s < e
    for i in 0..length(rules):
        if rules[i][0] <= x and x < rules[i][1]: return i
    return none
```
After:
```text
function build(rules):                 // once per rule set
    cuts = [];  active = ordered_tree();  frag = [(-infinity, none)]
    for i in 0..length(rules):
        cuts.append((rules[i][0], 1, i));  cuts.append((rules[i][1], 0, i))
    sort(cuts)
    for (at, opens, i) in cuts:
        if opens: active.insert(i)
        else: active.remove(i)
        frag.append((at, active.first_at_least(0)))    // lowest active index, or none
    return frag                        // several entries at one position: the last one counts
function f(frag, x):                   // binary search on position only
    return frag[upper_bound(frag, x, key=position) - 1][1]
// up to 2n+1 fragments; rebuild when rules change; 2-4x at 4-16 rules, 8x at 100
```

## pebble-008 — Binary-search sorted metadata and return sub-slices instead of scanning

### Generic form
Before:
```text
function overlapping(ranges, a, b):  // sorted, not overlapping; which ones touch a..b, for a < b
    first = 0; last = 0
    for i in 0..len(ranges):
        if ranges[i].end <= a: first = i + 1
        if ranges[i].start < b: last = i + 1
    return ranges[first..last]
```
After:
```text
function overlapping(ranges, a, b):  // a view, nothing is copied
    lo = 0; hi = len(ranges)
    while lo < hi:                   // first range that ends after a
        m = (lo + hi) >> 1
        if ranges[m].end <= a: lo = m + 1
        else: hi = m
    first = lo; hi = len(ranges)
    while lo < hi:                   // first range that starts at or after b, searched from there
        m = (lo + hi) >> 1
        if ranges[m].start < b: lo = m + 1
        else: hi = m
    return ranges[first..lo]
// 7.6-39x with 2,000 ranges
// 32 ranges: 1.7-1.9x with SSE2, but 0.65-0.74x against a scan vectorised with AVX-512
```

## pebble-011 — Track many thresholds with a min-heap "frontier" instead of checking each one per item

### Generic form
Before:
```text
function run(keys, limits):          // keys ascending; report each limit when a key reaches it
    fired = array(len(limits), false); out = []
    for k in keys:
        for i in 0..len(limits):     // every limit, for every key
            if not fired[i] and k >= limits[i]:
                fired[i] = true
                out.append({limit: i, key: k})
    return out
```
After:
```text
function run(keys, limits):
    heap = heap_of(limits)           // min-heap of {at, index}, smallest at first, then index
    out = []
    next = INF
    if len(heap) > 0: next = heap_top(heap).at
    for k in keys:
        while k >= next:             // one compare for nearly every key
            out.append({limit: heap_pop(heap).index, key: k})
            next = INF
            if len(heap) > 0: next = heap_top(heap).at
    return out
// 3-4x with 2 limits, 18x with 16, over 500x with 500
// limits passed by the same key are reported in order of limit, not of index
```

## pebble-012 — Search from where you already are before searching from scratch

### Generic form
Before:
```text
for key in keys:
    pos = binary_search(a[0..n], key)
```
After:
```text
pos = 0
for key in keys:
    if a[pos] <= key:                    // gallop forward from the last answer
        w = 1
        while pos + w < n and a[pos + w] <= key: pos += w; w *= 2
        pos += binary_search(a[pos .. min(pos + w, n)], key)
    else:
        pos = binary_search(a[0..pos], key)
// for ascending or nearby keys; about twice as slow on random keys
```

## pebble-034 — Store records column by column inside each block, with a pluggable key schema

### Generic form
Before:
```text
function lower_bound(rows, k):       // rows of 48 bytes: {key, seq, value}; keys sorted
    lo = 0; hi = len(rows)
    while lo < hi:
        m = (lo + hi) >> 1
        if rows[m].key < k: lo = m + 1
        else: hi = m
    return lo
```
After:
```text
function lower_bound(block, k):      // block: {key: [...], seq: [...], value: [...]}
    lo = 0; hi = len(block.key)
    while lo < hi:
        m = (lo + hi) >> 1
        if block.key[m] < k: lo = m + 1
        else: hi = m
    return lo
function row(block, i):              // a full row gathers from every column
    return {key: block.key[i], seq: block.seq[i], value: block.value[i]}
// scanning the keys: 4-7.6x; binary search over 4,096 rows: 1.8-1.9x
// binary search over 128 rows is mixed: 1.4x, and 0.6x in the AVX-512 build
```

## pebble-037 — Frame-of-reference integers: one base plus the narrowest fixed-width deltas

### Generic form
Before:
```text
store n values as 8 bytes each
get(i): return values[i]
```
After:
```text
base = min(values)
width = narrowest of {0,1,2,4,8} bytes that holds max - min
store base, then (v - base) in width bytes for each v
get(i): return base + deltas[i]        // still O(1)
```

## pebble-039 — Bit-pack k-bit codes and read them with one unaligned word load

### Generic form
Before:
```text
codes = array of 16-bit or 32-bit integers, each using only k bits
get(i): return codes[i]
```
After:
```text
pack codes back to back, k bits each; pad the tail with spare bytes
get(i):
    bit = i * k
    w = unaligned 32-bit load at byte (bit / 8)
    return (w >> (bit % 8)) & ((1 << k) - 1)
// smaller, not faster to decode while the unpacked array fits in cache
```

## pebble-040 — Give degenerate columns (all-zero, no-null, constant) a zero-byte encoding

### Generic form
Before:
```text
for group in block:
    decode_header_then_group(group)
```
After:
```text
code = read_block_code()
if code == ALL_ZERO:
    fill(out, 0, block_size)
else if code == RAW:
    copy(out, input, block_size)
else:
    for group in block:
        decode_header_then_group(group)
```

## pebble-041 — Add small summary or rank structures to bitmaps

### Generic form
Before:
```text
function next_set(words, i):         // first set bit at or after i, or -1
    w = i >> 6
    if w >= len(words): return -1
    m = (words[w] >> (i & 63)) << (i & 63)
    while m == 0:
        w += 1
        if w == len(words): return -1
        m = words[w]                 // walks every empty word
    return w * 64 + trailing_zeros(m)
```
After:
```text
function next_set(words, summary, i):          // summary bit w is set when words[w] is not 0
    w = i >> 6
    if w >= len(words): return -1
    m = (words[w] >> (i & 63)) << (i & 63)
    if m != 0: return w * 64 + trailing_zeros(m)
    w += 1; g = w >> 6
    if g >= len(summary): return -1
    s = (summary[g] >> (w & 63)) << (w & 63)
    while s == 0:                    // each summary word covers 4096 bits
        g += 1
        if g == len(summary): return -1
        s = summary[g]
    w = g * 64 + trailing_zeros(s)
    return w * 64 + trailing_zeros(words[w])
// walking 1 million bits: 57-69x with 16 set, 2.5x with 4,096 set
// a tie or slightly slower (0.9-1.07x) when half are set
```

## pebble-044 — Encode "same prefix as previous" bits so readers find the next distinct key without comparing

### Generic form
Before:
```text
function next_key(rows, i):          // rows of one key are adjacent; returns the first row of the next key
    p = rows[i].prefix
    i += 1
    while i < len(rows) and same(rows[i].prefix, p): i += 1     // decode and compare each
    return i
```
After:
```text
function next_key(is_new, count, i):           // bit i of is_new: prefix differs from row i - 1
    i += 1
    while i < count:
        m = is_new[i >> 6] >> (i & 63)
        if m != 0: return i + trailing_zeros(m)
        i = ((i >> 6) + 1) << 6      // rest of the word is the same key
    return count
// 7.5x with one version per key, 22x with 3, 290-400x with 50
```

## pebble-047 — Keep the field each comparison needs inline in the node, already decoded

### Generic form
Before:
```text
function before(a, b):               // follows both key pointers on every step of the search
    return compare(a.key, b.key) < 0
```
After:
```text
function abbreviate(key):            // once per node: first 8 bytes, big-endian, padded with zeros
    p = 0
    for i in 0..8:
        p = p << 8
        if i < len(key): p = p | key[i]
    return p
function before(a, b):               // prefix is stored in the node
    if a.prefix != b.prefix: return a.prefix < b.prefix       // unsigned
    return compare(a.key, b.key) < 0
// 2.6-3.1x with random keys
// loses with keys that share their first 8 bytes: 0.88-0.93x, so strip a common prefix first
```

## pebble-053 — Allocate many nodes from one pointer-free arena and link them by offsets

### Generic form
Before:
```text
node { op, next: pointer, alt: pointer }     // 24 bytes, one alloc each
n = start
while n.op != END:
  run(n)
  n = n.next
```
After:
```text
node { next_and_op: 32 bits, arg: 32 bits }  // 8 bytes, one array
i = start
while (nodes[i].next_and_op & OP_MASK) != END:
  run(nodes[i])
  i = nodes[i].next_and_op >> OP_BITS
```

## pebble-061 — Reset pooled objects in place, and clear only the dirty prefix

### Generic form
Before:
```text
function reset(state, seed):
    fillZero(state, sizeof(state))         # buffer and table included
    state.table = deriveTable(seed)        # every time
    state.seed = seed
```
After:
```text
# field order: table | buffer | used, total | seed
function reset(state, seed):
    if seed != state.seed:
        state.table = deriveTable(seed)
        state.seed = seed
    fillZero(from state.used to state.total)     # counters only
# creation must set a seed and its matching table once
```

## pebble-082 — Prefer xor or binary fuse filters for static sets

### Generic form
Before:
```text
for run in runs:
    if binary_search(run, key) found: return it
return none
```
After:
```text
h = hash(key)
for run in runs:                         // filter built once per immutable run
    (p0, p1, p2, fp) = positions_and_fingerprint(h, run.seed)
    if run.f[p0] xor run.f[p1] xor run.f[p2] != fp: continue
    if binary_search(run, key) found: return it
return none
// smaller than a bloom filter; a one-line blocked bloom usually probes faster
```

## pebble-106 — Shape branches and arithmetic for the common case

### Generic form
Before:
```text
function entry(offsets, i):          // 16-bit little-endian offsets, i + 1 also present
    start = load_le16(offsets, 2 * i)
    end = load_le16(offsets, 2 * i + 2)
    return (start, end - start)
```
After:
```text
function entry(offsets, i):
    w = load_le32(offsets, 2 * i)    // both neighbours in one load
    start = w & 0xFFFF
    return (start, (w >> 16) - start)
// 1.9-2.15x with random i
// a load that begins just after one of the two was stored must wait for the store
```

## pebble-166 — Push iteration bounds to the leaves and elide them where a whole unit is inside

### Generic form
Before:
```text
for each block, for each entry:
    if key < lower: skip
    if key >= upper: stop
    visit(entry)
```
After:
```text
for each block:
    if block is empty or its last key < lower: skip the block
    if its first key >= upper: stop
    check_lower = first key < lower
    check_upper = last key >= upper
    if neither: visit every entry        // no comparisons at all
    else for each entry:
        if check_lower and key < lower: skip
        if check_upper and key >= upper: stop
        visit(entry)
```

## pebble-169 — Cache the current covering range, and open each per-file sub-iterator at most once

### Generic form
Before:
```text
for p in sorted points:
    r = binary search for the first range with end > p
    if r exists and r.start <= p: p is covered
```
After:
```text
i = 0;  start = end = none
for p in sorted points:
    if no range is cached yet or p >= end:
        i = first index >= i with range[i].end > p       // search the rest only
        (start, end) = range[i], or (infinity, infinity) if none left
    if p >= start: p is covered
// pays when several points in a row fall before the same range end
```

## pebble-171 — Cache decoded entries to iterate backward over forward-only encodings

### Generic form
Before:
```text
previous(i):
    decode forward from the restart point before entry i, up to i
// a whole backward walk decodes each entry many times
```
After:
```text
for each restart interval, last to first:
    key_bytes = empty;  cache = empty
    decode every entry of the interval once, forward:
        push (offset in key_bytes, key length, value) on cache
        append the full key to key_bytes
    while cache is not empty:
        visit pop(cache)                 // entries come out in reverse
```
