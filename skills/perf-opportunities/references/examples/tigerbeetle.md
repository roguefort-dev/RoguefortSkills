# Before/after examples for tigerbeetle cards (62 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## tigerbeetle-NNN /{p=1;print;next} /^## /{p=0} p' tigerbeetle.md

## tigerbeetle-001 — Use one hash probe per check-and-insert, and pick the map shape for how it is iterated

### Generic form
Before:
```text
function f(keys):
    count = hash_map()
    for k in keys:
        if k not in count: count[k] = 0    // probe, then probe again to insert
        count[k] += 1                      // third probe
    return count
```
After:
```text
function f(keys):
    count = map_with_capacity(length(keys))    // never rehashes below
    for k in keys:
        slot = get_or_put(count, k, 0)     // one probe: finds k, or inserts it with 0
        slot.value += 1
    return {k: s.value for (k, s) in count.items()}
// the slot reference is valid only until the next insert that could grow the table
// 3x at 1000 keys, 1.15x at 1M, where cache misses dominate
```

## tigerbeetle-002 — Hash fixed-width keys with an inlined multiply-mix, and map to N buckets with fastrange

### Generic form
Before:
```text
function bucket(key, n):             // 64-bit integer key, any n
    h = 0xcbf29ce484222325
    for byte in key_bytes(key):
        h = ((h xor byte) * 0x100000001b3) & ALL
    return h mod n                         // 64-bit division
```
After:
```text
function bucket(key, n):
    x = key xor (key >> 32)
    x = (x * 0x9E3779B97F4A7C15) & ALL     // & ALL: keep the low 64 bits
    x = x xor (x >> 32)
    x = (x * 0xD6E8FEB86659FD93) & ALL
    x = x xor (x >> 32)
    return (x * n) >> 64                   // high half of a 64 x 64 -> 128-bit product
// works for any n, power of two or not; uses the HIGH bits, so they must be well mixed
// not safe against keys chosen by an attacker; 3-3.7x, about half of it from dropping mod
```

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

## tigerbeetle-004 — Exploit existing order: track sortedness, sort small suffixes into runs, and merge

### Generic form
Before:
```text
function f(batches):                 // append batches, then deliver in order
    all = []
    for b in batches: all += b
    sort(all)
    return all
```
After:
```text
function f(batches):
    runs = []
    for b in batches:                      // at append time
        if not is_sorted(b): sort(b)         // one-pass check, sort only if needed
        if not b: continue
        if runs and runs[-1][-1] <= b[0]: runs[-1] += b    // continues the last run
        else: runs.append(b)
    while length(runs) > 1:                // at flush: merge runs pairwise
        runs = [merge(runs[i], runs[i+1] if i+1 < length(runs) else []) for i in range(0, length(runs), 2)]
    return runs[0] if runs else []
// moves the sorting out of the flush; 1.1-2.5x over a plain quicksort of the whole
// a fast library sort of the whole buffer was mostly quicker (runs 0.2-0.8x; 1.2x with 16 long sorted batches)
```

## tigerbeetle-005 — Sort fixed-width integer keys with an LSD radix sort that skips trivial passes

### Generic form
Before:
```text
sort(items, compare_by_key)                # n log n indirect calls
```
After:
```text
count[4][256] = 0
for it in items:
    for b in 0..4: count[b][byte b of it.key] += 1
turn each count[b] into starting offsets
for b in 0..4:                             # 4 stable scatter passes
    for it in src: dst[offset[b][byte b of it.key]++] = it
    swap(src, dst)
```

## tigerbeetle-007 — Use the lightest primitive the inputs allow (2-way, or synchronous, merge)

### Generic form
Before:
```text
function merge(a, b):                // the general k-way merge: a heap of stream heads
    return merge_streams([a, b])
```
After:
```text
function merge(a, b):                // two sorted arrays already in memory
    out = []; i = 0; j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:             // ties come from a first
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    extend(out, a[i..len(a)])
    extend(out, b[j..len(b)])
    return out
// 6-9x for runs of 100, 2.2-3.1x for runs of 100,000
```

## tigerbeetle-009 — Set-associative cache with dense metadata arrays, SIMD tag match and CLOCK counters

### Generic form
Before:
```text
function find(set, key):                     // set.entries: 16 large records
    for i in 0..16:
        if set.entries[i].used and set.entries[i].key == key: return i      // a cache line per way
    return -1
```
After:
```text
function find(set, key):                     // set.tags: 16 bytes side by side, 0 = empty
    tag = (hash(key) & 0x7f) | 0x80
    hits = compare_bytes(set.tags, tag)      // one bit per way, from one vector comparison
    while hits != 0:
        i = trailing_zeros(hits)
        if set.entries[i].key == key: return i
        hits = hits & (hits - 1)
    return -1
// 2.1x when every lookup hits, 8.7-8.9x when none do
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

## tigerbeetle-014 — Resume iterators from a saved cursor, validated by a generation counter

### Generic form
Before:
```text
function next(it):                           // it.n: items returned so far
    k = it.n
    for part in it.parts:                    // finds its place again on every call
        if k < len(part):
            it.n += 1
            return part[k]
        k -= len(part)
    return null
```
After:
```text
function next(it):                           // it.p, it.k: where the last call stopped
    if it.seen != it.owner.version: restart(it)       // the parts have changed: find the place once
    while it.p < len(it.parts):
        if it.k < len(it.parts[it.p]):
            it.k += 1
            return it.parts[it.p][it.k - 1]
        it.p += 1
        it.k = 0
    return null
