# Before/after examples for kafka cards (59 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## kafka-NNN /{p=1;print;next} /^## /{p=0} p' kafka.md

## kafka-002 — Know the real cost of each collection operation

### Generic form
Before:
```text
function remove_all(items, unwanted):
    out = []
    for x in items:
        if not contains(unwanted, x): out.append(x)      // scans the whole list
    return out
```
After:
```text
function remove_all(items, unwanted):
    if len(unwanted) <= 64: return remove_by_scan(items, unwanted)
    gone = sort(unwanted)
    out = []
    for x in items:
        if binary_search(gone, x) < 0: out.append(x)
    return out
// 5.3-5.7x for 2,048 integers removed from 2,048, 2.9-3.1x with a hash set in place of the sorted copy
// at 64 the scan of a flat integer array won: 0.33-0.37x sorted, 0.1x hash set
```

## kafka-006 — Check, register on all keys, check again (not once per key)

### Generic form
Before:
```text
function wait_for(op, keys):
    if op.try_complete(): return             // looks at every key
    for k in keys:
        watchers[k].append(op)
        if op.try_complete(): return         // once per key: quadratic
```
After:
```text
function wait_for(op, keys):
    if op.try_complete(): return
    for k in keys: watchers[k].append(op)    // each append under the lock of its list
    op.try_complete()                        // needed: the condition may have come true before the last append
// 31x for 200 keys, 3x for 4. try_complete() must act only once, whoever calls it (an atomic flag)
// an operation that completes early is now on more lists: the watchers must drop finished ones
```

## kafka-007 — Scan for expired items only when the earliest deadline could have passed

### Generic form
Before:
```text
function expire(items, now):         // items: map from id to deadline
    out = []
    for id in items.keys_sorted():
        if items.get(id) <= now: out.append(id)
    for id in out: items.remove(id)
    return out
```
After:
```text
earliest = [INF]                     // never later than the real minimum
function track(items, id, deadline):
    items.put(id, deadline)
    earliest[0] = min(earliest[0], deadline)
function expire(items, now):
    out = []
    if now < earliest[0]: return out           // the common call
    m = INF
    for id in items.keys_sorted():
        if items.get(id) <= now: out.append(id)
        else: m = min(m, items.get(id))
    for id in out: items.remove(id)
    earliest[0] = m
    return out
// 14-15x with 16 items, 4-8x with 512, with few calls finding something due
// removing or extending an item may leave the bound too early: one wasted scan, never a missed item
```

## kafka-008 — Least-loaded selection: sort once for a single pass, use a heap for repeated picks

### Generic form
Before:
```text
function f(items, bins):             // give each item to the least-loaded bin
    load = array(bins);  owner = []
    for x in items:
        k = 0
        for b in 1..bins:              // scan all bins per item
            if load[b] < load[k]: k = b
        load[k] += x;  owner.append(k)
    return owner
```
After:
```text
function f(items, bins):
    h = [(0, b) for b in 0..bins]      // min-heap of (load, bin)
    owner = []
    for x in items:
        (load, b) = h[0];  t = (load + x, b)
        i = 0                              // replace the top and sift down once
        while 2*i+1 < bins:
            c = 2*i+1
            if c+1 < bins and h[c+1] < h[c]: c += 1
            if t <= h[c]: break
            h[i] = h[c];  i = c
        h[i] = t;  owner.append(b)
    return owner
// 2x at 16 bins, 6x at 100; with 4 bins the scan was faster (0.8x)
```

## kafka-009 — Closed-form quota assignment with a fast path for the homogeneous case

### Generic form
Before:
```text
function quotas(items, m):           // deals the items one at a time to the least loaded member
    load = array(m, 0)
    for i in 0..items:
        best = 0
        for k in 1..m:
            if load[k] < load[best]: best = k
        load[best] += 1
    return load
```
After:
```text
function quotas(items, m):           // m is at least 1
    load = []
    for k in 0..m:
        q = items / m                // integer division
        if k < items % m: q += 1     // the first ones take the remainder
        load.append(q)
    return load
// 30-35x with 20 members, 90-117x with 2,000, against a heap of loads
// only when every member may take every item
```

## kafka-010 — Store per-group facts at the group, not per member

### Generic form
Before:
```text
function assign(topics, members):
    out = []
    for t in topics:
        for p in t.parts: out.append([p, candidates(t, members)])     // the same answer for every part
    return out
```
After:
```text
function assign(topics, members):
    out = []
    for t in topics:
        c = candidates(t, members)           // a fact about the topic; its parts share one copy
        for p in t.parts: out.append([p, c])
    return out
// 98-161x for 20 topics of 200 parts and 100 members: close to one computation in 200
```

## kafka-011 — Sort once, then sweep or two-pointer walk

### Generic form
Before:
```text
function f(intervals):               // union of closed intervals
    out = []
    for (s, e) in intervals:
        i = 0
        while i < length(out):             // rescan after every merge
            (a, b) = out[i]
            if a <= e and s <= b:
                s = min(s, a);  e = max(e, b);  out.pop(i);  i = 0
            else: i += 1
        out.append((s, e))
    sort(out)
    return out
```
After:
```text
function f(intervals):
    sort(intervals)                        // by start
    out = []
    for (s, e) in intervals:
        if out and s <= out[-1][1]:        // out[-1]: last merged interval
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else: out.append((s, e))
    return out
// closed intervals: touching ends merge; for half-open keep one convention throughout
// about 3x at 100 intervals, 30x at 1000; no gain at 10
```

