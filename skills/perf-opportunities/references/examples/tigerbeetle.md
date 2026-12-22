# Before/after examples for tigerbeetle cards (113 cards)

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

## tigerbeetle-020 — Split execution into a prefetch phase and a synchronous execute phase

### Generic form
Before:
```text
function run_batch(db, batch):
    for t in batch:
        a = read_account(db, t.from)     // waits for the disk, then for the next one
        b = read_account(db, t.to)
        apply(t, a, b)
```
After:
```text
function run_batch(db, batch):
    want = new_set()
    for t in batch:
        for id in [t.from, t.to]:
            if not has(db.cache, id):
                add(want, id)            // each only once
    read_all_into_cache(db, want)        // all of them at the same time, as deep as the disk allows
    for t in batch:
        a = get(db.cache, t.from)        // must hold a whole batch: nothing may be evicted here
        b = get(db.cache, t.to)
        apply(t, a, b)                   // no waiting any more, and no half-done transfer
// simulated, 0.1 ms per read, 32 at a time: 34x sooner
// keys that only the first reads reveal need a second round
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

## tigerbeetle-032 — Respond as soon as the essential work is durable; fan out side effects later

### Generic form
Before:
```text
function handle(s, request):
    r = commit(s, request)
    for h in s.hooks:
        call_hook(h, r)                  // the client waits for them all, or for their failure
    reply(request, r)
```
After:
```text
function handle(s, request):
    r = commit(s, request)               // the note about the hooks is part of it, see below
    reply(request, r)
function commit(s, request):
    return write_together(s, request, {todo: request.id})    // so a crash loses no hook
function hook_worker(s):
    loop:
        t = wait_for_todo(s)             // stays in the list until mark_done
        for h in s.hooks:
            call_hook(h, t)              // may come twice after a crash: hooks must stand that
        mark_done(s, t)
// simulated, three hooks of 50 ms and a write of 2 ms: the client waits 2 instead of 152 ms
// not for steps whose result the client needs or may ask for right away
```

## tigerbeetle-033 — Make the batch the unit of the API, and fill it to the limit

### Generic form
Before:
```text
function transfer(s, t):
    check(t)
    write_log(s, [t])
    sync(s)
    apply(s, t)
    return OK
```
After:
```text
function transfer_many(s, list):         // the clients fill the list; one result for each
    results = []
    good = []
    for t in list:
        r = check_and_apply(s, t)        // in order: a later one may depend on an earlier one
        append(results, r)
    write_log(s, list)                   // the whole list: replaying gives the same results
    sync(s)
    return results                       // nobody may see them before the sync
// timed, records of 200 bytes written through to a disk: 30 to 39 us each alone, 4 to 6 in batches
// of 8, 0.6 in batches of 64, 0.1 in batches of 1,024
// each one needs its own result, or a bad one spoils the batch; clients that send one at a time
// need something in front that collects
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

## tigerbeetle-037 — Make hot records fixed-size and sized to whole cache lines

### Generic form
Before:
```text
function record_size():                  // id 8, two amounts of 16, account 8, time 8, text 16
    return 8 + 2 * 16 + 8 + 8 + 16       // 72 bytes: most records lie on two lines
```
After:
```text
function record_size():                  // the text moves to a table of its own; an 8-byte id finds it
    n = 8 + 2 * 16 + 8 + 8 + 8
    if n % 64 != 0:
        fail("a record must fill whole cache lines")    // checked when the program is built
    return n
// timed: 1.0 to 1.6x faster with 5,000 records of 64 instead of 72 bytes, 1.1 to 1.2x with 1 million
// both sizes were equal while everything fitted in the first cache
// growing a record to the next multiple of 64 instead made 1 million records slower (0.8x)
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

## tigerbeetle-047 — Solve block layouts at compile time from record sizes

### Generic form
Before:
```text
function entry_place(i):
    return HEADER + i * (KEY + VALUE)    // values lie across cache lines
```
After:
```text
function solve(block, header, key, value):       // by the compiler, for each kind of record
    n = floor((block - header) / (key + value))
    while n > 0 and round_up(header + n * key, 64) + n * value > block:
        n -= 1
    l = {count: n, keys: header, values: round_up(header + n * key, 64)}
    check(n > 0 and header % 64 == 0)
    check(l.values + n * value <= block)
    return l
// counted, blocks of 64 KB, keys of 8 and values of 128 bytes: 481 entries, each value in exactly
// 2 lines instead of 3 for most of them
```

## tigerbeetle-048 — Allocate everything at startup and forbid allocation afterwards

### Generic form
Before:
```text
function on_request(s, r):
    c = allocate(CONTEXT)                // can fail, or take long, in the middle of the work
    handle(s, c, r)
    free_memory(c)
```
After:
```text
function start(s, limits, allocator):
    for i in 0..limits.requests:
        append(s.free, allocator.allocate(CONTEXT))
    allocator.closed = true              // from here on allocate() stops the program
function on_request(s, r):
    if len(s.free) == 0:
        return "busy"                    // the limit is known, and so is the memory
    c = pop(s.free)
    handle(s, c, r)
    append(s.free, c)
    return "done"
// counted: no allocation after the start, and a request beyond the limit is refused instead of
// failing half way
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

## tigerbeetle-055 — Derive every pool size from protocol limits, then tighten the bound

### Generic form
Before:
```text
BUFFERS = 1000                           // has always been enough
```
After:
```text
CLIENTS, REPLICAS, PIPELINE, DISK = 32, 3, 8, 16
BUFFERS = CLIENTS + REPLICAS + PIPELINE + DISK + 1       // one for each place that can hold a buffer
function take(pool):
    if pool.used >= BUFFERS:
        fail("somebody holds more than planned")         // the sum is wrong: find out who
    pool.used += 1
    return pool.free.pop()
function on_vote(op, from):              // do not keep the message only to count it
    op.votes = op.votes | (1 << from)
    return count_ones(op.votes) >= floor(REPLICAS / 2) + 1
// computed: 60 instead of 1,000 buffers of 1 MB, and never one too few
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

## tigerbeetle-062 — Give small and large buffers separate pools, until static sizing makes the split pointless

### Generic form
Before:
```text
function make_pools(slots):              // slots: the largest number of messages under way, by design
    return {large: new_pool(slots, 1048576), small: new_pool(slots, 256)}
function take(p, size):
    if size <= 256:
        return p.small.take()
    return p.large.take()
