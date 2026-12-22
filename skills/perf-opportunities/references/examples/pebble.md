# Before/after examples for pebble cards (95 cards)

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

## pebble-009 — Pick the hash table design for the real table size; re-measure as designs improve

### Generic form
Before:
```text
function find(t, key):                       // chained: one heap node per entry
    n = t.buckets[hash(key) & (len(t.buckets) - 1)]
    while n != none:
        if n.key == key:
            return n.value
        n = n.next
    return none
```
After:
```text
function find(t, key):                       // t.slots: {used, key, value}; at least one slot unused
    i = hash(key) & (len(t.slots) - 1)
    while t.slots[i].used:
        if t.slots[i].key == key:
            return t.slots[i].value
        i = (i + 1) & (len(t.slots) - 1)
    return none
// 1.4x for 500,000 entries (half full); 0.8x for 500 entries, all in cache: measure your size
// deleting must move later entries back or leave a marker
```

## pebble-010 — Design the ordered in-memory index for its workload: arena offsets, truncated towers, single-writer variant

### Generic form
Before:
```text
function new_node(l, key):
    return {key: key, next: array(MAX_LEVEL)}    // 12 links, of which 1.3 are used on average
```
After:
```text
function level_for(r):                   // r: 32 random bits, one number for each node
    h = 1
    while h < MAX_LEVEL and r % 4 == 0:  // a quarter goes one level up
        h += 1
        r = floor(r / 4)
    return h
function new_node(l, key, r):            // l.words: one array of 32-bit words, only appended to
    h = level_for(r)
    at = len(l.words)
    append(l.words, key)
    for i in 0..h:
        append(l.words, 0)               // 0: none; links are places in l.words
    return at, h                         // nobody reads level i of a node that is not linked there
// counted, 20,000 keys: 9.3 instead of 104 bytes for each entry with 12 links of 8 bytes, and no
// memory request for each node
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

## pebble-014 — Keep your current position and loaded state after a negative or same-place answer

### Generic form
Before:
```text
function seek(key):
    b = find_block(key)                      // binary search in the index
    block = load(b)                          // and decode, even if it is the current one
    return position of the first key >= key in block
```
After:
```text
function seek(key):
    if block is loaded and key >= first_key(block) and key <= last_key(block):
        return position of the first key >= key in block
    b = find_block(key)
    block = load(b)
    return position of the first key >= key in block
// blocks of 64 keys, loading is a copy: 11x for steps of about 1 key, 1.5-1.6x for 40
// 0.97-1.03x for steps of 3,000; a load that decompresses gains more
```

## pebble-015 — Stop as soon as the answer cannot change (exhaustion, prefix and bound short-circuits)

### Generic form
Before:
```text
function has_live_key(entries, i, prefix):   // sorted entries, i = first entry with this prefix or later
    while i < len(entries) and entries[i].deleted:
        i += 1                               // walks through the deleted keys of other prefixes
    return i < len(entries) and entries[i].prefix == prefix
```
After:
```text
function has_live_key(entries, i, prefix):
    while i < len(entries):
        if entries[i].prefix != prefix:
            return false                     // sorted: nothing behind this point can match
        if not entries[i].deleted:
            return true
        i += 1
    return false
// 160x when 1,000 deleted keys of other prefixes follow, same cost when none do
```

## pebble-016 — Build optional machinery only when the data actually needs it

### Generic form
Before:
```text
function scan(sources, handle):              // each source is sorted by key
    heap = make_heap(sources)                // also for one source, the usual case
    while len(heap) > 0:
        s = heap[0]
        handle(s.items[s.pos])
        s.pos += 1
        heap_fix_first(heap)                 // moves the source down, or removes it at its end
```
After:
```text
function scan(sources, handle):
    if len(sources) == 1:
        s = sources[0]
        while s.pos < len(s.items):
            handle(s.items[s.pos])
            s.pos += 1
        return
    heap = make_heap(sources)
    while len(heap) > 0:
        s = heap[0]
        handle(s.items[s.pos])
        s.pos += 1
        heap_fix_first(heap)
// 5.8x for one source of 10,000 keys
// use file metadata to drop sources that cannot matter, so that this case happens more often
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

## pebble-019 — Hand out lazy handles; let the consumer decide what to materialize

### Generic form
Before:
```text
function scan(entries, visit):
    for e in entries:
        value = unpack(e.packed)             // for every entry, read or not
        visit(e.key, len(value), value)
```
After:
```text
function scan(entries, visit):
    for e in entries:
        visit(e.key, e.length, e)            // a handle; the visitor calls resolve(e) if it needs the value
function resolve(e):
    return unpack(e.packed)
// 44-47x when no value is read, 14x at 5%, 1.0x when all are
// the block behind the handle must stay alive until resolve
```

## pebble-020 — Skip comparisons whose answer an invariant already implies

### Generic form
Before:
```text
// entries sorted by key, then newest version first; collect the newest version of each key
i = 0
while i < n:
    emit(entries[i])
    j = i + 1
    while j < n and compare(entries[j].key, entries[i].key) == 0: j += 1
    i = j
```
After:
```text
// the writer sets last_version on the final entry of each key
i = 0
while i < n:
    emit(entries[i])
    while not entries[i].last_version: i += 1                // no key is compared
    i += 1
// 3.3-3.5x with one version per key, 1.6-1.8x with one to three
// the bit must be right on every entry: the last entry of a file cut in mid-key needs it set as well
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

## pebble-023 — Update incrementally, and skip a rebuild when a cheap check shows nothing relevant changed

### Generic form
Before:
```text
for e in entries:                            // key = prefix of the bundle + suffix of the entry
    key = concat(e.bundle.prefix, e.suffix)
    use(key)
```
After:
```text
key = empty growable buffer
current = none
for e in entries:
    if e.bundle is not current:
        key.clear()
        key.append(e.bundle.prefix)
        plen = len(e.bundle.prefix)
        current = e.bundle
    key.truncate(plen)
    key.append(e.suffix)
    use(key)                                 // valid only until the next step
// 2.5-2.8x with 16 entries per bundle; 0.97-1.15x when the bundle changes at every entry
```

## pebble-024 — Skip generic layers when the input is trivially simple

### Generic form
Before:
```text
function scan(sources, visit):
    heap = make_heap(sources)                // keyed by the head of each source
    while not heap_empty(heap):
        visit(heap_top(heap))
        heap_advance(heap)
```
After:
```text
function scan(sources, visit):
    if len(sources) == 1:
        for x in sources[0]:                 // nothing to merge
            visit(x)
        return
    heap = make_heap(sources)
    while not heap_empty(heap):
        visit(heap_top(heap))
        heap_advance(heap)
// 1.3x for one source with an inlined heap; more when each layer costs an indirect call
// no change with two sources
```

## pebble-025 — Let callers give an operation a work limit

### Generic form
Before:
```text
function next_visible(it):                   // skips deleted entries, however many there are
    while it.pos < len(it.entries) and it.entries[it.pos].deleted:
        it.pos += 1
    if it.pos == len(it.entries):
        return none
    return it.entries[it.pos]
