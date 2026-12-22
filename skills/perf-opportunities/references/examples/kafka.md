# Before/after examples for kafka cards (116 cards)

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

## kafka-029 — Remove redundant pipeline stages: duplicate shuffles and double serialization

### Generic form
Before:
```text
function plan(steps):                    // step: what it does and the key by which it needs the records grouped
    out = []
    for s in steps:
        if s.key != none:
            append(out, "send all records to the owners of their " + s.key)
        append(out, s.name)
    return out
```
After:
```text
function plan(steps):
    out = []
    grouped = none                       // how the records lie at the moment
    for s in steps:
        if s.key != none and s.key != grouped:
            append(out, "send all records to the owners of their " + s.key)
            grouped = s.key
        append(out, s.name)
        if s.changes_key:
            grouped = none
    return out
// counted for a sum, a join and a count by the same key: 1 instead of 3 passes over the network
```

## kafka-031 — Concentrate items so batches fill, and keep batches whole

### Generic form
Before:
```text
function place(p, record):
    p.next = (p.next + 1) % p.count
    return p.next                        // every destination has a thin batch
```
After:
```text
function place(p, record):               // for records without a key only
    if p.used >= BATCH_SIZE:             // change at the end of a batch
        p.current = random_below(p.count)
        p.used = 0
    p.used += len(record)
    return p.current
// simulated, 20 destinations and a flush after every 50 records: 2,859 instead of 20,000 batches;
// the fullest destination gets 1.22x the mean
// for a while one destination gets everything: a slow one should be chosen less often
```

## kafka-033 — Adaptive batching: send immediately when idle, coalesce while busy

### Generic form
Before:
```text
function add(s, item):                   // a fixed delay, also when nothing else is going on
    append(s.waiting, item)
    if len(s.waiting) == 1:
        start_timer(s, DELAY)
function on_timer(s):
    send(s, s.waiting)
    s.waiting = []
```
After:
```text
function add(s, item):
    append(s.waiting, item)
    if not s.busy:
        send_waiting(s)                  // idle: at once
function on_answer(s):                   // also on an error, or nothing is sent any more
    s.busy = false
    if len(s.waiting) > 0:
        send_waiting(s)                  // all that has come in the meantime
function send_waiting(s):
    n = min(len(s.waiting), MAX_BATCH)
    s.busy = true
    send(s, slice(s.waiting, 0, n))
    s.waiting = slice(s.waiting, n, len(s.waiting))
// simulated, an answer takes 20 us, against a timer of 50 us: 20 instead of 70 us for single
// messages, 31 instead of 46 us in 51 instead of 20 pieces under load
// timed over TCP: within 10% of "send what is there" (aeron-028) in age and work; it needs an
// answer for each piece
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

## kafka-036 — Compress whole batches once, at the producer

### Generic form
Before:
```text
function produce(p, records):
    for r in records:
        append(p.out, compress(r))       // each alone: hardly anything repeats
function consume(b):
    out = []
    for r in b:
        append(out, decompress(r))
    return out
```
After:
```text
function produce(p, records):            // record: a length and its bytes
    if len(records) > 0:
        append(p.out, compress(join_with_lengths(records)))    // stored and passed on in this form
function consume(b):
    out = []
    for part in b:
        extend(out, split_by_lengths(decompress(part)))
    return out
// timed with zstd, messages of 231 bytes: 6.8 times smaller in batches of 100, 3.7 in batches of
// 10, 1.15 each alone; 0.3, 1.3 and 7.0 us per message to pack
// to read one record the whole batch has to be unpacked; a broker that must change records loses
// the gain
```

## kafka-037 — Estimate a batch's final size with an EWMA of observed ratios

### Generic form
Before:
```text
function has_room(b, record):
    return b.plain + len(record) <= LIMIT    // after compression the batch is a quarter full
```
After:
```text
function has_room(b, record, ratio):     // the first record always goes in
    return b.plain == 0 or (b.plain + len(record)) * ratio.value * MARGIN <= LIMIT
function on_closed(b, ratio):            // ratio.value starts with 1
    seen = b.packed / b.plain
    if seen > ratio.value:
        ratio.value = seen               // up at once: too large a batch has to be split
    else:
        ratio.value = max(ratio.value - STEP, seen)    // down slowly
// simulated, data that packs to 25%, later to 50%: 1,022 instead of 2,420 batches, 87 instead of
// 37% full, 2 above the limit
// a batch above the limit has to be split and sent again; keep one ratio for each topic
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

## kafka-041 — Bulk-load state through one reader, in write batches, with load-tuned storage settings

### Generic form
Before:
```text
function restore(stores, log):
    for s in stores:
        for r in log.read_all():         // the whole log for each store
            if r.store == s.name:
                s.put(r.key, r.value)
```
After:
```text
function restore(stores, log):           // stores: by name
    batches = new_map()
    for s in stores.values():
        s.set_mode("load")               // no compaction, large buffers
        set(batches, s.name, [])
    for r in log.read_all():             // once
        if has(batches, r.store):
            b = get(batches, r.store)
            append(b, r)
            if length(b) == 1000:
                get(stores, r.store).write(b)
                set(batches, r.store, [])
    for s in stores.values():
        if length(get(batches, s.name)) > 0:
            s.write(get(batches, s.name))
        s.compact()
        s.set_mode("serve")              // before the first question
// counted for 5 stores and 20,000 records: 20,000 instead of 100,000 records read, 20 instead of 20,000 writes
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

## kafka-052 — Carry lifecycle state in the record header, not in external file metadata

### Generic form
Before:
```text
function can_drop_marker(segment, now):
    return now - file_time(segment) > KEEP       // each rewrite of the file starts the time again
```
After:
```text
function clean(record, now, out):        // the cleaner copies the records that stay
    if record.is_marker:
        if record.drop_at == none:
            record.drop_at = now + KEEP  // the first pass that sees it: written into its header
        else if now >= record.drop_at:
            return                       // not copied: gone
    append(out, record)
// simulated, a pass every 60 units, KEEP 100: the marker is gone after 120; with the time of the
// file it is never dropped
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

## kafka-058 — Size buffers to actual use: allocate lazily, grow in chunks, and shrink back after bursts