```
After:
```text
function make_pools(slots):              // each slot may need a large message, so the small ones save nothing
    return {large: new_pool(slots, 1048576)}
function take(p, size):
    return p.large.take()                // all have one size: the address alone is enough
// computed for 1,000 slots: 256 KB and one pool less, 8 instead of 16 bytes for a reference without its size
// a pool that is smaller than the worst case is another matter: there small messages must not use up the large blocks
```

## tigerbeetle-063 — Make a large static footprint resident, cheap to translate, and out of core dumps

### Generic form
Before:
```text
function start(m, n):
    m.data = map_new(m, n)               // the pages come later, one fault each, in the middle of the work
```
After:
```text
function start(m, n):                    // everything is allocated here, nothing later
    m.data = map_new(m, n)
    ask_for_large_pages(m.data)          // may be refused
    for at in 0..n step 4096:
        m.data[at] = 0                   // the fault happens now; locking the pages does the same
    leave_out_of_dumps(m.data)
// timed, touching included: no gain in the sum (0.79 to 0.92x when all is used, 0.50 to 0.65x when 1/8 is), but
// the work itself meets no fault any more; a second thread that touches the next buffer gave 1.05 to 2.1x
// from 4 MB on, 0.05 to 0.12x with 256 KB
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

## tigerbeetle-065 — Cache only data that gets re-read, and allow zero-size caches

### Generic form
Before:
```text
function make_caches(kinds, bytes):
    for k in kinds:
        k.cache = new_cache(bytes / len(kinds))        // also for a log that nobody reads again
```
After:
```text
function make_caches(kinds, bytes):      // k.curve: hits per second for each number of units,
    for k in kinds:                      // measured under real load; k.units: 0 at first
        k.units = 0
    for i in 0..UNITS:
        best = none
        for k in kinds:
            g = k.curve[k.units + 1] - k.curve[k.units]
            if g > 0 and (best == none or g > best_gain):
                best = k
                best_gain = g
        if best == none:
            break                        // more memory would not help anybody
        best.units += 1
    for k in kinds:
        k.cache = none                   // look-ups must then go straight to the storage
        if k.units > 0:
            k.cache = new_cache(k.units * bytes / UNITS)
// simulated, 4 kinds of data, one of them never read again: 1612 instead of 1306 hits per second
// with the same memory (the best split there is)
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

## tigerbeetle-068 — Probe cached state synchronously, go async only on a miss, and resume where the probe stopped

### Generic form
Before:
```text
function get(s, key, done):
    queue_task(s, lookup_task, key, done)    // even if the object is in memory
```
After:
```text
function get(s, key, done):
    v = s.objects[key]
    if v != none:
        done(v)                          // at once: the caller has to be ready for this
        return
    for level in 0..len(s.levels):
        b = cached_block(s.levels[level], key)
        if b == UNKNOWN:                 // not in memory: only from here on it needs the disk
            queue_task(s, lookup_task, key, level, done)
            return
        v = find_in(b, key)              // none if the key cannot be in this level
        if v != none:
            done(v)
            return
    done(none)                           // known to be absent, without any read
// counted, 80% of the blocks in memory: 1,902 instead of 5,000 lookups go through the task queue
// the cached blocks must not change between the walk and the task, or it starts at level 0; done
// may be called before get returns
```

## tigerbeetle-070 — Cache whole objects once, at the layer that understands them, with an eviction stash

### Generic form
Before:
```text
function get_object(s, id):
    row = s.id_tree.cache[id]
    if row == none:
        row = read_tree(s.id_tree, id)
    o = s.object_tree.cache[row]         // two caches, two lookups, blocks instead of objects
    if o == none:
        o = read_tree(s.object_tree, row)
    return o
```
After:
```text
function get_object(s, id):              // after prefetch: everything a batch needs is in memory
    o = s.cache[id]
    if o == none:
        o = s.stash[id]
    return o
function put_object(s, o):
    old = insert(s.cache, o.id, o)       // the entry that had to go, or none
    if old != none and old.id != o.id:
        s.stash[old.id] = old            // this batch may still need it
    remove_key(s.stash, o.id)            // an older copy must not come back later
function end_of_batch(s):
    s.stash = {}                         // at most one entry for each put of the batch
// counted, a cache of 8 and batches with 6 objects: one lookup for an object instead of two,
// nothing that a batch needs is missing, at most 6 entries in the stash
// an object that was changed has to be in the write buffer before the stash is cleared
```

## tigerbeetle-071 — Don't let a cache duplicate data that is already held elsewhere

### Generic form
Before:
```text
function put(s, key, value):
    s.buffer[key] = value
    s.cache[key] = value                 // every write is in memory twice
function get(s, key):
    return s.cache[key]
```
After:
```text
function put(s, key, value):             // value: DELETED for a removal
    s.buffer[key] = value
function get(s, key):
    v = s.buffer[key]                    // the newest is here
    if v == none:
        v = s.cache[key]
    if v == DELETED:
        return none
    return v
function freeze(s):                      // when the buffer is full and goes to the disk
    for key, value in s.buffer:
        if value == DELETED:
            remove_key(s.cache, key)
        else:
            s.cache[key] = value
    s.buffer = {}
// counted: 15,323 instead of 20,000 stores for 10,000 writes, and no write is held twice while the
// buffer fills
// every read asks two places; this version keeps the cache without a limit, a real one evicts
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

## tigerbeetle-074 — Design keys so indexes are small and queries are range scans

### Generic form
Before:
```text
function find_payments(db, account, from, to):
    out = []
    for id in db.by_account[account]:    // each points to a row somewhere in the table
        r = read_row(db, id)
        if from <= r.time and r.time <= to:
            append(out, r)
    return out
```
After:
```text
function add_payment(db, r):             // r.time: rises with each row, and is the key of the table
    append(db.rows, r)
    insert_sorted(db.by_account, [r.account, r.time])       // no other content
function find_payments(db, account, from, to):
    out = []
    for key in range(db.by_account, [account, from], [account, to]):     // both ends included
        append(out, read_by_time(db, key[1]))
    return out
// counted, 25 queries for an account and a time: 1606 instead of 7500 rows read; an entry of the
// index is 16 bytes
// all inserts hit the end of the table: good for logs and LSM trees, a hot page in a B-tree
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

## tigerbeetle-088 — Ship lean release binaries: strip symbols and unwind tables, avoid embedded initializer images

### Generic form
Before:
```text
ENTRY = {kind: 1, size: 7, body: filled(1048576, 0)}    // stored in the program, all of it
function first_entry():
    return ENTRY