function has_key_before(it, limit):
    e = next_visible(it)
    return e != none and e.key < limit
```
After:
```text
function next_visible(it, limit):            // returns an entry, AT_LIMIT or none
    while it.pos < len(it.entries):
        e = it.entries[it.pos]
        if e.key >= limit:
            return AT_LIMIT                  // the position is kept: a later call can go on
        if not e.deleted:
            return e
        it.pos += 1
    return none
function has_key_before(it, limit):
    e = next_visible(it, limit)
    return e != none and e != AT_LIMIT
// 110 us -> 0.5 us with 200,000 deleted entries, of which 1,000 are inside the range
// callers must handle the third answer
```

## pebble-027 — Wait a little on purpose so more work can join the batch

### Generic form
Before:
```text
function sync_loop(log):
    loop:
        wait_for_request(log)
        sync(log)
        wake_those_before(log, log.synced)
```
After:
```text
function sync_loop(log):
    last = 0
    loop:
        wait_for_request(log)
        if now() - last < INTERVAL:      // they come quickly: let a few more join
            sleep(last + INTERVAL - now())
        last = now()                     // a single request after a quiet time does not wait
        sync(log)
        wake_those_before(log, log.synced)
// simulated, a sync takes 100 us and requests come every 20: 80 instead of 401 syncs, and 340
// instead of 140 us of waiting; no change when they are rare
// timed over TCP, 20 us of waiting: half of the calls for 7 to 20 us more age
// it pays when syncs are what limits the disk, or wear it out; not for a single fast client
```

## pebble-029 — Batch updates per lock acquisition, with a bounded batch size

### Generic form
Before:
```text
function on_hit(cache, e):
    cache.lock.acquire()
    move_to_front(cache, e)               // the lock costs more than the work
    cache.lock.release()
```
After:
```text
function on_hit(cache, mine, e):          // mine: this thread's own list
    append(mine, e)
    if len(mine) == 64: flush(cache, mine)
function flush(cache, mine):              // also when the thread ends or goes idle
    cache.lock.acquire()
    for e in mine: move_to_front(cache, e)
    cache.lock.release()
    clear(mine)
// 4 threads: 12-17x; one thread: 1.9-2.1x
// the order is a little stale, fine for LRU; buffered entries must not be freed before the flush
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

## pebble-036 — Two-level prefix compression that keeps O(1) random access

### Generic form
Before:
```text
function key_at(block, i):                   // entries: {shared, rest}; full key every 16 entries
    j = i - i % 16
    key = []
    while j <= i:                            // rebuilds all keys since the restart
        truncate(key, block[j].shared)
        extend(key, block[j].rest)
        j += 1
    return key
```
After:
```text
function encode(keys):                       // sorted
    b = {prefix: common_prefix(keys), groups: [], rests: []}
    for g in 0..len(keys) step 16:
        last = min(g + 16, len(keys))
        p = common_prefix(keys[g..last])
        append(b.groups, p[len(b.prefix)..len(p)])
        for i in g..last:
            append(b.rests, keys[i][len(p)..len(keys[i])])
    return b
function key_at(b, i):                       // always three slices
    key = clone(b.prefix)
    extend(key, b.groups[floor(i / 16)])
    extend(key, b.rests[i])
    return key
// 3x per random key; 20 KB of keys took 4.3 KB, against 3.4 KB with restart points
// groups whose keys differ early compress worse than with restart points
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

## pebble-038 — Fixed-width offset tables for positional lookup instead of searchable key/value blocks

### Generic form
Before:
```text
function locate(id):
    i = lower_bound(ids, id)                 // binary search, though ids are 0, 1, 2, ...
    return (start[i], length[i])
```
After:
```text
// offset has n + 1 entries: the end of item i is the start of item i + 1
function locate(id):                         // the caller checks id < n
    return (offset[id], offset[id + 1] - offset[id])
// 3.8-4.7x for 100 items, 9-11x for 10,000, 27-29x for 1,000,000; 4 bytes per item instead of 12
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

## pebble-043 — Precompute expensive read-time facts at write time and store them as per-row bits

### Generic form
Before:
```text
for i in 0..n:                               // sorted by key, newest version first
    if i > 0 and key[i] == key[i - 1]: continue      // an older version
    emit(i)
```
After:
```text
// the writer compares neighbours once: bit i of shadowed = (key[i] == key[i - 1])
for w in 0..number of 64-bit words in shadowed:
    live = ~shadowed[w]
    if last word: live = live & mask of the rows that exist
    while live != 0:
        emit(w * 64 + count_trailing_zeros(live))
        live = live & (live - 1)
// 24-byte keys: 1.2-1.6x with no shadowed rows, 1.7-2.1x with 30%, 17x with 95%
// readers of an old snapshot may need a shadowed row: they must take the slow way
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

## pebble-045 — Put small block-wide summaries in the header to unlock fast paths

### Generic form
Before:
```text
for i in 0..n:
    if bit(null_bits, i) == 0: s += value[i]
```
After:
```text
// has_nulls: one byte in the block header, set by the writer
if not has_nulls:
    for i in 0..n: s += value[i]             // no test per row, vectorised
else:
    for i in 0..n:
        if bit(null_bits, i) == 0: s += value[i]
// blocks without nulls: 4.4x, 15x with wide vectors; 1.0x with a null
// every writer has to maintain the flag: treat "unknown" as true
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

## pebble-050 — Recycle a whole operation's object graph as one pooled bundle

### Generic form
Before:
```text
function open_scan():
    return {heap: buffer(), key: buffer(), levels: buffer(), pos: buffer()}  // five allocations
function close_scan(s):
    free_all(s)
```
After:
```text
pool = []
function open_scan():
    if len(pool) > 0:
        return pop(pool)
    return {heap: buffer(), key: buffer(), levels: buffer(), pos: buffer()}
function close_scan(s):
    clear(s.heap)                            // also drop every reference to data
    clear(s.key)
    clear(s.levels)
    clear(s.pos)
    if len(pool) < 16:
        append(pool, s)
    else:
        free_all(s)
// 22-27x for opening and closing (150 ns -> 7 ns); one pool per thread, or a lock is needed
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

## pebble-055 — Avoid boxing values into interfaces

### Generic form
Before:
```text
function put_all(tree, points):
    for p in points:
        put(tree, {kind: "point", value: copy_of(p)})    // turned into an interface: copied to the heap
function put(tree, item):
    tree.sum += item.value.x * 3 + item.value.y
```
After:
```text
function put_all(tree, points):
    for p in points:
        put(tree, p)                     // the interface holds a pointer to the value that is there
function put(tree, p):                   // must not keep p after the call, nor change it
    tree.sum += p.x * 3 + p.y
// timed: 19 to 31x faster, 21 to 35 ns less for each value of 24 bytes
```

## pebble-058 — Append-style APIs and single-buffer formatting

### Generic form
Before:
```text
function key(prefix, id, suffix):
    return format("{}:{}", prefix, format("{}/{}", id, suffix))     // two strings per key