## kafka-012 — Minimal-movement (sticky) assignment that reports "unchanged"

### Generic form
Before:
```text
function assign(items, workers):
    for i in 0..len(items): items[i].owner = workers[i % len(workers)]
    return true                              // always reported as changed
```
After:
```text
function assign(items, workers):             // returns whether anything moved
    quota = floor(len(items) / len(workers))
    extra = len(items) % len(workers)        // this many workers may have one more
    load = map()
    for w in workers: load.set(w, 0)
    homeless = []
    for it in items:                         // first pass: stay where possible
        if load.has(it.owner) and has_room(load, it.owner): take(load, it, it.owner)
        else: homeless.append(it)
    j = 0
    for it in homeless:
        while not has_room(load, workers[j]): j += 1
        take(load, it, workers[j])
    return len(homeless) > 0
// has_room: n < quota, or n == quota and extra > 0; take: adds 1 to the load, extra -= 1 when n was quota
// 11 workers instead of 10: 90 of 1,000 items move, not 900. The computation itself runs at 0.7-0.86x
// the loads are equal here (quota or quota + 1); allow more difference only up to a limit
```

## kafka-013 — Remember a failed search and resume from a cursor

### Generic form
Before:
```text
function place(items, m):            // each item goes to the first member with the lowest load
    load = array(m, 0); out = []
    for i in 0..items:
        best = 0
        for k in 1..m:
            if load[k] < load[best]: best = k
        load[best] += 1
        out.append(best)
    return out
```
After:
```text
function place(items, m):            // m is at least 1
    load = array(m, 0); out = []
    level = 0; k = 0                 // no member before k has load == level
    for i in 0..items:
        while load[k] != level:
            k += 1
            if k == m:               // nobody is left at this level: remember it, start the next
                level += 1
                k = 0
        load[k] += 1
        out.append(k)
    return out
// 23x with 20 members, 2,500x with 2,000, against a rescan from the lowest level
// restart level and cursor whenever a load can go down
```

## kafka-014 — Fair, load-aware selection: weighted random over a cumulative table, per-destination cursors

### Generic form
Before:
```text
t = random(0 .. total)
s = 0
for i in 0..n:
    s += weight[i]
    if s > t: return i
```
After:
```text
// after weights change: cum[i] = weight[0] + ... + weight[i]
t = random(0 .. total)
return first i with cum[i] > t       // binary search
```

## kafka-015 — Match the access path to the question: point get, bounded range, range clear

### Generic form
Before:
```text
function range_sum(map, first, last):        // keys first to last, some of them missing
    s = 0
    for k in first..=last:
        v = map.get(k)                       // a search from the top per key
        if v != null: s += v
    return s
```
After:
```text
function range_sum(map, first, last):
    s = 0
    it = map.seek(first)                     // one search, then neighbours
    while it.valid() and it.key() <= last:
        s += it.value()
        it.next()
    return s
// 35x for a range read from an ordered tree
// for a single known key a plain get is right: seek and get took the same time (0.97-1.12x)
```

## kafka-017 — Size and resize hash tables correctly

### Generic form
Before:
```text
function build(keys):
    t = new_table(16)
    for k in keys:
        if t.count > 0.75 * length(t.head):
            old = t;  t = new_table(2 * length(old.head))
            for e in old.head:
                while e is not none: insert(t, e.key);  e = e.next     // hash, search, allocate again
        insert(t, k)
    return t
```
After:
```text
function build(keys):
    t = new_table(max(16, next_power_of_two(ceil(length(keys) / 0.75))))
    for k in keys: insert(t, k)            // no growth on the way
    return t
function grow(t):                      // when the count was not known
    big = new_table(2 * length(t.head))
    for e in t.head:
        while e is not none:               // move the nodes; keys are unique, so no search
            next = e.next;  b = hash64(e.key) & (length(big.head) - 1)
            e.next = big.head[b];  big.head[b] = e;  e = next
    big.count = t.count
    return big
// presizing gave 2.4-3.2x, relinking alone 1.1-1.3x; cap a count that comes from outside
```

## kafka-018 — Bound worst-case complexity before doing exact work on untrusted input

### Generic form
Before:
```text
function to_int64(mantissa, exponent):       // the text "7e1000000000" reaches this too
    big = big_integer(mantissa) * big_power_of_10(exponent)
    if big > MAX_INT64: return null
    return big
```
After:
```text
function to_int64(mantissa, exponent):       // mantissa: an integer, not 0; exponent >= 0
    if exponent > 18: return null            // 10^19 does not fit, whatever the mantissa is
    big = big_integer(mantissa) * big_power_of_10(exponent)
    if big > MAX_INT64: return null
    return big
// 7e5000: 460 us before, a few ns after; nothing lost for 7e3
// handle a zero mantissa first: 0e30 is 0
```

## kafka-019 — Integer, overflow-safe midpoint in binary search, with invariants preserved

### Generic form
Before:
```text
function f(a, x):                    // first index with a[i] >= x
    lo = 0;  hi = length(a)
    while lo < hi:
        mid = floor((lo + hi) / 2.0)       // to floating point and back
        if a[mid] < x: lo = mid + 1
        else: hi = mid
    return lo
```
After:
```text
function f(a, x):
    lo = 0;  hi = length(a)
    while lo < hi:
        mid = lo + ((hi - lo) >> 1)        // cannot overflow
        if a[mid] < x: lo = mid + 1
        else: hi = mid
    return lo
// a loop that sets lo = mid must round up instead: lo + ((hi - lo + 1) >> 1), or it never ends
// 2.6-5x from 8 to 100k entries; compilers turn an integer (lo + hi) / 2 into a shift anyway
```

