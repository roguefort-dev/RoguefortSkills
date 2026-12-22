# Before/after examples for kafka cards (15 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## kafka-NNN /{p=1;print;next} /^## /{p=0} p' kafka.md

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