for id in ids: put(key("user", id, "profile"))
```
After:
```text
function append_key(out, prefix, id, suffix):
    out.append(prefix); out.append(":")
    append_decimal(out, id)                  // digits go straight into out
    out.append("/"); out.append(suffix)
buf = []
for id in ids:
    buf.clear()
    append_key(buf, "user", id, "profile")
    put(buf)                                 // put() must copy what it wants to keep
// 14-15x for 100 keys of about 18 bytes
```

## pebble-060 — Transfer ownership or reuse stable copies instead of cloning

### Generic form
Before:
```text
function submit(queue, batch):
    append(queue, copy(batch))               // the caller throws its batch away afterwards
```
After:
```text
function submit(queue, batch):               // takes ownership: the caller must not touch it again
    append(queue, batch)
// 6.6x for 100 bytes, 9 us -> 6 ns for 100 KB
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

## pebble-070 — Keep one spare large buffer for the next user instead of freeing it

### Generic form
Before:
```text
function new_buffer():
    return allocate_pages(64 << 20)          // every page faults in again
function retire(b):
    free_pages(b)
```
After:
```text
spare = none                                 // at most one, or it hoards memory
function new_buffer():
    b = exchange(spare, none)
    if b != none:
        return b                             // old content: the user must not rely on zeros
    return allocate_pages(64 << 20)
function retire(b):                          // nobody reads b any more
    old = exchange(spare, b)
    if old != none:
        free_pages(old)
// 40x for 64 MB of which every page is touched (4.4 ms -> 0.1 ms)
// 64 MB stay in use while nobody needs them: release the spare after an idle time
```

## pebble-071 — Grow preallocated buffers with demand

### Generic form
Before:
```text
buf = new_array(limit, 0)                // the full window, even for a few bytes
n = 0
for chunk in chunks:                     // total size never exceeds limit
    copy(buf, n, chunk, 0, len(chunk))
    n += len(chunk)
return [n, checksum(buf, n)]
```
After:
```text
buf = new_array(min(limit, 16), 0)       // or the exact size if it is known
n = 0
for chunk in chunks:
    if n + len(chunk) > len(buf):
        bigger = new_array(min(limit, max(2 * len(buf), n + len(chunk))), 0)
        copy(bigger, 0, buf, 0, n)       // old and new coexist for a moment
        buf = bigger
    copy(buf, n, chunk, 0, len(chunk))
    n += len(chunk)
return [n, checksum(buf, n)]
```

## pebble-074 — Use different scratch-memory strategies for small, medium and huge jobs

### Generic form
Before:
```text
function run_job(p, size):
    s = take_from_pool(p)                // a job of 1 GB leaves its scratch memory in the pool
    use_scratch(s, size)
    give_to_pool(p, s)
```
After:
```text
function run_job(p, size):
    if size <= SMALL:
        s = take_from_pool(p)
        use_scratch(s, size)
        give_to_pool(p, s)
        return
    wait_for_room(p.budget, min(size, p.budget.total))   // big jobs share a budget in bytes
    s = none
    if size <= MEDIUM and len(p.medium) > 0:
        s = pop(p.medium)
    s = use_scratch(s, size)             // none: it allocates
    if size <= MEDIUM and len(p.medium) < 2:
        append(p.medium, s)
    leave_room(p.budget, min(size, p.budget.total))
// simulated, 1 job in 200 is very large, 8 workers: at most 480 instead of 16780 units held
// afterwards
```

## pebble-075 — Do not let small or stale references pin large memory

### Generic form
Before:
```text
function remember(index, block, at, n):      // block: 64 KB, shared by count
    append(index, view_shared(block, at, n))             // 16 bytes keep 64 KB alive
```
After:
```text
function remember(index, block, at, n):
    if n * 4 < block.size:
        append(index, copy(block.bytes[at..at + n]))     // the block can go
    else:
        append(index, view_shared(block, at, n))
// the 64 KB can be freed at once; costs one small allocation and copy per value
// no gain if most values of a block are kept anyway
```

## pebble-076 — Intern repeated strings and keep only the metadata someone reads

### Generic form
Before:
```text
function make(records):
    for r in records:
        r.name = new shared string(r.raw_name)       // the same 20 names again and again
```
After:
```text
function make(records):
    names = map from text to shared string           // for a small, bounded vocabulary
    for r in records:
        s = names.get(r.raw_name)
        if s == NONE:
            s = new shared string(r.raw_name)
            names.insert(r.raw_name, s)
        r.name = s                                   // one more reference
// 1.7-1.8x for 20,000 records with 20 names, and 20 strings instead of 20,000
// with unbounded names the table itself becomes the leak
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

## pebble-083 — Spend more filter bits where lookups probe most and data is smallest

### Generic form
Before:
```text
function build_filters(levels):
    for level in levels:
        level.filter = new_filter(level.keys, 10)    // bits per key, the same for all
```
After:
```text
function build_filters(levels, BITS):    // BITS = [20, 18, 16, 13, 9]: each level holds ten times as
                                         // many keys as the one before, and every lookup asks them all
    for i in 0..len(levels):
        level = levels[i]
        level.filter = new_filter(level.keys, BITS[min(i, len(BITS) - 1)])
// timed, 5 levels, 10 million keys, 12.7 MB: 0.023 instead of 0.053 needless reads per absent key;
// or the same number with 23% less memory
// the numbers depend on the growth from level to level; if nearly all keys that are asked for
// exist, leave out the filter of the last level: 78% less memory
```

## pebble-084 — Tune blocked Bloom filters by simulation, not the textbook formula

### Generic form
Before:
```text
function probes_for(bits_per_key):
    return max(1, round(0.69 * bits_per_key))        // right for bits spread over the whole filter
function may_contain(filter, h1, h2, probes):        // all bits of a key are in one line of 512
    line = filter.lines[h1 % len(filter.lines)]
    for i in 0..probes:
        bit = (h2 + i * delta(h2)) & 511
        if ((line[bit >> 5] >> (bit & 31)) & 1) == 0: return false
    return true
```
After:
```text
// found by building filters and counting false positives, for this layout and this hash
PROBES = [1, 1, 1, 2, 2, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6, 6]       // by bits per key, 0..=16
function probes_for(bits_per_key):
    return PROBES[min(bits_per_key, 16)]
// 16 bits per key: 6 or 7 probes give 0.25% false positives, 11 give 0.35%; 7 run 1.4-1.46x as fast as 11
// 10 bits per key: 5 probes 1.21%, 7 probes 1.24%, 1.26-1.32x. Lines of another size need another table
```

## pebble-085 — Cap filter size, lowering precision rather than growing without bound

### Generic form
Before:
```text
function build_filter(keys):
    return new_filter(keys, 10)          // 10 bits per key, for any number of keys
```
After:
```text
function build_filter(keys):
    if len(keys) == 0:
        return none                      // none: the reader has to look
    bits = min(10, floor(MAX_BITS / len(keys)))
    if bits < 3:                         // passes a quarter and more: not worth its memory
        return none
    return new_filter(keys, bits)