### Generic form
Before:
```text
function new_batch(p):
    p.buffer = allocate(MAX_BATCH)       // 16 KB for each of 5,000 partitions
```
After:
```text
function append_record(p, data):         // p.buffer: none, p.used: 0 at first
    if p.used + len(data) > MAX_BATCH:
        return false                     // the batch is full: send it first
    if p.buffer == none:
        p.buffer = allocate(max(512, len(data)))
    if p.used + len(data) > len(p.buffer):
        p.buffer = grow(p.buffer, min(MAX_BATCH, max(2 * len(p.buffer), p.used + len(data))))
    copy_into(p.buffer, p.used, data)
    p.used += len(data)
    return true
function after_send(p):
    p.peak = max(p.used, 0.9 * p.peak)   // falls slowly, so that it does not shrink and grow in
    if p.buffer != none and len(p.buffer) > 4 * p.peak:     // turns
        release(p.buffer)
        p.buffer = none
    p.used = 0
// simulated, 1,000 partitions, 2% of them busy, one burst: at most 2.8 instead of 16.4 MB, 0.09
// allocations per batch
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

## kafka-062 — Unregister completed or obsolete work from every index that references it

### Generic form
Before:
```text
function complete(op):
    op.done = true                       // the other lists keep it, and all that it refers to
```
After:
```text
function complete(op):
    if swap(op.done, true):
        return                           // the timer and an event can both come here
    cancel_timer(op.timer)
    for key in op.keys:
        list = op.owner.watch[key]
        remove(list, op)
        if len(list) == 0:
            remove_key(op.owner.watch, key)
// counted, 2,000 operations on 1 or 2 keys each, 5 of them open: 10 instead of 3,771 entries held
// at the end
// if add_watch can still run, it must look at op.done again after it has added the entry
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

## kafka-072 — Put repeated expensive conversions and remote fetches behind a bounded cache with a real eviction policy

### Generic form
Before:
```text
function convert(c, input):
    if c.map[input.id] == none:
        c.map[input.id] = expensive(input)    // grows for ever
    return c.map[input.id]
```
After:
```text
function convert(c, input):              // c.map: keeps the order of insertion
    e = c.map.get(input.id)
    if e != none:
        c.map.delete(input.id)           // it goes in again at the end, as the last used
    else:
        e = {value: expensive(input), used: 0}
    e.used = now()
    c.map.set(input.id, e)
    for id, old in c.map:                // from the one unused for longest
        if c.map.size <= LIMIT and now() - old.used < IDLE:
            break
        c.map.delete(id)
    return e.value
// counted, 90% of the requests for 80 inputs, the rest seen once: at most 100 instead of 848
// entries, 1261 instead of 848 conversions
// behind one lock the change of order on each hit can cost more than it saves: use a concurrent
// cache there
```

## kafka-073 — Answer from an in-memory mirror of the authoritative store, and checkpoint it so restarts skip the rebuild

### Generic form
Before:
```text
function start(s):
    s.state = {}
    for r in read_log(0):                // the whole history
        apply(s.state, r)
function leader_of(s, part):
    return ask_store(part)               // a round trip per question
```
After:
```text
function start(s):
    c = load_checkpoint()                // {state, next} or none; both from the same moment
    if c == none:
        c = {state: {}, next: 0}
    s.state = c.state
    s.next = c.next
    for r in read_log(s.next):
        on_change(s, r)
function on_change(s, r):                // the same events that change the store
    apply(s.state, r)
    s.next = r.at + 1
function leader_of(s, part):
    return s.state[part]
function checkpoint(s):                  // now and then; a new file, then renamed over the old
    save_atomically({state: s.state, next: s.next})
// counted: a restart applies 50 instead of 5,050 changes, and no question needs a round trip
// correct only while the copy is fed by the very events that change the store
```

## kafka-074 — Cache slow-changing routing answers and recent failures on the client, and repair the cache on error

### Generic form
Before:
```text
function send(c, part, data):
    leader = ask_leader(part)            // a round trip before each request
    return request(leader, part, data)
```
After:
```text
function send(c, part, data):
    for attempt in 0..MAX_ATTEMPTS:
        if c.leader[part] == none:
            c.leader[part] = ask_leader(part)
        r = request(c.leader[part], part, data)
        if r.error != "wrong leader":
            return r
        c.leader[part] = r.leader        // the answer names the new one, or none: then ask
    return r
// counted, 2,000 requests, 9 changes of leader: 2101 instead of 4000 round trips, 2192 when the
// error does not name the new leader
// the server must refuse a request that reached the wrong place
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

## kafka-077 — Keep file-derived and listing-derived metadata in memory and update it on write

### Generic form
Before:
```text
function append_entry(x, e):
    if e.time > last_entry_of(x.file).time:    // may wait for a page from the disk
        write_entry(x.file, e)
function resize(x, n):
    set_file_length(x.file, n)           // also when nothing changes
```
After:
```text
function open_index(x):
    x.last = last_entry_of(x.file)
    x.length = file_length(x.file)
function append_entry(x, e):
    if e.time > x.last.time:
        write_entry(x.file, e)
        x.last = e
function resize(x, n):
    if n != x.length:
        set_file_length(x.file, n)
        x.length = n
function truncate(x, count):             // every way to change the file updates the copies
    drop_entries(x.file, count)
    x.last = last_entry_of(x.file)
// counted, 1,000 entries: 11 instead of 1000 reads from the file, 9 instead of 100 calls to set its
// length
// a change of the file from outside makes the copies wrong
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

## kafka-091 — Let the compiler inline deep abstraction stacks

### Generic form
Before:
```text
function read_number(s):                 // s: a buffered reader around a counting reader around bytes
    return s.next() | (s.next() << 8) | (s.next() << 16)    // each call goes through three objects
```
After:
```text
function read_number(s):
    b = s.bytes                          // the bytes themselves; the layers are asked once
    i = s.at
    s.at = i + 3
    s.counted += 3
    return b[i] | (b[i + 1] << 8) | (b[i + 2] << 16)
// timed: 7.5x faster than calls through pointers, 40x where the loop then runs in lanes
// a compiler does the same when it knows the types: final classes, generic code instead of interfaces
```

## kafka-092 — Shorten runtime startup: load optional code lazily, archive class metadata, compile ahead of time

### Generic form
Before:
```text
CODECS = {gzip: load("gzip"), lz4: load("lz4"), zstd: load("zstd")}    // at every start
function codec(name):
    return CODECS[name]
```
After:
```text
CODECS = {}
function codec(name):
    if CODECS[name] == none:
        CODECS[name] = load(name)        // loaded, checked and compiled at the first use
    return CODECS[name]
// timed with node, 1 of 12 modules used: start after 43 instead of 137 ms (an empty program: 29 ms)
// a compile cache kept from the last run gave 84 ms without a change of the code
// the first use is slow now, and a missing module is noticed only then
```