// 7.5x with 8 containers, 230-310x with 512
```

## tigerbeetle-016 — Count interval overlaps with a two-pointer sweep instead of per-item binary search

### Generic form
Before:
```text
function f(As, Ae, Bs, Be):          // sorted half-open intervals, disjoint within A and within B
    count = array(length(As))
    for i in 0..length(As):
        first = upper_bound(Be, As[i])     // B intervals that end before A[i] starts
        last = lower_bound(Bs, Ae[i])      // B intervals that start before A[i] ends
        count[i] = last - first
    return count
```
After:
```text
function f(As, Ae, Bs, Be):
    count = array(length(As));  first = last = 0
    for i in 0..length(As):
        while last < length(Bs) and Bs[last] < Ae[i]: last += 1
        while first < length(Be) and Be[first] <= As[i]: first += 1
        count[i] = last - first            // both pointers only move forward
    return count
// 4-10x with A and B of like size or A longer; with B 100x longer than A
// the sweep walks all of B and lost (0.54x): binary-search there
```

## tigerbeetle-017 — Weighted random choice in one pass with O(1) memory (weighted reservoir sampling)

### Generic form
Before:
```text
function f(items):                   // one draw, probability proportional to weight
    end = [];  pick = [];  total = 0
    for x in items:
        if x.eligible: total += x.weight;  end.append(total);  pick.append(x)
    if total == 0: return none
    return pick[upper_bound(end, random_below(total))]
```
After:
```text
function f(items):
    total = 0;  chosen = none
    for x in items:
        if not x.eligible: continue
        total += x.weight                  // weights are positive integers
        if random_below(total) < x.weight: chosen = x
    return chosen                          // none if nothing was eligible
// no array, one pass, item count unknown in advance; 1.7-5x with a cheap generator
// one random number per item: with a costly generator, sum first and walk once more
// for many draws from fixed weights keep the cumulative array or an alias table
```

## tigerbeetle-018 — Track out-of-order completions as a watermark plus coalesced disjoint ranges

### Generic form
Before:
```text
complete(i):                        # each i once, any order
  done[i] = true
prefix():
  n = 0
  while n < count and done[n]: n += 1
  return n
```
After:
```text
mark = 0;  ranges = []              # sorted, disjoint [from, to)
complete(i):                        # each i once
  if i == mark:
    mark += 1
    if ranges not empty and ranges[0].from == mark:
      mark = ranges[0].to;  remove ranges[0]
    return
  k = number of ranges with from < i
  left  = k > 0 and ranges[k - 1].to == i
  right = k < length(ranges) and ranges[k].from == i + 1
  if left and right: ranges[k - 1].to = ranges[k].to;  remove ranges[k]
  elif left:  ranges[k - 1].to = i + 1
  elif right: ranges[k].from = i
  else: insert [i, i + 1) at k      # slow if order is fully random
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

## tigerbeetle-021 — Single-flight: never do the same in-flight work twice

### Generic form
Before:
```text
function load_all(requests, on_done):
    for r in requests:
        on_done(r.id, fetch(r.key))          // the same key is fetched again and again
```
After:
```text
function load_all(requests, on_done):
    waiting = {}                             // key -> ids that wait for this fetch
    for r in requests:
        if has(waiting, r.key):
            append(waiting[r.key], r.id)
        else:
            waiting[r.key] = [r.id]
    for k in keys(waiting):
        value = fetch(k)
        for id in waiting[k]:
            on_done(id, value)
// 1.7-2x for a 45 ns fetch and 16 keys in 256 requests; more the slower the fetch is
// 0.5x when the keys are distinct and the fetch is that cheap
// differs: completions arrive grouped by key; report an error to every waiter
```

## tigerbeetle-022 — Ask the weakest question that answers the need

### Generic form
Before:
```text
last = NONE
for i in 0..n:
  s = next[s][input[i]]
  if accepting[s]: last = i + 1
return last != NONE            // caller wanted yes or no
```
After:
```text
for i in 0..n:
  s = next[s][input[i]]
  if accepting[s]: return true
return false
```

## tigerbeetle-023 — Collapse duplicate writes and cancel opposing ones before they are persisted

### Generic form
Before:
```text
function flush(writes, store):               // (key, value) in arrival order
    for (k, v) in writes: store.persist(k, v)              // record, checksum, index insert
    writes.clear()
```
After:
```text
function put(buffer, k, v): buffer[k] = v    // hash map: the last value wins
function flush(buffer, store):
    for (k, v) in buffer: store.persist(k, v)
    buffer.clear()
// 1,024 writes, about 100 ns per persist: 7x with 16 distinct keys, 1.4x with about 440
// loses (0.7x) when all keys differ, and when persisting costs no more than the map insert
// records leave in map order: only where the order between keys does not matter
```

## tigerbeetle-024 — Do not maintain derived data nobody reads

### Generic form
Before:
```text
function update(row, new_value):
    index.remove((row.value, row.id))
    index.insert((new_value, row.id))
    row.value = new_value
```
After:
```text
// no query ever asks for value == 0, the default
function update(row, new_value):
    if row.value != 0: index.remove((row.value, row.id))
    if new_value != 0: index.insert((new_value, row.id))
    row.value = new_value
// 92-181x when all values are the default, 15-18x at 90%
// 0.85-1.0x when none is; a query for the default value now needs a full scan
```