```
After:
```text
ENTRY = {kind: 0, size: 0, body: none}   // all zero: takes no room in the program file
function first_entry():
    if ENTRY.kind == 0:
        ENTRY.kind = 1
        ENTRY.size = 7
        ENTRY.body = zeros(1048576)      // the system hands out zeroed memory
    return ENTRY
// counted: a program of 137 KB instead of 1,160 KB
// leaving out unwinding and symbols saved 1% of a small program, optimising all of it for size 16%
// keep the symbol file, or reports of crashes cannot be read
```

## tigerbeetle-089 — Software-pipeline read → compute → write with double buffers

### Generic form
Before:
```text
function export(source, out):
    buffer = allocate(CAPACITY)
    used = 0
    for block in source:               // each block fits in the buffer
        if used + block.size > CAPACITY:
            write_all(out, buffer, used)
            used = 0
        copy(buffer + used, block)
        used += block.size
    write_all(out, buffer, used)
```
After:
```text
// full[] starts as 0 = free; side = 0, used = 0. Writer thread, from side 0: wait for
// full[side] != 0; stop at END; write buf[side]; full[side] = 0; side ^= 1; repeat
function hand_over():
    full[side] = used
    side ^= 1
    wait until full[side] == 0
    used = 0
for block in source:
    if used + block.size > CAPACITY:
        hand_over()
    copy(buf[side] + used, block)
    used += block.size
if used > 0:
    hand_over()
full[side] = END                       // then join the writer
```

## tigerbeetle-090 — Schedule by resource availability, and let the pipeline emerge

### Generic form
Before:
```text
function run(jobs, disk):
    for j in jobs:                       // read, merge and write take turns
        a = wait(disk.read(j))
        b = merge(a)
        wait(disk.write(b))
```
After:
```text
function dispatch(s):                    // called at the start and whenever something is finished
    while length(s.to_write) > 0 and s.free_writes > 0:  // the last stage first: it gives buffers back
        s.free_writes -= 1
        s.start_write(s.to_write.shift())
    while length(s.to_merge) > 0 and s.free_cpus > 0:
        s.free_cpus -= 1
        s.start_merge(s.to_merge.shift())
    while length(s.to_read) > 0 and s.free_reads > 0 and s.free_buffers > 0:
        s.free_reads -= 1
        s.free_buffers -= 1              // held until the block is written
        s.start_read(s.to_read.shift())
function on_done(s, kind, block):
    if kind == "read":
        s.free_reads += 1
        append(s.to_merge, block)
    else if kind == "merge":
        s.free_cpus += 1
        append(s.to_write, block)
    else:
        s.free_writes += 1
        s.free_buffers += 1
    dispatch(s)
// simulated for 100 blocks, 3 ms to read, 2 to merge, 3 to write, one of each at a time: 305 instead of 800 ms
// each stage must be able to finish with the buffers it holds, or everything stops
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

## tigerbeetle-092 — Partition concurrent jobs so they can never touch the same data

### Generic form
Before:
```text
function compact_all(pool, levels):      // job i reads level i and writes level i + 1
    pool.each(pool.size, length(levels) - 1, i => locked_job(levels, i))
function locked_job(levels, i):
    lock(levels[i])
    lock(levels[i + 1])
    move_down(levels, i)
    unlock(levels[i + 1])
    unlock(levels[i])
```
After:
```text
function compact_all(pool, levels):      // jobs of one phase never share a level
    jobs = length(levels) - 1
    pool.each(pool.size, (jobs + 1) >> 1, k => move_down(levels, 2 * k))
    pool.each(pool.size, jobs >> 1, k => move_down(levels, 2 * k + 1))
// timed with 16 jobs of 5 us on 8 threads: 2.2 to 3.0x faster than one thread, with locks 1.8 to 2.3x
// jobs of 0.1 us are faster on one thread (0.04 to 0.68x)
// the order differs from one job after the other: even levels move first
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

## tigerbeetle-103 — Commit on the fastest quorum; never wait on the slowest replica or your own disk

### Generic form
Before:
```text
function on_ack(op, node):               // the leader stores the entry first, and only then sends it
    op.acks += 1
    if op.acks == op.nodes:
        commit(op)                       // as slow as the slowest of them
```
After:
```text
function start(op):                      // op.acked: an empty set
    send_to_all(op)
    write_log_async(op)                  // ends with on_ack(op, SELF): one vote like the others
function on_ack(op, node):
    add(op.acked, node)                  // a set: an ack may come twice
    if len(op.acked) >= op.quorum and not op.committed:
        op.committed = true
        commit(op)
// simulated, 2 of 5 with a pause of 50 ms now and then: the median 2.6x, the 99th percentile 19x sooner
// a smaller quorum here needs a larger one for electing a leader: the two together exceed all nodes
```

## tigerbeetle-104 — Pipeline consensus rounds, commit in order, and keep the pipeline full across checkpoints

### Generic form
Before:
```text
function submit(l, op):
    append(l.waiting, op)
    if l.current == none:
        send_first(l)
function send_first(l):
    l.current = none
    if len(l.waiting) > 0:
        l.current = pop_front(l.waiting) // one at a time: a round trip each
        send_to_all(l.current)
function on_quorum(l, op):
    commit(op)
    send_first(l)
```
After:
```text
function submit(l, op):                  // l.flying and l.waiting start empty
    append(l.waiting, op)
    fill(l)
function fill(l):
    while len(l.flying) < DEPTH and len(l.waiting) > 0:
        op = pop_front(l.waiting)
        append(l.flying, op)
        send_to_all(op)
function on_quorum(l, op):
    op.done = true
    while len(l.flying) > 0 and l.flying[0].done:
        commit(pop_front(l.flying))      // strictly in order, whichever came back first
    fill(l)
// simulated, round trips of 1-3 ms and a depth of 8: 6.6x more operations per second
// DEPTH: bandwidth x round trip; more only makes the next leader's start longer
```

## tigerbeetle-105 — Apply replicated entries from memory, not by re-reading the log

### Generic form
Before:
```text
function on_entry(r, e):
    write_log(r, e)
function commit_up_to(r, op):
    while r.done < op:
        r.done += 1
        apply(r, read_log(r, r.done))    // reads back what it held a moment ago
```
After:
```text
function on_entry(r, e):                 // r.recent: SLOTS places, all none at first
    write_log(r, e)
    r.recent[e.op % SLOTS] = e