## kafka-093 — Release OS resources deterministically instead of leaving them to the garbage collector

### Generic form
Before:
```text
class NativeStream:
    fn finalize():                     // runs late, or never
        native_free(handle)
stream = new NativeStream()
use(stream)                            // freed some time after it is unreachable
```
After:
```text
class NativeStream:
    fn close():                        // safe to call twice
        if handle != 0:
            native_free(handle)
            handle = 0
stream = new NativeStream()
try:
    use(stream)
finally:
    stream.close()                     // memory returns at once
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

## kafka-096 — Parallelize the compiler backend up to the measured plateau

### Generic form
Before:
```text
function build(modules):
    return generate_code(modules, 1)     // one thread turns all modules into machine code
```
After:
```text
function build(modules, processors):
    return generate_code(modules, min(8, processors))    // no gain beyond 8 here; measure yours
// timed, 80 modules on 12 cores: 10.2 s with 1 part, 6.4 with 2, 4.8 with 4, 3.3 with 8, 3.5 with 32
// parts are optimised on their own: the program grew by 5%, so release with fewer parts if speed counts
```

## kafka-100 — Never spin: wake only on state changes and sleep exactly until the next real deadline

### Generic form
Before:
```text
function loop(w):
    while w.running:
        w.wait(10)                       // milliseconds, whether something is due or not
        run_due(w)
```
After:
```text
function loop(w):
    while w.running:
        next = NEVER
        for t in w.timers:
            if t.active:                 // those of another role must not count
                next = min(next, t.at)
        if next > w.now():
            w.wait(next - w.now())       // ends early when somebody calls wake()
        run_due(w)                       // moves every timer that fired, or the loop spins
NEVER = 10 ** 15
// simulated for two timers of 100 and 250 ms over 10 s: 120 instead of 1,000 wake-ups, and nothing runs late
```

## kafka-103 — Choose the concurrent structure by measured read/write ratio and contention, not by default

### Generic form
Before:
```text
function get(t, key):                    // t.now: a table that is never changed
    return load(t.now)[key]
function put(t, key, value):
    lock(t.mutex)
    m = copy_table(t.now)                // the whole table for each write
    m[key] = value
    store(t.now, m)
    unlock(t.mutex)
```
After:
```text
function get(t, key):
    lock(t.mutex)
    v = t.table[key]
    unlock(t.mutex)
    return v
function put(t, key, value):
    lock(t.mutex)
    t.table[key] = value
    unlock(t.mutex)
// timed, a table of 4,096 entries, every second step a write: 0.016 instead of 1.2 us, with 8
// threads 0.19 instead of 2.4 us. The copy wins with 8 threads and 1 write in 10,000: 4 instead
// of 97 ns; at 1 in 100 it wins with 256 entries, not with 4,096
```

## kafka-106 — Reactor threading: acceptor, N selector threads and a separate handler pool

### Generic form
Before:
```text
function on_accept(main, fd):
    open_connection(main, fd)            // one thread serves everybody
```
After:
```text
function on_accept(main, fd):            // each child runs its own loop in its own thread
    child = main.children[main.next]
    main.next += 1
    if main.next == len(main.children):
        main.next = 0
    defer(child, fd)                     // its loop opens the connection and owns it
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

## kafka-110 — Never block a single-threaded loop on a slow API; probe with zero timeout and retry next iteration

### Generic form
Before:
```text
function run_loop(l):
    while not l.stop:
        poll_sockets(l, 100)
        m = l.log_reader.poll(1000)      // blocks for a second while sockets are ready
        apply(l, m)
```
After:
```text
function run_loop(l):
    while not l.stop:
        t = 100
        if l.want_log:
            t = min(t, RETRY)            // ask again soon, without spinning
        poll_sockets(l, t)
        if l.want_log:
            m = l.log_reader.poll(0)     // answers at once: records, or nothing yet
            if len(m) > 0:
                apply(l, m)
                l.want_log = more_expected(l)
// simulated, a request every 50 ms and a record every 400 ms: a request waits at most 0 instead
// of 1000 ms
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

## kafka-115 — Propagate deltas, build the shared payload once, and skip no-op transitions

### Generic form
Before:
```text
function on_change(s, key, value):
    put(s.state, key, value)
    for m in s.members:
        send(m, {version: 0, full: copy_of(s.state)})    // everything, for everyone, each time
```
After:
```text
function on_change(s, key, value):       // s.version starts at 0, m.version of a newcomer at -1
    if has(s.state, key) and get(s.state, key) == value:
        return                           // nothing has changed
    put(s.state, key, value)
    s.version += 1
    change = {version: s.version, key: key, value: value}    // built once, shared by all
    full = none
    for m in s.members:
        if m.version == s.version - 1:
            send(m, change)
        else:                            // new, or it has missed something
            if full == none:
                full = {version: s.version, full: copy_of(s.state)}
            send(m, full)
        m.version = s.version
// counted, 200 keys and 20 members: 190x fewer entries sent
// a receiver that sees a gap in the versions must ask for the full state: set m.version = -1
```

## kafka-116 — Batch control-plane writes and requests across all affected entities

### Generic form
Before:
```text
function move_groups(store, groups):
    for g in groups:
        all = read_file(store)           // the whole file once per group
        all[g.id] = g.state
        write_file(store, all)
```
After:
```text
function move_groups(store, groups):
    if len(groups) == 0:
        return
    all = read_file(store)
    for g in groups:
        all[g.id] = g.state
    write_file(store, all)               // to a new file, then renamed: all of it or nothing
// counted, 500 groups: the file is read and written 1 instead of 500 times
// with requests instead of a file: limit the size of a batch, and keep the single form for old
// servers
```

## kafka-117 — Avoid stop-the-world rebalances: sticky placement, incremental cooperative protocols, static identities

### Generic form
Before:
```text
function assign(parts, members, old):    // old is not looked at: nearly everything moves
    plan = new_map()
    for i in 0..len(parts):
        put(plan, parts[i], members[i % len(members)])
    return plan
```
After:
```text
function assign(parts, members, old):    // old: part -> member; there is at least one member
    base = floor(len(parts) / len(members))
    extra = len(parts) % len(members)    // so many members get base + 1
    count = new_map()
    for m in members:
        put(count, m, 0)
    plan = new_map()
    free = []
    for p in parts:
        m = get(old, p)
        n = get(count, m)                // none: new part, or its member has left
        if n != none and (n < base or (n == base and extra > 0)):
            if n == base:
                extra -= 1
            put(count, m, n + 1)
            put(plan, p, m)              // stays where its state is
        else:
            append(free, p)
    for m in members:
        while len(free) > 0 and (get(count, m) < base or (get(count, m) == base and extra > 0)):
            if get(count, m) == base:
                extra -= 1
            put(count, m, get(count, m) + 1)
            put(plan, pop(free), m)
    return plan