## tigerbeetle-025 — Short-circuit trivial, degenerate and already-optimal cases

### Generic form
Before:
```text
function pick_victim(tables, next_level):    // the table that overlaps the fewest others
    best = none
    best_overlap = INFINITE
    for t in tables:
        n = overlap(t, next_level)
        if n < best_overlap:
            best = t
            best_overlap = n
    return best
```
After:
```text
function pick_victim(tables, next_level):
    best = none
    best_overlap = INFINITE
    for t in tables:
        n = overlap(t, next_level)
        if n < best_overlap:
            best = t
            best_overlap = n
            if n == 0:
                break                        // nothing can beat zero
    return best
// 89x when the 6th of 512 tables has no overlap, 1.0x when none has
```

## tigerbeetle-027 — Drop lookups and dedup that the caller or upstream already guarantees

### Generic form
Before:
```text
old = table.get(id)
new = apply(old, change)
table.update(id, new)

function update(id, new):
    old = this.get(id)                       // second lookup, for the index entry to remove
    index.replace(old.key, new.key, id)
    this.put(id, new)
```
After:
```text
old = table.get(id)
new = apply(old, change)
table.update(id, old, new)

function update(id, old, new):
    debug_assert(this.get(id) == old)
    index.replace(old.key, new.key, id)
    this.put(id, new)
// 1.3-1.4x
// old must still be the stored value: nothing may write the row between get and update
```

## tigerbeetle-028 — Hash a key once and carry the fingerprint through every stage

### Generic form
Before:
```text
function lookup(levels, table, key):
    for f in levels:
        if f.may_contain(hash(key)): touch(f)
    return table[hash(key) & 4095]
```
After:
```text
function lookup(levels, table, key):
    h = hash(key)
    for f in levels:
        if f.may_contain(h): touch(f)
    return table[h & 4095]
// byte-wise hash and 6 filters: 2.5x with 8-byte keys, 5.3x with 64-byte keys
// all consumers must accept the same hash; let each use different bits of it
```

## tigerbeetle-031 — Keep the common path O(1); compute rarely needed facts on demand

### Generic form
Before:
```text
function on_event(c, i): c.recency.move_to_back(i)         // doubly linked list
function oldest(c): return c.recency.front()
```
After:
```text
function on_event(c, i):                     // stamps start at 0, the clock at 1
    c.stamp[i] = c.clock
    c.clock += 1
function oldest(c):
    best = 0
    for i in 0..len(c.stamp):
        if c.stamp[i] < c.stamp[best]: best = i
    return best
// 1,024 items: 4.6-4.8x with 4,096 events per search for the oldest
// loses (0.3x) with 64 events per search, because each search reads every stamp
```

## tigerbeetle-035 — Process whole blocks in tight loops, and emit only full blocks

### Generic form
Before:
```text
while true:
    check both inputs are ready          // calls per value
    x = a.peek();  y = b.peek()
    if both ended: stop
    emit the smaller;  advance its iterator
```
After:
```text
x = empty;  y = empty                    // resident slices
loop:
    if x is empty: load the next block of a into x
    if y is empty: load the next block of b into y
    if either input has ended: copy all that is left of the other in bulk;  stop
    i = 0;  j = 0
    while i < length(x) and j < length(y):      // no calls, no I/O checks
        if x[i] <= y[j]: emit x[i];  i += 1
        else:            emit y[j];  j += 1
    x = x[i..];  y = y[j..]
```

## tigerbeetle-036 — Apply bulk changes as one structural edit, and coalesce adjacent ranges

### Generic form
Before:
```text
function insert_many(a, at, xs, starts, node):    // starts: first index of each node
    for (i, x) in indexed(xs):
        for j in len(a) down to at + i + 1: a[j] = a[j - 1]       // moves the tail for each element
        a[at + i] = x
        for n in node + 1..len(starts): starts[n] += 1
```
After:
```text
function insert_many(a, at, xs, starts, node):    // room for len(xs), at most half a node
    k = len(xs)
    for j in len(a) - 1 down to at: a[j + k] = a[j]               // one move of the tail
    for (i, x) in indexed(xs): a[at + i] = x
    for n in node + 1..len(starts): starts[n] += k                // one update of the index
// into the middle of 1,024: 32x for 64 elements, 2.5x for 4
```

## tigerbeetle-038 — Make the wire and disk format identical to the in-memory layout

### Generic form
Before:
```text
view = new Table
for i in 0..count:
    view.block[i] = allocate(size[i])
    copy bytes from file into view.block[i]
```
After:
```text
// payload stored aligned, in native byte order, checked in header
view = new Table
offset = payload_start
for i in 0..count:
    view.block[i] = address of file_bytes[offset]   // no copy
    offset += size[i]
// read-only; valid only while file_bytes stays mapped
```

## tigerbeetle-041 — Store each fact once: derive counts, project keys, reference by index

### Generic form
Before:
```text
function element(k):                         // the k-th element over all nodes
    for i in 0..nodes:
        if k < count[i]: return node[i][k]
        k -= count[i]
```
After:
```text
// first[i]: number of elements before node i; first[nodes]: the total. It replaces count[]
function count(i): return first[i + 1] - first[i]
function element(k):                         // the caller checks k < first[nodes]
    i = (first index with first[index] > k) - 1      // binary search
    return node[i][k - first[i]]
// random reads: 2.8x with 64 nodes, 14-15x with 512, 0.8x with 8
// inserting into node i now changes every first[] after it
```