function commit_up_to(r, op, checksums): // checksums: what the leader says about each op
    while r.done < op:
        n = r.done + 1
        e = r.recent[n % SLOTS]
        if e == none or e.op != n or e.checksum != get(checksums, n):
            e = read_log(r, n)           // fell out, or it came from an old leader
        apply(r, e)
        r.done = n
// simulated, commits up to 100 entries behind and 64 slots: 11x fewer reads
// apply before the own write has ended only if the protocol allows it: others hold the entry
```

## tigerbeetle-106 — Relay before persisting; route around slow peers, then measure whether routing pays at all

### Generic form
Before:
```text
function on_entry(r, e):
    if e.op == r.last + 1:               // one that comes early is not passed on
        write_log(r, e)                  // the next node waits for this disk
        r.last = e.op
        send(r.next, e)
```
After:
```text
function on_entry(r, e):                 // r.seen: checksums of the recent ones
    if contains(r.seen, e.checksum):
        return                           // goes round only once
    add(r.seen, e.checksum)
    if r.next != none:
        send(r.next, e)                  // first, in order or not
    put(r.early, e.op, e)
    while has(r.early, r.last + 1):
        r.last += 1
        write_log(r, get(r.early, r.last))
        remove(r.early, r.last)
// simulated, 5 nodes in a chain, 1 ms per write, 0.3 ms per hop: 2.8x sooner on the last disk
// the hops still add up: where the leader has bandwidth to spare, sending to all is faster
```

## tigerbeetle-107 — Act on new information immediately, but not before normal flow has had its chance

### Generic form
Before:
```text
function on_message(r, op, now):         // op: a new entry has this number
    add(r.have, op)
    while has(r.have, r.next):
        remove(r.have, r.next)
        r.next += 1
    for m in r.next..op:
        if not has(r.have, m):
            ask_for(m)                   // most of them are on their way already
```
After:
```text
function on_message(r, op, now):
    add(r.have, op)
    while has(r.have, r.next):           // go on at once, not at the next tick
        remove(r.have, r.next)
        r.next += 1
        r.moved_at = now
    r.newest = max(r.newest, op)
    repair(r, now)
function repair(r, now):                 // also from a timer: the last gap has no message after it
    for m in r.next..r.newest:
        if not has(r.have, m) and (m + NEAR < r.newest or now - r.moved_at >= QUIET):
            if now - asked_at(r, m) >= RETRY:    // -INFINITY when it was never asked for
                put(r.asked, m, now)
                ask_for(m)
// simulated, messages up to 3 places late, 1% lost: 32x fewer requests
// NEAR and QUIET only delay the repair of a real gap: keep them just above the usual disorder
```

## tigerbeetle-108 — Repair what unblocks progress first, then what is about to be lost

### Generic form
Before:
```text
function next_repairs(l, n):             // whatever was found missing last
    out = []
    i = len(l.missing) - 1
    while i >= 0 and len(out) < n:
        append(out, l.missing[i])
        i -= 1
    return out
```
After:
```text
function next_repairs(l, n):             // l.missing: sorted; l.done: the last one applied
    out = []
    for op in l.missing:                 // first those that will soon be overwritten in the ring
        if len(out) < n / 2 and op + SLOTS - l.newest < MARGIN:
            append(out, op)
    for op in l.missing:                 // then what the next step needs, oldest first
        if len(out) < n and op > l.done and not contains(out, op):
            append(out, op)
    for op in l.missing:                 // and old history when there is nothing better to do
        if len(out) < n and not contains(out, op):
            append(out, op)
    return out
// simulated, 40 gaps, 4 repairs per round: on average 2x fewer entries wait to be applied
// the total time stays the same
```

## tigerbeetle-109 — Repair in parallel and in wide requests: fewer round trips, earlier starts

### Generic form
Before:
```text
function repair(node, peers):
    ids = ask(peers[0], {op: "ids", from: node.at})      // one trip
    for id in ids:
        node.store(ask(peers[0], {op: "block", id: id})) // one more for each
```
After:
```text
function repair(node, peers):
    have = new_map()
    q = ask_many(peers, {op: "ids and blocks", from: node.at, up_to: node.at + 1000})    // all at the same time
    for a in q:
        for b in a.blocks:
            if hash(b.data) == b.id:     // came before anybody could say what is wanted
                set(have, b.id, b)
    for a in q:
        if a.ids_confirmed:
            for id in a.ids:
                if has(have, id):        // ask again for the others
                    node.store(get(have, id))
            return
// counted for 50 blocks: 1 instead of 51 round trips
// ask for no more than the other side can hold ready
```

## tigerbeetle-110 — Budget, jitter and randomize repair traffic per peer

### Generic form
Before:
```text
function each_tick(r):
    for op in r.missing:                 // each tick, and again, whatever is on its way already
        ask(r.peers[op % len(r.peers)], op)
```
After:
```text
function each_tick(r, now):              // p.budget starts at MAX_FLYING, r.asked empty
    for op in r.missing:
        if now - last_asked(r, op) >= RETRY:     // -INFINITY when it was never asked for
            p = pick_peer(r)
            if p == none:
                return                   // all of them are busy
            p.budget -= 1
            put(r.asked, op, now)
            ask(p, op)
function pick_peer(r):
    best = none
    start = random(len(r.peers))         // no fixed order: the same op must not meet the same peer
    explore = random(10) == 0            // sometimes try one that used to be slow
    for i in 0..len(r.peers):
        p = r.peers[(start + i) % len(r.peers)]
        if p.budget > 0 and (best == none or (p.latency < best.latency and not explore)):
            best = p
    return best
function on_reply_or_timeout(p, time):   // exactly once for each request
    p.budget += 1
    p.latency = p.latency * 0.8 + time * 0.2
// simulated, 200 gaps, one of 4 peers dead: 212 requests and all gaps closed
// before, 50 gaps never closed, for each of them asked the dead peer again and again
// the budget limits the speed: at least bandwidth x round trip / size of an entry
```

## tigerbeetle-111 — Tune retries to real network speed, reset backoff, and hedge

### Generic form
Before:
```text
function on_timeout(c):                  // c.wait starts at 100 ms and never goes down again
    c.wait = min(c.wait * 2, 10000)
    send(c.primary, c.request)
    set_timer(c, c.wait)
```
After:
```text
function start_request(c):               // c.rtt: smoothed, measured by on_reply
    c.tries = 0                          // a bad moment in the past does not count
    send(c.primary, c.request)
    set_timer(c, first_wait(c))