// simulated, up to 120 parts, members come and go: 2.5x fewer parts move, just as evenly spread
// give each member a fixed name, so that a restart within a time limit moves nothing at all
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

## kafka-120 — Bound replay with periodic snapshots, triggered by bytes and age

### Generic form
Before:
```text
function on_append(l, rec):
    append(l.log, rec)
    apply(l.state, rec)
    l.count += 1
    if l.count == 1000:                  // small or large records, busy or quiet: the same
        take_snapshot(l)
        l.count = 0
```
After:
```text
function on_append(l, rec, now):         // l.bytes and l.oldest start at 0
    if l.bytes == 0:
        l.oldest = now                   // the first one that the last snapshot does not hold
    append(l.log, rec)
    apply(l.state, rec)
    l.bytes += len(rec)
    if l.bytes >= MAX_BYTES:
        snapshot_now(l)
function on_timer(l, now):               // for quiet times, when MAX_BYTES never comes
    if l.bytes > 0 and now - l.oldest >= MAX_AGE:
        snapshot_now(l)
function snapshot_now(l):
    take_snapshot(l)                     // write, sync, rename, then cut the log
    l.bytes = 0
// simulated, records of 10 B to 50 KB: the longest log to replay 27 MB -> 1 MB (the limit)
// a snapshot costs as much as the state is large: with a big state choose a larger MAX_BYTES
```

## kafka-121 — Make startup proportional to unsafe work: bounded, parallel and lazy recovery

### Generic form
Before:
```text
function open_store(segments):
    for s in segments:                   // 20,000 files
        check_records(s)
        s.index = load_index(s)
```
After:
```text
function open_store(segments, mark):     // mark: {clean, safe}, written with each sync; clean only
    if not mark.clean:                   // by an orderly stop, and removed at the start
        for s in segments:
            if s.end > mark.safe:
                cut_after_last_good(s, mark.safe)      // usually one file
    remove_mark()
function index_of(s):                    // opened by the first reader
    if s.index == none:
        lock(s.mutex)
        if s.index == none:              // another one may have been faster
            s.index = load_index(s)
        unlock(s.mutex)
    return s.index
// counted for 20,000 files with one written since the last sync: 1 instead of 20,000 files checked
// after a crash and none after an orderly stop; 800 random schedules: an index is loaded once
```

## kafka-123 — Shut down in time proportional to the slowest component, not the sum

### Generic form
Before:
```text
function stop_all(workers):
    for w in workers:
        w.stopping = true
        wait_for_exit(w)                 // the next one has not even been told
```
After:
```text
function stop_all(workers):
    for w in workers:
        w.stopping = true
        put_message(w.inbox, WAKE_UP)    // it may be waiting for work with a long timeout
    for w in workers:
        wait_for_exit(w)                 // they all wind down at the same time
// simulated, 8 workers of 0-100 ms and a poll timeout of 100 ms: 8.9x sooner
// stop those who produce work before those who consume it: one such round for each stage
```

## kafka-124 — Request, cache and refresh only the metadata you actually use

### Generic form
Before:
```text
function send_to(c, topic, message):
    all = fetch_metadata("all topics")   // a round trip for each message
    return send(all[topic], message)
```
After:
```text
function send_to(c, topic, message):
    for i in 0..3:
        m = c.map[topic]
        if m == none:
            m = {leader: fetch_metadata(topic), used: 0}
            c.map[topic] = m
        m.used = now()                   // a timer removes what is unused for 5 minutes
        r = send(m.leader, message)
        if r != "not leader":
            return r
        remove_key(c.map, topic)         // stale: the wrong server has told us so
    return "failed"
// simulated, 5,000 messages, a leader changes ten times: 12 instead of 5000 requests for metadata,
// nothing lost
// only where a wrong target answers with an error; a wrong answer that looks right stays unnoticed
```

## kafka-125 — Rate-limit expensive coordinator computations and run them off the state-machine thread

### Generic form
Before:
```text
function on_change(g):                   // 100 members join one after another: 100 plans
    g.plan = make_plan(copy_of(g.members))       // and the thread serves nobody meanwhile
```
After:
```text
function on_change(g):                   // g.epoch and g.last start at 0, the flags at false
    g.epoch += 1
    g.stale = true                       // g.plan goes on serving as it is
function each_tick(g, now):
    if g.stale and not g.running and now - g.last >= INTERVAL:
        g.stale = false
        g.running = true
        g.last = now
        start_in_background(g, copy_of(g.members), g.epoch)  // ends with on_plan
function on_plan(g, plan, epoch):        // back on the thread that owns g
    g.running = false
    if epoch == g.epoch:
        g.plan = plan                    // else g.stale is set, and the next one is coming
// simulated, bursts of 50 joins: 25x fewer plans
// everyone sees the old plan for up to INTERVAL and more; if changes never stop, take it anyway
```

## kafka-126 — Spend consensus work only where the protocol counts it

### Generic form
Before:
```text
function on_records(node, records):
    node.log.write(records)
    node.log.sync()                      // on every machine
    node.answer(node.log.end)
function on_timer(leader, now):
    for p in leader.peers:
        p.send("heartbeat")
```
After:
```text
function on_records(node, records):
    node.log.write(records)
    if node.has_vote:                    // only these answers decide whether a record is safe
        node.log.sync()
    node.answer(node.log.end)
function on_vote_given(node):            // before its first answer that counts
    node.log.sync()
    node.has_vote = true
function on_timer(leader, now):          // p.last_sent: set by every message
    for p in leader.peers:
        if now - p.last_sent >= 50:
            p.send("heartbeat")
            p.last_sent = now
// counted for 3 voters and 20 observers: 3 instead of 23 syncs for each write; no heartbeats while data flows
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

## kafka-129 — Store data as an append-only log split into immutable, offset-named segments

### Generic form
Before:
```text
function append_record(l, rec):          // l.recs: one file, l.first: offset of its first record
    append(l.recs, rec)
function drop_before(l, offset):
    n = min(max(offset - l.first, 0), len(l.recs))
    l.recs = view(l.recs, n, len(l.recs))        // writes all the rest again
    l.first += n