// timed, largest of 5 levels with 8 million keys held to 4 MB: 6.8 instead of 12.8 MB, 0.19 instead
// of 0.05 needless reads per absent key
// it buys memory with reads: for files that are seldom asked, or where most keys exist
```

## pebble-090 — Make cache-entry access lock-free on the hit path: publish once, refcount atomically, fetch everything in one lookup

### Generic form
Before:
```text
function use(c, key):
    e = find(c, key)
    t = take_from(e.slot)                // a channel with room for one: readers pass in single file
    give_to(e.slot, t)
    points = open_points(t)
    e = find(c, key)                     // the second part costs a second lookup
    t = take_from(e.slot)
    give_to(e.slot, t)
    return points, open_ranges(t)
```
After:
```text
function use(c, key):                    // e.table is written once, before e.loaded is set
    e = find_and_add_reference(c, key)   // both under the lock of the map
    if load(e.loaded) == 0:
        wait_until_loaded(e)             // a failed load has to end this wait as well
    if e.table == none:
        drop(e)
        return none, none
    return open_points(e.table), open_ranges(e.table)    // both hold e until they are closed
function drop(e):
    if fetch_sub(e.references, 1) == 1:
        free_table(e)
// timed, 1,024 entries: one lookup for both parts 1.7 to 2x; published once 1.2 to 1.5x over the
// slot with 1 thread, 0.75 to 1.8x with 4 and 12, where the lock of the map decides
// the map holds a reference of its own, so the entry cannot vanish between lookup and use
```

## pebble-091 — Buffer cache-hit bookkeeping and apply it in batches

### Generic form
Before:
```text
function on_hit(entry):
    lock(mutex)                              // for each hit
    move_to_front(entry)
    unlock(mutex)
```
After:
```text
// hits: a list per thread; each entry in it holds a reference, so it cannot be freed meanwhile
function on_hit(entry):
    hits.append(entry)
    if len(hits) == 64: flush()
function flush():                            // also before the thread ends
    lock(mutex)
    for e in hits:
        if e.in_cache: move_to_front(e)      // it may have been evicted since
    unlock(mutex)
    hits.clear()
// 8-10x with 4 threads, 14-16x with 12, 1.3x with one
// the order lags by up to 64 hits per thread: an entry just used can be evicted. Use small batches for small caches
```

## pebble-092 — Drop a hit-path shortcut when its synchronization costs more than the lookup it saves

### Generic form
Before:
```text
function get(c, key):
    e = find(c, key)
    lock_shared(e.lock)                  // only because a handle may look at e at any time
    v = e.value
    add_reference(v)
    unlock_shared(e.lock)
    return v
function get_by_handle(e):               // no lookup
    lock_shared(e.lock)
    v = e.value                          // none if it was evicted: then get()
    if v != none:
        add_reference(v)
    unlock_shared(e.lock)
    return v
```
After:
```text
function get(c, key):                    // for everyone, there are no handles any more
    return find_and_add_reference(c, key)    // the lock of the map covers both steps
// timed: the lock costs every plain lookup 1.2 to 1.7x (1 thread) and up to 2.7x (4 threads), a
// handle saves 1.6 to 1.8x
// so remove the handles if fewer than about half of all uses go through them, keep them if nearly
// all do
```

## pebble-094 — Make bulk invalidation cheap and keep it from holding locks

### Generic form
Before:
```text
function drop_owner(cache, owner):
    for k in all_keys(cache):                // the whole cache
        if cache.get(k).owner == owner: cache.delete(k)
```
After:
```text
// insert also does: keys_of[owner].append(k)
function drop_owner(cache, owner):
    for k in keys_of[owner]:
        e = cache.get(k)                     // may be evicted already, or belong to somebody else now
        if e != null and e.owner == owner: cache.delete(k)
    keys_of[owner] = []
// one owner of 1,000 in 20,000 entries: 27-36x; one of 10: 0.81-0.86x, a scan is as good
// the extra list costs the build 1.2-2x: 0.5x in total when a cache is filled for only 5 drops
// evicted keys stay in the list until the drop, so clean it when it outgrows the entries
```

## pebble-095 — Disk-backed caches: per-entry locks and bounded asynchronous fill

### Generic form
Before:
```text
function read_block(c, key):
    lock(c.lock)                         // one lock for all blocks, held during the disk access
    data = disk_read(c, key)
    unlock(c.lock)
    if data == none:
        data = fetch(key)
        start_task(store_block, c, key, data)    // a task for each miss, without a limit
    return data
```
After:
```text
function read_block(c, key):
    lock(c.lock)
    e = c.map[key]
    if e != none:
        e.readers += 1                   // keeps the place on the disk; not while it is written
    unlock(c.lock)
    if e != none:
        data = disk_read(c, e.place)
        lock(c.lock)
        e.readers -= 1
        unlock(c.lock)
        return data
    data = fetch(key)
    try_push(c.to_store, [key, data])    // full: skip it, the cache is only a help
    return data
function store_worker(c):                // a fixed, small number of these
    loop:
        key, data = wait_and_pop(c.to_store)
        place = take_free_place(c)       // none: nothing is free of readers
        if place != none:
            disk_write(c, place, data)   // no lock held
            lock(c.lock)
            if c.map[key] == none:
                c.map[key] = {place: place, readers: 0}    // visible only when it is complete
            else:
                give_back(c, place)      // another worker was faster, and its entry may have readers
            unlock(c.lock)
// simulated, 3 readers and 2 workers under 1,500 random schedules: no block is read while it is
// overwritten, and the disk is never used under the lock
// the same block may be fetched twice at the start; that is cheaper than waiting under the lock
```

## pebble-096 — Serve already-cached pieces when copying or downloading a file

### Generic form
Before:
```text
function copy_file(c, file, out):
    for from in 0..file.size step CHUNK:
        append_all(out, remote_read(file, from, min(from + CHUNK, file.size)))
```
After:
```text
function copy_file(c, file, out):
    from = 0
    while from < file.size:
        b = peek(c, file, from)          // without a change to the order of eviction
        if b != none:
            append_all(out, b)
            from += len(b)
            continue
        to = min(from + BLOCK, file.size)
        while to < file.size and to - from < CHUNK and not in_cache(c, file, to):
            to = min(to + BLOCK, file.size)    // one request for neighbours that are missing
        append_all(out, remote_read(file, from, to))
        from = to
// counted, 60% of the blocks in the cache: 3,860 instead of 10,000 bytes from the other machine, in
// 247 instead of 250 requests
// the requests become smaller: where a request costs more than the bytes, fetch short gaps of
// cached blocks as well
```

## pebble-097 — Size small per-operation caches by the operation's fan-out

### Generic form
Before:
```text
function open_scan(store):
    return {store: store, readers: new_lru(FIXED)}    // too few with many levels, a waste with one
```
After:
```text
function open_scan(store):
    levels = 0
    for l in store.levels:
        if len(l.files) > 0:
            levels += 1
    return {store: store, readers: new_lru(max(PER_LEVEL * levels, 1))}