function first_wait(c):
    return max(c.rtt * 2, 1)
function on_timeout(c):
    c.tries += 1
    send(c.primary, c.request)
    send(any_other_node(c), c.request)   // perhaps only the way to the first one is broken
    limit = min(first_wait(c) * pow(2, c.tries), 10000)
    set_timer(c, first_wait(c) / 2 + random_real() * limit)
function on_reply(c, time):              // time: only of requests that were sent once
    if c.tries == 0:
        c.rtt = c.rtt * 0.875 + time * 0.125
// simulated, 3 ms round trip and 5% loss: the 99th percentile 10 s -> 9 ms, for 5% more requests
// a request may arrive twice: it needs a number by which the server knows it again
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

## tigerbeetle-115 — Make the log write path cheap: synchronous-on-write files, sequenced writes, preallocated space, minimal formatting

### Generic form
Before:
```text
function append_entry(log, entry):
    write_at(log.file, log.end, entry)   // the file grows: its size has to be written as well
    log.end += len(entry)
    sync(log.file)
```
After:
```text
function open_log(name):
    f = open_file(name, WRITE_THROUGH)   // a write returns when it is on the disk
    fill_with_zeros(f, LOG_SIZE)         // in full, once; the size does not change again
    return {file: f, end: 0}
function append_entry(log, entry):
    if log.end + len(entry) > LOG_SIZE:
        log.end = 0                      // around: what is there must not be needed any more
    write_at(log.file, log.end, entry)   // a check sum in the entry shows where the log ends
    log.end += len(entry)
// timed on Windows with an NVMe disk, 200 bytes: 30 to 39 us instead of about 2,000 for a write and
// a sync; 70 to 85 if the file is not laid out before
// laying out the file gained nothing as long as each write was followed by a sync
// some disks confirm a write that is only in their own memory: test with a power cut or trust the
// data sheet
```

## tigerbeetle-117 — Catch up lagging replicas proactively and in parallel, and keep them on the cheap path

### Generic form
Before:
```text
function read_block(node, id):           // after a jump to a newer state most blocks are missing
    b = node.disk.read(id)
    if b == none:
        b = ask_peer(id)                 // one after the other, whenever somebody stumbles over it
        node.disk.write(id, b)
    return b
```
After:
```text
function after_jump(node, wanted):       // wanted: all blocks of the new state
    node.missing = filter(wanted, id => not node.disk.has(id))
    node.busy = 0
    fetch_more(node)
function fetch_more(node):
    while node.busy < 8 and length(node.missing) > 0:
        node.busy += 1
        node.request(node.missing.shift())
function on_block(node, id, b):
    node.busy -= 1
    node.disk.write(id, b)
    fetch_more(node)
function delay_of_leader(lag):           // before a slow copy falls out of the log and needs all this
    return max(0, min(lag - 100, 100))   // milliseconds for each batch; lag in batches
// simulated for 800 blocks at 10 ms: complete after 1 instead of 8 seconds
```

## tigerbeetle-118 — Make restart and fault recovery parallel, salvaging, and idempotent

### Generic form
Before:
```text
function read_log(d, n):
    out = []
    for i in 0..n:
        b = read(d, i, 1)                // one after the other
        if b == none:
            return "damaged"
        extend(out, b)
    return out
```
After:
```text
function read_log(d, n):
    out = array(n, none)
    todo = []
    for i in 0..n step 8:
        append(todo, {at: i, count: min(8, n - i)})
    while len(todo) > 0:
        list = todo[0..min(DEPTH, len(todo))]
        todo = todo[len(list)..len(todo)]
        got = read_together(d, list)     // starts all, then waits; none for a failed one
        for k in 0..len(list):
            r = list[k]
            if got[k] != none:
                for j in 0..r.count:
                    if checksum_ok(got[k][j]):
                        out[r.at + j] = got[k][j]
            else if r.count > 1:         // cut in halves until the bad sector stands alone
                half = r.count >> 1
                append(todo, {at: r.at, count: half})
                append(todo, {at: r.at + half, count: r.count - half})
    return out                           // none: must come from another copy
// simulated, 300 entries with 4 bad sectors: 5 rounds of up to 16 reads at once instead of 300
// single reads, and only the bad entries are lost
```

## tigerbeetle-120 — Yield and drain in user space, never through a kernel timer

### Generic form
Before:
```text
function on_next_tick(io, f):
    add_timer(io, 0, f)                  // through the kernel, one round for each link of a chain
```
After:
```text
function on_next_tick(io, f):            // io.ready starts empty
    append(io.ready, f)
function run_once(io):
    n = 0
    while len(io.ready) > 0 and n < MAX_PER_TURN:
        f = pop_front(io.ready)
        call(f)                          // may append more: they run in this same turn
        n += 1
    if len(io.ready) > 0:
        submit_and_wait(io, 0)           // only look: there is still work here
    else:
        submit_and_wait(io, NEXT_TIMER)
// counted, chains of 5 steps: 5x fewer system calls
// without MAX_PER_TURN a callback that queues itself again would starve the I/O
```

## tigerbeetle-121 — Pay for durability only where and when it is required

### Generic form
Before:
```text
function write_checkpoint(db):
    for b in db.dirty:
        write(db.data, b)
        sync(db.data)                    // for each block
    write(db.cache_file, db.cache)
    sync(db.cache_file)                  // although it can be computed again
```
After:
```text
function write_checkpoint(db):
    for b in db.dirty:                   // to free places: the old checkpoint must stay readable
        write(db.data, b)
    sync(db.data)                        // once, before the block that points to them
    write(db.data, header_with_checksum(db.dirty))
    sync(db.data)
    write(db.cache_file, db.cache)       // no sync: it has a checksum and is rebuilt if that fails
// counted, 3 blocks: 2 instead of 4 syncs; timed, NVMe: a sync takes 2 ms, so 3 of them 6.0 and 2
// of them 3.95 ms
```

## tigerbeetle-123 — Embed completion state in the caller and queue it intrusively