function read_record(l, offset):
    if offset < l.first or offset >= l.first + len(l.recs):
        return none
    return l.recs[offset - l.first]
```
After:
```text
function append_record(l, rec):          // l.segs starts with one: {first: 0, recs: []}
    s = l.segs[len(l.segs) - 1]
    if len(s.recs) == MAX_RECS:          // or it has become too old
        s = {first: s.first + len(s.recs), recs: []}     // the file is named after .first
        append(l.segs, s)
    append(s.recs, rec)
function drop_before(l, offset):         // whole files only, and never the last one
    while len(l.segs) > 1 and l.segs[1].first <= offset:
        delete_segment(pop_front(l.segs))
function read_record(l, offset):
    lo = 0
    hi = len(l.segs)
    while lo < hi:                       // the last segment that starts at or before offset
        mid = floor((lo + hi) / 2)
        if l.segs[mid].first <= offset:
            lo = mid + 1
        else:
            hi = mid
    if lo == 0:
        return none
    s = l.segs[lo - 1]
    if offset - s.first >= len(s.recs):
        return none
    return s.recs[offset - s.first]
// counted, keeping the last 2,000 records: nothing is written twice; before, 13 rewrites of each
// differs: up to one segment of old records stays readable after drop_before
```

## kafka-130 — Let the page cache absorb writes and batch fsync; get durability from replicas

### Generic form
Before:
```text
function append_batch(log, batch):
    write(log.file, batch)
    sync(log.file)
```
After:
```text
function append_batch(log, batch):       // the other copies answer before the client is told
    write(log.file, batch)               // in the memory of the system: outlives the process,
    log.unsynced += batch.count          // not a power failure of all copies at once
    if log.unsynced >= MAX_RECORDS:
        sync_log(log)
function on_timer(log):
    if log.unsynced > 0:                 // nothing new: no call
        sync_log(log)
function sync_log(log):
    n = log.unsynced
    if sync(log.file):
        log.unsynced -= n                // what came in the meantime is not covered
// counted: 81 instead of 1,000 syncs; timed, 200 bytes: a write with a sync takes about 2,000 us,
// without one 2, with a sync by a helper every 50 ms 2.8
// with a single copy a power failure loses all that was confirmed since the last sync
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

## kafka-136 — Delete files by rename, then unlink later in the background

### Generic form
Before:
```text
function drop_segment(l, s):
    lock(l.mutex)
    remove(l.segments, s.base)
    delete_file(s.path)                  // large file: appends and reads wait for the disk
    unlock(l.mutex)
```
After:
```text
function drop_segment(l, s, now):        // l.doomed starts empty
    lock(l.mutex)
    remove(l.segments, s.base)
    rename_file(s.path, s.path + ".deleted")     // short; whoever has it open reads on
    append(l.doomed, {path: s.path + ".deleted", at: now + DELAY})
    unlock(l.mutex)
function each_second(l, now):            // on a background thread
    loop:
        path = none
        lock(l.mutex)
        if len(l.doomed) > 0 and l.doomed[0].at <= now:
            path = pop_front(l.doomed).path
        unlock(l.mutex)
        if path == none:
            return
        delete_file(path)                // no lock is held
function at_start(dir):
    for name in list_names(dir):
        if ends_with(name, ".deleted"):
            delete_file(dir + "/" + name)        // left over from a crash
// simulated, 30 ms per unlink: the lock is held 0.1 ms instead of 30 ms
// Windows refuses to rename a file that others have open without the right sharing mode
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

## kafka-140 — Make background compaction resumable within a fixed memory budget

### Generic form
Before:
```text
function clean(l):                       // keep only the newest record of each key
    newest = new_map()
    for r in l.recs:
        put(newest, r.key, r.at)
        if len(newest) > MAX_KEYS:
            return false                 // no memory for so many: this log is never cleaned
    kept = []
    for r in l.recs:
        if get(newest, r.key) == r.at:
            append(kept, r)
    l.recs = kept
    return true
```
After:
```text
function clean(l):                       // l.cleaned: next position to look at, starts at 0
    newest = new_map()
    end = l.cleaned
    for r in l.recs:
        if r.at >= l.cleaned:
            if len(newest) == MAX_KEYS and not has(newest, r.key):
                break                    // full: this is as far as this pass goes
            put(newest, r.key, r.at)
            end = r.at + 1
    kept = []
    for r in l.recs:                     // older records too: a newer one may have come
        if r.at >= end or not has(newest, r.key) or get(newest, r.key) == r.at:
            append(kept, r)
    l.recs = kept
    l.cleaned = end                      // the next pass goes on from here
    return true
// simulated, 5,000 keys and room for 1,000: the log shrinks from 40,000 records to 5,000 in 36 passes
// each pass copies the clean part again: with far too little room most of the work is copying
```

## kafka-142 — Tune embedded storage engines to the data's real role, and test that the tuning applies

### Generic form
Before:
```text
function open_store(name):
    return open_database(name, {})       // its own log although everything is in the outer log already
```
After:
```text
OPTIONS = {log: false, sync: false, memory: 16 * 1024 * 1024}
function open_store(name, is_small):
    o = copy_options(OPTIONS)
    if is_small:
        o.memory = 64 * 1024             // a table with a few hundred rows
    return open_database(name, o)
function recover(store, outer_log):
    for r in outer_log.read_from(store.last_saved()):    // must bring back everything
        store.put(r.key, r.value)
function test_options():
    s = open_store("test", false)
    s.put("a", 1)
    if s.statistics().log_writes != 0:   // options get lost when code is moved
        fail("the option does not arrive")
// counted: 1 instead of 2 log writes for each change
```

## kafka-143 — Answer from the fast tier first, and stop re-listing the slow tier once validated

### Generic form
Before:
```text
function total_size(p):
    n = 0
    for f in list_remote(p):             // 100 ms and a fee, at each check
        n += f.size
    return n
```
After:
```text
function total_size(p):
    if p.total == none:
        n = p.changes                    // counted up by each change
        sum = 0
        for f in list_remote(p):
            sum += f.size
        if n != p.changes:
            return sum                   // it changed meanwhile: do not keep this one
        p.total = sum
    return p.total
function on_added(p, size):
    p.changes += 1
    if p.total != none:
        p.total += size
function on_removed(p, size):
    p.changes += 1
    if p.total != none:
        p.total -= size
function on_new_leader(p):               // others may have changed it
    p.changes += 1
    p.total = none