## kafka-023 — Stream, don't materialize, and stop as soon as the answer is known

### Generic form
Before:
```text
function first_at_least(bytes, target):
    values = []
    p = 0
    while p < len(bytes):
        (v, p) = decode_varint(bytes, p)
        values.append(v)
    for i in 0..len(values):
        if values[i] >= target: return i
    return none
```
After:
```text
function first_at_least(bytes, target):
    p = 0
    i = 0
    while p < len(bytes):
        (v, p) = decode_varint(bytes, p)
        if v >= target: return i
        i += 1
    return none
// 4,096 values: about 200x when the answer is at 1%, 10-11x at 50%
// still 1.5-1.8x when the last value is the answer, because no list is built
```

## kafka-024 — Pass bytes through untouched when nothing needs to change

### Generic form
Before:
```text
function forward(message, new_offset, out):  // message = 8-byte offset, then records
    records = decode_records(message[8..])
    out.append_u64(new_offset)
    for r in records: encode_record(r, out)
```
After:
```text
function forward(message, new_offset, out):
    out.append_u64(new_offset)
    if message.format == out.format:         // nothing in the records has to change
        out.append(message[8..])
        return
    for r in decode_records(message[8..]): encode_record(r, out)
// 48-53x when every message can pass through, 2.2x when half can, a tie when none can
// passing through skips the checks that decoding made: verify a checksum if the sender is not trusted
```

## kafka-027 — Skip no-op writes, empty items and repeated transitions; scope follow-up work to what changed

### Generic form
Before:
```text
function checkpoint(store, offsets):
    for p in 0..len(offsets):
        store[p] = serialize(p, offsets[p])
```
After:
```text
last = []                                    // value written last per partition
function checkpoint(store, offsets):
    while len(last) < len(offsets):
        append(last, none)
    for p in 0..len(offsets):
        if offsets[p] != last[p]:
            store[p] = serialize(p, offsets[p])
            last[p] = offsets[p]
// 40x when 10 of 1,000 entries moved
// needs a single writer: another process changing the store makes "last" wrong
```

## kafka-035 — One file or store write per batch, not per item; throttle checkpoints by change volume

### Generic form
Before:
```text
function commit(offsets, changes, file):
    for c in changes:
        put(offsets, c.key, c.value)
        write_file(file, serialize(offsets)) // the whole file again for each change
```
After:
```text
function commit(offsets, changes, file):
    if len(changes) == 0:
        return
    for c in changes:
        put(offsets, c.key, c.value)
    write_file(file, serialize(offsets))     // once per batch
// 20x for 20 changes in a file of 200 entries, without counting the disk
// differs: a crash inside the batch leaves the old file, not a half-applied one
```

## kafka-039 — One lock acquisition and one wake-up per batch

### Generic form
Before:
```text
for t in tasks:
    queue.push(t)
    semaphore.release(1)      // possible kernel call each time
```
After:
```text
if tasks is empty: return
for t in tasks:
    queue.push(t)
// more permits than workers would only cause empty wake-ups
// workers drain the queue until it is empty before sleeping
semaphore.release(min(tasks.count, worker_count))
```

## kafka-042 — Lease blocks of identifiers from a central allocator

### Generic form
Before:
```text
function next_id(shared): return shared.counter.fetch_add(1)
```
After:
```text
function next_id(shared, local):             // local.next = local.end = 0 at first
    if local.next == local.end:
        local.next = shared.counter.fetch_add(1000)
        local.end = local.next + 1000
    id = local.next
    local.next += 1
    return id
// 8 threads: 24-25x with blocks of 1,000; one thread: 3x with blocks of 100
// ids are no longer in time order, and the rest of a block is lost when its owner stops
```

## kafka-043 — Debounce bursts of triggers into one expensive reaction

### Generic form
Before:
```text
function on_change(s, now):
    rebuild(s)                           // 50 changes in a row: 50 rebuilds
```
After:
```text
function on_change(s, now):              // s.dirty starts as false
    if not s.dirty:
        s.dirty = true
        s.latest = now + MAX_DELAY       // or a steady stream would put it off for ever
    s.due = min(now + QUIET, s.latest)
    set_timer(s, s.due)
function on_timer(s, now):               // if rebuild writes a file: at shutdown with now = s.due
    if s.dirty and now >= s.due:
        s.dirty = false                  // before the work: it may cause new changes
        rebuild(s)
// simulated: 25x fewer rebuilds, at most 50 ms late
// a single change waits for QUIET as well: not if somebody waits for the result
```

## kafka-044 — Renumber entities to dense integers and keep per-entity data in primitive arrays

### Generic form
Before:
```text
function total_load(moves, load_of):           // load_of: hash map from broker name to load
    s = 0
    for m in moves: s += load_of.get(m.from) - load_of.get(m.to)
    return s
```
After:
```text
function number(names):              // once: name -> 0, 1, 2, ...
    id_of = map()
    for n in names:
        if not id_of.has(n): id_of.put(n, id_of.size_now())
    return id_of
function total_load(moves, load):    // moves hold ids; load is a plain array
    s = 0
    for m in moves: s += load[m.from] - load[m.to]
    return s
// 28-34x when the events already carry ids; 3.2x when each event's name is first looked up for four attributes
// renumber when the set of names changes
```

## kafka-046 — Use variable-length integers and zero-cost optional fields in serialized formats