### Generic form
Before:
```text
function read_async(io, fd, buf, ctx, callback):
    op = {fd: fd, buf: buf, ctx: ctx, callback: callback}        // allocated for each operation
    start(io, op)
function on_complete(io, op, result):
    call(op.callback, op.ctx, result)    // which may start one that completes at once, and so on
```
After:
```text
function read_async(io, op, fd, buf, callback):  // op: a field inside the caller's own object
    op.fd = fd
    op.buf = buf
    op.callback = callback
    op.next = none
    start(io, op)
function on_complete(io, op, result):    // io.first and io.last start as none
    op.result = result
    op.next = none
    if io.last == none:
        io.first = op
    else:
        io.last.next = op
    io.last = op
function run_completed(io):
    while io.first != none:
        op = io.first
        io.first = op.next               // before the callback: it may use op again
        if io.first == none:
            io.last = none
        call(op.callback, op, op.result) // finds its owner from the address of op
// no allocation per operation, and a chain of 100,000 no longer overflows the stack
// the owner must neither move nor go away while op is on its way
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

## tigerbeetle-129 — Persist metadata as one shared append-only log, kept small

### Generic form
Before:
```text
function save_catalogue(c, change):
    apply(c.tables, change)
    write_all(c.file, c.tables)          // all of it for each change
```
After:
```text
function save_catalogue(c, change):      // change: {op: "insert" or "remove", table}
    apply(c.tables, change)
    append(c.block, change)
    if len(c.block) == PER_BLOCK:
        append(c.log, c.block)           // written once, never changed
        c.block = []
    if len(c.log) * PER_BLOCK > 2 * c.tables.size + 4 * PER_BLOCK:
        compact(c)
function compact(c):                     // or a few blocks at a time, to avoid the long pause
    old = c.block                        // these changes are part of c.tables already
    c.log = []
    c.block = []
    for t in values(c.tables):
        append(c.block, {op: "insert", table: t})
        if len(c.block) == PER_BLOCK:
            append(c.log, c.block)
            c.block = []
// simulated, 3,000 changes in a catalogue of about 200 tables: 4,544 instead of 563,132 entries
// written
// the block that is not full yet must be written with each checkpoint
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

## tigerbeetle-131 — Reserve allocation ranges up front, in a fixed order

### Generic form
Before:
```text
function run_jobs(space, jobs):
    for each_step in interleave(jobs):   // which job gets which block depends on their speed
        each_step.block = take_free(space)
```
After:
```text
function run_jobs(space, jobs):          // jobs in the same order on every machine
    for j in jobs:
        j.blocks = []
        for i in 0..j.most:              // an upper limit that is known before
            append(j.blocks, take_free(space))
    for each_step in interleave(jobs):
        each_step.block = pop_front(each_step.job.blocks)
    for j in jobs:                       // when all are done, again in this order
        for b in j.blocks:
            give_back(space, b)
// counted over 200 random orders of the same three jobs: 1 instead of 200 different results, so the
// machines can work in parallel and still agree
// blocks that are reserved and not used are missing for others until the end; the limit must be a
// true upper limit
```

## tigerbeetle-132 — Grow LSM levels purely exponentially with disjoint tables everywhere

### Generic form
Before:
```text
function flush(t, memory):
    t.fresh.unshift(sorted_file(memory))         // files with overlapping keys, merged later, 4 at a time
function find(t, key):
    for f in t.fresh:                    // each of them may hold the key
        v = f.search(key)
        if v != none:
            return v
    for level in t.levels:
        f = file_for(level, key)
        if f != none and f.search(key) != none:
            return f.search(key)
    return none
```
After:
```text
function flush(t, memory):
    t.levels[0] = merge(t.levels[0], memory)     // rewrites only the files whose keys overlap; memory wins
function largest(level):                 // the number of files in a level
    return 8 ** (level + 1)
function find(t, key):
    for level in t.levels:               // in each level the files do not overlap: one at most
        f = file_for(level, key)
        if f != none:
            v = f.search(key)
            if v != none:
                return v
    return none
// counted for a missing key, 3 levels and 4 fresh files: 3 instead of 7 files searched
// each flush has to wait for its merge: spread the merging evenly over the writes, or they stall
```

## tigerbeetle-134 — Coalesce under-filled tables, but only when it matters

### Generic form
Before:
```text
function choose_input(level, first):
    return [first]                       // tables that are a tenth full stay as they are
```
After:
```text
function choose_input(level, i):         // level.tables lie side by side in the order of keys
    list = [level.tables[i]]
    if len(level.tables) + 1 < level.max_tables:
        return list                      // there is room: rewriting more would be wasted now
    rows = level.tables[i].rows
    k = i + 1
    while k < len(level.tables) and rows + level.tables[k].rows <= MAX_ROWS:
        rows += level.tables[k].rows
        append(list, level.tables[k])
        k += 1
    return list
// simulated, small tables come and go: the level holds 53 instead of 818 tables, 30 instead of 21%
// full, for 12 extra rows rewritten per step
```

## tigerbeetle-137 — Publish structural changes by snapshot number, not by buffering

### Generic form
Before:
```text
function finish_merge(m, old, new):
    lock(m.mutex)                        // all changes are collected until the merge has ended
    for t in old:
        remove(m.tables, t)
    extend(m.tables, new)
    unlock(m.mutex)
```
After:
```text
function replace(m, op, old, new):       // at any time during the merge that is called op
    if new != none:
        new.from = op                    // seen by readers of op and later
        new.until = LAST
        append(m.tables, new)
    if old != none:
        old.until = op - 1
function finish_merge(m, op):
    m.visible = op                       // now, in one step
function tables_for(m, snapshot):        // a reader takes snapshot = m.visible and keeps it
    out = []
    for t in m.tables:
        if t.from <= snapshot and snapshot <= t.until:
            append(out, t)
    return out
function drop_old(m, oldest):            // oldest: the lowest snapshot of a reader, or m.visible
    keep = []
    for t in m.tables:
        if t.until >= oldest:
            append(keep, t)
    m.tables = keep
// simulated, 400 runs with readers at every point of 7 merges: each reader sees all keys exactly
// once; nothing has to be collected until the end of a merge
```

## tigerbeetle-138 — Make redundant copies byte-identical, and keep as few as you need

### Generic form
Before:
```text
function write_root(d, root):
    for i in 0..4:
        root.copy = i                    // inside the checksum: four different blocks
        root.sum = checksum(root)
        write(d, i, root)
```
After:
```text
function write_root(d, root):
    root.sum = checksum(root)            // of everything but the number of the copy
    for i in 0..COPIES:
        write(d, i, root)                // the same bytes
function read_root(d):
    best = none
    for i in 0..COPIES:
        r = read(d, i)
        if r != none and r.sum == checksum(r):
            if best == none or r.version > best.version:
                best = r
    return best                          // then repair the copies that differ from it
// counted, 4 copies: 1 instead of 4 checksums, one buffer instead of 4; a crash during any of the
// writes leaves a valid root
// write the copies one after the other with a sync between, so that one old or new copy survives
```