// simulated, 400 random histories: the kept total is always right; one listing after a change of
// leader instead of one for each check
```

## kafka-145 — Delay moving data to the cold tier while it still lives in the hot tier

### Generic form
Before:
```text
function on_closed(t, s):
    upload(s)                            // stored twice for as long as it is also kept here
    s.uploaded = true
function each_minute(t, now):
    while len(t.local) > 0 and now - t.local[0].closed_at >= KEEP_LOCAL:
        drop_local(pop_front(t.local))
```
After:
```text
function each_minute(t, now):            // t.local: closed segments, oldest first
    for s in t.local:
        if now - s.closed_at < LAG:      // LAG: well below KEEP_LOCAL
            break
        if not s.uploaded:
            upload(s)
            s.uploaded = true
    while len(t.local) > 0 and now - t.local[0].closed_at >= KEEP_LOCAL:
        if not t.local[0].uploaded:
            break                        // never drop the only copy
        drop_local(pop_front(t.local))
// simulated, a third of the segments is deleted early: 30% fewer uploads, 7x less stored twice
// the last LAG minutes exist on this machine and its replicas only
```

## kafka-146 — Derive related file names from the primary key instead of scanning directories

### Generic form
Before:
```text
function delete_segment(dir, base):
    for name in list_names(dir):         // thousands of entries, to find three
        if starts_with(name, base + "."):
            delete_file(dir + "/" + name)
```
After:
```text
function delete_segment(dir, base):      // the names follow from the key
    for ext in [".log", ".index", ".time"]:
        delete_file(dir + "/" + base + ext)      // a missing one is no error
// 5,000 files in the folder, NTFS: 6x
// one listing at start-up is still needed, for what a crash has left behind
```

## kafka-147 — Give diagnostic tools a byte cap on production data

### Generic form
Before:
```text
function dump(file):
    for r in parse(file.read(0, file.size)):
        print(r)
```
After:
```text
function dump(file, limit):              // record: 4 bytes of length, then the data
    data = file.read(0, min(file.size, limit))
    at = 0
    while at + 4 <= length(data):
        n = u32_at(data, at)
        if at + 4 + n > length(data):
            break                        // cut by the limit: stop after the last whole record
        print(data[at + 4..at + 4 + n])
        at += 4 + n
    if at < file.size:
        print_note("stopped at byte " + at)
// computed for a file of 1 GB and a limit of 1 MB: a thousandth of the reads on a machine that is in use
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

## kafka-149 — Wake parked requests on exactly the state changes they wait for, promptly and without flooding

### Generic form
Before:
```text
function park(w):
    append(waiting, w)
function on_append(part):                // under the lock of part; other events are forgotten
    for w in copy_of(waiting):           // wakes also those who wait for something else
        if is_satisfied(w):
            answer(w)
            remove_value(waiting, w)
```
After:
```text
function park(t, w):                     // t.by_key: key -> requests, with a lock of its own
    for k in w.keys:                     // every partition that it waits for
        if not has(t.by_key, k):
            put(t.by_key, k, [])
        append(get(t.by_key, k), w)
    check(t, w)                          // it may have come true while it was being added
function on_event(t, k):                 // append, commit, leader change, delete: all of them
    append(t.touched, k)
function after_unlock(t):                // same request, but no lock is held any more
    while len(t.touched) > 0:
        k = pop(t.touched)
        if has(t.by_key, k):
            for w in copy_of(get(t.by_key, k)):
                check(t, w)
function check(t, w):
    if not w.done and is_satisfied(w):
        w.done = true
        for k in w.keys:                 // from every list, or they fill up with dead entries
            remove_value(get(t.by_key, k), w)
            if len(get(t.by_key, k)) == 0:
                remove(t.by_key, k)
        answer(w)
// simulated, 500 requests that wait on 1 to 3 of 100 partitions: 47x fewer checks
// one kind of event that nobody reports, and its requests wait for the full timeout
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

## kafka-153 — Piggyback control information on the data path instead of a separate round trip

### Generic form
Before:
```text
function follow(f):                      // after every change of the leader
    d = ask(f.leader, {what: "end of epoch", from: f.at, epoch: f.epoch})
    while d != none:                     // see find_divergence below
        cut_log(f, d)
        d = ask(f.leader, {what: "end of epoch", from: f.at, epoch: f.epoch})
    fetch(f)                             // a second round trip
```
After:
```text
function fetch(f):                       // f.epoch: epoch of the last record in f.log
    r = ask(f.leader, {what: "records", from: f.at, epoch: f.epoch})
    if r.diverged != none:               // the answer comes instead of the records
        cut_log(f, r.diverged)           // and the next fetch checks again
        return
    append_all(f.log, r.records)
    f.at += len(r.records)
    if len(r.records) > 0:
        f.epoch = r.records[len(r.records) - 1].epoch
function cut_log(f, d):                  // also sets f.at and f.epoch to the new end
    truncate(f, min(d.at, end_of_epoch(f.log, d.epoch)))
function answer_fetch(l, q):             // on the leader
    d = find_divergence(l, q)
    if d != none:
        return {diverged: d}
    return {diverged: none, records: records_from(l, q.from)}
function find_divergence(l, q):
    e = last_epoch_up_to(l.log, q.epoch) // the largest one in this log that is <= q.epoch
    end = end_of_epoch(l.log, e)         // position after the last record with an epoch <= e
    if q.from > 0 and (e != q.epoch or q.from > end):    // the position alone is not enough
        return {epoch: e, at: end}
    return none
// counted: 1 round trip after a change of leader instead of 2, except when logs have diverged
// needs a new version of the message: old servers must still get the separate question
```

## kafka-154 — One fetcher per source node, fetching many streams per request

### Generic form
Before:
```text
function follow_all(streams):
    for s in streams:
        start_thread(fetch_loop, [s])    // a thread and a connection for each stream
function fetch_loop(streams):
    while keep_running():
        for r in ask(streams[0].source, streams):
            store_records(r)
```
After:
```text
function follow_all(streams):
    by_source = new_map()
    for s in streams:
        if not has(by_source, s.source):
            put(by_source, s.source, [])
        append(get(by_source, s.source), s)
    for source in by_source:
        start_thread(fetch_loop, get(by_source, source))
function fetch_loop(streams):            // one request for all of them
    while keep_running():
        for r in ask(streams[0].source, streams):
            if r.error == none:
                store_records(r)
            else:
                retry_later(r.stream)    // the others go on
// counted, 600 streams from 3 nodes: 200x fewer threads, connections and requests
// a source that cannot keep up needs two or three of these, not one per stream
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

