# Before/after examples for pebble cards (28 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## pebble-NNN /{p=1;print;next} /^## /{p=0} p' pebble.md

## pebble-003 — Share unchanged structure between versions (copy-on-write, persistent trees)

### Generic form
Before:
```text
function with_change(items, i, v):           // a new version for every edit
    out = copy(items)
    out[i] = v
    return out
```
After:
```text
function with_change(node, i, v, shift):     // a tree with 16 children per node, call with the top shift
    n = copy(node)                           // only the nodes on the path; the rest is shared
    k = (i >> shift) & 15
    n[k] = if shift == 0 then v else with_change(node[k], i, v, shift - 4)
    return n
// 11.5-51x per version for 100,000 items
// 0.64x for 1,000 items, and reading everything runs at 0.76-1.06x of the flat array
```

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

## pebble-007 — Pack overlapping items into non-overlapping layers (interval layering), built by line sweep

### Generic form
Before:
```text
function lookup(files, key):                 // files: ranges that may overlap, newest first
    for f in files:
        if key >= f.low and key <= f.high:
            v = f.get(key)
            if v != null: return v
    return null
```
After:
```text
function lookup(layers, key):                // within a layer no two ranges overlap; newest layer first
    for l in layers:
        i = first_with_high_from(l, key)     // binary search
        if i < len(l) and key >= l[i].low:
            v = l[i].get(key)
            if v != null: return v
    return null
// 3.1-9.9x when the files fit in 2 layers
// 0.1-0.3x with 185 layers: a binary search per layer costs more than a plain test per file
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

## pebble-013 — Remember the last answer and turn repeated operations into no-ops

### Generic form
Before:
```text
function seek(it, target):                   // smallest key >= target
    it.pos = lower_bound(it.keys, target)
    return it.pos
```
After:
```text
function seek(it, target):                   // it.low = 1, it.high = 0 at first: an empty range
    if target >= it.low and target <= it.high: return it.pos
    it.pos = lower_bound(it.keys, target)
    if it.pos < len(it.keys):
        it.high = it.keys[it.pos]
        it.low = it.keys[it.pos - 1] + 1 if it.pos > 0 else 0
    else:
        it.low = 1
        it.high = 0
    return it.pos
// near-ascending targets (60 to 70% land on the same key): 1.4x with 1,000 keys, 2.2x with 1 million
// loses at random (0.77-0.83x); reset the range whenever the keys change
```

## pebble-018 — Return a cheap placeholder and resolve it only if it wins

### Generic form
Before:
```text
function merge_first(files, n):
    for f in files:
        f.block = decode(f.bytes)
        f.head = f.block[0]
    repeat n times:                          // n is at most the total number of keys
        f = file with the smallest head
        emit(f.head)
        advance(f)                           // head = next key, or infinity at the end
```
After:
```text
function merge_first(files, n):
    for f in files:
        f.block = none
        f.head = f.smallest_key              // from the file index, no decode
    repeat n times:
        f = file with the smallest head
        if f.block is none: f.block = decode(f.bytes)      // only now it is needed
        emit(f.head)
        advance(f)
// first 200 keys of 8 files with 1,024 keys: 4.7x when the files do not overlap
// a tie (0.96-0.98x) when all of them start in the range that is read
// if the index holds only a lower bound, take the real key after decoding and choose again
```

## pebble-021 — Ask the cheapest question that suffices: equality over ordering, prefix proxies, dominant field first

### Generic form
Before:
```text
function lower_bound(keys, target):          // byte strings of 24 bytes or more
    lo = 0
    hi = len(keys)
    while lo < hi:
        m = (lo + hi) / 2
        if compare(keys[m], target) < 0: lo = m + 1
        else: hi = m
    return lo
```
After:
```text
function lower_bound(keys, prefix, target):  // prefix[i] = first 8 bytes of keys[i], big-endian
    p = first_8_bytes_big_endian(target)
    lo = 0
    hi = len(keys)
    while lo < hi:
        m = (lo + hi) / 2
        less = prefix[m] < p if prefix[m] != p else compare(keys[m], target) < 0
        if less: lo = m + 1
        else: hi = m
    return lo