### Generic form
Before:
```text
for v in values:                 // mostly small, unsigned
    write_u64(out, v)            // always 8 bytes
```
After:
```text
for v in values:                 // 7 bits per byte, low bits first
    while v >= 128:
        out.push((v & 127) | 128)    // high bit: more bytes follow
        v = v >> 7
    out.push(v)

read(in):
    v = 0; shift = 0
    loop:
        b = in.next()            // fail if the input ends here
        v = v | ((b & 127) << shift)     // v and the shift are 64-bit
        if b < 128: return v
        shift = shift + 7        // fail if it exceeds 63
```

## kafka-047 — Store positions relative to a base, so inner data never changes and only a fixed header field is patched

### Generic form
Before:
```text
function assign_offsets(batch, base):
    for i in 0..len(batch.records):
        batch.records[i].offset = base + i   // touches, and may have to recompress, every record
function offset_of(batch, i):
    return batch.records[i].offset
```
After:
```text
function assign_offsets(batch, base):        // records[i].delta = i, written once by the producer
    batch.base = base
function offset_of(batch, i):
    return batch.base + batch.records[i].delta
// 56x or more for 500 plain records, far more when the block is compressed
// reading ran at 0.7x (one addition per record)
```

## kafka-049 — Order composite keys so the dominant operation touches one contiguous range

### Generic form
Before:
```text
// ordered store; key = (time, owner): grouped by time
function delete_owner(store, owner):
    for k, v in store:                       // reads everything
        if k.owner == owner:
            remove(store, k)
```
After:
```text
// key = (owner, time): all entries of one owner are neighbours
function delete_owner(store, owner):
    k = seek(store, {owner: owner, time: MIN_TIME})
    while k != none and k.owner == owner:
        next = next_key(store, k)
        remove(store, k)
        k = next
// 150-160x for reading one of 200 owners in 200,000 entries
// queries by time alone now read everything; a second index costs a write per change
```

## kafka-051 — Flatten value objects: hold primitive fields directly instead of wrapping another object

### Generic form
Before:
```text
function make_offset(topic, part, pos):
    return {partition: {topic: topic, part: part}, pos: pos}         // two objects, one hop
function same_place(a, b):
    return a.partition.part == b.partition.part and a.partition.topic == b.partition.topic
```
After:
```text
function make_offset(topic, part, pos):
    return {topic: topic, part: part, pos: pos}          // one object, no hop
function same_place(a, b):
    return a.part == b.part and a.topic == b.topic
// creating: 22 ns -> under 1 ns; comparing 100,000 in random order: 2.2x
// no gain if many objects share one inner object: then the reference saves memory
```

## kafka-055 — Return views of collections instead of materializing unions, translations, sublists or defensive copies

### Generic form
Before:
```text
function count_known(sets, queries):
    all = new set
    for s in sets: all.insert_all(s)         // copies every element
    n = 0
    for q in queries:
        if all.contains(q): n += 1
    return n
```
After:
```text
function count_known(sets, queries):
    n = 0
    for q in queries:
        for s in sets:                       // the union as a view: ask each part
            if s.contains(q):
                n += 1
                break
    return n
// 3 sets of 500: 880-900x for one lookup, 11.5x for 100, 0.8x for 5,000
// build the union when it is queried many times or has many parts
```

## kafka-057 — Pool equal-sized buffers under a global memory cap, with fair waiting or a non-blocking fallback

### Generic form
Before:
```text
on_payload(size):
  buf = allocate(size)
  fill(buf); emit(buf)             # consumer frees it
```
After:
```text
pool = make_pool(size, on_release = return_to_free_list)
on_payload(size):
  buf = pool.get()                 # recycled when available
  fill(buf); emit(buf)             # release returns it to the pool
```

## kafka-059 — Copy on first write when deriving a new result from an old one, and keep the sharing path reachable

### Generic form
Before:
```text
function apply(old, changes):                // old: list of shared, immutable parts
    parts = [deep_copy(p) for p in old]
    for (i, j, value) in changes: parts[i][j] = value
    return parts
```
After:
```text
function apply(old, changes):
    parts = shallow_copy(old)                // references only
    for (i, j, value) in changes:
        if parts[i][j] == value: continue    // not a change
        if parts[i] is old[i]: parts[i] = copy(old[i])     // first write to this part
        parts[i][j] = value
    return parts
// 100 parts of 32 values: 17-20x with no change, 11-12x with 3, 0.94x with all of them
// callers can now skip parts for which new[i] is old[i]
```

## kafka-063 — Never allocate from a declared size until you have checked it, and bound memory in bytes

### Generic form
Before:
```text
count = read_u64(header)
table = allocate_zeroed(count * ENTRY_SIZE)
if table == NULL: return ERROR
if bytes_left < count * MIN_BYTES_PER_ENTRY: free(table); return ERROR
```
After:
```text
count = read_u64(header)
if count > bytes_left / MIN_BYTES_PER_ENTRY:   // cannot overflow
    return ERROR
table = allocate_zeroed(count * ENTRY_SIZE)
if table == NULL: return ERROR
```

## kafka-067 — Keep a secondary or inverted index for the dominant lookup, built eagerly or lazily as the access pattern demands

### Generic form
Before:
```text
function owned_by(items, owner):
    out = []
    for x in items:
        if x.owner == owner: out.append(x)
    return out
```
After:
```text
function build_index(items):                 // or maintained at every insert, move and delete
    index = {}
    for x in items: index[x.owner].append(x) // a missing list starts empty
    return index
function owned_by(index, owner): return index.get(owner, [])
// 1,000 items, 100 owners, 1,000 lookups per build: 8-13x including the build
// loses for a single lookup (0.01-0.02x: about 60 scans pay for one build), a tie (0.9-1.2x) for 8 items
```

