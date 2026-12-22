# Before/after examples for pebble cards (12 cards)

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