## tigerbeetle-042 — Right-size identifiers and fields, and spend the saved bytes deliberately

### Generic form
Before:
```text
handlers = {}                                // hash map: operation code -> handler
function register(code, handler):
    handlers[code] = handler
function handler_for(code):
    if has(handlers, code):
        return handlers[code]
    return none
```
After:
```text
FIRST = 128                                  // operation codes start here
handlers = array(73, none)                   // 128..=200, one slot per possible code
function register(code, handler):
    handlers[code - FIRST] = handler
function handler_for(code):
    i = code - FIRST
    if i < 0 or i >= len(handlers):
        return none
    return handlers[i]
// 13.5x against a general hash map; needs a small, bounded range of codes
```

## tigerbeetle-043 — Separate hot and cold data, and measure whether the split pays

### Generic form
Before:
```text
struct Item {state: 32 bits, other: 32 bits, payload: 120 bytes}
n = 0
for it in items:
    if it.state == READY: n += 1             // 128 bytes per item pass through the cache
```
After:
```text
state = [32 bits per item]                   // dense, scanned often
payload = [120 bytes per item]               // same index, touched only for the items that match
n = 0
for s in state:
    if s == READY: n += 1
// scan: 1.5-6x for 100 items, 5-17x for 10,000, 37-58x for 1,000,000
// 0.8-0.96x when single items are read whole at random: two places instead of one
```

## tigerbeetle-046 — Run-length compress mostly uniform bitmaps before persisting them

### Generic form
Before:
```text
function store(bitmap): write(bitmap)        // 65,536 words, mostly all 0 or all 1
```
After:
```text
function store(bitmap):                      // 64-bit words
    i = 0
    while i < len(bitmap):
        run = bitmap[i]; a = i
        if run == 0 or run == ALL_ONES:
            while a < len(bitmap) and bitmap[a] == run: a += 1
        b = a                                // then words with mixed bits
        while b < len(bitmap) and bitmap[b] != 0 and bitmap[b] != ALL_ONES: b += 1
        ones = 1 if (run == ALL_ONES) else 0
        write(ones | ((a - i) << 1) | ((b - a) << 32))   // the marker: bit, run length, literals
        write(bitmap[a..b])
        i = b
// 65,536 words: 3 words when all runs are long, 203 with 100 stray bits, 9,318 with 5,000
// encoding takes 1.7-4.4x the time of a plain copy in memory: worth it when the write is the slow part
```

## tigerbeetle-050 — Reserve capacity up front and use assume-capacity, single-probe operations

### Generic form
Before:
```text
counts = hash_map()
for k in keys:
    if not counts.contains(k): counts.insert(k, 0)      // probe, probe
    counts.set(k, counts.get(k) + 1)                    // probe, probe
```
After:
```text
counts = hash_map with room for the most keys that can occur
for k in keys:
    slot = counts.get_or_insert(k, 0)        // one probe, returns a pointer to the value
    slot.value += 1
// both with room reserved: 2.7x for 1,000 new keys, 2.1-2.3x for 50 repeated ones, 1.7-1.8x for 100,000 keys
// the slot pointer is valid only until the next insertion
```

## tigerbeetle-051 — Share buffers by reference count instead of copying them

### Generic form
Before:
```text
function broadcast(msg, peers):
    for p in peers:
        append(p.queue, copy(msg))           // one buffer per destination
```
After:
```text
function broadcast(msg, peers):              // the sender holds one reference itself
    msg.refs += len(peers)
    for p in peers:
        append(p.queue, msg)
function sent(msg):
    msg.refs -= 1
    if msg.refs == 0:
        append(free_buffers, msg)
// 6x for 128 bytes to 5 peers, 14x for 8 KB; msg must not change while anyone refers to it
```

## tigerbeetle-054 — Touch only the bytes that matter: zero, copy and read the minimum

### Generic form
Before:
```text
function fill_block(buf, payload):           // buf: 65,536 bytes, reused
    fill(buf, 0)
    copy(payload, buf[0..len(payload)])
    write(buf[0..round_up(len(payload), 512)])
```
After:
```text
function fill_block(buf, payload):
    n = len(payload)
    end = round_up(n, 512)                   // the sectors that will be written
    copy(payload, buf[0..n])
    fill(buf[n..end], 0)                     // only the padding that leaves the process
    write(buf[0..end])
// 3.5x for 100 bytes, 8x for 5,000, 1.6-1.7x for 60,000
// bytes after `end` stay stale: assert that nothing writes or hashes past it
```

## tigerbeetle-058 — Recycle fixed buffers through free lists: LIFO for warmth, one queue per lifecycle stage

### Generic form
Before:
```text
function take(): return pool.pop_front()     // the buffer that has rested the longest
function give(b): pool.push_back(b)
```
After:
```text
function take(): return pool.pop_back()      // the one used last, probably still in cache
function give(b): pool.push_back(b)
// 4 KB buffers, 4 in use, filled each time: 1.3x with 256 in the pool, 1.4-2x with 2,048
// the same few buffers come back at once, which hides a use after give(): poison them in test builds
```

## tigerbeetle-064 — State the overlap at each call site: memcpy versus memmove

### Generic form
Before:
```text
move(src, dst, n)                            // allows overlap, so it tests for it
```
After:
```text
assert src + n <= dst or dst + n <= src      // states the precondition, checked in test builds
copy_disjoint(src, dst, n)
// 1.0x for 100, 1,000 and 100,000 bytes, 0.9-1.0x for 16: the library routines cost the same
// the value is the stated and checked assumption; shifting inside one buffer still needs move()
```