## kafka-156 — Bound in-flight memory per connection: read one request at a time and mute when memory is short

### Generic form
Before:
```text
function on_readable(c):
    while true:
        r = read_request(c)              // everything that has arrived goes into memory
        if r == none:
            return
        append(c.queue, r)
```
After:
```text
function on_readable(c, m):              // m.left: bytes that all requests together may use
    if c.busy:                           // starts as false
        return                           // the rest waits in the socket, and then at the sender
    size = peek_size(c)
    if size == none:
        return
    if m.left <= 0:
        append(m.muted, c)
        stop_reading(c)
        return
    m.left -= size                       // may go below 0 once: large requests get through
    c.busy = true
    stop_reading(c)
    serve(c, read_request(c), size)
function on_answered(c, m, size):
    m.left += size
    c.busy = false
    start_reading(c)                     // also reports what has been waiting there
    if m.left > 0:
        list = m.muted
        m.muted = []                     // first: whoever finds too little left is muted again
        for x in list:
            start_reading(x)
// simulated, 200 clients send faster than they are served, one of them 5 MB at once, m.left is 1 MB:
// at most 6 MB in memory instead of 113 MB
// one request at a time: a client that wants more in parallel opens another connection
```

## kafka-157 — Route each request to the cheapest capable node

### Generic form
Before:
```text
function pick_node(nodes):               // for a question that any of them can answer
    return nodes[random(len(nodes))]     // perhaps a new connection, perhaps behind a large request
```
After:
```text
function pick_node(nodes):               // n.flying: requests that wait for an answer
    start = random(len(nodes))
    best = none
    for i in 0..len(nodes):
        n = nodes[(start + i) % len(nodes)]
        if n.connected and n.flying == 0:
            return n                     // cannot get better
        if n.connected and (best == none or n.flying < best.flying):
            best = n
    if best == none:
        return nodes[start]              // none is open: this one gets a new connection
    return best
// simulated, 10 nodes, half of them connected and often busy: the wait is 12x shorter
// only for reads that may be a little old, and for metadata
```

## kafka-158 — Serve reads from the closest replica

### Generic form
Before:
```text
function read(client, part):
    return ask(part.leader, part, client.at)
```
After:
```text
function choose_replica(leader, client, part):   // on the leader, which knows how far each one is
    for r in part.replicas:
        if r.zone == client.zone and r.in_sync and r.start <= client.at and client.at <= r.end:
            return r
    return leader
function read(client, part):
    source = client.source ?? part.leader
    a = ask(source, part, client.at)
    if a.better_source != none:
        client.source = a.better_source  // next time
    if a.failed:
        client.source = none             // back to the leader
    return a
// computed for 3 zones and readers in all of them: none instead of 2 of 3 bytes read cross a zone
// new data arrives a little later: a replica must have it first
```

## kafka-159 — Shape retries to the failure: fast first retry for expected races, short server-side waits, per-round backoff, negative caching

### Generic form
Before:
```text
function with_retry(op, items):
    for x in items:
        while not call(op, x):
            sleep(100)                   // each item for itself, and 100 ms from the start
```
After:
```text
function with_retry(op, items):
    left = items
    wait = 5                             // nearly always enough for a race that is expected
    while len(left) > 0:
        again = []
        for x in left:
            if not call(op, x):
                append(again, x)
        left = again
        if len(left) > 0:
            sleep(wait)                  // once per round, not per item
            wait = min(wait * 3, 1000)
// simulated, 50 items of which 1 in 5 is ready only after 4 ms: 100 ms -> 5 ms
// add some randomness and a limit when many clients can fail for the same reason
```

## kafka-161 — Encrypted connections: drain per readiness event, but stop revisiting channels that cannot progress

### Generic form
Before:
```text
function on_readable(c):
    b = read_socket(c)                   // one buffer, then back to the poller
    append_bytes(c.raw, b)
    r = decrypt_one(c)                   // none: only part of a record is here
    if r != none:
        take(c, r)
function has_more(c):
    return len(c.raw) > 0                // also true for half a record: spins for nothing
```
After:
```text
function on_readable(c):
    room = ROOM                          // what this connection may take per turn
    while room > 0:
        r = decrypt_one(c)
        if r == none:
            b = read_socket(c)
            if len(b) == 0:
                break                    // the socket is empty, and no whole record is here
            append_bytes(c.raw, b)
        else:
            take(c, r)
            room -= len(r)
    c.ended_early = room <= 0
function has_more(c):                    // asked before the loop sleeps
    return c.ended_early                 // else only new bytes can help, and the poller sees those
// simulated, records of 16 KB: 7.2x fewer turns of the loop; without any progress: 41, not 1,500
// without ROOM one busy connection would keep the others waiting
```

## kafka-162 — When encryption rules out sendfile, make the user-space copy cheap

### Generic form
Before:
```text
function send_file(c, file):
    while c.at < file.size:
        part = file.read(c.at, 8192)     // new memory each time, even if the socket takes nothing
        c.at += length(part)
        append_all(c.out, encrypt(part))
        c.write_some()                   // what remains piles up
```
After:
```text
function send_file(c, file):             // called again when the socket can take more
    repeat:
        if not c.write_all_waiting():    // the last block first
            return "wait"
        if c.at >= file.size:
            return "done"
        n = file.read_into(c.buffer, c.at, 32768)        // the same memory for every block
        c.at += n
        c.out = encrypt(c.buffer[0..n])
// simulated for a file of 1 MB and a client that takes 16 KB at a time: at most 32 KB wait instead of 0.5 MB,
// and 32 instead of 128 reads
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

## kafka-165 — Keep service fair across connections and destinations

### Generic form
Before:
```text
function serve(s, dest):                 // s.cursor: one for all destinations
    items = get(s.lists, dest)
    s.cursor += 1
    send(dest, items[s.cursor % len(items)])     // may skip the same ones for ever
```
After:
```text
function serve(s, dest):                 // s.lists: destination -> items, in order of their turn
    items = get(s.lists, dest)
    for i in 0..len(items):
        x = items[i]
        if send_data(dest, x) > 0:       // was really served, not only looked at
            remove_at(items, i)
            append(items, x)             // to the end of its own queue
            return true
    return false                         // nobody had anything; the order stays