## kafka-071 — Detect "unchanged" with a version stamp or content hash, and invalidate derived caches precisely

### Generic form
Before:
```text
function derived(c, state):
    if c.copy != state:                      // compares all of it
        c.copy = copy(state)
        c.value = compute(state)
    return c.value
```
After:
```text
function set(state, i, v):
    state.items[i] = v
    state.version += 1                       // on every path that changes the state
function derived(c, state):                  // versions start at 1, c.version at 0
    if c.version != state.version:
        c.version = state.version
        c.value = compute(state)
    return c.value
// unchanged state: 2.3-3.9x over 32 calls that include the first computation, for 8 or 4,096 items
// changed before every call: 1.04-1.4x, from the copy that is no longer made
// writing the same value again bumps the version too: compare in set if that is common
```

## kafka-075 — Index append-only data sparsely: one small entry per N bytes, binary search, then a short forward scan

### Generic form
Before:
```text
for key in keys:
    pos = binary_search(a[0..n], key)
```
After:
```text
sparse = every 64th element of a        // small enough to stay in cache
for key in keys:
    b = binary_search(sparse, key) * 64
    pos = b - 1 + count of a[b..b+64] that are <= key   // bounded linear scan
```

## kafka-076 — Carry the resolved physical position alongside a logical position, so later checks skip the lookup

### Generic form
Before:
```text
function ready(waiters, end):                // end: a logical offset
    out = []
    for w in waiters:
        if byte_position(end) - byte_position(w.from) >= w.min_bytes: out.append(w)   // index searches
    return out
```
After:
```text
// when a waiter is added: w.at = byte_position(w.from), kept next to w.from
function ready(waiters, end):
    out = []
    limit = byte_position(end)
    for w in waiters:
        if limit - w.at >= w.min_bytes: out.append(w)
    return out
// 17-43x with 64 index entries, 180-400x with 262,144 (4,096 waiters)
// compare the segment identity first: a rolled, truncated or compacted segment makes w.at wrong
```

## kafka-078 — Make binary search cache-friendly when lookups cluster at the tail

### Generic form
Before:
```text
for key in keys:
    pos = binary_search(a[0..n], key)
```
After:
```text
tail = n - 512
for key in keys:
    if key >= a[tail]: pos = tail + binary_search(a[tail..n], key)
    else:              pos = binary_search(a[0..tail], key)
// modest gain: helps large arrays whose lookups cluster at the end
```

## kafka-080 — Remove invisible allocations from hot loops: boxing, tuples, varargs and capturing lambdas

### Generic form
Before:
```text
function next_pair(x): return new_object({first: x, second: x + 1})     // allocated per record
function scan(records):
    s = 0
    for x in records:
        p = next_pair(x)
        s += p.first ^ p.second
    return s
```
After:
```text
function scan(records):
    s = 0
    for x in records:
        first = x                            // two plain values, or a pair returned in registers
        second = x + 1
        s += first ^ second
    return s
// 22-23x when the pair was put on the heap and the work is one operation
// a runtime that proves the object stays local may remove it already: look at the allocation profile
```

## kafka-081 — Use plain loops instead of stream / functional pipelines on hot paths

### Generic form
Before:
```text
function total(items):
    a = [x for x in items if x % 3 == 0]     // a list per stage
    b = [2 * x for x in a]
    return sum(b)
```
After:
```text
function total(items):
    s = 0
    for x in items:
        if x % 3 == 0: s += 2 * x
    return s
// 4.3x, or 16x with wide vectors, against a list per stage for 4,096 items
// no gain against lazy stages that the compiler merges into one loop: those were just as fast
```

## kafka-082 — Serialize through generated or streaming code, not generic trees, combinators or reflection

### Generic form
Before:
```text
function write_record(out, rec, schema):
    tree = []
    for f in schema:                         // one generic node per field
        append(tree, {type: f.type, value: read_field(rec, f.name)})
    for n in tree:
        if n.type == "int64":
            put_int(out, n.value, 8)
        else if n.type == "int32":
            put_int(out, n.value, 4)
        else:
            put_int(out, n.value, 2)
```
After:
```text
// generated from the schema at build time
function write_record(out, rec):
    put_int(out, rec.offset, 8)
    put_int(out, rec.partition, 2)
    put_int(out, rec.size, 4)
    put_int(out, rec.time, 8)
// 39x for a record of 4 integers; about half of it is the list that holds the tree
// generate again whenever the schema changes
```

## kafka-084 — Make exceptions cheap and keep them out of control flow

### Generic form
Before:
```text
function sum_all(stream):
    total = 0
    try:
        loop:
            total += read_byte(stream)       // throws END when nothing is left
    catch END:
        return total
```
After:
```text
function sum_all(stream):
    total = 0
    while stream.pos < len(stream.data):     // the expected end is a plain test
        total += stream.data[stream.pos]
        stream.pos += 1
    return total
// one throw and catch costs 3 microseconds here: 180-210x for a 10-byte stream, 2.7-3.9x for 1,000 bytes
// keep the exception for real failures, such as a stream that is cut off in the middle of a record
```

## kafka-085 — Branch-light variable-length integer coding