## tigerbeetle-066 — Store both fence keys and checksums for every child in the index block

### Generic form
Before:
```text
function find(index, key):
    i = first_at_least(index.max_key, key)   // binary search
    if i == len(index.max_key): return null
    return search_block(read_block(i), key)  // also for keys between two blocks
```
After:
```text
function find(index, key):
    i = first_at_least(index.max_key, key)
    if i == len(index.max_key): return null
    if index.min_key[i] > key: return null   // in the gap: no block is read
    return search_block(read_block(i), key)
// 1.4x with 60% of the keys in gaps and all blocks in memory, 0.98x without gaps; a saved disk read is worth far more
// one more key per block in the index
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

## tigerbeetle-073 — Relax power-of-two and alignment rules so caches fit the memory budget

### Generic form
Before:
```text
function make_cache(budget):
    sets = 1
    while sets * 2 * WAYS <= budget: sets *= 2           // may leave almost half of the budget unused
    return {sets: sets, entries: slots(sets * WAYS)}
function set_of(cache, h): return h & (cache.sets - 1)
```
After:
```text
function make_cache(budget):                 // budget >= WAYS
    sets = floor(budget / WAYS)
    return {sets: sets, entries: slots(sets * WAYS)}
function set_of(cache, h):                   // h: 32 well-mixed bits; the product needs 64
    return high_32_bits(h * cache.sets)      // 0..sets without a division
// budget for 2,000 entries: 25% fewer misses than with 1,024; 1.3x when a miss costs 200 hash rounds, 1.07x at 20
// a modulo instead of the product: 0.96-1.0x for cheap misses. The upper bits of h must be good
```

## tigerbeetle-075 — Precompute at write time what reads would recompute, for the readers who opt in

### Generic form
Before:
```text
function balance_at(account, time):
    b = 0
    for e in account.events:                 // the whole history
        if e.time > time: break
        b += e.amount
    return b
```
After:
```text
function record(account, time, amount):      // times never decrease
    b = 0
    if len(account.events) > 0: b = account.events.last().balance
    account.events.append({time: time, amount: amount, balance: b + amount})
function balance_at(account, time):
    i = first_later_than(account.events, time)           // binary search
    if i == 0: return 0
    return account.events[i - 1].balance
// 9-13x with 2,000 events per account, 0.84-0.95x with 20
// one more number per event: only for accounts that need it. A late or corrected event breaks all later ones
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

## tigerbeetle-079 — Make the comparator primitive: native operators, no callbacks, no short-circuit

### Generic form
Before:
```text
function compare(a, b):              // two unsigned keys
    if a[0] < b[0]: return -1
    if a[0] > b[0]: return 1
    if a[1] < b[1]: return -1
    if a[1] > b[1]: return 1
    return 0
function less(a, b): return compare(a, b) < 0
```
After:
```text
function less(a, b):                 // only the relation the caller needs
    return (a[0] < b[0]) | ((a[0] == b[0]) & (a[1] < b[1]))    // no short circuit
// 1.25-1.3x in a branch-free merge; 0.97-1.3x where the merge itself branches on the result
```

## tigerbeetle-080 — Software-prefetch every possible next address in pointer-free searches

### Generic form
Before:
```text
function upper(T, key):              // length(T) is a power of two
    base = 0
    half = length(T) div 2
    while half > 0:
        base = select(T[base + half - 1] <= key, base + half, base)
        half = half div 2
    return base + to_integer(T[base] <= key)
```
After:
```text
function upper(T, key):
    base = 0
    half = length(T) div 2
    while half > 0:
        next = half div 2
        prefetch(address_of(T, base + next))           // probe if this step goes low
        prefetch(address_of(T, base + half + next))    // probe if it goes high
        base = select(T[base + half - 1] <= key, base + half, base)
        half = next
    return base + to_integer(T[base] <= key)
// 1.12-1.18x at 64 MB, where every step can miss
// slower (0.59-0.74x) up to 1 MB: enable by table size
```

## tigerbeetle-082 — Choose a checksum that maps onto hardware instructions, and refuse the slow fallback

### Generic form
Before:
```text
function checksum(data):                     // CRC-32C with a 256-entry table
    c = 0xffffffff
    for b in data:
        c = table[(c ^ b) & 255] ^ (c >>> 8)
    return u32(~c)
```
After:
```text
function checksum(data):                     // same polynomial, computed by the CPU
    c = 0xffffffff
    i = 0
    while i + 8 <= len(data):
        c = crc_step_8_bytes(c, data, i)     // one instruction
        i += 8
    while i < len(data):
        c = crc_step_1_byte(c, data[i])
        i += 1
    return u32(~c)
// 4.5-6x for 16 bytes, 21-23x from 1 KB on
// refuse to start, or warn, on a CPU without the instruction, so that nobody runs the table by accident
```

## tigerbeetle-083 — Checksum headers separately, and checksum the final bytes exactly once

### Generic form
Before:
```text
function scan(log):                          // one checksum covers header and body
    good = []
    for r in log:
        if checksum(join(r.header.fields, r.body)) == r.header.sum: append(good, r.header.id)
    return good
```
After:
```text
function scan(log):
    good = []
    for r in log:
        if checksum(r.header.fields) == r.header.sum: append(good, r.header.id)
    return good                              // the body has body_sum, checked when the body is used
// 1,000 records with 64-byte headers: 1.8-2x with 64-byte bodies, 22-27x with 1 KB, 340-450x with 16 KB
// differs: a damaged body is found later. body_sum must be one of the fields that header.sum covers
```