## tigerbeetle-139 — Alternate the order of paired writes to distant regions

### Generic form
Before:
```text
function append_entry(d, header, body):
    write_at(d, d.header_at, header)
    write_at(d, d.body_at, body)         // the disk travels there and back for each entry
    d.header_at += len(header)
    d.body_at += len(body)
```
After:
```text
function append_entry(d, header, body):  // d.odd starts as false
    if d.odd:
        write_at(d, d.body_at, body)     // the head is still here from the last time
        write_at(d, d.header_at, header)
    else:
        write_at(d, d.header_at, header)
        write_at(d, d.body_at, body)
    d.odd = not d.odd
    d.header_at += len(header)
    d.body_at += len(body)
// simulated: half the way for the head of a rotating disk; next to nothing on flash
// recovery must cope with either of the two missing after a crash
```

## tigerbeetle-140 — Bisect failed large reads, then continue sequentially

### Generic form
Before:
```text
function read_what_is_left(f, from, to): // the large read has failed
    good = []
    for s in from..to:
        b = read_sectors(f, s, 1)        // thousands of small reads for one bad sector
        if b != FAILED:
            append(good, s)
    return good
```
After:
```text
function read_what_is_left(f, from, to): // from < to
    good = []
    at = from
    size = to - from
    while at < to:
        size = min(size, to - at)
        if read_sectors(f, at, size) != FAILED:
            for s in at..at + size:
                append(good, s)
            at += size
            size = size * 2              // clean again: larger steps
        else if size == 1:
            at += 1                      // this one is lost; bad ones come in groups: stay small
        else:
            size = floor(size / 2)
    return good
// simulated, 4,096 sectors with one bad group of 1-8: 100x fewer reads
// a failing read may take seconds: set a limit for the whole attempt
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
function add(b, x):
    append(b.items, x)
function on_timer(b):                    // every 10 ms, full or not
    if len(b.items) > 0:
        send_batch(b, b.items)
        b.items = []
```
After:
```text
function add(b, x, now):                 // b.due starts at INFINITY
    append(b.items, x)
    if len(b.items) == 1:
        b.due = now + MAX_WAIT           // counts from the first one
    if len(b.items) == MAX_ITEMS:
        flush(b)                         // full: nothing to wait for
function on_timer(b, now):
    if now >= b.due:
        flush(b)
function flush(b):
    items = b.items
    b.items = []
    b.due = INFINITY
    if len(items) > 0:
        send_batch(b, items)
// simulated, batches of at most 100: the wait 5 ms -> 0.5 ms at 100 items per ms, for 10x more batches
// with little traffic each item waits for MAX_WAIT: take it from what the user may notice
```

## tigerbeetle-143 — Let callers encode straight into the send buffer

### Generic form
Before:
```text
function submit(client, items):
    for x in items:
        append(client.waiting, copy_of(x))
    message = new_message()
    for x in client.waiting:
        encode(message, x)               // the second copy
    client.waiting = []
    send(client, message)
```
After:
```text
function acquire(client, n):             // none: too many, or no free message
    if n > MAX_ITEMS:
        return none
    client.message = take_message(client)
    return client.message                // the caller writes its items right into it
function submit(client, message, n):
    message.count = n
    send(client, message)                // belongs to the client until the answer is there
// counted: each item written 1 instead of 2 times; timed: handing on a body of 64 KB instead of
// copying it 31 to 111x faster than formatting and copying, no gain below 1 KB
// for callers that already have a full batch; many small callers still need something that collects
```

## tigerbeetle-147 — Push back through TCP by leaving messages unread

### Generic form
Before:
```text
function on_input(c):
    m = parse(c.buffer)
    while m != none:
        if not handle(m):
            drop(m)                      // no free place to write it: the sender sends it again
        consume(c.buffer, m.size)
        m = parse(c.buffer)
```
After:
```text
function on_input(c):
    c.paused = false
    m = parse(c.buffer)
    while m != none:
        if not can_take(m.kind):
            c.paused = true              // it stays in the buffer, and nothing more is read: the
            c.waits_for = m.kind         // window of TCP fills and slows the sender
            stop_reading(c)
            return
        handle(m)
        consume(c.buffer, m.size)
        m = parse(c.buffer)
    start_reading(c)
function on_free_place(all, kind):
    for c in all:
        if c.paused and c.waits_for == kind:
            on_input(c)                  // checks once more: another one may have been faster
// simulated, 200 messages, 50 of them wait for a place to be written: 0 instead of 138 are dropped
// and sent again, and the order is kept
// everything behind that message waits, too: use it only for short waits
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

## tigerbeetle-149 — Deliver messages to yourself immediately

### Generic form
Before:
```text
function send_message(n, to, m):
    transport_send(n, to, m)             // also to itself: comes back in the next turn
```
After:
```text
function send_message(n, to, m):         // n.own starts empty, n.in_handler as false
    if to != n.id:
        transport_send(n, to, m)
        return
    append(n.own, m)
    if not n.in_handler:
        drain(n)
function on_message(n, m):
    n.in_handler = true
    handle(n, m)                         // may send to itself: not called from inside itself
    n.in_handler = false
    drain(n)
function drain(n):
    while len(n.own) > 0:
        n.in_handler = true
        handle(n, pop_front(n.own))      // may add more: this loop goes on until all are done
        n.in_handler = false
// counted: no turn of the loop for a message to itself instead of one each
// order changes on purpose: it comes before whatever the network has already queued
```

## tigerbeetle-151 — Cap message size by the head-of-line latency it causes

### Generic form
Before:
```text
MESSAGE_MAX = 4194304                    // bytes; as large as throughput tests liked it
function longest_wait_ms(link_bits):
    return MESSAGE_MAX * 8 * 1000 / link_bits
```
After:
```text
function message_max(link_bits, wait_ms):        // how long may one message block the next one?
    n = link_bits / 8 * wait_ms / 1000
    size = 65536                         // below this the headers and calls cost too much
    while size * 2 <= n:
        size = size * 2
    return size
// computed for 1 Gbit/s: a message of 4 MiB blocks the link for 34 ms, 2 MiB for 17 ms
// with a limit of 20 ms this gives 2 MiB; measure that throughput has levelled off there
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

## tigerbeetle-155 — Benchmark with realistic arrivals, keys and configuration