// counted: 4 places for a store with one level and 28 for one with 7, instead of 64 for each scan
// the scan reads one file per level at a time, so a few places for each are enough
```

## pebble-098 — Hand-inline small hot helpers the compiler refuses to inline

### Generic form
Before:
```text
function smallest(items, n):
    m = 0
    for i in 1..n:
        if less(items[i], items[m]):     // too large for the compiler to inline here
            m = i
    return m
```
After:
```text
function smallest(items, n):
    m = 0
    for i in 1..n:
        a, b = items[i], items[m]
        if a.key < b.key or (a.key == b.key and a.seq > b.seq):    // the body of less()
            m = i
    return m
// timed: 2.6 to 3.1x faster
// look at the machine code first: most compilers inline such a function or take a hint; two copies of a
// rule must be changed together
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

## pebble-103 — Shape loops so the compiler can prove indexes in range (bounds-check elimination)

### Generic form
Before:
```text
function dot(a, b, n):
    s = 0
    for i in 0..n: s += a[i] * b[i]          // two range checks per step, if the compiler keeps them
    return s
function step(table, x): return table[x]
```
After:
```text
function dot(a, b, n):
    a = a[0..n]                              // views, no copies: one check each, before the loop
    b = b[0..n]
    s = 0
    for i in 0..n: s += a[i] * b[i]
    return s
function step(table, x): return table[x & 255]           // table: an array type of exactly 256 entries
// 1.0x for both with an optimising compiler that splits the loop itself: read the machine code first
// a too short array now fails before the loop, not in the middle; the mask hides a wrong x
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

## pebble-108 — Store data uncompressed when compression does not pay

### Generic form
Before:
```text
packed = compress(block)
stored = concat([1], packed)                // always compressed
```
After:
```text
packed = compress(block)
if len(packed) < len(block)
    stored = concat([1], packed)            // flag 1: compressed
else
    stored = concat([0], block)             // flag 0: raw, read without decoding
```

## pebble-109 — Match codec cost to data lifetime, data kind and platform

### Generic form
Before:
```text
fn write_batch(bytes) {
    return encode("fast", bytes)                // recompressed by a later merge
}
```
After:
```text
fn write_batch(bytes) {
    let codec = len(bytes) >= 100000000 ? "strong" : "fast"
    return encode(codec, bytes)
}
```

## pebble-110 — Choose the codec per block from a sampled, byte-weighted estimate

### Generic form
Before:
```text
function pack_block(b):
    return strong(b)                     // for data where the fast one is as good
```
After:
```text
function pack_block(s, b):               // s.gain: bytes that the strong one saves, per input byte
    s.count += 1
    if s.count % 16 == 1:                // a sample: both; the first block as well
        f = fast(b)
        g = strong(b)
        now = (len(f) - len(g)) / len(b)
        w = 0.25
        if s.count == 1:
            w = 1
        s.gain = s.gain + w * (now - s.gain)
        if s.gain > CUTOFF:
            return g
        return f
    if s.gain > CUTOFF:
        return strong(b)
    return fast(b)
// measured with zstd levels 1 and 19, 300 blocks of noise and then 300 of text: 240 instead of
// 600 runs of the strong one, 0.9% more bytes than strong for all (fast for all: 3.1%)
```

## pebble-111 — Keep hot accessors under the inliner budget and assert codegen in CI

### Generic form
Before:
```text
function read_length(b, at):             // 7 bits in each byte; the loop makes it too large to inline
    x, shift = 0, 0
    while b[at] >= 128:
        x += (b[at] - 128) * (1 << shift)
        shift += 7
        at += 1
    return x + b[at] * (1 << shift), at + 1
```
After:
```text
function read_long(b, at):               // never inlined
    x, shift = 0, 0
    while b[at] >= 128:
        x += (b[at] - 128) * (1 << shift)
        shift += 7
        at += 1
    return x + b[at] * (1 << shift), at + 1
function read_length(b, at):             // small enough to be inlined everywhere
    if b[at] < 128:
        return b[at], at + 1
    return read_long(b, at)
// timed: 3.3 to 3.9x faster when all lengths take one byte, 1.7x with 30% longer ones
// let a test fail when the compiler no longer inlines it: one more line can push it over the limit
```

## pebble-112 — Make debug checks free in release builds and bounded in debug builds

### Generic form
Before:
```text
function insert(t, key):
    insert_key(t, key)
    check_whole_tree(t)                  // test build: every test takes minutes
```
After:
```text
function insert(t, key):
    if CHECKS and random_below(100) == 0:
        insert_slowly(t, key)         // the path that is seldom used
    else:
        insert_key(t, key)
    if CHECKS and random_below(1 + len(t)) < 16:
        check_whole_tree(t)              // about 16 steps for each insert, whatever the size
// counted, 20,000 inserts in a build with checks: 18 instead of 10,000.5 entries checked for each
// insert
// CHECKS is a constant of the build, so a release contains none of it. Print the random seed
```

## pebble-120 — Split a coarse lock by role and lock per entry for slow operations

### Generic form
Before:
```text
function get(c, key):
    lock(c.mutex)
    e = c.table[key]
    if e == none:
        e = {value: read_disk(key)}      // everybody waits for this read
        c.table[key] = e
    unlock(c.mutex)
    return e.value
```
After:
```text
function get(c, key):
    lock(c.mutex)                        // short: only for the table
    e = c.table[key]
    first = e == none
    if first:
        e = {mutex: new_mutex(), ready: new_condition(), state: LOADING, value: none}
        c.table[key] = e
    unlock(c.mutex)
    if first:
        v = read_disk(key)
        lock(e.mutex)                    // one lock for each entry
        e.value = v
        e.state = DONE
        unlock(e.mutex)
        broadcast(e.ready)
        return v
    lock(e.mutex)
    while e.state == LOADING:
        wait(e.ready, e.mutex)
    v = e.value
    unlock(e.mutex)
    return v
// simulated, 1,500 random schedules, each block is read once; a hit during the misses of others
// takes 18 instead of 130 steps
// if the read fails, set another state, take the entry out of the table and wake the waiters
```

## pebble-121 — Size in-flight limits deliberately: bound what can explode, unbound what only stalls

### Generic form
Before:
```text
function load_all(files, pool):
    for f in files:
        pool.start(load, f)              // 10,000 files: 10,000 blocks in memory
```
After:
```text
function load_all(files, pool, room):    // room.free: bytes, or the size of the budget at the start
    for f in files:
        n = min(f.size, room.size)       // one that is larger than everything runs alone
        room.take(n)                     // waits until there is enough
        pool.start(load_and_give_back, f, room, n)
function load_and_give_back(f, room, n):
    load(f)                              // give back after an error, too
    room.give(n)
// simulated for 1,000 files of 1 to 64 MB and a budget of 256 MB: at most 256 MB instead of 35 GB at the same time
// a small limit in front of a queue that only bridges short delays does harm: let memory be the limit there
```

## pebble-126 — Lock-free ring queue with packed head/tail in one atomic word

### Generic form
Before:
```text
function push_head(q, x):                    // one owner pushes and pops here, others pop_tail
    lock(q.mutex)
    append(q.items, x)
    unlock(q.mutex)