## tigerbeetle-085 — Compare many small fingerprints with one vector instruction

### Generic form
Before:
```text
function find(set, key):             // 16 slots; key is unsigned 32-bit
    for i in 0..16:
        if set.keys[i] == key: return i
    return none
```
After:
```text
function find(set, key):             // set.tags[i] = top byte of keys[i], 16 bytes together
    hits = equal_mask(set.tags, key >> 24)     // one vector compare, 16-bit mask
    while hits != 0:
        i = count_trailing_zeros(hits)
        if set.keys[i] == key: return i        // a tag match is only a hint
        hits = hits & (hits - 1)
    return none
// 1.9-3x, half the lookups being misses
// comparing the tags in a scalar loop was slower than comparing the keys (0.6-0.8x)
```

## tigerbeetle-091 — Pace background work into fixed per-slot quotas, recomputed every slot

### Generic form
Before:
```text
function on_request(job, i):                 // i: number of the request
    handle_request(i)
    if (i + 1) % PERIOD == 0:
        while job.left > 0:                  // this request waits for the whole job
            job.left -= do_units(job, job.left)
```
After:
```text
function on_request(job, i):
    handle_request(i)
    slots = PERIOD - (i % PERIOD)            // requests until the deadline, this one included
    quota = ceil(job.left / slots)           // new each time: late or added work is spread
    if quota > 0:
        job.left -= do_units(job, quota)     // returns the units done, at most quota
// simulated, up to 2,000 units per 32 requests: worst request does 62 units instead of 1,965
// the same total; the job needs an upper bound per period, or the quota grows without limit
```

## tigerbeetle-093 — Keep enough I/O in flight, through a bounded slot pool with direct handoff

### Generic form
Before:
```text
function finish_io(pool, slot):
    release(pool, slot)                      // a newcomer may take it before a waiter wakes up
    if len(pool.waiting) > 0:
        retry(pop_front(pool.waiting))       // starts from the beginning
```
After:
```text
function start_io(pool, op):                 // pool.idle: the free slots, as many as the depth
    if len(pool.idle) == 0:
        append(pool.waiting, op)             // first in, first out
        return
    submit(pop(pool.idle), op)
function finish_io(pool, slot):
    if len(pool.waiting) > 0:
        submit(slot, pop_front(pool.waiting))            // straight to the oldest waiter
    else:
        append(pool.idle, slot)
// keeps the order and the depth without a gap between two operations; no gain when nothing waits
// beyond the depth where the device is busy, more slots only add delay
```

## tigerbeetle-094 — Reserve capacity per class so background traffic cannot starve the critical path

### Generic form
Before:
```text
function may_start(pool, kind):
    return pool.used < pool.size             // background jobs can take every slot
```
After:
```text
function may_start(pool, kind):              // pool.reserved[k]: slots kept for class k
    if pool.running[kind] < pool.reserved[kind]:
        return pool.used < pool.size         // own share: always there
    free = pool.size - pool.used
    for k in 0..len(pool.reserved):          // leave what the others may still claim
        if k != kind:
            free -= max(0, pool.reserved[k] - pool.running[k])
    return free > 0                          // the sum of reserved is at most the size
// no gain in speed: the reserved class always finds a slot; others wait a little longer
// slots kept for a quiet class stand idle: keep the reserve small
```

## tigerbeetle-096 — Copy-on-write the bytes being written so in-memory state keeps moving

### Generic form
Before:
```text
function flush(table, i):                    // one sector of a table in memory
    table.busy[i] = true
    write_async(table.sectors[i], i)
function update(table, i, at, v):
    while table.busy[i]:
        wait_for_io()                        // the disk reads this memory right now
    table.sectors[i][at] = v
```
After:
```text
function flush(table, i):                    // table.copies: one buffer per write in flight
    if len(table.copies) == 0:
        return false                         // all in flight: try again after a completion
    c = pop(table.copies)
    copy_into(c, table.sectors[i])           // 4 KB, not the whole table
    write_async(c, i)
    return true
function on_written(table, c):
    append(table.copies, c)
function update(table, i, at, v):
    table.sectors[i][at] = v                 // never waits; order of writes to i: see flush
// an update costs 1 ns instead of the rest of the write; the copy of 4 KB takes 26 ns
// writes to the same sector must reach the disk in order: start the next after on_written
```

## tigerbeetle-097 — Drive timeouts from logical ticks and arm only the earliest deadline

### Generic form
Before:
```text
function poll(timers):                       // every turn of the loop
    for t in timers:
        if read_clock() - t.start >= t.limit:            // a clock read per timer
            t.start = read_clock()
            t.fire()
```
After:
```text
function start(t, after):                    // after: number of ticks, at least 1
    t.left = after
    t.after = after
function tick(timers):                       // from one repeating timer, every 10 ms
    for t in timers:
        if t.left > 0:                       // 0: stopped
            t.left -= 1
            if t.left == 0:
                t.left = t.after             // before fire, which may stop or restart it
                t.fire()
// 33-97x per pass over 32 timers (800 ns -> 8-23 ns)
// precise to one tick, and late when the loop is late
```

## tigerbeetle-098 — Fork-join independent async steps on a completion set