// simulated, two destinations in turn: all 4 items get the same share; before, 2 got nothing
// one list per destination: remove it together with the destination
```

## kafka-166 — Keep the per-partition replication loop free of lookups, clock reads and allocations

### Generic form
Before:
```text
function update(parts, tables, clock):
    for p in parts:
        t = get(tables.throttled, p.id)          // side table
        now = clock.now()
        if quota_exceeded(now) and t and not p.in_sync:
            p.wait_until = now + 100
        else:
            p.wait_until = 0
```
After:
```text
function update(parts, tables, clock):   // p.throttled is kept up to date by whoever changes the table
    exceeded = none                      // asked at most once in a pass
    now = none
    for p in parts:
        p.wait_until = 0                 // 0: no delay
        if not p.in_sync and p.throttled:        // cheap tests first; most followers are in sync
            if exceeded == none:
                now = clock.now()
                exceeded = quota_exceeded(now)
            if exceeded:
                p.wait_until = now + 100
// counted for 1,000 parts of which 1% lag: 1 clock reading and no look-up instead of 1,000 of each
```

## kafka-167 — Replicas validate authoritative metadata from the leader instead of recomputing it

### Generic form
Before:
```text
function on_batch(f, b):                 // the follower does the work of the leader again
    recs = decompress(b.data)
    for r in recs:
        r.offset = f.next
        f.next += 1
    append(f.log, {first: recs[0].offset, last: f.next - 1, data: compress(recs)})
```
After:
```text
function on_batch(f, b):                 // b.first and b.last: given by the leader
    if b.first < f.next or b.last < b.first or b.checksum != checksum_of(b.data):
        fail("the batch does not fit to the log")
    append(f.log, b)                     // as it came
    f.next = b.last + 1
// nothing is unpacked or packed any more: what is left is a checksum over the bytes
// only from an authenticated leader; what clients send must still be checked record by record
```

## kafka-168 — Align delivery to stored batch boundaries and merge adjacent ranges

### Generic form
Before:
```text
function on_acquired(out, offsets, tries):
    for i in 0..len(offsets):            // an entry for each record
        append(out, {first: offsets[i], last: offsets[i], tries: tries[i]})
```
After:
```text
function on_acquired(out, offsets, tries):       // offsets go up
    for i in 0..len(offsets):
        n = len(out)
        if n > 0 and out[n - 1].last + 1 == offsets[i] and out[n - 1].tries == tries[i]:
            out[n - 1].last = offsets[i]
        else:
            append(out, {first: offsets[i], last: offsets[i], tries: tries[i]})
// counted, 1 of 50 records was tried before: 20x fewer entries in the answer
// let the limit on records end at a stored batch, or that batch has to be read twice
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

## kafka-172 — Look up loggers once, never per request or per object

### Generic form
Before:
```text
function make_connection(loggers, id):
    lock(loggers)
    log = get(loggers.all, "net.Connection")
    unlock(loggers)
    return {id: id, log: log}
```
After:
```text
LOG = none
function start(loggers):                 // once for the class
    LOG = get(loggers.all, "net.Connection")
function make_connection(loggers, id):
    return {id: id, log: LOG}
// timed: 39 to 43x faster, 21 to 23 ns less for each object
```

## kafka-173 — Make metric recording one cheap branch: check enablement once, reuse a timestamp, skip empty sensors and unused quota checks

### Generic form
Before:
```text
function on_record(m, r):
    m.sensors.bytes.record(len(r), now())
    m.sensors.count.record(1, now())
    m.sensors.age.record(now() - r.time, now())          // 4 clock readings for each record
```
After:
```text
function on_batch(m, records):
    if not m.enabled:                    // decided when the configuration was read
        return
    t = now()                            // good enough for rates and for the age
    bytes = 0
    oldest = 0
    for r in records:
        bytes += len(r)
        oldest = max(oldest, t - r.time)
    m.sensors.bytes.record(bytes, t)
    m.sensors.count.record(len(records), t)
    if m.sensors.age.used:
        m.sensors.age.record(oldest, t)  // one value for the batch: differs by design
// counted, batches of 500: 2,000x fewer clock readings, 500x fewer updates
// a histogram of single values needs every record
```

## kafka-174 — Keep metric registries and hot counters free of contention and O(n) inserts

### Generic form
Before:
```text
function count(m, name, thread):
    lock(m)
    if not has(m.all, name):             // a hit waits here as well
        m.all = copy_with(m.all, name, {cells: zeros(1)})    // a new copy of the whole map
    get(m.all, name).cells[0] += 1
    unlock(m)
function value(m, name):
    return sum(get(m.all, name).cells)
```
After:
```text
function count(m, name, thread):         // m.all: a map that many threads may read and change
    c = get(m.all, name)
    if c == none:
        c = put_if_missing(m.all, name, {cells: zeros(8)})    // returns the one that is in the map
    c.cells[thread % 8] += 1             // atomic; each cell in a cache line of its own
function value(m, name):
    return sum(get(m.all, name).cells)
// timed: hits that share the lock 3.3 to 9x faster with 8 threads, 0.88 to 1.26x with 1; cells for
// each thread 0.9 to 5.1x more with 8 threads, nothing with 1
// a sum over cells is not a snapshot: do not steer by it
```

## kafka-175 — Build descriptive metric metadata lazily, and do not create metrics for disabled features

### Generic form
Before:
```text
function make_metric(name, tags):
    return {name: name, info: describe(name, tags), value: 0}
function info(m):
    return m.info
```
After:
```text
function make_metric(name, tags):        // tags must not change later, or be copied here
    return {name: name, tags: tags, info: none, value: 0}
function info(m):
    if m.info == none:
        m.info = describe(m.name, m.tags)
    return m.info
// timed: 13 to 15x faster when nobody asks, 9 to 13x when 1% are read, equal when all are
```

## kafka-176 — Bound the memory of metrics: expire idle sensors, shrink buffers, share strings

### Generic form
Before:
```text
function sensor_for(m, client):
    if m.map[client] == none:
        m.map[client] = new_sensor(client)               // stays, although the client is long gone
    return m.map[client]
```
After:
```text
function sensor_for(m, client, t):
    s = m.map[client]
    if s == none:
        s = new_sensor(client)
        m.map[client] = s
    s.last = t
    return s
function each_minute(m, t):
    old = []
    for client, s in m.map:
        if t - s.last > IDLE:
            append(old, client)          // not while walking through the map
    for client in old:
        remove(m.map, client)            // under the same lock as sensor_for
// simulated, 100 new clients per minute that stay for 5, IDLE 60 minutes, 1 day: 6,500 sensors
// instead of 144,000
// who keeps a reference to a sensor writes to one that nobody reads any more: ask for it again
```