function pop_tail(q):
    lock(q.mutex)
    x = none
    if len(q.items) > 0:
        x = pop_front(q.items)
    unlock(q.mutex)
    return x
```
After:
```text
function push_head(q, x):                    // q.ends: head * 2^32 + tail, both modulo 2^32
    e = load(q.ends)                         // N slots, a power of two; none = free
    head = floor(e / TWO32)
    tail = e % TWO32
    if (tail + N) % TWO32 == head:
        return false                         // full
    if load_acquire(q.slots[head % N]) != none:
        return false                         // a consumer is still emptying this slot
    q.slots[head % N] = x
    atomic_add(q.ends, TWO32)                // publishes the slot; 64-bit, so head may wrap
    return true
function pop_tail(q):                        // any thread
    loop:
        e = load_acquire(q.ends)
        head = floor(e / TWO32)
        tail = e % TWO32
        if head == tail:
            return none
        if compare_exchange(q.ends, e, (head * TWO32) + ((tail + 1) % TWO32)):
            x = q.slots[tail % N]            // ours alone now
            store_release(q.slots[tail % N], none)
            return x
// one producer: 1.9x with 1 consumer, 1.2-3.7x with 3
// differs: push can fail, so the caller needs a place for the overflow
```

## pebble-133 — Rank across queues by raw urgency; apply reclamation weighting only within a queue

### Generic form
Before:
```text
function pick(levels):
    best = none
    top = 1                              // below 1 a level is not too full
    for l in levels:
        s = 0
        for f in l.files:
            s += f.size + f.dead_below   // bytes that its deletions would free further down
        if s / l.target > top:
            top = s / l.target
            best = l
    return best                          // one large deletion, and level 0 has to wait
```
After:
```text
function pick(levels):
    best = none
    top = 1
    for l in levels:
        s = 0
        for f in l.files:
            s += f.size                  // how urgent: only what is really there
        if s / l.target > top:
            top = s / l.target
            best = l
    return best
function pick_file(l):                   // within the level: here the deletions count
    best = none
    for f in l.files:
        if best == none or f.size + f.dead_below > best.size + best.dead_below:
            best = f
    return best
// simulated with a large deletion deep down: at most 5 files in level 0 instead of 47
// space comes back later: add an urgent rule of its own for when the disk is nearly full
```

## pebble-136 — Reclaim deleted ranges with metadata edits instead of rewrites

### Generic form
Before:
```text
function delete_range(files, lo, hi):        // removes keys in lo..hi; files are not empty
    out = []
    for f in files:
        kept = []
        for e in f.entries:                  // reads and writes all data to drop it
            if e < lo or e >= hi:
                append(kept, e)
        if len(kept) > 0:
            append(out, {entries: kept, first: kept[0], last: kept[len(kept) - 1]})
    return out
```
After:
```text
function delete_range(files, lo, hi):
    out = []
    for f in files:
        if f.first >= hi or f.last < lo:
            append(out, f)                   // untouched
        else if f.first < lo or f.last >= hi:
            kept = []                        // only files on the edges are rewritten
            for e in f.entries:
                if e < lo or e >= hi:
                    append(kept, e)
            if len(kept) > 0:
                append(out, {entries: kept, first: kept[0], last: kept[len(kept) - 1]})
    return out                               // files inside the range: one line in the manifest
// 1,250x when only whole files are affected; each edge costs the rewrite of one file
// files must hold nothing but the deleted data, and no open snapshot may need them
```

## pebble-139 — Split flushed output at key boundaries so later merges can run in parallel

### Generic form
Before:
```text
function flush(entries):                 // sorted by key
    return [make_file(entries)]          // one wide file: it overlaps all that lies below
```
After:
```text
function flush(entries, bounds):         // bounds: sorted keys that split the data into even parts
    files = []
    from = 0
    for b in bounds:
        to = from
        while to < len(entries) and entries[to].key < b:
            to += 1
        if to - from >= MIN_ENTRIES:     // else it goes along with the next part
            append(files, make_file(view(entries, from, to)))
            from = to
    if from < len(entries):
        append(files, make_file(view(entries, from, len(entries))))
    return files
// counted, 8 parts: 8 merges into the next level can run at the same time instead of 1
// take the bounds from the files below; small flushes must not become a crowd of tiny files
```

## pebble-140 — Widen a merge to an extra level only when predicted write amplification says so

### Generic form
Before:
```text
function inputs(levels, i, a):           // a: files chosen from level i
    return [a, overlap(levels[i + 1], a)]
```
After:
```text
function inputs(levels, i, a):
    b = overlap(levels[i + 1], a)
    if i + 2 >= len(levels) or len(b) == 0:
        return [a, b]
    c = overlap(levels[i + 2], concat(a, b))
    two = (bytes(a) + bytes(b)) / bytes(a)       // read per byte that moves down
    three = (bytes(a) + bytes(b) + bytes(c)) / (bytes(a) + bytes(b))
    if three < two and bytes(a) + bytes(b) + bytes(c) <= MAX_BYTES:
        return [a, b, c]                 // in one go: b is not rewritten first
    return [a, b]
// counted, middle level as large as the one below: 1.5x fewer bytes than two merges in a row
// rare when the levels grow by a steady factor; allow only one or two such large jobs at a time
```

## pebble-142 — Trigger merges from write-time density statistics of dead entries

### Generic form
Before:
```text
function pick(files):
    best = none
    for f in files:
        if best == none or f.size > best.size:
            best = f                     // nobody knows where scans step over long dead stretches
    return best
```
After:
```text
function end_of_block(f, block):         // while the file is written; f.blocks, f.dense start at 0
    f.blocks += 1
    if block.dead >= block.count * 0.5:
        f.dense += 1                     // a scan reads this block for next to nothing
function pick(files):
    best = none
    for f in files:
        r = f.dense / f.blocks
        if r >= 0.1 and f.overlap_below < MAX_OVERLAP:
            if best == none or r > best.dense / best.blocks:
                best = f
    return best                          // none: nothing is worth a merge
// simulated: the merge that it picks removes 2.9x more blocks that scans read in vain
// it does not see deletions in newer files that hide entries of this one
```

## pebble-144 — Pace bulk deletions smoothly in proportion to pressure

### Generic form
Before:
```text
function delete_files(files):            // after a large merge: 10 GB at once
    for f in files:
        delete_file(f.path)
```
After:
```text
function delete_files(d, files):         // d.queue starts empty, d.waiting and d.credit at 0
    for f in files:
        append(d.queue, f)
        d.waiting += f.size
function each_tick(d, dt, free):         // dt: seconds since the last call
    if len(d.queue) == 0:
        d.credit = 0                     // no saving up while there is nothing to do
        return
    rate = max(d.usual_rate, d.waiting / CATCH_UP)       // a long queue goes faster
    if free < LOW_SPACE:
        rate += (LOW_SPACE - free) / CATCH_UP    // smoothly, not all of a sudden
    d.credit += rate * dt
    while len(d.queue) > 0 and d.credit > 0:
        f = pop_front(d.queue)
        delete_file(f.path)
        d.credit -= f.size               // may go below 0: a large file is paid off afterwards
        d.waiting -= f.size