// 4,096 random keys: 2.3-2.4x
// loses (0.85x) when all keys share their first 16 bytes: take the 8 bytes after the common prefix instead
// keys shorter than 8 bytes: pad with zeros, ties still go to the full compare
```

## pebble-022 — Replace per-item checks with one coarse check that covers the whole group

### Generic form
Before:
```text
function sum_below(keys, values, bound):     // keys ascending
    s = 0
    for i in 0..len(keys):
        if keys[i] >= bound: break
        s += values[i]
    return s
```
After:
```text
function sum_below(keys, values, bound):     // the length is a multiple of 256
    s = 0
    for b in 0..len(keys) / 256:
        if keys[b * 256 + 255] < bound:      // the last key speaks for the block
            for i in b * 256 .. (b + 1) * 256: s += values[i]
        else:
            for i in b * 256 .. (b + 1) * 256:
                if keys[i] >= bound: return s
                s += values[i]
    return s
// 65,536 keys: 6x when half or all are below the bound (13x with AVX-512), 3.4-4.4x at 1%
// most of the gain is that the inner loop without the exit vectorises
```

## pebble-032 — Accumulate operands and combine once at the end

### Generic form
Before:
```text
function merge_operands(operands):           // each one is a serialised sorted list
    acc = empty bytes
    for op in operands:
        list = decode(acc)
        list.append_all(decode(op))
        sort(list)
        acc = encode(list)
    return acc
```
After:
```text
function merge_operands(operands):
    list = []
    for op in operands: list.append_all(decode(op))
    sort(list)
    return encode(list)
// 4 operands 1.6x, 64 operands 4.6x with one value each and 8x with 16
// all decoded operands are in memory at once: for long chains combine every few thousand
```

## pebble-033 — Amortize full snapshots against accumulated deltas

### Generic form
Before:
```text
function append(s, edit):
    s.log.append(edit)
    if len(s.log) >= 1000:                   // fixed
        s.snapshot = copy(s.state)
        s.log.clear()
```
After:
```text
function append(s, edit):
    s.log.append(edit)
    if len(s.log) >= max(1000, len(s.state)):              // the rewrite is paid for by as many edits
        s.snapshot = copy(s.state)
        s.log.clear()
// 20,000 edits of a state of 100,000 entries: 2x, in memory; a tie with 1,000 entries
// recovery replays up to len(state) edits: add an absolute cap if start-up time matters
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

## pebble-081 — Per-file membership filters, built from one hash and keyed on a prefix

### Generic form
Before:
```text
function find(files, key):                   // 8 sorted files of 4,096 keys, newest first
    for f in files:
        i = binary_search(f.keys, key)
        if i is found: return (f, i)
    return none
```
After:
```text
function find(files, key):                   // each filter: 10 bits per key, 6 probes
    h = hash64(key)                          // hashed once for all files
    for f in files:
        if not f.filter.may_contain(h): continue
        i = binary_search(f.keys, key)
        if i is found: return (f, i)
    return none
// 7x for keys that are in no file, all in memory; far more when a search means reading a block
// loses (0.45x) when the first file always has the key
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

## pebble-099 — Replace callback-driven generic search with a specialized typed loop

### Generic form
Before:
```text
function lower_bound(n, is_before):
    a = 0
    b = n
    while a < b:
        m = (a + b) >> 1
        if is_before(m): a = m + 1           // an indirect call per probe
        else: b = m
    return a
```
After:
```text
function lower_bound(v, key):
    a = 0
    n = len(v)
    while n > 0:
        half = n >> 1
        less = v[a + half] < key
        a = if less then a + half + 1 else a          // both chosen without a branch
        n = if less then n - half - 1 else half
    return a
// 3.9-4.4x at 16 to 4,096 integers, 1.6x at 1,048,576; 1.2-2.0x with wide-vector code generation
// a typed loop that the compiler builds with branches gained 1.2-1.6x, or lost (0.5-0.9x): check the code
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