### Generic form
Before:
```text
function run(server, n):
    times_taken = []
    for i in 0..n:                       // the next question waits for the answer: in a pause nobody asks
        t = server.now()
        server.ask(key(i))
        append(times_taken, server.now() - t)
    return times_taken
```
After:
```text
function run(server, n, per_ms, random): // random(): 0 <= x < 1
    times_taken = []
    due = server.now()
    for i in 0..n:
        due += -log(1 - random()) / per_ms       // clients come when they like
        server.wait_until(due)           // does nothing if the server is behind
        server.ask(skewed_key(random()))
        append(times_taken, server.now() - due)  // from the moment at which the client wanted it
    return times_taken
// simulated: 0.1 ms for an answer, every 1,000th takes 100 ms, 2 questions in a ms:
// 99 of 100 answers within 97 ms; the closed loop reports 0.1 ms
// in a real test many clients at once; keep one simple test as well, to compare over the years
```

## tigerbeetle-157 — Microbenchmark each data-structure choice with optimizer barriers and robust estimates

### liquid-dsp b9de9d403 2008-10-29 · `src/fft/bench/fft_benchmark.h` · `fft_bench`
Signal: a performance-critical transform with no benchmark that times repeated calls across input sizes.
Source: https://github.com/jgaeddert/liquid-dsp/commit/b9de9d403 (MIT)
Before:
```c
/* no benchmark for the FFT */
BENCHMARKS = \
	src/modem/bench/modem_benchmark.h \
	src/nco/bench/nco_benchmark.h
```
After:
```c
void fft_bench(struct rusage *_start, struct rusage *_finish,
               unsigned long int *_num_iterations,
               unsigned int _n, int _direction)
{
    float complex x[_n], y[_n];
    memset(x, 0, _n*sizeof(float complex));
    fftplan p = fft_create_plan(_n, x, y, _direction);

    unsigned long int i;
    getrusage(RUSAGE_SELF, _start);
    for (i=0; i<(*_num_iterations); i++)
        fft_execute(p);
    getrusage(RUSAGE_SELF, _finish);

    fft_destroy_plan(p);
}

void benchmark_fft_4   FFT_BENCH_API(4,  FFT_FORWARD)
void benchmark_fft_16  FFT_BENCH_API(16, FFT_FORWARD)
void benchmark_fft_10  FFT_BENCH_API(10, FFT_FORWARD)
```

### liquid-dsp 4391bec73 2026-10-04 · `src/buffer/bench/window_push_benchmark.c` · `window_write_bench`
Signal: a buffer bulk-write routine that is performance-sensitive but has only per-element benchmarks or none at all.
Source: https://github.com/jgaeddert/liquid-dsp/commit/4391bec73 (MIT)
Before:
```c
/* no benchmark for windowcf_write() */
```
After:
```c
float window_write_bench(unsigned long num_iterations, unsigned int _n)
{
    windowcf w = windowcf_create(_n);
    float complex * buf = (float complex*)malloc(960*sizeof(float complex));
    memset(buf, 0x00, 960*sizeof(float complex));

    unsigned long int i, n = 1 + (num_iterations / (521 + 761 + 331 + 960));
    liquid_timer timer = liquid_timer_create(LIQUID_TIMER_RUSAGE);
    for (i=0; i<n; i++) {
        windowcf_write(w, buf, 521);
        windowcf_write(w, buf, 761);
        windowcf_write(w, buf, 331);
        windowcf_write(w, buf, 960);
    }
    float extime = liquid_toc(timer);
    free(buf);
    windowcf_destroy(w);
    return extime;
}
```

## tigerbeetle-160 — Build span tracing in, at zero cost when off

### Generic form
Before:
```text
function commit(t, op):
    if t.on:
        append(t.spans, ["begin", "commit", t.now()])
    apply(op)
    if t.on:
        append(t.spans, ["end", "commit", t.now()])
```
After:
```text
TRACING = false                          // set when the program is built
function commit(t, op):
    if TRACING:                          // the compiler drops both blocks
        append(t.spans, ["begin", "commit", t.now()])
    apply(op)
    if TRACING:
        append(t.spans, ["end", "commit", t.now()])
// timed: 1.4 to 2x faster than a flag that is off (0.2 to 0.5 ns less for a request with 1 point), no
// difference with 8 points; so a run-time flag is the better choice nearly everywhere
```

## tigerbeetle-161 — Split event-loop time into kernel wait and callback CPU

### Generic form
Before:
```text
function turn(loop):
    events = wait(loop)
    for e in events:
        start = clock()
        e.run()
        loop.busy += clock() - start
```
After:
```text
function turn(loop):                     // loop.mark: time at which the last turn ended
    events = wait(loop)
    t = clock()
    loop.idle += t - loop.mark           // inside the system
    for e in events:
        e.run()
    loop.mark = clock()
    loop.busy += loop.mark - t           // everything outside
// timed: with one reading as an end and a start 1.9x faster around 5 ns of work, 1.3x around 60 ns;
// counted: two readings for a turn instead of two for each event
```

## tigerbeetle-162 — Log only slow sections, with a stack trace

### Generic form
Before:
```text
function timed(name, work):
    t = now()
    work()
    write_log(text("$ took $", name, now() - t))         // thousands of lines that say nothing
```
After:
```text
function timed(name, work, limit):
    t = now()
    work()
    d = now() - t
    if d >= limit:
        write_log(text("$ took $", name, d))
// counted, 10,000 sections of which 12 are slow: 12 lines instead of 10,000
// also count the calls, or nobody knows whether 12 is many; a stack trace here needs a rate limit
```

## tigerbeetle-163 — Keep metrics and logging overhead bounded

### Generic form
Before:
```text
function count(m, name, n):
    m.socket.send(name + ":" + n + "|c") // a packet and a text for each event
```
After:
```text
NAMES = ["reads", "writes", "misses"]
function count(m, which, n):             // which: a number known when the program is built
    m.values[which] += n                 // m.values: 0 for each name
function on_timer(m):                    // every 10 seconds
    if m.sending:
        m.skipped += 1                   // do not wait and do not queue; the sums are still right
        return
    text = ""
    for i in 0..length(NAMES):
        if m.values[i] > 0:
            text = text + NAMES[i] + ":" + m.values[i] + "|c "
            m.values[i] = 0
    if text != "":
        m.sending = true                 // false again when the packet is out
        m.socket.send(text)
// counted for 1,000,000 events in 10 seconds: 1 instead of 1,000,000 packets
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