// simulated, 10 GB in files of 64 MB: at most 64 MB per tick instead of 10 GB
// no use on storage where deletes are free, such as an object store
```

## pebble-145 — Keep reclamation candidates in priority heaps with low- and high-priority thresholds

### Generic form
Before:
```text
function next_candidate(files):
    best = null
    for f in files:                          // all files for each pick
        if best == null or f.garbage > best.garbage: best = f
    return best
```
After:
```text
// heap: largest garbage on top; each file knows its place in it
function garbage_changed(f, bytes):
    f.garbage += bytes
    heap.move(f)                             // O(log n), on every change
function next_candidate():
    if len(heap) == 0 or heap.peek().garbage < LOW: return null
    return heap.peek()
// 1,000 picks, each followed by one change: 5-6x with 20 files, 120-170x with 5,000
// many changes between two picks favour the scan again
```

## pebble-146 — Use idle time for single-file cleanup rewrites

### Generic form
Before:
```text
function drop_old_markers(t):
    return                               // they go when a neighbour is merged, which may never be
```
After:
```text
function when_idle(t):                   // no flush and no merge is waiting
    for f in t.bottom:                   // nothing lies below, so a marker has nothing to hide
        if f.markers > 0 and f.newest_marker < t.oldest_snapshot:
            rewrite_without_markers(t, f)
            return true                  // one file, then look for more urgent work again
    return false
// counted, 20 files, 10 with markers: 7 are cleaned in 7 separate steps, the 3 that a snapshot
// still needs are left alone
```

## pebble-147 — Bound the delay before deletes free space with a time-based flush

### Generic form
Before:
```text
function delete_range(m, from, to):
    append(m.entries, {from: from, to: to})      // no space comes back before the next flush
```
After:
```text
function delete_range(m, from, to, now): // m.flush_by starts at INFINITY
    append(m.entries, {from: from, to: to})
    m.flush_by = min(m.flush_by, now + MAX_DELAY)        // the first one sets the time
function on_timer(m, now):               // the timer is set to m.flush_by
    if now >= m.flush_by:
        flush(m)
function flush(m):                       // also when the buffer is full
    write_table(m.entries)
    clear(m.entries)
    m.flush_by = INFINITY
// no gain in speed: with few writes the space comes back after MAX_DELAY and not hours later
// makes small files: MAX_DELAY should be long enough to collect several deletions
```

## pebble-148 — Migrate legacy data through normal background rewrites, without cascades

### Generic form
Before:
```text
function compact(inputs, now):
    for f in inputs:
        if f.format < NEWEST:
            rewrite_values(inputs)       // one old file: the values of all are written again
            break
    return merge_keys(inputs)
NEWEST = 7
```
After:
```text
function compact(inputs, now):
    out = merge_keys(inputs)             // keys always get the newest format; values stay where they are
    for f in inputs:
        if f.garbage > 0.3 * f.size:     // the usual rule, for the file itself
            rewrite_values([f])
    return out
function on_idle(db):                    // cold files that nothing else touches
    f = find_old(db.files, NEWEST)
    if f != none:
        db.schedule_rewrite(f)           // one at a time; count what is left
NEWEST = 7
// counted for 10 inputs of 100 MB, one of them old: 0 instead of 1,000 MB of values written again
// make sure that nothing is left before the program forgets the old format
```

## pebble-153 — Reference data by logical ID so files can be rewritten without touching referrers

### Generic form
Before:
```text
function read_value(files, ref):         // ref: {file, at, size}
    return read_file_at(get(files, ref.file), ref.at, ref.size)
function compact_values(files, tables, old, live):
    moved = write_new_file(files, live)
    for t in tables:                     // every file that points into the old one
        rewrite_refs(t, old, moved)
```
After:
```text
function read_value(files, ref):         // ref: {file, index}: the number of the value
    f = get(files, ref.file)
    p = f.places[ref.index]              // in the file's own table; none: it was dropped
    return read_file_at(f.data, p.at, p.size)
function compact_values(files, old, live):   // live: indexes that are still in use
    f = get(files, old)
    places = filled(len(f.places), none)
    data = []
    for i in live:
        p = f.places[i]
        places[i] = {at: len(data), size: p.size}
        append_bytes(data, read_file_at(f.data, p.at, p.size))
    put(files, old, {places: places, data: data})    // same name for all who point to it
// the files that point here are no longer rewritten; each read costs one more lookup in memory
// not worth it if values are read often and compacted rarely
```

## pebble-155 — Let the log writer's queue absorb device hiccups, bounded only by a natural limit

### Generic form
Before:
```text
function write(log, record):
    while length(log.queue) >= 4:        // blocks waiting for the disk
        log.wait()                       // all writers stand still for a short delay
    append(log.queue, record)
    log.wake_writer()
```
After:
```text
function write(log, record):             // log.waiting: bytes in the queue
    while log.waiting + length(record) > log.limit and length(log.queue) > 0:
        log.wait()                       // limit: the size of the table in memory that is full by then anyway
    append(log.queue, record)            // memory for a block is taken only when it is needed
    log.waiting += length(record)
    log.wake_writer()
function on_written(log):
    log.waiting -= length(log.queue.shift())
    log.wake_writers_that_wait()
// simulated for a pause of 50 ms and a write every ms: the writers stand still for 0 instead of 46 ms
// a disk that is always too slow shows only when the queue is full: watch its length
```

## pebble-156 — Fail writes over to a secondary device when the primary stalls

### Generic form
Before:
```text
function write_log(log, record):
    log.disk.write_and_sync(record)      // 2 seconds when this disk has a bad moment
```
After:
```text
function write_log(log, record):
    log.current.start_write(record)
function on_timer(log, now):             // every 10 ms
    o = log.current.oldest_open_write()
    if o != none and now - o > 100 and log.current == log.primary:
        log.open_writes = log.primary.all_open_writes()
        log.current = log.second         // a new file with the next number
        for r in log.open_writes:        // nobody knows whether they have arrived: write them again
            log.second.start_write(r)
        log.back_at = now + 10000
    if log.current == log.second and now > log.back_at and log.primary.answers_quickly():
        log.current = log.primary        // not at once, or it swings to and fro
// simulated for a pause of 2 seconds: a write waits at most 0.11 instead of 2 seconds
// recovery reads both places in the order of the file numbers and skips what it finds twice
```

## pebble-158 — Copy compressed blocks verbatim instead of decoding and re-encoding

### Generic form
Before:
```text
for b in blocks_in_range(src):
    rows = decompress(b)
    out.append(compress(rows))
```
After:
```text
for b in blocks_in_range(src):
    out.append_bytes(b.raw)                  // checksum and format stay valid
    out_index.add(b.first_key, position)