### Generic form
Before:
```text
function varint_size(v):               // unsigned 32-bit, 7 bits per byte
    n = 1
    while v >= 128:
        v = v >> 7
        n = n + 1
    return n
```
After:
```text
function varint_size(v):
    z = count_leading_zeros_32(v)      // must return 32 for v = 0
    return (((38 - z) * 74899) >> 19) + (z >> 5)
// 74899 / 2^19 is about 1/7; z >> 5 is 1 only for v = 0
// gains when lengths vary unpredictably, or when the loop over v vectorises
// if nearly all values fit in one byte, the loop's branch predicts well and can be faster
```

## kafka-087 — Make hot hash keys cheap: cached hashCode, inlined combine, cheap fields first in equals

### Generic form
Before:
```text
function hash_of(k): return hash(k.topic) * 31 + k.part      // walks the string on every use
function equal(a, b): return a.topic == b.topic and a.part == b.part
```
After:
```text
function make_key(topic, part):              // never changed afterwards
    return {topic: topic, part: part, h: hash(topic) * 31 + part}
function hash_of(k): return k.h
function equal(a, b): return a.part == b.part and a.topic == b.topic      // the cheap field first
// 2.9x for lookups with names of about 36 bytes, 10 names and 1,000 keys
// keys that are used once gain nothing from the stored value
```

## kafka-088 — Validate and dispatch with character tests, switches and ranges, not regexes and string round-trips

### Generic form
Before:
```text
name_pattern = compile_regex("^[A-Za-z0-9_]+$")
function valid(name):
    return name_pattern.matches(name)
```
After:
```text
function valid(name):
    if len(name) == 0: return false
    for c in name:
        if not (c >= "a" and c <= "z" or c >= "A" and c <= "Z" or c >= "0" and c <= "9" or c == "_"): return false
    return true
// 3.8x against a small backtracking matcher compiled per call, names of 6 to 25 bytes
// a regex engine that compiles the pattern ahead narrows this; keep the pattern in the tests
```

## kafka-094 — Pick the runtime collection that matches the key type and sharing pattern

### Generic form
Before:
```text
function total(cost_map, kinds):             // kinds are values of a small enumeration
    s = 0
    for k in kinds: s += cost_map.get(k)     // hash, probe, compare
    return s
```
After:
```text
function total(costs, kinds):                // one array element per value of the enumeration
    s = 0
    for k in kinds: s += costs[k]
    return s
// 38x for 12 values against a general map with a strong hash
```

## kafka-108 — Skip cross-thread round trips when a version stamp says nothing changed

### Generic form
Before:
```text
function assignment(client):                 // called for every poll
    request = new_request("assignment")
    send(client.background, request)
    return wait_for(request)                 // two thread switches
```
After:
```text
// the background thread adds 1 to client.version after every change it makes
function assignment(client):                 // cached_version starts at -1, version at 0
    v = load_acquire(client.version)         // before asking: a later change is then seen next time
    if v != client.cached_version:
        request = new_request("assignment")
        send(client.background, request)
        client.cached = wait_for(request)
        client.cached_version = v
    return client.cached
// 520 ns -> 0.2 ns while nothing changes; the same round trip as before when something did
// every change must raise the version; forgetting one place serves old state forever
```

## kafka-111 — Close completion races cheaply: check, register, check; tryLock plus a pending flag

### Generic form
Before:
```text
function check(op):                          // from every thread that changes something for op
    lock(op.mutex)                           // they queue up behind each other
    if not op.done and op.can_finish():
        op.done = true
        op.finish()
    unlock(op.mutex)
```
After:
```text
function check(op):                          // op.pending starts at 0
    loop:
        store_ordered(op.pending, 1)         // "something changed": before the attempt
        if not try_lock(op.mutex):
            return                           // the holder will look again
        store_ordered(op.pending, 0)         // before looking, or a change could be lost
        if not op.done and op.can_finish():
            op.done = true
            op.finish()
        done = op.done
        unlock(op.mutex)
        if done or load_ordered(op.pending) == 0:
            return
// 8 threads with checks of 10 ns: 2.6x; one thread: 0.85x
// checks must be cheap to repeat: the holder runs them for the others
```

## kafka-118 — Immutable metadata images updated by deltas with structural sharing

### Generic form
Before:
```text
function apply(image, changes):
    next = deep_copy(image)                  // all topics, changed or not
    for c in changes: next.topics[c.topic].leaders[c.part] = c.leader
    return next
```
After:
```text
function apply(image, changes):
    next = {topics: copy(image.topics)}      // an array of references
    fresh = map()
    for c in changes:
        if not fresh.has(c.topic):
            next.topics[c.topic] = {leaders: copy(image.topics[c.topic].leaders)}
            fresh.set(c.topic, true)
        next.topics[c.topic].leaders[c.part] = c.leader
    return next
// 200 topics with 100 parts: 14-43x when one topic changes, 1.0x when all do
// nobody may write to an image after it is published. Consumers can compare references to find the changes
```

## kafka-119 — Multi-version (timeline) in-memory state with cheap rollback, bounded by snapshot cuts

### Generic form
Before:
```text
function begin(): saved = copy_of(table)     // everything, whatever will change
function put(key, value): table.set(key, value)
function commit(): saved = null
function revert(): table = saved
```
After:
```text
function begin(): undo = []
function put(key, value):
    undo.append([key, table.get(key)])       // null when the key was absent
    table.set(key, value)
function commit(): undo = []
function revert():
    while len(undo) > 0:
        [key, old] = undo.pop()              // newest first: the oldest value of a key wins
        if old == null: table.delete(key)
        else: table.set(key, old)
// 20x for 10 changes in 20,000 entries, 0.4-0.5x when as many entries change as there are
// readers of the old state need more: a version number in each old value
```