### Generic form
Before:
```text
function open(db, done):
    db.failed = false
    read_part(db, 0, done)
function on_part(db, i, ok, done):           // completion of part i, on the loop thread
    if not ok:
        db.failed = true
    if i == 2:
        done(not db.failed)
    else:
        read_part(db, i + 1, done)           // starts only now: the delays add up
```
After:
```text
function open(db, done):                     // the three reads do not need each other
    db.missing = 7                           // set before any start: one may finish at once
    db.failed = false
    read_part(db, 0, done)
    read_part(db, 1, done)
    read_part(db, 2, done)
function on_part(db, i, ok, done):           // completion of part i, on the loop thread
    if not ok:
        db.failed = true
    db.missing = db.missing & (7 - (1 << i))
    if db.missing == 0:
        done(not db.failed)                  // once, also after an error
// simulated, reads of 30, 50 and 20 ms: open takes 50 ms instead of 100
// no gain if the three share one device queue that is already full
```

## tigerbeetle-099 — Lock-free multi-producer submission with coalesced wakeups

### Generic form
Before:
```text
function submit(req):                        // many threads
    lock(m); list.append(req); unlock(m)
function drain():                            // one thread
    lock(m); swap(list, local); unlock(m)
    for r in local: handle(r)
```
After:
```text
function submit(req):
    h = head.load(relaxed)
    loop:
        req.next = h
        if head.compare_exchange_weak(h, req, release, relaxed): break        // reloads h on failure
    if h is none: signal(event)              // event stays set until waited for
function drain():
    wait(event)
    r = head.exchange(none, acquire)         // may be none after a late signal
    for q in reverse(r): handle(q)           // read q.next before handling: q may be freed
// 2x on 1 thread, 4.4-5.8x on 4, 1.7-2.5x on 12, without the signal
// safe from ABA only because nobody ever pops a single node
```

## tigerbeetle-100 — Do not pay for locks you do not need: skip unused mutexes, test before swapping

### Generic form
Before:
```text
allocator = create()           // locks per call
```
After:
```text
allocator = create(EXTERNALLY_SYNCHRONIZED)
// all calls come from the owning thread
```

## tigerbeetle-112 — Answer retried requests from a cached-reply table instead of re-executing

### Generic form
Before:
```text
function on_request(sessions, r):            // {client, number, body}
    return execute(r.body)                   // a retry runs again, and changes the state again
```
After:
```text
function on_request(sessions, r):            // one entry per client; numbers grow, one request in flight
    if has(sessions, r.client):
        s = sessions[r.client]
        if r.number == s.number:
            return s.reply                   // the client missed the reply
        if r.number < s.number:
            return none                      // an old duplicate from the network
    reply = execute(r.body)
    sessions[r.client] = {number: r.number, reply: reply}
    return reply
// 2.0x when every request arrives twice; without retries it costs one lookup
// store the session with the state it protects; evicting a live session breaks the guarantee
```

## tigerbeetle-113 — Count votes with bitsets, not retained messages

### Generic form
Before:
```text
function on_vote(round, message, quorum):    // round.votes: one slot per replica, none at the start
    round.votes[message.replica] = message   // keeps a whole message buffer for one bit
    n = 0
    for v in round.votes:
        if v != none:
            n += 1
    return n == quorum
```
After:
```text
function on_vote(round, message, quorum):    // round.votes = 0 at the start
    round.votes = round.votes | (1 << message.replica)
    return popcount(round.votes) == quorum   // the message buffer is free again right here
// 22-45x for 6 votes with 256-byte messages
// both report a repeated vote at quorum again: test the bit first if the action must run once
// data of the vote that is needed later needs a field of its own
```

## tigerbeetle-114 — Make WAL entries addressable by sequence number, with headers in memory

### Generic form
Before:
```text
function append_entry(log, op, body):        // entries of any length, one after the other
    log.where[op] = {at: len(log.bytes), length: len(body)}  // a map that must be rebuilt at start
    extend(log.bytes, body)
function read_entry(log, op):
    if not has(log.where, op):
        return none
    w = log.where[op]
    return log.bytes[w.at..w.at + w.length]
```
After:
```text
function append_entry(log, op, body):        // headers: SLOTS times {op: -1, length: 0}, in memory
    s = op % SLOTS                           // the place follows from the number
    copy(log.bytes, s * SLOT_SIZE, body)     // len(body) <= SLOT_SIZE
    log.headers[s] = {op: op, length: len(body)}
function read_entry(log, op):
    s = op % SLOTS
    if log.headers[s].op != op:              // overwritten, or never written
        return none
    return log.bytes[s * SLOT_SIZE..s * SLOT_SIZE + log.headers[s].length]
// 24-33x for the bookkeeping, against a hash map
// differs: keeps the last SLOTS entries; small entries still use a whole slot
```

## tigerbeetle-125 — Write only full output units; absorb small flushes in memory

### Generic form
Before:
```text
function flush(store, entries):              // every small batch becomes a block of its own
    write_block(store, sorted(entries))      // merged with the others by a later pass
function close(store):
    return
```
After:
```text
function flush(store, entries):              // store.pending = [] at the start
    extend(store.pending, entries)
    if len(store.pending) >= BLOCK:
        write_block(store, sorted(store.pending))
        store.pending = []
function close(store):
    if len(store.pending) > 0:
        write_block(store, sorted(store.pending))
        store.pending = []
// 1.4-1.5x with batches of 20 and blocks of 256: one sort and one write instead of a write and a merge
// readers must look into pending too, and a crash replays more of the log
```