// 6-68x for run-length coded blocks; a stronger codec gives more
// same format, codec and dictionary needed; a block at the edge of the range brings extra rows
// along: record the bounds, or decode just the first and last block
```

## pebble-159 — Treat each remote request as expensive: open once, coalesce reads, never serialize them

### Generic form
Before:
```text
function open_table(store, name):
    footer = store.read(name, store.size(name) - 48, 48)
    index = store.read(name, footer.index_at, footer.index_size)
    facts = store.read(name, footer.facts_at, footer.facts_size)
    return {index: index, facts: facts}
```
After:
```text
function open_table(store, name):
    size = store.size(name)              // once; kept with the open table
    at = max(size - 32768, 0)            // the tail usually holds all three
    tail = store.read(name, at, size - at)
    footer = footer_of(tail)
    index = piece(store, name, tail, at, footer.index_at, footer.index_size)
    facts = piece(store, name, tail, at, footer.facts_at, footer.facts_size)
    return {index: index, facts: facts}
function piece(store, name, tail, at, from, n):
    if from >= at:
        return tail.part(from - at, n)
    return store.read(name, from, n)     // larger than expected
// counted: 1 read instead of 3; choose the size of the tail from real files
```

## pebble-162 — Count buffered, not-yet-written data when deciding where to cut output files

### Generic form
Before:
```text
function should_cut(w):
    return w.written >= TARGET           // index, filter and the open block come on top
```
After:
```text
function should_cut(w):                  // everything that this file will still get
    return w.written + len(w.block) + w.index_bytes + w.filter_bytes >= TARGET
// simulated: largest file 60% above TARGET -> 2%
```

## pebble-163 — Keep hot and cold copies side by side, and summarize data by age with compact sketches

### Generic form
Before:
```text
function move_to_cold(v, hot, cold):
    v.cold = cold.write(hot.read(v.hot))
    hot.delete(v.hot)
    v.hot = none                         // from now on every read is slow
function bytes_older_than(files, age):
    sum = 0
    for f in files:
        for v in f.read_all():           // reads all data to decide whether moving pays
            if v.age >= age:
                sum += v.size
    return sum
```
After:
```text
function move_to_cold(v, hot, cold):
    v.cold = cold.write(hot.read(v.hot))         // both places are known; reads use v.hot while it is there
function on_space_needed(v, hot):
    if v.cold != none and v.hot != none:
        hot.delete(v.hot)
        v.hot = none
function finish_file(f, values):         // while the file is written, ages less than 2^32: bytes for each doubling of the age
    f.bins = zeros(33)
    for v in values:
        f.bins[bit_length(v.age)] += v.size
function bytes_older_than(files, age):   // exact if age is a power of two, else a little too much
    sum = 0
    for f in files:
        for b in bit_length(age)..33:
            sum += f.bins[b]
    return sum
// counted: 33 numbers for each file instead of all its values
// both copies take space until the first one goes: decide when that is
```

## pebble-164 — Make "lookup by prefix" a first-class mode pushed through every layer

### Generic form
Before:
```text
function find_prefix(files, p):          // all versions of one key, for example
    out = []
    for f in files:
        if f.last >= p:                  // the prefix may lie in here
            t = open_table(f)
            i = seek(t, p)
            while i < len(t) and starts_with(t[i], p):
                append(out, t[i])
                i += 1
    return out
```
After:
```text
function find_prefix(files, p):          // "only this prefix" is known in every layer
    out = []
    for f in files:
        if f.last < p or (f.first > p and not starts_with(f.first, p)):
            continue                     // all keys lie before it or after it
        if not maybe_in(f.prefix_filter, p):
            continue                     // not even opened
        t = open_table(f)
        i = seek(t, p)
        while i < len(t) and starts_with(t[i], p):
            append(out, t[i])
            i += 1
    return out
// counted, 40 files with 1% false positives: 24x fewer files opened
// the filter has to be built from the same prefix rule; a plain range scan cannot use it
```

## pebble-165 — Positioning calls return the current entry; drop chatty getters

### Generic form
Before:
```text
function visit_all(it, visit):               // each call goes through every layer of iterators
    while it.valid():
        visit(it.key(), it.value())
        it.next()
```
After:
```text
function visit_all(it, visit):
    e = it.next()                            // position and result in one call
    while e != none:
        visit(e.key, e.value)
        e = it.next()
// 2.7-2.8x through 3 layers with virtual calls
// say how long the returned key stays valid: often only until the next call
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

## pebble-167 — Offer "skip to the next distinct prefix" as a native step at every layer

### Generic form
Before:
```text
function distinct_keys(entries):             // sorted; several versions per key
    out = []
    i = 0
    while i < len(entries):
        out.append(entries[i].key)
        i = first_greater(entries, entries[i].key)       // from the top of the index each time
    return out
```
After:
```text
function distinct_keys(entries):
    out = []
    i = 0
    while i < len(entries):
        k = entries[i].key
        out.append(k)
        step = 1
        while i + step < len(entries) and entries[i + step].key == k:
            i += step                        // doubling steps from the current place
            step *= 2
        end = min(i + step, len(entries))
        i = first_greater_in(entries, i + 1, end, k)     // binary search in i + 1..end; end if none
    return out
// 200,000 entries: 25-30x with 2 versions per key, 8-9x with 300
// single steps are best for 2 versions (38x), and 0.9-1.0x for 300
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

## pebble-170 — Merge in regions where range coverage is constant, and park fully covered inputs

### Generic form
Before:
```text
function merge(inputs, dels):            // inputs[0] is the newest; dels: {level, from, to} hides
    out = []                             // from <= key < to in the inputs behind its level
    for key, level, value in merged(inputs):
        hidden = false
        for d in dels:                   // tested for each entry
            if d.level < level and d.from <= key and key < d.to:
                hidden = true
        if not hidden:
            append(out, [key, level, value])
    return out
```
After:
```text
function merge(inputs, dels):
    cuts = all_bounds(dels)              // sorted, each once, with -infinity and +infinity
    out = []
    for r in 0..len(cuts) - 1:           // between two bounds the same deletions are valid
        from = cuts[r]
        to = cuts[r + 1]
        seen = len(inputs)               // inputs from this number on are hidden here
        for d in dels:
            if d.from <= from and to <= d.to:
                seen = min(seen, d.level + 1)
        parts = []
        for i in 0..seen:                // the hidden ones are not read at all
            append(parts, seek_range(inputs[i], from, to))
        for key, level, value in merged(parts):
            append(out, [key, level, value])
    return out
// counted, 500 random merges with up to 4 range deletions: 5,559 instead of 6,392 entries read, and
// no test per entry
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

## pebble-172 — Randomly disable fast paths in test builds

### Generic form
Before:
```text
function seek(it, key):
    if key >= it.key and it.steps_to(key) < 4:   // nearly always true in tests: the other way goes untested
        return it.step_forward(key)
    return it.search(key)
```
After:
```text
function seek(it, key):                  // TESTING: a constant, so that a real build has no trace of it
    near = key >= it.key and it.steps_to(key) < 4
    if near and not (TESTING and random() < 0.5):        // random: from a seed that the test prints
        return it.step_forward(key)
    return it.search(key)
// simulated with an error in the search for 1 key in 10 and 1 of 1,000 calls that needs the search: found after 8 instead of 10,400 calls on average
```