## kafka-127 — Suppress duplicate and doomed control requests

### Generic form
Before:
```text
function find_owner(c, key, on_answer):
    ask_server(key, on_answer)           // each caller, and each retry
```
After:
```text
function find_owner(c, key, on_answer, now):     // c.failed: key -> time; c.asking: key -> list
    t = get(c.failed, key)
    if t != none and now < t:
        on_answer(none)                  // it has just failed: not again for a moment
        return
    if has(c.asking, key):
        append(get(c.asking, key), on_answer)
        return
    put(c.asking, key, [on_answer])
    ask_server(key)
function on_reply(c, key, owner, now):   // owner: none after an error or a timeout
    if owner == none:
        put(c.failed, key, now + SHORT)
    else:
        remove(c.failed, key)
    waiting = get(c.asking, key)
    remove(c.asking, key)
    for f in waiting:
        f(owner)
// simulated, half of the answers fail: 6x fewer questions
// a server that has just come back is noticed up to SHORT later
```

## kafka-128 — Route sub-requests only to the shard that owns each key

### Generic form
Before:
```text
function describe(shards, ids):
    found = []
    for s in shards:
        for id in ids:                       // each shard looks for keys it cannot have
            if has(s, id):
                append(found, s[id])
    return found
```
After:
```text
function describe(shards, ids):
    parts = []
    repeat len(shards) times:
        append(parts, [])
    for id in ids:
        append(parts[id % len(shards)], id)  // the same rule that placed the key
    found = []
    for i in 0..len(shards):
        for id in parts[i]:                  // skip the request when the part is empty
            if has(shards[i], id):
                append(found, shards[i][id])
    return found
// 5.6-5.9x for 64 keys and 16 shards
// ownership can move meanwhile: "not mine" must lead to a retry
```

## kafka-131 — Move fsync off the request path and out from under hot locks

### Generic form
Before:
```text
function append_records(l, data):
    lock(l.mutex)
    write_file(l.file, data)
    l.end += len(data)
    if l.end - l.synced >= SYNC_BYTES:
        sync(l.file)                     // every writer waits for the disk
        l.synced = l.end
    unlock(l.mutex)
```
After:
```text
function append_records(l, data):        // for data that may be lost in a crash of the machine
    lock(l.mutex)
    write_file(l.file, data)
    l.end += len(data)
    if l.end - l.synced >= SYNC_BYTES:
        signal(l.wanted)
    unlock(l.mutex)
function sync_now(l):                    // also before anything that relies on the data
    lock(l.mutex)
    end = l.end                          // what is written up to here
    unlock(l.mutex)
    sync(l.file)                         // without the lock
    lock(l.mutex)
    l.synced = max(l.synced, end)        // not l.end: more was written meanwhile
    unlock(l.mutex)
function syncer(l):                      // one thread
    loop:
        lock(l.mutex)
        while l.end - l.synced < SYNC_BYTES and not l.stopping:
            wait(l.wanted, l.mutex)
        stop = l.stopping
        unlock(l.mutex)
        sync_now(l)
        if stop:
            return
// no writer waits for the disk any more; the number of syncs stays about the same
// up to SYNC_BYTES and what comes during a sync are lost if the machine stops
```

## kafka-132 — Navigate stored data by fixed-size headers and load bodies only when needed

### Generic form
Before:
```text
p = 0
while read_at(p, header):
    read_at(p + HEADER, body of header.length)       // copied, then ignored
    check(header);  p += HEADER + header.length
```
After:
```text
p = 0
while read_at(p, header) returns a full header:
    if check(header) says found: stop
    p += HEADER + header.length                      // jump over the body
// pays when bodies are large; for bodies of a few KB or less read big chunks
```

## kafka-135 — Coalesce directory fsyncs into one per batch of file creations or renames

### Generic form
Before:
```text
function add_files(dir, files):
    for f in files:
        write_whole_file(f.tmp, f.data)
        sync_file(f.tmp)
        rename(f.tmp, f.path)
        sync_folder(dir)                 // costs as much as the file itself
```
After:
```text
function add_files(dir, files):
    for f in files:
        write_whole_file(f.tmp, f.data)
        sync_file(f.tmp)                 // still before the rename, for each file
        rename(f.tmp, f.path)
    if len(files) > 0:
        sync_folder(dir)                 // one covers all the new names
    // only now may anybody be told that the files are there
// counted, 5 files: 10 syncs -> 6
// a crash in between can leave some of the files without a name: clean up at the start
```

## kafka-138 — Spend background rewrite I/O where it reclaims the most

### Generic form
Before:
```text
function next_to_clean(logs):
    return logs[random_below(len(logs))]     // rewrites clean data as well
```
After:
```text
function next_to_clean(logs, now):       // l.clean_bytes: the part that is clean already
    best = none
    best_ratio = 0
    for l in logs:
        dirty = l.size - l.clean_bytes
        if dirty == 0:
            continue
        ratio = dirty / l.size
        if now - l.cleaned_at > MAX_LAG:
            ratio = ratio + 1            // waited too long: before all the others
        if ratio >= MIN_RATIO and ratio > best_ratio:
            best = l
            best_ratio = ratio
    return best                          // none: nothing is worth the work
// simulated, 80% of the writes to one of 8 logs: 24% less copied, the largest log 1.7x smaller
```

## kafka-148 — Long-poll: let the server hold a read until there is enough data or a deadline passes