## tigerbeetle-127 — Index only what is queried, and skip default values

### Generic form
Before:
```text
function index_row(index, row):              // ordered set of {value, id}
    insert(index, row.code, row.id)
function rows_with_code(index, table, code):
    return range_of(index, code)
```
After:
```text
function index_row(index, row):
    if row.code != 0:                        // 0 = not set: most rows, and nobody asks for them
        insert(index, row.code, row.id)
function rows_with_code(index, table, code):
    if code == 0:                            // the rare question costs a full scan
        ids = []
        for r in table:
            if r.code == 0:
                append(ids, r.id)
        return ids
    return range_of(index, code)
// 30-36x to build when 5% of 5,000 rows have a value, and 5% of the index size
```

## tigerbeetle-130 — Track free space with a two-level bitmap sized to the configured limit

### Generic form
Before:
```text
allocate:
    for i in 0..words:                  // rescans the full part every time
        if free[i] != 0: take its lowest set bit
```
After:
```text
// summary bit s is set when shard s (8 words) has a free block
allocate:
    for i in 0..summary_words:
        if summary[i] == 0: continue
        s = i*64 + lowest_set_bit(summary[i])
        find the first nonzero word in shard s and clear its lowest set bit
        if shard s is now all zero: clear summary bit s
        return the block number
    return none
release(block): set its free bit and its shard's summary bit
```

## tigerbeetle-141 — Coalesce concurrent small requests into one network message

### Generic form
Before:
```text
function submit(client, op, items, done):
    append(client.queue, {op: op, items: items, done: done})
    if client.running == none:
        client.running = pop_front(client.queue)
        send(client.running.op, client.running.items)
function on_reply(client, results):
    r = client.running
    client.running = none
    if len(client.queue) > 0:                // one round trip per submission
        client.running = pop_front(client.queue)
        send(client.running.op, client.running.items)
    r.done(results)
```
After:
```text
function submit(client, op, items, done):    // one result per item; len(items) <= MAX_ITEMS
    append(client.queue, {op: op, items: items, done: done})
    if len(client.running) == 0:             // client.running starts as an empty list
        send_next(client)
function send_next(client):
    if len(client.queue) == 0:
        return
    all = []
    op = client.queue[0].op
    while len(client.queue) > 0 and client.queue[0].op == op:        // keeps the order
        if len(all) + len(client.queue[0].items) > MAX_ITEMS:
            break
        r = pop_front(client.queue)
        extend(all, r.items)
        append(client.running, r)
    send(op, all)
function on_reply(client, results):
    parts = client.running
    client.running = []
    send_next(client)
    at = 0
    for r in parts:
        r.done(results[at..at + len(r.items)])           // each caller gets its own slice
        at += len(r.items)
// simulated, a reply comes for every fourth submission: 92 messages instead of 329
// a lone caller gains nothing, and one big batch delays the small ones in it
```

## tigerbeetle-142 — Batch at the edge with a time-or-count window

### Generic form
Before:
```text
on each outgoing packet: http_post(packet)
```
After:
```text
on each outgoing packet:
    pending.append(packet); count += 1
    if count >= flush_interval (default 10) or packet must go out now:
        http_post(pending); pending.clear(); count = 0
on close: if count > 0: http_post(pending)
```

## tigerbeetle-148 — Return only failures from batch requests

### Generic form
Before:
```text
function reply_to(results):                  // one code per item, 0 for success
    out = []
    for r in results:
        append_u32(out, r)                   // 8,000 zeros
    return out
```
After:
```text
function reply_to(results):
    out = []
    for i in 0..len(results):
        if results[i] != 0:
            append_u32(out, i)
            append_u32(out, results[i])
    return out                               // empty: everything went well
function codes(reply, n):                    // client; n: number of items that it sent
    out = array(n, 0)
    for p in 0..len(reply) step 8:
        out[read_u32(reply, p)] = read_u32(reply, p + 4)
    return out
// nothing instead of 4 bytes per item when all went well; bigger if more than half fail
// the client must know how many items it sent
```

## tigerbeetle-154 — Keep connection churn O(1); do reclamation work only when needed

### Generic form
Before:
```text
function on_traffic(s, c):
    remove(s.by_age, c)                  // searches the list, for every message
    append(s.by_age, c)
function make_room(s):
    c = pop_front(s.by_age)
    close_conn(c)
    return c
```
After:
```text
function on_traffic(s, c, tick):
    c.last_used = tick                   // one store
function make_room(s):                   // only when all slots are taken
    old = s.conns[0]
    for c in s.conns:
        if c.last_used < old.last_used:
            old = c
    close_conn(old)
    return old
// one store per message instead of a list operation; the scan runs once per new connection
// a few hundred connections at most
```

## tigerbeetle-164 — Use a fixed-memory histogram for latency percentiles

### Generic form
Before:
```text
on sample(v): append(samples, v)       # grows forever
on report(q):
    sort(samples)
    return samples[round(q * (count - 1))]
```
After:
```text
bins = zeros(LIMIT + 1)                # last bin: overflow
on sample(v):
    bins[min(bucket(v), LIMIT)] += 1
    count += 1
on report(q):
    rank = round(q * (count - 1)); seen = 0
    for b in 0..=LIMIT:
        seen += bins[b]
        if seen > rank: return value_of(b)
```