### Generic form
Before:
```text
function client_loop(c):
    while c.running:
        b = ask(c.server, {op: "read", at: c.at})
        if len(b) == 0:
            sleep_ms(100)                // late by 50 ms on average, and mostly for nothing
        else:
            take(c, b)
```
After:
```text
function on_read_request(log, r, now):   // r: {at, min_bytes, max_wait, reply}
    if log.end - r.at >= r.min_bytes or r.max_wait == 0:
        r.reply(read_log(log, r.at))
        return
    r.deadline = now + r.max_wait
    append(log.parked, r)                // no thread waits here
function on_append(log, now):            // after log.end has moved; also from a timer
    keep = []
    done = []
    for r in log.parked:
        if log.end - r.at >= r.min_bytes or now >= r.deadline:
            append(done, r)
        else:
            append(keep, r)
    log.parked = keep                    // first: a reply can bring the next request
    for r in done:
        r.reply(read_log(log, r.at))     // may be empty at the deadline
// no empty replies in between, and data goes out as soon as min_bytes are there
// each parked request holds a connection: max_wait has to stay below the timeouts on the way
```

## kafka-152 — Incremental sessions: let the server remember a large request and send only changes

### Generic form
Before:
```text
function poll_server(c):
    send_request(c, c.wanted)            // thousands of entries, the same ones each time
```
After:
```text
function poll_server(c):                 // c.sent: what the server knows, starts empty
    changed = []
    gone = []
    for k, at in entries(c.wanted):
        if get(c.sent, k) != at:
            append(changed, [k, at])
    for k in keys(c.sent):
        if not has(c.wanted, k):
            append(gone, k)
    send_request(c, {session: c.session, round: c.round, changed: changed, gone: gone})
    c.sent = copy_map(c.wanted)
    c.round += 1
function on_unknown_session(c):          // the server has restarted or dropped it, or a gap
    c.sent = new_map()
    c.round = 0                          // round 0: the server starts with an empty list
function on_server(s, r):                // s.sessions: id -> {round, entries}
    x = get(s.sessions, r.session)
    if r.round == 0:
        x = {round: 0, entries: new_map()}
        put(s.sessions, r.session, x)
    if x == none or x.round != r.round:
        return none                      // "unknown session"
    for k, at in r.changed:
        put(x.entries, k, at)
    for k in r.gone:
        remove(x.entries, k)
    x.round += 1
    return x.entries
// simulated, 20 entries and one change per round: 8x fewer entries sent
// state on the server for each client: it needs a limit and has to be dropped some time
```

## kafka-155 — Bound total bytes per response and items per poll, but always allow progress

### Generic form
Before:
```text
function collect(parts):
    out = []
    for p in parts:
        append(out, read_part(p, PART_MAX))      // parts * PART_MAX bytes in memory
    return out
```
After:
```text
function collect(s, parts):              // s.first starts at 0
    out = []
    left = TOTAL_MAX
    n = len(parts)
    for k in 0..n:
        p = parts[(s.first + k) % n]
        b = read_part(p, min(left, PART_MAX))    // whole messages only
        if len(b) == 0 and len(out) == 0:
            b = read_one_message(p)      // larger than the limit: or it would block for ever
        if len(b) > 0:
            append(out, b)
            left = max(left - len(b), 0)
        if left == 0:
            break
    s.first = (s.first + 1) % max(n, 1)  // another one goes first next time
    return out
// TOTAL_MAX, or one large message, in memory instead of parts * PART_MAX
// a small TOTAL_MAX needs more round trips
```

## kafka-163 — Make idle connections nearly free and reap them in O(1)

### Generic form
Before:
```text
function sweep(conns, now, limit):
    for c in copy(conns):                    // 100,000 connections, every second
        if now - c.used > limit:
            close(conns, c)
```
After:
```text
function on_use(list, c, now):               // list: linked, longest unused first
    c.used = now
    list_move_to_back(list, c)               // new connections go to the back as well
function sweep(list, now, limit):
    while len(list) > 0 and now - list_first(list).used > limit:
        close(list, list_first(list))        // removes it; the first young one ends the loop
// looks at one connection instead of all: 75 us -> 1 ns for 100,000 idle ones
// moving c in on_use costs a few stores per use, and needs one common limit for the list
```

## kafka-169 — Throttle with a token bucket that admits bursts and computes an exact wait

### Generic form
Before:
```text
function wait_for(c, n, now):                // counts per window of 1,000 ms
    if now - c.start >= 1000:
        c.start = now
        c.used = 0
    c.used += n
    if c.used <= c.rate:
        return 0
    return c.start + 1000 - now              // too long for a small excess, too short for a big one
```
After:
```text
function wait_for(c, n, now):                // now in ms; c.rate: units per second
    gained = (now - c.time) * c.rate / 1000
    c.credit = min(c.credit + gained, c.burst)           // starts at c.burst
    c.time = now
    c.credit -= n                            // accepted in any case; may go below 0
    if c.credit >= 0:
        return 0
    return ceil(-c.credit * 1000 / c.rate)   // exactly until the debt is paid
// simulated at 1,000 units per second: 1,004 instead of 1,032 pass, longest wait 100 ms, not 985
// use memcached-144's form to refuse requests: this one takes them and delays the next
```

## kafka-171 — Keep log calls out of per-item loops: demote, hoist, log on transitions only

### Generic form
Before:
```text
for item in items:
    process(item)
    if trace_enabled(): trace(item)      // checked per item
```
After:
```text
if trace_enabled():                      // checked once per batch
    for item in items: process(item);  trace(item)
else:
    for item in items: process(item)
// gain is large only when the level check itself is slow
```
