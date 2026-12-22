# Before/after examples for redis cards (159 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## redis-NNN /{p=1;print;next} /^## /{p=0} p' redis.md

## redis-001 — Do one lookup per logical operation, not two

### Generic form
Before:
```text
if find(key) == NOT_FOUND:
    if growth_left == 0: grow()
    i = find_first_free(hash)      # walks the same groups again
    put(i, key)
```
After:
```text
(found, group, empty_mask) = find_with_state(key)
if not found:
    hint = group + lowest_bit(empty_mask)
    if growth_left > 0 and no_tombstones:
        i = hint
    else:
        i = slow_prepare(hash)     # grow or look for an earlier tombstone
    put(i, key)
```

## redis-002 — Keep a handle to your container node for O(1) removal

### Generic form
Before:
```text
function remove(list, client):       // walks to the node that holds client
    n = list.next                    // list is a ring with a sentinel node
    while n != list:
        if n.client == client:
            n.prev.next = n.next
            n.next.prev = n.prev
            return
        n = n.next
```
After:
```text
function add(list, client):
    n = {client: client, prev: list.prev, next: list}
    list.prev.next = n
    list.prev = n
    client.node = n                  // remembered; or embed the links in the client
function remove(list, client):
    n = client.node
    if n == none: return
    n.prev.next = n.next
    n.next.prev = n.prev
    client.node = none
// 370-380x with 2,000 members, no reliable gain with 16
// every path that unlinks the node must clear the handle
```

## redis-003 — Replace linear scans with a hashed or sorted index

### Generic form
Before:
```text
function find(names, name):          // compares with every name
    for i in 0..len(names):
        if names[i] == name: return i
    return -1
```
After:
```text
function build(names):               // once; again whenever the names change
    index = map()
    for i in 0..len(names):
        if not index.has(names[i]): index.put(names[i], i)
    return index
function find(index, name):
    if index.has(name): return index.get(name)
    return -1
// hash: 1.2x with 16 names, 7x with 100; sorted array and binary search: 1.0x, 2.5-2.9x, 21-23x with 2,000
// loses with 6 names: 0.55x for both
```

## redis-004 — Approximate exact policies by sampling: sampled LRU/LFU with a persistent candidate pool

### Generic form
Before:
```text
function touch(cache, e):
    cache.list.unlink(e)                     // every read rewrites up to six links
    cache.list.push_front(e)
function victim(cache): return cache.list.last()
```
After:
```text
function touch(cache, e):
    e.used = cache.clock                     // a coarse clock, one store
function victim(cache):                      // pool: the best candidates seen so far
    for i in 0..5:
        e = random_entry(cache)
        if not cache.pool.has(e): cache.pool.add(e)
    v = oldest(cache.pool)                   // smallest e.used
    cache.pool.remove(v)
    trim(cache.pool, 16)                     // keeps the 16 oldest; drop entries that are deleted too
    return v
// 4.8-5.3x for the access path alone; the eviction path was not timed
// the victim is only probably old: compare hit rates before relying on it
```

## redis-005 — Augment ordered indexes with counts for O(log N) rank, count and offset

### Generic form
Before:
```text
function kth(root, k):               // k-th smallest key, counted from 0
    stack = [];  e = root
    while stack or e is not none:          // in-order walk past k entries
        while e is not none: stack.append(e);  e = e.left
        e = stack.pop()
        if k == 0: return e.key
        k -= 1;  e = e.right
    return none
```
After:
```text
function kth(root, k):                 // e.size: number of nodes in e's subtree
    e = root
    while e is not none:
        before = e.left.size if e.left else 0
        if k == before: return e.key
        if k < before: e = e.left
        else: k -= before + 1;  e = e.right
    return none
// rank of a key: the same descent, adding before + 1 at every step to the right
// insert, delete and rotations must update size on the whole path
// 8-10x even for k < 8 from a cold start; with an iterator already in place, just step
```

## redis-006 — Pick the algorithm per call from cheap metadata (cost model, input ratio)

### Generic form
Before:
```text
function f(a, b):                    // common elements of two sorted sets
    out = [];  i = j = 0
    while i < length(a) and j < length(b):
        if a[i] == b[j]: out.append(a[i]);  i += 1;  j += 1
        else if a[i] < b[j]: i += 1
        else: j += 1
    return out
```
After:
```text
function f(a, b):
    if length(a) > length(b): a, b = b, a
    if length(a) * bit_width(length(b)) < length(a) + length(b):
        out = []                           // few against many: probe
        for x in a:
            j = lower_bound(b, x)
            if j < length(b) and b[j] == x: out.append(x)
        return out
    return merge_intersect(a, b)           // similar sizes: the linear walk
// probing 1000 in 100k: 11x over merging; probing 50k in 100k: 0.4x, so neither alone will do
// calibrate the cost formula on the target; both branches must return the same result
```

## redis-007 — Partition the index along the dimension you query by

### Generic form
Before:
```text
function total(items, part):                 // one index over everything
    s = 0
    for (p, v) in items:
        if p == part: s += v
    return s
```
After:
```text
function total(parts, part):                 // parts[p]: a table of its own
    s = 0
    for v in parts[part]: s += v
    return s
// 400-480x to walk one of 256 partitions, against a walk over all items
// 0.70-0.92x to walk everything: 256 small tables instead of one large one
```

## redis-009 — Accumulate unordered, then order once

### Generic form
Before:
```text
s = ordered_tree()
for x in input: s.insert(x)       // O(log n) scattered nodes per element
return s in order
```
After:
```text
seen = hash_set(); v = []
for x in input:
    if seen.add(x): v.append(x)
sort(v)                            // sorts only the distinct values
return v
// pays when the input is heavily duplicated
```

## redis-010 — Walk the big space once and group by key so expensive work runs once per key

### Generic form
Before:
```text
function f(owner_of, owners):        // slots per owner
    result = []
    for o in 0..owners:
        result.append([s for s in range(0, length(owner_of)) if owner_of[s] == o])     // every slot, per owner
    return result
```
After:
```text
function f(owner_of, owners):
    result = [[] for o in 0..owners]
    for s in 0..length(owner_of):      // one walk, grouped by owner
        result[owner_of[s]].append(s)
    return result
// 16384 slots: 12-14x with 100 owners, 1.4x with 3, slower with one (0.6x)
```

## redis-011 — Turn per-element edits of packed arrays into one batched pass

### Generic form
Before:
```text
function f(a, new):                  // sorted packed array, k new values
    for x in new:
        a.insert(lower_bound(a, x), x)     // moves the tail k times
    return a
```
After:
```text
function f(a, new):
    sort(new);  n = length(a);  k = length(new)
    a += array(k)                          // grow once
    end = n
    for j in k-1 down to 0:                // from the back: each record moves once
        p = lower_bound(a, new[j], 0, end)
        a[p+j+1 : end+j+1] = a[p : end]    // overlapping move, as memmove
        a[p+j] = new[j]
        end = p
    return a
// 2 edits: no gain; 50 edits in 1000 records 3.7x; 1000 edits in 100k 65x
```

## redis-012 — Sort only the window you return (partial sort / top-K)

### Generic form
Before:
```text
copy = a[0..n]
sort(copy)
return copy[0..k]
```
After:
```text
copy = a[0..n]
partition copy so the k smallest are in copy[0..k]   // quickselect, O(n)
sort(copy[0..k])
return copy[0..k]
// better than a heap when k is a sizeable fraction of n
```

## redis-013 — Sample from a hash table in contiguous batches, not by independent random probes

### Generic form
Before:
```text
function sample(slots, k):           // slots[i] = none when empty
    out = []
    while length(out) < k:
        x = slots[random_below(length(slots))]     // a cache miss, often an empty slot
        if x is not none: out.append(x)
    return out
```
After:
```text
function sample(slots, k):
    out = [];  n = length(slots);  i = random_below(n)
    for step in 0..n:                    // at most once round the table
        if length(out) == k: break
        if slots[i] is not none: out.append(slots[i])
        i = i + 1 if i + 1 < n else 0
    return out                             // fewer than k if the table holds fewer
// 64 samples: 9x at 50% occupancy, 4-5x at 5%
// neighbours are correlated and items after long gaps are favoured: no use for statistics
```

## redis-014 — Stateless resumable iteration over a resizable hash table (reverse-binary cursor)

### Generic form
Before:
```text
function scan(table, pos, emit):             // pos: 0 at first; returns 0 at the end
    for x in table.buckets[pos]:
        emit(x)
    pos += 1                                 // after a resize, buckets are missed
    if pos >= len(table.buckets):
        return 0
    return pos
```
After:
```text
function scan(table, pos, emit):             // len(table.buckets): a power of two
    mask = len(table.buckets) - 1            // no state in the server, only pos
    for x in table.buckets[pos & mask]:
        emit(x)                              // may come twice if the table shrinks
    bit = floor(len(table.buckets) / 2)      // add 1 from the top bit down
    pos = pos & mask
    while bit > 0 and (pos & bit) != 0:
        pos -= bit
        bit = bit >> 1
    return pos + bit                         // 0: done
// in 300 scans with random resizes, 150 missed items before, none now
// items may come twice; every call visits one bucket, however full it is
```

## redis-015 — Use cache-sized blocks of packed elements as nodes (unrolled lists, B+ trees)

### Generic form
Before:
```text
function f(keys):                    // sorted sequence with inserts anywhere
    a = []
    for x in keys:
        a.insert(lower_bound(a, x), x)     // moves half of the array on average
    return a
```
After:
```text
function f(keys):                      // list of sorted blocks of at most MAX keys
    blocks = [[]]
    for x in keys:
        b = max(0, upper_bound(blocks, x, key = first_key) - 1)
        blocks[b].insert(lower_bound(blocks[b], x), x)     // moves at most MAX keys
        if length(blocks[b]) == MAX:
            half = blocks[b][MAX div 2 :];  blocks[b][MAX div 2 :] = []
            blocks.insert(b + 1, half)
    return [x for block in blocks for x in block]
// MAX = 128 keys of 8 bytes: inserts 2x at 1000 keys, 56x at 200k
// a walk over 64-key blocks was 11-20x (1000) to 80-115x (200k) faster than one node per key
// the list of blocks is itself an array: above some millions of keys make it a tree
```

## redis-016 — Exploit the ordering in your real access pattern

### Generic form
Before:
```text
function insert(list, item):         // ordered by time; walks from the oldest entry
    p = list                         // list is a ring with a sentinel node
    while p.next != list and p.next.time <= item.time: p = p.next
    link_after(p, item)
```
After:
```text
function insert(list, item):         // new items are nearly always the latest
    p = list.prev                    // so walk back from the newest
    while p != list and p.time > item.time: p = p.prev
    link_after(p, item)
// 2,000 items: 480x when always the newest, 180x with 20% late by a few places
// input in reverse order now meets the worst case instead
```

## redis-017 — Seek from whichever end is closer

### Generic form
Before:
```text
function at(list, k):                // 0 <= k < list.length
    e = list.head
    for i in 0..k: e = e.next
    return e
```
After:
```text
function at(list, k):
    if k < list.length div 2:
        e = list.head
        for i in 0..k: e = e.next
    else:
        e = list.tail                      // needs prev links and a stored length
        for i in 0..list.length - 1 - k: e = e.prev
    return e
// 2x for random k, far more if most accesses are near the tail
// still linear: with frequent access by index choose another structure
```

## redis-018 — Merge-join two sorted sequences instead of seeking per element

### Generic form
Before:
```text
for x in a:
    i = lower_bound(b, x)            // full search per element
    if b[i] == x: emit x
```
After:
```text
i = j = 0
while i < len(a) and j < len(b):
    if a[i] == b[j]: emit a[i]; i += 1; j += 1
    elif a[i] < b[j]: i += 1
    else: j += 1
// for inputs of similar size
```

### liquid-dsp 33a0e8e5f 2012-07-18 · `src/matrix/src/smatrix.c` · `SMATRIX(_mul)`
Signal: two nested loops that compare every element of one sorted index list against every element of another to find matches.
Source: https://github.com/jgaeddert/liquid-dsp/commit/33a0e8e5f (MIT)
Before:
```c
T p = 0;
int set_value = 0;
for (i=0; i<nnz_a_r; i++) {
    for (j=0; j<nnz_b_c; j++) {
        if (_a->mlist[r][i] == _b->nlist[c][j]) {
            p += _a->mvals[r][i] * _b->nvals[c][j];
            set_value = 1;
        }
    }
}
```
After:
```c
T p = 0;
int set_value = 0;
i=0;
j=0;
while (i < nnz_a_row && j < nnz_b_col) {
    unsigned int ca = _a->mlist[r][i];
    unsigned int rb = _b->nlist[c][j];
    if (ca == rb) {
        p += _a->mvals[r][i] * _b->nvals[c][j];
        set_value = 1;
        i++;
        j++;
    } else if (ca < rb)
        i++;
    else
        j++;
}
```

## redis-021 — Prefer robust worst-case behaviour over average-case heuristics

### Generic form
Before:
```text
function sort(v, lo, hi):                    // sorts v[lo..hi]
    if hi - lo <= 16:
        insertion_sort(v, lo, hi)
        return
    m = partition(v, lo, hi, v[lo])          // sorted input: every split is 0 against n - 1
    sort(v, lo, m)
    sort(v, m, hi)
```
After:
```text
function sort(v, lo, hi, depth):             // first call: depth = 2 * log2(hi - lo)
    if hi - lo <= 16:
        insertion_sort(v, lo, hi)
        return
    if depth <= 0:
        heap_sort(v, lo, hi)                 // never worse than n log n
        return
    m = partition(v, lo, hi, v[lo])
    sort(v, lo, m, depth - 1)
    sort(v, m, hi, depth - 1)
// 5-10x for 1,000 values that are already sorted, without limit as n grows; random input: no loss
// partition must leave at least one value on each side
```

## redis-022 — Fenwick tree for weighted pick and positional seek across partitions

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
update(i, d): j = i+1; while j <= n: tree[j] += d; j += j & -j
pick(): t = random(0 .. total); p = 0
    for step in powers of two from the largest <= n down to 1:
        if p + step <= n and tree[p+step] <= t:
            p += step; t -= tree[p]
    return p
// pays when weights change between picks
```

## redis-023 — Reuse a 1-D ordered index for 2-D queries via a space-filling curve

### Generic form
Before:
```text
function near(points, cx, cy, radius):
    out = []
    for p in points:
        if inside(p, cx, cy, radius): out.append(p)      // exact distance, for every point
    return out
```
After:
```text
// index: the points sorted by z = interleave(x, y), the bits of x and y in turn; 0 <= x, y < SIDE
function near(index, cx, cy, radius):        // radius >= 1
    b = 0
    while (1 << b) < radius: b += 1          // cells with a side of 2^b >= radius
    out = []
    for y in max(0, (cy >> b) - 1)..=min((SIDE - 1) >> b, (cy >> b) + 1):
        for x in max(0, (cx >> b) - 1)..=min((SIDE - 1) >> b, (cx >> b) + 1):
            z = interleave(x, y) << (2 * b)  // one cell is one range of z
            i = first_at_least(index, z)
            while i < len(index) and index[i].z < z + (1 << (2 * b)):
                if inside(index[i], cx, cy, radius): out.append(index[i])
                i += 1
    return out
// 68-360x for a radius of 100 in 100,000 points on a square of 65,536
// 0.16-0.85x for a radius of 20,000: the 9 cells cover everything, and the plain scan vectorizes
```

## redis-024 — Shrink a power-of-two hash table by masking the old index

### Generic form
Before:
```text
function shrink(head, size):
    small = array(size, none)
    for e in head:
        while e is not none:
            next = e.next
            b = hash64(e.key) & (size - 1)     // loads and hashes every key
            e.next = small[b];  small[b] = e;  e = next
    return small
```
After:
```text
function shrink(head, size):           // both sizes powers of two, size < length(head)
    small = array(size, none)
    for old in 0..length(head):
        e = head[old];  b = old & (size - 1)   // same for the whole chain
        while e is not none:
            next = e.next
            e.next = small[b];  small[b] = e;  e = next
    return small
// 1.7-1.8x with 8-byte keys, 2.2-2.4x with 40-byte keys
// only for bucket = hash & mask, and only when shrinking
```

## redis-025 — Grow capacity geometrically, never by a constant step

### Generic form
Before:
```text
append(data):
    need = length + data.size
    if need > capacity: reallocate(need)      // copies everything on each append
```
After:
```text
append(data):
    need = length + data.size
    if need > MAX: fail
    if need > capacity: reallocate(min(MAX, max(need, capacity * 2)))
```

### curl d3f9b2a490 2000-10-03 · `lib/sendf.c` · `add_buffer`
Signal: a request is emitted as many small formatted writes straight to the socket, one per header or field, with no growable buffer to collect them.
Source: https://github.com/curl/curl/commit/d3f9b2a490 (curl)
Before:
```c
sendf(data->firstsocket, data,
      "%s %s HTTP/1.0\r\n%s%s%s%s%s%s%s%s%s",
      request, ppath, /* ... header strings ... */);

while(co) {
  if(co->value && strlen(co->value)) {
    if(0 == count)
      sendf(data->firstsocket, data, "Cookie:");
    sendf(data->firstsocket, data,
          "%s%s=%s", count?"; ":"", co->name, co->value);
    count++;
  }
  co = co->next;
}
if(count)
  sendf(data->firstsocket, data, "\r\n");
```
After:
```c
req_buffer = add_buffer_init();
add_bufferf(req_buffer,
            "%s %s HTTP/1.0\r\n%s%s%s%s%s%s%s%s%s",
            request, ppath, /* ... header strings ... */);
while(co) {
  /* ... */
  add_bufferf(req_buffer,
              "%s%s=%s", count?"; ":"", co->name, co->value);
  co = co->next;
}
if(count)
  add_buffer(req_buffer, "\r\n", 2);
/* ... later: add_buffer_send(sockfd, conn, req_buffer) in one shot */

CURLcode add_buffer(send_buffer *in, void *inptr, size_t size)
{
  if(size > 0) {
    if(!in->buffer ||
       ((in->size_used + size) > (in->size_max - 1))) {
      new_size = (in->size_used+size)*2;
      if(in->buffer)
        new_rb = (char *)realloc(in->buffer, new_size);
      else
        new_rb = (char *)malloc(new_size);
      if(!new_rb)
        return CURLE_OUT_OF_MEMORY;
      in->buffer = new_rb;
      in->size_max = new_size;
    }
    memcpy(&in->buffer[in->size_used], inptr, size);
    in->size_used += size;
  }
  return CURLE_OK;
}
```

### curl 3acd1146f9 2008-09-05 · `lib/sendf.c` · `Curl_client_write`
Signal: an accumulating buffer grows on every append by allocating a new block of the exact new size, copying all old contents into it and freeing the old block.
Source: https://github.com/curl/curl/commit/3acd1146f9 (curl)
Before:
```c
newlen = len + data->state.tempwritesize;
newptr = malloc(newlen);
if(!newptr)
  return CURLE_OUT_OF_MEMORY;
/* copy the previously held data to the new area */
memcpy(newptr, data->state.tempwrite, data->state.tempwritesize);
/* copy the new data to the end of the new area */
memcpy(newptr + data->state.tempwritesize, ptr, len);
/* free the old data */
free(data->state.tempwrite);
data->state.tempwrite = newptr;
data->state.tempwritesize = newlen;
```
After:
```c
newlen = len + data->state.tempwritesize;
newptr = realloc(data->state.tempwrite, newlen);
if(!newptr)
  return CURLE_OUT_OF_MEMORY;
/* copy the new data to the end of the new area */
memcpy(newptr + data->state.tempwritesize, ptr, len);
data->state.tempwrite = newptr;
data->state.tempwritesize = newlen;
```

## redis-026 — Run background maintenance in short, time-budgeted, resumable slices

### Generic form
Before:
```text
function clean_up(table):                    // from a timer
    for i in 0..len(table):
        release_if_dead(table, i)            // the whole table in one go
```
After:
```text
cursor = 0                                   // the next slice goes on from here
function clean_up(table, budget_us):         // from a timer
    start = read_clock()
    while cursor < len(table):
        stop = min(cursor + 128, len(table)) // one clock read per 128 entries
        while cursor < stop:
            release_if_dead(table, cursor)
            cursor += 1
        if read_clock() - start >= budget_us:
            return false                     // not finished
    cursor = 0
    return true
// 1,000,000 entries: the longest pause falls from 9 ms to 0.5 ms, the total work stays the same
// one huge entry can still break the budget: such an entry needs slices of its own
```

## redis-027 — Resize hash tables incrementally, piggybacking on the buckets you already touch

### Generic form
Before:
```text
function insert(t, key):
    if t.count * 2 >= len(t.slots):
        bigger = new slots of twice the size
        for k in t.slots: if k is used: place(bigger, k)   // all at once
        t.slots = bigger
    place(t.slots, key)
    t.count += 1
```
After:
```text
function insert(t, key):
    if t.count * 2 >= len(t.slots):
        move_slots(t, len(t.old))            // finish the move before, normally nothing is left
        t.old = t.slots
        t.slots = new slots of twice the size
        t.moved = 0
    move_slots(t, 8)
    place(t.slots, key)
    t.count += 1
function move_slots(t, n):
    repeat n times while t.moved < len(t.old):
        if t.old[t.moved] is used: place(t.slots, t.old[t.moved])
        t.moved += 1
// slowest insert among 262,144: 22x shorter (46 us instead of 1.0 ms); all inserts together 0.9x
// lookups must probe t.old too until the move is done: leave moved keys in place there, so probing works
```

## redis-028 — Advance a cursor; compact the buffer once per batch

### Generic form
Before:
```text
while buffer.size >= RECORD:
    consume(buffer[0 .. RECORD])
    move buffer[RECORD ..] to the front       // O(n) per record
```
After:
```text
read = 0
while buffer.size - read >= RECORD:
    consume(buffer[read .. read + RECORD])
    read += RECORD
move buffer[read ..] to the front             // once per batch
```

## redis-029 — Cap the work per incremental step, not just the useful work

### Generic form
Before:
```text
function step(table, cursor, want):       // moves up to want entries
    moved = 0
    while moved < want and cursor < len(table):
        if table[cursor] != null: move(table[cursor]); moved += 1
        cursor += 1                       // empty slots are not counted: may walk them all
    return cursor
```
After:
```text
function step(table, cursor, want):
    moved = 0; visits = 10 * want         // a cap on slots, empty ones included
    while moved < want and visits > 0 and cursor < len(table):
        if table[cursor] != null: move(table[cursor]); moved += 1
        cursor += 1; visits -= 1
    return cursor                         // progress, even when nothing was moved
// longest step in a table of 2^20 slots, first half empty: 4,600x shorter; total work unchanged
// a call may now return nothing before the end: callers must go by the cursor, not the result
```

## redis-030 — Resize with hysteresis, and pause auto-resize during bulk mutations

### Generic form
Before:
```text
function after_insert(t):
    if t.count * 2 > t.capacity: t.resize(t.capacity * 2)
function after_remove(t):
    if t.count * 4 <= t.capacity and t.capacity > 1024: t.resize(t.capacity / 2)
```
After:
```text
function after_insert(t):
    if t.count * 2 > t.capacity: t.resize(t.capacity * 2)
function after_remove(t):                    // shrink at 1/16 full, far below the growth point
    if t.count * 16 < t.capacity and t.capacity > 1024: t.resize(t.capacity / 2)
// count swinging by 16 around a growth point: 22-30x; by 1,500 around 512: 2.1-2.5x
// a table that shrank for good keeps up to 8 times the memory until it is nearly empty
```

## redis-031 — Chunk long operations and service the event loop between chunks

### Generic form
Before:
```text
function load_all(s, items):
    for x in items:
        add_item(s, x)                   // for seconds nobody else is served
```
After:
```text
function load_all(s, items):
    n = 0
    for x in items:
        add_item(s, x)
        n += 1
        if n % 1024 == 0 and now() - s.served >= 50:    // the clock is read only now and then
            s.served = now()
            serve_waiting(s, LOADING)    // answers "loading"; must not touch what is half built
// simulated, 100,000 items of 0.1 ms: others wait at most 102 instead of 10,000 ms, for 97 looks at
// them
// requests that come in between must not start the same work again, or change what it reads
```

## redis-032 — Amortize expensive checks: test every N iterations or after a threshold delta

### Generic form
Before:
```text
function run(items, deadline):
    for i in 0..len(items):
        handle(items[i])
        if clock() > deadline: return i + 1
    return len(items)
```
After:
```text
function run(items, deadline):
    for i in 0..len(items):
        handle(items[i])
        if i % 16 == 15 and clock() > deadline: return i + 1
    return len(items)
// items of about 1 ns: 7.6-7.7x; a tie (1.01x) for items of 1.9 us
// can overrun by up to 15 items: count work units if items differ a lot
```

## redis-033 — Process a rotating slice of a large population per tick

### Generic form
Before:
```text
heartbeat():
  for c in full_list:            # grows with the heap
    collect(c)
```
After:
```text
heartbeat(force):
  c = full_list.first; seen = 0
  while c != NONE and (force or seen < K):
    next = c.next
    collect(c)
    c = next; seen += 1
  if c != NONE:
    rotate_so_that_first_is(full_list, c)
# every entry is still visited, but over several heartbeats
```

## redis-034 — Expire lazily on access plus an adaptive background sweep

### Generic form
Before:
```text
function set_expiry(db, k, t):
    db.by_time.remove(db.expiry[k], k)    // ordered index kept exact on every write
    db.expiry[k] = t
    db.by_time.insert(t, k)
```
After:
```text
function read(db, k, now):                // expiry: time per slot, 0 means none; writes set it only
    if db.expiry[k] != 0 and db.expiry[k] <= now: remove(db, k)
    return db.values[k]
function sweep(db, now):                  // now and then, for keys that nobody reads
    loop:
        found = 0
        for i in 0..20:
            k = db.cursor; db.cursor = (k + 1) % len(db.expiry)
            if db.expiry[k] != 0 and db.expiry[k] <= now: remove(db, k); found += 1
        if found <= 5: return             // few were stale: stop. Add a time limit too
// 1,000 mixed reads and writes on 4,096 keys: 34x
// expired keys that nobody reads hold memory until the sweep comes by
```

## redis-035 — Spread large catch-up work across commands and a timer continuation

### Generic form
Before:
```text
function before_command(db):
    while db.used > db.limit: evict_one(db)       // may run for a long time
```
After:
```text
function before_command(db):
    n = 0
    while db.used > db.limit:
        evict_one(db); n += 1
        if n % 16 == 0 and time_is_up():          // a clock read every 16 evictions
            start_timer(db)                       // the event loop calls this again until it is done
            return
// 100,000 items over the limit, 500 per call: longest pause 250-350x shorter
// the limit stays exceeded for a while: decide what writes may do until then
```

## redis-036 — Tune the tick rate: more frequent, smaller slices vs idle CPU

### Generic form
Before:
```text
PERIOD = 1000                            // milliseconds
function tick(db):
    clean(db, 1000)                      // up to 1,000 expired entries at once
```
After:
```text
PER_SECOND = 10                          // can be changed while it runs; low when idle, higher with many clients
function tick(db):                       // called PER_SECOND times a second
    clean(db, ceil(1000 / PER_SECOND))   // everything that is "per tick" follows from it
// computed at 2 microseconds for an entry: the longest stop is 0.2 instead of 2 ms, for the same work
// each tick wakes a machine that could sleep
```

## redis-037 — Stream accumulated deltas to the background worker continuously

### Generic form
Before:
```text
function finish_snapshot(child, changes):
    wait_for_child(child)
    write(child.file, changes)           // all that came in the meantime, while clients wait
    rename_file(child)
```
After:
```text
function on_tick(child, changes):        // while the child is writing
    n = write_some(child.pipe, changes)  // takes what fits, never waits
    drop_first(changes, n)
function finish_snapshot(child, changes):
    stop_reading(child)                  // the child stops, writes what it has read, and ends
    wait_for_child(child)
    write(child.file, changes)           // what the child did not take
    rename_file(child)
// simulated: at most 45 instead of 4,977 changes left to write while clients wait
// if changes come faster than the child can take them, the rest grows again: repeat the round, or
// slow the clients
```

## redis-038 — Run the cheap, decisive check first and exit early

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

## redis-039 — Skip work that nobody observes and updates that change nothing

### Generic form
Before:
```text
function assign(index, item, score):
    old = item.score
    if old != none:
        index_remove(index, old, item)
    item.score = score
    index_insert(index, score, item)
```
After:
```text
function assign(index, item, score):
    old = item.score
    if old == score:
        return                               // the index already says so
    if old != none:
        index_remove(index, old, item)
    item.score = score
    index_insert(index, score, item)
// 3-5x per no-op update of a 5,000-entry ordered set (even with a lookup to detect it)
// check first who listens to updates: logs, replicas and notifications may count on the event
```

## redis-040 — Operate on the native encoding; never decode just to re-encode or compare

### Generic form
Before:
```text
function equal(a, b): return to_string(a) == to_string(b)
```
After:
```text
function equal(a, b):
    if a and b are both stored as integers: return a.number == b.number
    return to_string(a) == to_string(b)
// 590x and more over 1,000 pairs of 6-digit integers, in a loop that can be vectorised
// valid because an integer is only stored as one when its text is canonical: "007" has to stay a string
```

## redis-041 — Stream results straight to the output; skip intermediate collections

### Generic form
Before:
```text
function reply(items, out):
    list = []
    for x in items:
        if wanted(x): list.append(to_text(x))              // one allocation per item
    for s in list: out.append(s)
```
After:
```text
function reply(items, out):
    for x in items:
        if wanted(x): append_text(out, x)    // formats straight into the output
// 3.6-4.5x for 8 or 1,024 small integers
// a protocol that sends the count first needs a placeholder or a counting pass
```

## redis-042 — Hoist loop-invariant and duplicated small computations

### Generic form
Before:
```text
function count_equal(key, patterns):         // zero-terminated key; each pattern stores its length
    n = 0
    for p in patterns:
        if string_length(key) == p.length and key[0 .. p.length] == p.bytes: n += 1
    return n
```
After:
```text
function count_equal(key, patterns):
    n = 0
    length = string_length(key)
    for p in patterns:
        if length == p.length and key[0 .. p.length] == p.bytes: n += 1
    return n
// 64 patterns: 2.7-3.1x with a key of 8 bytes, 15-28x with 256
// nothing to gain when the compiler can see that the helper is pure and the key does not change
```

## redis-043 — Make disabled features and instrumentation cost nothing

### Generic form
Before:
```text
function call(cmd):
    t = read_clock()                         // two clock reads, although nobody asked
    r = cmd.run()
    record(cmd, read_clock() - t)
    return r
```
After:
```text
function call(cmd):
    if not timing_on:                        // one load and a branch that is always predicted
        return cmd.run()
    t = read_clock()
    r = cmd.run()
    record(cmd, read_clock() - t)
    return r
// 4-4.5x around a command of 14 ns (62 ns -> 14 ns), about 48 ns saved per call
// what was skipped must start right when timing is switched on while running
```

## redis-044 — Remove steps the semantics do not require

### Generic form
Before:
```text
members = sort(set.members())                // the order of the members is not visible in the result
digest = 0
for m in members: digest = wrapping_add(digest, hash(m))
```
After:
```text
digest = 0
for m in set.members():                      // any order gives the same sum
    digest = wrapping_add(digest, hash(m))
// 7.5-8x for 100 members, 14x for 10,000
// only when the combining step is commutative and associative (floating-point sums are not)
```

## redis-045 — Defer initialization and representation upgrades until something needs them

### Generic form
Before:
```text
function new_set():
    return {table: new_hash_table()}
function add(s, x):
    s.table[x] = true
```
After:
```text
function new_set():
    return {small: [], table: none}
function add(s, x):
    if s.table == none:
        if contains(s.small, x):
            return
        if len(s.small) < FEW:
            append(s.small, x)
            return
        s.table = new_hash_table()       // from now on, also if it shrinks again
        for y in s.small:
            s.table[y] = true
        s.small = none
    s.table[x] = true
// counted, 90% of 1,000 sets with at most 5 entries: 100 instead of 1,000 hash tables
// keep FEW so low that a search in the list is as fast as in the table, about 8 to 16 short entries
```

## redis-046 — Push filters into the iterator so rejects are never materialized

### Generic form
Before:
```text
rows = [copy(r) for r in table.scan()]
return [r for r in rows if r.type == wanted]
```
After:
```text
out = []
for r in table.scan():                       // r is a view into the table
    if r.type != wanted: continue            // rejected before anything is copied
    out.append(copy(r))
return out
// one row in ten kept: 8-9x for rows of 100 bytes, 39x for 4,000
// put the cheapest test first; a slow filter under a lock holds up the writers
```

## redis-047 — Prune partitions the predicate provably excludes

### Generic form
Before:
```text
function find_keys(parts, pattern):          // 64 partitions
    out = []
    for p in parts:
        for k in p.keys:
            if matches(pattern, k): out.append(k)
    return out
```
After:
```text
function find_keys(parts, pattern):
    targets = parts
    if every match of pattern is in one partition:         // literal key, or a literal hash tag
        targets = [parts[partition_of(pattern)]]
    out = []
    for p in targets:
        for k in p.keys:
            if matches(pattern, k): out.append(k)
    return out
// 63x with 64 partitions of 256 keys when the pattern pins one, a tie when it does not
```

## redis-048 — Borrow live data for read-only operations instead of copying

### Generic form
Before:
```text
function reply_range(client, list, from, to):
    items = []
    for i in from..to:
        append(items, copy(list[i]))         // private copies, freed right after
    for x in items:
        add_reply(client, x)                 // copies the bytes a second time
    free_all(items)
```
After:
```text
function reply_range(client, list, from, to):
    for i in from..to:
        add_reply(client, view(list[i]))     // the output buffer makes the only copy
// 15x for 100 elements of 20 bytes
// nothing may change or free the list during the loop: no callbacks and no expiry in between
```

## redis-049 — Decode and validate only what you consume

### Generic form
Before:
```text
function field(record, name):
    map = decode_all(record)                 // two strings per field
    return map.get(name)
```
After:
```text
function field(record, name):                // record: length, name, length, value, ...
    i = 0
    while i < len(record):
        n = record[i]; v = record[i + 1 + n]
        at = i + 2 + n
        if record[i + 1..i + 1 + n] == name: return view(record, at, v)
        i = at + v
    return NONE
// 12 fields: 200x and more for the first, 29-30x for the last, 54x for an absent one
// it trusts the lengths: validate a record once, when it enters the system
```

## redis-050 — Use invariants to skip regions known to be empty

### Generic form
Before:
```text
function for_each(old_table, visit):         // while the table is being migrated
    for bucket in old_table:
        for e in bucket: visit(e)
```
After:
```text
function for_each(old_table, migrated, visit):             // buckets 0..migrated are empty
    for b in migrated..len(old_table):
        for e in old_table[b]: visit(e)
// 4,096 buckets: 6x when 95% are migrated, 1.2-1.3x at 50%, a tie at 0%
// holds only while migration runs from low to high and nothing is inserted below the cursor
```

## redis-051 — Update in place when the ordering position does not change

### Generic form
Before:
```text
function update_score(list, pos, score):     // sorted by (score, id)
    e = list.remove(pos)
    list.insert_sorted((score, e.id))
```
After:
```text
function update_score(list, pos, score):
    e = (score, list[pos].id)
    fits_left = pos == 0 or list[pos - 1] < e
    fits_right = pos + 1 == len(list) or e < list[pos + 1]
    if fits_left and fits_right:
        list[pos] = e
        return
    list.remove(pos)
    list.insert_sorted(e)
// changes that keep the position: 11-12x in a sorted array of 128, 7x with 4,096
// a tie (1.0-1.03x) when every update moves the element
```

## redis-052 — Implement bulk replace as a pointer swap; bound loops to the target

### Generic form
Before:
```text
function swap_databases(a, b):
    tmp = a.take_all_entries()
    for (k, v) in b.take_all_entries(): a.insert(k, v)
    for (k, v) in tmp: b.insert(k, v)
```
After:
```text
// clients hold a pointer to the wrapper a or b, never to the table inside it
function swap_databases(a, b):
    swap(a.table, b.table)
    swap(a.expiry_table, b.expiry_table)     // and every other per-dataset structure
// 3 ns at any size: 700x for 100 entries, 70,000x for 10,000
// whoever caches a pointer into the table (iterators, watchers, blocked clients) must be told
```

## redis-053 — Propagate the cheapest equivalent form; patch rather than rebuild

### Generic form
Before:
```text
function rewrite_expire(argv, now):          // argv: name, key, seconds; arguments are shared objects
    out = [make_string("PEXPIREAT"), make_string(argv[1]), make_string(absolute(argv[2], now))]
    return out                               // the key is copied as well
```
After:
```text
PEXPIREAT = "PEXPIREAT"                      // one shared object
function rewrite_expire(argv, now):
    argv[2] = make_string(absolute(argv[2], now))
    argv[0] = PEXPIREAT                      // the key stays where it is
    return argv
// 2.2x for a 3-argument command even with a copied vector of references
// differs: patches the vector in place, so copy it first if the original is still needed
```

## redis-054 — Move rare-case checks onto the failure path

### Generic form
Before:
```text
function dispatch(name, table):
    if name == "post" or name == "host:":    // attack check in front of every command
        return "close"
    if name not in table:
        return "unknown"
    return table[name]
```
After:
```text
function dispatch(name, table):
    if name in table:                        // neither word is ever a command
        return table[name]
    if name == "post" or name == "host:":
        return "close"
    return "unknown"
// 1.8x with a 1.4 ns lookup, only 1.03x with an ordinary hash map lookup of 12 ns
```

## redis-055 — Reject on length before parsing

### Generic form
Before:
```text
function parse_i64(s):
    return parse_digits(s)                   // fails at the first bad character or on overflow
```
After:
```text
function parse_i64(s):
    if len(s) > 20: return none              // sign + 19 digits is the longest valid form
    return parse_digits(s)
// 3x when half of the strings are 25 to 64 digits long, 30x when all are, a tie (0.97-0.99x) when none is
// changes the result for numbers with many leading zeros: only valid if such input is rejected anyway
// strings that fail at their first character gain nothing
```

## redis-056 — Compute serialized size with a dry-run serializer, not by writing it somewhere

### Generic form
Before:
```text
size(symbols)
    w = new_writer(temporary_buffer)
    for s in symbols: w.write(code[s], length[s])
    return w.bits_written()
```
After:
```text
size(symbols)
    bits = 0
    for s in symbols: bits += length[s]
    return bits
// adaptive coder: bits += cost[state[c]][bit]; state[c] = next[state[c]][bit]
// cost[][] holds fractions of a bit, for example in units of 1/256
```

## redis-058 — Delete with tombstones; trim approximately at block granularity

### Generic form
Before:
```text
function delete(block, i):                   // records of 16 bytes, first byte = length
    move block[(i + 1) * 16 .. block.size] down to i * 16
    block.size -= 16
function visit_all(block, visit):
    for i in 0..block.size / 16: visit(block, i)
```
After:
```text
function delete(block, i):
    if (block[i * 16] & 0x80) == 0:
        block[i * 16] |= 0x80                // positions of other records stay the same
        block.dead += 1                      // compact once dead passes half of the records
function visit_all(block, visit):
    for i in 0..block.size / 16:
        if (block[i * 16] & 0x80) == 0: visit(block, i)
// deleting half of a 4 KB block: 25x, still 1.3x with 16 walks afterwards
// 128-byte block: 1.0-1.3x for the deletes, a loss (0.8x) once the block is walked 16 times
```

## redis-059 — Pack small collections into one contiguous blob; promote to a real structure past a threshold

### Generic form
Before:
```text
function get(o, field):              // a hash map for every object, however small
    if o.fields.has(field): return o.fields.get(field)
    return none
```
After:
```text
LIMIT = 8
function get(o, field):              // small: [len, name bytes, value, len, ...] in one byte array
    if o.big != none:                // converted once, when it passed LIMIT fields
        if o.big.has(field): return o.big.get(field)
        return none
    i = 0
    while i < len(o.blob):
        n = o.blob[i]
        if n == len(field) and same(o.blob[i + 1..i + 1 + n], field): return o.blob[i + 1 + n]
        i += n + 2
    return none
// reading one field: 2.1-2.4x with 4 fields
// loses with more: 0.64-0.72x at 16, 0.17x at 64; a higher limit trades read time for memory
```

## redis-060 — Co-allocate an object's header, payload and metadata in one block

### Generic form
Before:
```text
// node = { flags, next_ptr }  ->  separate array
for i in 0..n:
  t = mem[node + NEXT_PTR]       // load 1
  node = mem[t + cls[input[i]]]  // load 2 waits for load 1
```
After:
```text
// node = { flags, next[0], next[1], ... } in one block
for i in 0..n:
  node = mem[node + NEXT + cls[input[i]]]   // one load
```

## redis-061 — Order, narrow and derive struct fields to kill padding and fit a smaller size class

### Generic form
Before:
```text
struct Section:
  contents: pointer, length            // 16 bytes
  name: pointer, length                // 16 bytes
  header: pointer                      // 8 bytes
  is_alive, is_visited, is_code, is_data: bool   // 4 bytes
```
After:
```text
struct Section:
  contents: pointer                    // length is header.size
  file: u32                            // finds the header
  header_index: u32
  name_length: u16                     // pointer comes from the header
  flags: u8                            // one bit per boolean
function header(s): return files[s.file].headers[s.header_index]
function length(s): return header(s).size
```

## redis-062 — Keep hot fields in the first cache line and keep inline buffers sized to the common case

### Generic form
Before:
```text
struct Cursor:
    value, has_value
    tree_path[136 bytes]        // used when changing block
    container_position
    high_bits
    cached_word, cached_index
```
After:
```text
struct Cursor:
    value, has_value            // per element: first 64 bytes
    high_bits
    container_position
    cached_word, cached_index
    tree_path[136 bytes]        // used when changing block
```

## redis-064 — Store numbers as machine integers, tagged with an encoding

### Generic form
Before:
```text
function set_value(o, text): o.text = text
function increment(o, by):           // parses and formats each time
    o.text = to_text(to_int(o.text) + by)
function get_text(o): return o.text
```
After:
```text
function set_value(o, text):
    n = parse_exact_int(text)        // none unless to_text(n) gives back the same text
    if n != none:
        o.tag = INT; o.value = n     // in the slot itself
    else:
        o.tag = TEXT; o.value = text
function increment(o, by):           // o.tag must be INT, else report an error
    o.value += by
function get_text(o):
    if o.tag == INT: return to_text(o.value)
    return o.value
// numeric reads: 14x with 1,000 values, 27-32x with 200,000
// loses when values are mostly read back as text: 0.35x; texts such as 007 or +5 must stay text
```

## redis-065 — Use variable-length length/type prefixes and spend spare tag bits on tiny values

### Generic form
Before:
```text
function put(out, item):
    extend(out, fixed_bytes(len(item), 8))           // 8-byte length in front of each item
    extend(out, item)
function next_item(bytes, p):
    n = read_fixed(bytes, p, 8)
    return {first: p + 8, last: p + 8 + n}
```
After:
```text
function put(out, item):                     // len(item) < 16384
    n = len(item)
    if n < 64:
        append(out, n)                       // 00xxxxxx: most lengths take one byte
    else:
        append(out, 64 | (n >> 8))           // 01xxxxxx plus one more byte
        append(out, n & 255)
    extend(out, item)
function next_item(bytes, p):
    if bytes[p] < 64:
        return {first: p + 1, last: p + 1 + bytes[p]}
    n = ((bytes[p] & 63) << 8) | bytes[p + 1]
    return {first: p + 2, last: p + 2 + n}
// 36% smaller for items of 0 to 19 bytes with a few longer ones; a walk over them costs the same
// two free tag values (10, 11) can mark longer lengths or small integers without any payload
```

## redis-066 — Choose each object's header width from its payload size

### Generic form
Before:
```text
function make_string(bytes):                 // 8-byte length, 8-byte capacity, 1-byte type
    b = allocate(17 + len(bytes))
    write_u64(b, 0, len(bytes))
    write_u64(b, 8, len(bytes))
    b[16] = 0
    copy_into(b, 17, bytes)
    return {block: b, at: 17}
function size_of(s):
    return read_u64(s.block, s.at - 17)
```
After:
```text
function make_string(bytes):                 // the type byte sits right before the text
    n = len(bytes)
    if n < 256:
        b = allocate(3 + n)                  // two 1-byte fields
        b[0] = n
        b[1] = n
        b[2] = 1
        copy_into(b, 3, bytes)
        return {block: b, at: 3}
    b = allocate(17 + n)                     // real code has 2- and 4-byte fields as well
    write_u64(b, 0, n)
    write_u64(b, 8, n)
    b[16] = 8
    copy_into(b, 17, bytes)
    return {block: b, at: 17}
function size_of(s):
    if s.block[s.at - 1] == 1:
        return s.block[s.at - 3]
    return read_u64(s.block, s.at - 17)
// 14 bytes less for each string below 256 bytes; reading the size takes 0.4 ns and one more test
// a string that grows past 255 has to move to a new block
```

## redis-067 — Share one immutable instance of hot small values (flyweight), but only values known to be hot

### Generic form
Before:
```text
case THIS:  return allocate(this_node)
case EMPTY: return allocate(empty_node)
```
After:
```text
constant THIS_NODE = this_node
constant EMPTY_NODE = empty_node
case THIS:  return THIS_NODE
case EMPTY: return EMPTY_NODE
```

## redis-068 — Store data once and point to it; drop fields an invariant already implies

### Generic form
Before:
```text
function insert(s, name, score):
    set(s.by_name, copy_of_text(name), score)
    insert_sorted(s.by_score, {score: score, name: copy_of_text(name)})
function drop(s, name):
    remove_entry(s.by_score, get(s.by_name, name), name)
    remove(s.by_name, name)
```
After:
```text
function insert(s, name, score):
    n = copy_of_text(name)               // one copy; both indexes point to it
    set(s.by_name, n, score)
    insert_sorted(s.by_score, {score: score, name: n})
function drop(s, name):                  // the text goes only after it has left both indexes
    remove_entry(s.by_score, get(s.by_name, name), name)
    remove(s.by_name, name)
// timed: 1.2 to 1.6x faster to fill, read and drop; counted: 44 instead of 72 bytes for each name of
// 12 bytes, 92 instead of 168 for 60 bytes
// both indexes must change together, on one thread or under one lock
```

## redis-069 — Store small scalars inline in the container slot instead of boxing them

### Generic form
Before:
```text
function set_int(slot, v): slot.p = box(v)     // a heap object for each number
function get_int(slot): return unbox(slot.p)
```
After:
```text
struct Slot: kind: u8, union { p: pointer, i: i64, d: f64 }
function set_int(slot, v):           // free what p owned first if kind was a pointer
    slot.kind = INT; slot.u = v      // stored in the slot
function get_int(slot): return slot.u
// replacing: 64-112x; random reads 1.6-1.7x with 200,000 values
// no reliable gain for reads (0.6-1.2x) while everything is in cache
// always test kind before using the union
```

## redis-071 — Pack small metadata into bitfields and spare header bits

### Generic form
Before:
```text
cost[i] = c
type[i] = t
if type[i] == 3: total += cost[i]
```
After:
```text
// c is clamped to 14 bits: values above 16383 are stored as 16383; t in 0..3
packed[i] = min(c, 16383) | (t << 14)
if (packed[i] >> 14) == 3: total += packed[i] & 16383
```

## redis-072 — Pick the representation by fill level: sparse run-length that promotes to dense

### Generic form
Before:
```text
function new_sketch(): return [0] * 16384    // one byte per register, nearly all stay 0
function raise(s, i, v): s[i] = max(s[i], v)
```
After:
```text
function new_sketch(): return empty sorted list of (i, v)
function raise(s, i, v):                     // v > 0
    if s is dense: s[i] = max(s[i], v); return
    p = lower_bound(s, i)
    if p < len(s) and s[p].i == i: s[p].v = max(s[p].v, v)
    else if len(s) < 750: s.insert(p, (i, v))
    else: convert s to 16,384 dense registers; s[i] = max(s[i], v)      // once, never back
// build and read a sketch with 20 updates: 1.9-5.6x and 80 bytes instead of 16,384
// 0.06-0.12x for 700 updates, 0.3x for 20,000: set the limit by memory, and lower it when updates are hot
```

## redis-073 — Factor out what neighbouring records share: base values, deltas and schema templates

### Generic form
Before:
```text
function pack_block(records):                // {id, names, values}; ids ascend
    out = []
    for r in records:
        append(out, {id: r.id, names: copy(r.names), values: r.values})
    return out
```
After:
```text
function pack_block(records):                // at least one record
    m = records[0]
    out = {base: m.id, names: copy(m.names), items: []}
    for r in records:
        if same_list(r.names, m.names):
            append(out.items, {delta: r.id - m.id, values: r.values})
        else:                                // the odd one brings its own names
            append(out.items, {delta: r.id - m.id, names: copy(r.names), values: r.values})
    return out
function record_at(block, i):
    x = block.items[i]
    names = block.names
    if x.names != none:
        names = x.names
    return {id: block.base + x.delta, names: names, values: x.values}
// the names are stored once per block instead of once per record
// no gain if neighbours differ in their names; keep blocks small, a change rewrites all of one
```

## redis-074 — Compress cold interior data and keep the hot ends raw

### Generic form
Before:
```text
function push_node(list, data):
    append(list, {raw: data, packed: none})  // all nodes stay raw
function read_node(list, i):
    return list[i].raw
```
After:
```text
function push_node(list, data):              // DEPTH: raw nodes at each end, at least 1
    append(list, {raw: data, packed: none})
    i = len(list) - 1 - DEPTH                // has just left the hot end
    if i >= DEPTH:                           // and is not part of the other one
        p = compress(list[i].raw)
        if len(p) < len(list[i].raw):
            list[i] = {raw: none, packed: p}
function pop_first(list):                    // the list is not empty
    x = read_node(list, 0)
    pop_front(list)
    if len(list) >= DEPTH:                   // the next one gets hot
        i = DEPTH - 1
        list[i] = {raw: read_node(list, i), packed: none}
    return x
function read_node(list, i):
    if list[i].raw != none:
        return list[i].raw
    return decompress(list[i].packed)        // slow: for the rare look into the middle
// memory of the middle shrinks by the compression ratio; both ends are as fast as before
// each read in the middle pays for decompression: not for lists that are searched
```

## redis-075 — Decode compact inputs once into a simple working format before combining them

### Generic form
Before:
```text
// a sketch: n six-bit registers packed without gaps
for s in sketches:
    for i in 0..n:
        v = get6(s, i)
        if v > get6(result, i): set6(result, i, v)
```
After:
```text
max = [0] * n                                // one byte per register
for s in sketches:
    for i in 0..n: max[i] = maximum(max[i], get6(s, i))
for i in 0..n: set6(result, i, max[i])       // only when the packed form is needed again
// 16,384 registers, without the packing step: 2.2-2.4x for one sketch, 1.7-3.2x for 3, 2.3x for 20
```

## redis-076 — Start every element at the narrowest width and widen the whole array only on demand

### Generic form
Before:
```text
function new_list():
    return {width: 64, items: new_ints(64, 0)}    // 8 bytes for every number
function add_number(l, x):
    grown = new_ints(l.width, length(l.items) + 1)
    grown[0..length(l.items)] = l.items
    grown[length(l.items)] = x
    l.items = grown
```
After:
```text
function width_for(x):
    if x >= -32768 and x <= 32767:
        return 16
    if x >= -2147483648 and x <= 2147483647:
        return 32
    return 64
function new_list():
    return {width: 16, items: new_ints(16, 0)}
function add_number(l, x):
    l.width = max(l.width, width_for(x))      // one wide number widens all of them, for good
    grown = new_ints(l.width, length(l.items) + 1)
    grown[0..length(l.items)] = l.items
    grown[length(l.items)] = x
    l.items = grown
// timed: random reads of small numbers 1.2 to 2.35x faster, 2 instead of 8 bytes each
// a few huge numbers take the whole gain away (8 bytes again, reads at 0.4 to 1.0x)
```

## redis-077 — Share one refcounted stream buffer among many consumers

### Generic form
Before:
```text
function feed(replicas, bytes):
    for r in replicas:
        append_bytes(r.out, bytes)           // one copy per replica, and the memory for it
```
After:
```text
function feed(stream, bytes):                // stream.blocks: at least one, each {data, start, readers}
    last = stream.blocks[len(stream.blocks) - 1]
    if len(last.data) + len(bytes) > BLOCK_SIZE and len(last.data) > 0:
        last = {data: [], start: last.start + len(last.data), readers: 0}
        append(stream.blocks, last)
    append_bytes(last.data, bytes)           // once
function attach(stream, r):                  // r reads from the newest block on
    r.block = stream.blocks[len(stream.blocks) - 1]
    r.block.readers += 1
    r.pos = len(r.block.data)
function trim(stream):                       // after a reader has moved to a later block
    while len(stream.blocks) > 1 and stream.blocks[0].readers == 0:
        pop_front(stream.blocks)
// 4.6-5x for 100 bytes to 5 replicas; a slow replica pins the blocks behind it: limit it
```

## redis-078 — Queue output in fixed-capacity chunks sized by the allocator, filled completely before adding another

### Generic form
Before:
```text
function add_reply(client, bytes):
    append(client.queue, copy(bytes))        // a node and a block for 40 bytes
```
After:
```text
function add_reply(client, bytes):
    from = 0
    if len(client.queue) > 0:
        t = client.queue[len(client.queue) - 1]
        n = min(len(bytes), t.cap - len(t.data))
        append_bytes(t.data, bytes[0..n])    // fill the last block to the end
        from = n
    if from < len(bytes):
        block = new_block(max(16384, len(bytes) - from))
        block.cap = usable_size(block)       // the allocator may have given more
        append_bytes(block.data, bytes[from..len(bytes)])
        append(client.queue, block)
// 10x for 1,000 replies of 40 bytes, and one gather entry per 16 KB
// values above some 10 KB are better referenced than copied
```

## redis-079 — Size per-connection buffers from observed peaks, with hysteresis

### Generic form
Before:
```text
function new_client():
    return {buf: array(16384), used: 0}      // for ever, also for clients that send 50 bytes
```
After:
```text
function new_client():
    return {buf: array(16384), used: 0, peak: 0}
function on_write(c, n):                     // c.peak: most bytes used since the last check
    c.peak = max(c.peak, c.used)             // used has already grown by n
function check_size(c):                      // from a timer, some clients per tick
    size = len(c.buf)
    want = size
    if c.peak == size:
        want = min(size * 2, 16384)          // it was full: more room
    else if c.peak < floor(size / 4):        // not at 1/2: a gap against flapping
        want = max(1024, floor(size / 2))
    if want != size and c.used <= want:
        c.buf = resize(c.buf, want)          // keeps the first c.used bytes
    c.peak = c.used
// a client that sends 50 bytes at a time falls from 16 KB to 1 KB in 4 checks
// spread the checks: resizing many buffers in one tick is a pause of its own
```

## redis-080 — Trim slack once a buffer is sealed or becomes long-lived, but only when the saving is real

### Generic form
Before:
```text
function seal(b):
    b.data = resize(b.data, b.used)      // copies, often to save nothing
    b.capacity = b.used
```
After:
```text
function seal(b):                        // nothing will be appended any more
    now = size_class(b.capacity)
    want = size_class(b.used)
    if want < now and (b.capacity - b.used) * 10 > b.capacity:
        b.data = resize(b.data, b.used)
        b.capacity = b.used
// counted, up to 2x slack: 36% fewer calls for 96% of the saving
```

## redis-081 — Gate large structure growth on the memory budget

### Generic form
Before:
```text
function maybe_grow(t):
    if t.used >= t.size:
        resize(t, t.size * 2)                // 1 GB more, and everything else gets evicted
```
After:
```text
function maybe_grow(t, budget):
    if t.used < t.size:                      // the cheap test first, for every insert
        return
    size = 4
    while size <= t.used:                    // next power of two above used
        size *= 2
    fits = budget.used + (size * 8) <= budget.limit      // 8 bytes per bucket
    if fits or t.used > t.size * 5:          // chains of 5: speed matters more now
        resize(t, size)
// a cheaper miss of the budget, not a gain in speed: chains get up to 5 long meanwhile
// ask the budget only when growth is due: asking at every insert was a real slowdown
```

## redis-082 — Approximate large counters with a few bits: probabilistic logarithmic counting with lazy decay

### Generic form
Before:
```text
function hit(o, now):
    o.count += 1                             // 8 bytes per object, and it never forgets
function heat(o, now):
    return o.count
```
After:
```text
function hit(o, now):                        // o.count: 8 bits, new objects start at 5
    o.count = heat(o, now)
    o.time = now                             // minutes, 16 bits
    if o.count < 255:
        base = max(0, o.count - 5)
        if random() * ((base * LOG_FACTOR) + 1) < 1:     // random() is in [0, 1)
            o.count += 1                     // the higher, the rarer
function heat(o, now):                       // loses 1 per DECAY minutes without a hit
    passed = (now - o.time) & 65535          // the clock may wrap
    return max(0, o.count - floor(passed / DECAY))
// simulated, LOG_FACTOR 10: 100 hits -> 11, 1,000 -> 21, 100,000 -> 144, 1M -> 255
// 3 bytes instead of 8 and it forgets; only good for comparing objects, not for exact counts
```

## redis-084 — Keep and reuse per-call scratch objects, buffers and nodes instead of allocating each time

### Generic form
Before:
```text
function call(args):
    argv = []
    for x in args:
        append(argv, new_buffer(x))          // one allocation per argument, plus the list
    r = execute(argv, len(argv))
    free_all(argv)
    return r
```
After:
```text
argv = []                                    // kept between calls
function call(args):
    for i in 0..len(args):
        if i == len(argv):
            append(argv, new_buffer(""))
        set_bytes(argv[i], args[i])          // reuses the capacity, grows only when needed
    r = execute(argv, len(args))
    drop_buffers_larger_than(argv, 4096)     // one huge request must not pin memory
    return r
// 24x for 3 short arguments; execute must not keep argv, and call must not run inside itself
```

## redis-085 — Pre-size hash tables and pick the final representation when the size is known

### Generic form
Before:
```text
t = new_table()
for i in 0..n:
    t.append(value(i))            // repeated growth
```
After:
```text
t = new_table(array_size = n, hash_size = 0)
for i in 0..n:
    t.append(value(i))
```

## redis-086 — Size byte buffers right the first time: good first guess, exact length, reserve then shrink

### Generic form
Before:
```text
function format(args):
    size = 16
    loop:
        buf = new array of size bytes
        n = print_into(buf, args)            // returns the full length, even when it does not fit
        if n <= size: return buf[0..n]
        size = size * 2                      // print everything again
```
After:
```text
function format(args):
    byte tmp[128]                            // on the stack; covers the usual result
    n = print_into(tmp, args)
    if n <= 128: return copy(tmp[0..n])
    buf = new array of n bytes               // the first call told the exact length
    print_into(buf, args)
    return buf
// 1.4-1.8x for 17 bytes, 2.7-3.3x for 85, 3-4.2x for 136 and 1,020
// reserve one more byte where print_into() ends the text with a zero
```

## redis-087 — Transfer ownership of buffers instead of copying, and use data in place on the common path

### Generic form
Before:
```text
pattern = read_pattern()           // owned buffer
s = build_searcher(borrow pattern)
s = s.to_owned()                   // allocates and copies
free(pattern)
```
After:
```text
pattern = read_pattern()
s = build_searcher_owned(move pattern)  // takes the buffer
```

## redis-088 — Build output directly in its destination; construct the final object instead of replacing a default

### Generic form
Before:
```text
lo = substring(prefix, 0, max)
hi = copy(lo)
if more: append(lo, extra_lo); append(hi, extra_hi)
out_lo = copy(lo)
out_hi = copy(hi)
```
After:
```text
assign(out_lo, prefix, 0, max)      // reuses out_lo's storage
assign(out_hi, out_lo)
if more: append(out_lo, extra_lo); append(out_hi, extra_hi)
```

## redis-089 — Borrow, don't materialize: zero-allocation iterators and stack wrappers over existing bytes

### Generic form
Before:
```text
function find(list, target):                 // packed bytes: length, then the element
    p = 0
    while p < len(list):
        e = clone(list[p + 1..p + 1 + list[p]])      // a string object per element
        if same(e, target):
            return p
        p += 1 + list[p]
    return -1
```
After:
```text
function find(list, target):
    p = 0
    while p < len(list):
        n = list[p]
        if n == len(target) and same(list[p + 1..p + 1 + n], target):       // compare in place
            return p
        p += 1 + n
    return -1
// 19-21x for a scan over 200 elements
// any change to the list invalidates borrowed elements
```

## redis-090 — Update in place when the value is uniquely owned or keeps its encoded size

### Generic form
Before:
```text
out = allocate_like(in)
for i in 0..n:
    out[i] = table[in[i]]
release(in)
return out
```
After:
```text
if is_writable(in):
    out = in                       # direct path
else:
    out = allocate_like(in)
for i in 0..n:
    out[i] = table[in[i]]
if out is not in: release(in)
return out
```

## redis-093 — Fit objects exactly into the allocator's size classes

### Generic form
Before:
```text
pool_leaf  = Pool(objects_per_chunk = 256)    // chunk bytes = 256 * size, arbitrary
pool_inner = Pool(objects_per_chunk = 256)
```
After:
```text
pool_leaf  = Pool(chunk_bytes = 16 KiB)       // equals a size class
pool_inner = Pool(chunk_bytes = 4 KiB)        // few of these per tree
objects_per_chunk = max(1, chunk_bytes / size_of(object))
```

## redis-094 — Claim the allocator's slack as capacity, and skip reallocs that would not change the size class

### Generic form
Before:
```text
newCapacity = max(needed, capacity * 2)
data = reallocate(newCapacity * SIZE)
```
After:
```text
want  = max(needed, capacity * 1.5)
bytes = allocatorSizeClass(want * SIZE)      # usable size
data  = reallocate(bytes)
capacity = bytes / SIZE
```

## redis-095 — Let the allocator track sizes instead of storing your own header, and avoid size queries on hot paths

### Generic form
Before:
```text
function counted_allocate(m, n):
    p = allocate(n + 8)
    write_word(p, n)                     // 8 more bytes; 64 becomes 72 and takes a piece of 80
    m.used += n
    return p + 8
function counted_free(m, p):
    m.used -= read_word(p - 8)
    free_memory(p - 8)
```
After:
```text
function counted_allocate(m, n):
    p, got = allocate_with_size(n)       // the allocator knows it at this point anyway
    m.used += got                        // what it really takes, not what was asked for
    return p
function counted_free(m, p):
    m.used -= free_with_size(p)          // returns the size that it has to look up for itself
// counted, sizes of 8 to 128 bytes: 11% less memory, and the count is exact instead of 16% too
// low
```

## redis-099 — Accumulate unbounded data in a list of fixed blocks, not one huge realloc'd buffer

### Generic form
Before:
```text
append(data):
    if need > capacity: reallocate one contiguous buffer and copy it all
```
After:
```text
append(data):
    while data is not empty:
        if last block is full: add a new fixed-size block to the list
        copy what fits into the last block    // old data never moves
```

## redis-100 — Pass the size when freeing (sized deallocation)

### Generic form
Before:
```text
for s in states:
  free(s)                     // allocator looks up the size
```
After:
```text
for s in states:
  size = HEADER + s.count * ELEM
  free_sized(s, size)         // straight to the size class
```

## redis-101 — Defragment a long-lived heap by relocating objects from sparse allocator runs

### Generic form
Before:
```text
function defragment(db):
    restart()                            // or live with pages that are used to a tenth
```
After:
```text
function defragment_some(db, until):     // called again and again; db.at: the next slot
    while now() < until and db.at < len(db.slot):
        p = db.slot[db.at]
        if p != none and use_of_slab(p) < average_use(class_of(p)):      // not the one being filled
            q = allocate_elsewhere(size_of(p))   // not from this thread's cache: p's neighbours
            copy_memory(q, p, size_of(p))
            db.slot[db.at] = q           // the program knows each place that points to p
            free_directly(p)
        db.at += 1
    if db.at == len(db.slot):
        db.at = 0
        return "finished"
    return "more"
// simulated, 80% of the objects deleted at random: 39 instead of 200 slabs after 6 passes, 0.8
// copies for each object
```

## redis-104 — Compute derived values once per request and pass them along

### Generic form
Before:
```text
function find(list, text):                   // entries are integers or strings
    for i in 0..len(list):
        if is_integer(list[i]):
            if parse_integer(text) == list[i]: return i     // parses again for each entry
        else if list[i] == text: return i
    return -1
```
After:
```text
function find(list, text):
    wanted = parse_integer(text)             // null when text is not an integer
    for i in 0..len(list):
        if is_integer(list[i]):
            if wanted == list[i]: return i
        else if list[i] == text: return i
    return -1
// 6x for 1,000 entries, 1.6x for 4 (half of them integers, a 6-digit text)
// a list without integers pays one parse for nothing: then parse at the first integer entry
```

### Opus 7a56741b 2009-06-13 · `libcelt/celt.c` · `celt_encode_float`
Signal: Two or more functions called on the same array that each apply the same expensive transform (log, sqrt, exp) to every element before using it.
Source: https://github.com/xiph/opus/commit/7a56741b (BSD-3-Clause)
Before:
```c
compute_band_energies(st->mode, freq, bandE);
if (shortBlocks || intra_decision(bandE, st->oldBandE, nbEBands)) /* ... */;
coarse_needed = quant_coarse_energy(st->mode, bandE, /* ... */);
/* intra_decision */
for (i=0;i<len;i++) {
   celt_word16_t d = SUB16(amp2Log(eBands[i]), oldEBands[i]);
   dist = MAC16_16(dist, d,d);
}
/* quant_coarse_energy_mono */
x = amp2Log(eBands[i]);
```
After:
```c
compute_band_energies(st->mode, freq, bandE);
for (i=0;i<st->mode->nbEBands*C;i++)
   bandLogE[i] = amp2Log(bandE[i]);
if (shortBlocks || intra_decision(bandLogE, st->oldBandE, nbEBands)) /* ... */;
coarse_needed = quant_coarse_energy(st->mode, bandLogE, /* ... */);
/* intra_decision */
for (i=0;i<len;i++) {
   celt_word16_t d = SUB16(eBands[i], oldEBands[i]);
   dist = MAC16_16(dist, d,d);
}
/* quant_coarse_energy_mono */
x = eBands[i];
```

### Opus d883670b 2008-04-04 · `libcelt/cwrs.c` · `decode_comb32`
Signal: Two functions called back to back with the same parameters that each allocate and fill an identical lookup table before using it.
Source: https://github.com/xiph/opus/commit/d883670b (BSD-3-Clause)
Before:
```c
celt_uint32_t ncwrs(int _n,int _m){
   ALLOC(nc,_n+1, celt_uint32_t);
   for (i=0;i<_n+1;i++) nc[i] = 1;
   for (i=0;i<_m;i++) next_ncwrs32(nc, _n+1, 0);
   return nc[_n];
}
void cwrsi(int _n,int _m,celt_uint32_t _i,int *_x,int *_s){
   ALLOC(nc,_n+1, celt_uint32_t);
   for (j=0;j<_n+1;j++) nc[j] = 1;
   for (k=0;k<_m-1;k++) next_ncwrs32(nc, _n+1, 0);
   /* ... unrank using nc ... */
}
cwrsi(N, K, ec_dec_uint(dec, ncwrs(N, K)), comb, signs);
```
After:
```c
celt_uint32_t ncwrs_u32(int _n,int _m,celt_uint32_t *_u){
  memset(_u,0,_n*sizeof(*_u));
  for(k=1;k<_m;k++)unext32(_u,_n,2);
  return ncwrs_unext32(_n,_u);   /* leaves column _m in _u */
}
void cwrsi32(int _n,int _m,celt_uint32_t _i,int *_x,int *_s,celt_uint32_t *_u){
  /* ... unrank using _u directly ... */
}
static inline void decode_comb32(int _n,int _m,int *_x,int *_s,ec_dec *_dec){
  ALLOC(u,_n,celt_uint32_t);
  cwrsi32(_n,_m,ec_dec_uint(_dec,ncwrs_u32(_n,_m,u)),_x,_s,u);
}
```

## redis-105 — Memoize results that cannot change for the life of the process or entity

### Generic form
Before:
```text
log(msg): write(systemProcessId(), systemThreadId(), msg)
```
After:
```text
log(msg):
    if tls.threadId == 0: tls.threadId = systemThreadId()
    write(cachedPid, tls.threadId, msg)
afterForkInChild():
    cachedPid = systemProcessId(); tls.threadId = 0
```

## redis-106 — Read the clock rarely: a cached coarse time, refreshed on a tick or bounded drift

### Generic form
Before:
```text
function is_expired(entry):
    return read_clock() >= entry.expires     // one clock read per key
```
After:
```text
now = read_clock()                           // so that the first use is right
function on_loop_pass():                     // at the start of every pass and after long work
    now = read_clock()
function is_expired(entry):
    return now >= entry.expires              // late by at most one pass
// 25 ns -> 0.3 ns per read
// measure durations with a real clock, never with the cached value
```

## redis-108 — Refresh expensive metrics on a timer, or estimate them by sampling

### Generic form
Before:
```text
function memory_of(list):
    total = 0
    for x in list: total += size_of(x)
    return total
```
After:
```text
function memory_of(list):                    // an estimate
    n = len(list)
    if n <= 5: return exact_memory_of(list)
    total = 0
    for i in 0..5: total += size_of(list[random_index(n)])
    return floor(total / 5 * n)
// 100,000 strings: 23 us for the walk, a few ns (or 5 cache misses) for 5 samples
// strings of 20-79 bytes: the worst of 1,000 estimates was 33% off; a few huge elements make it useless
// report the number of samples together with the result
```

## redis-111 — Replace a pure function over a small domain with a precomputed table

### Generic form
Before:
```text
digits = 1
while v >= 10:
    v = v / 10; digits += 1
```
After:
```text
table[0..65536] = precomputed digit counts   // built once
if v < 65536: digits = table[v]
else: digits = slow_path(v)
// only helps while inputs stay inside the table's domain
```

### liquid-dsp a2f64ec33 2011-01-12 · `src/fec/src/fec_hamming74.c` · `fec_hamming74_decode`
Signal: a decoder loop that computes a syndrome via parity dot products for each small codeword, branches on a nonzero syndrome to flip a bit, then shifts out the data bits.
Source: https://github.com/jgaeddert/liquid-dsp/commit/a2f64ec33 (MIT)
Before:
```c
for (i=0; i<_dec_msg_len; i++) {
    r0 = _msg_enc[2*i+0];
    r1 = _msg_enc[2*i+1];

    // compute syndromes
    z0 = (liquid_bdotprod_uint8(r0,0x55) << 0) |
         (liquid_bdotprod_uint8(r0,0x33) << 1) |
         (liquid_bdotprod_uint8(r0,0x0f) << 2);
    z1 = fec_hamming74_compute_syndrome(r1);

    if (z0) r0 ^= hamming74_bflip[z0];
    if (z1) r1 ^= hamming74_bflip[z1];

    s0 = (((0x10 & r0) >> 1) | ((0x07 & r0) >> 0));
    s1 = (((0x10 & r1) >> 1) | ((0x07 & r1) >> 0));

    _msg_dec[i] = (s0 << 4) | s1;
}
```
After:
```c
unsigned char hamming74_dec_gentab[128] = { 0x00, 0x00, 0x00, 0x03, /* ... */ };

for (i=0; i<_dec_msg_len; i++) {
    r0 = _msg_enc[2*i+0] & 0x7f;
    r1 = _msg_enc[2*i+1] & 0x7f;

    s0 = hamming74_dec_gentab[r0];
    s1 = hamming74_dec_gentab[r1];

    _msg_dec[i] = (s0 << 4) | s1;
}
```

### liquid-dsp c2e34500e 2011-07-27 · `src/fec/src/fec_hamming128.c` · `fec_hamming128_encode`
Signal: a function mapping a byte to a codeword by computing several parity bits with popcount/dot products and shuffling them into place, called per byte or inside a search loop.
Source: https://github.com/jgaeddert/liquid-dsp/commit/c2e34500e (MIT)
Before:
```c
unsigned int fec_hamming128_encode_symbol(unsigned int _sym_dec)
{
    if (_sym_dec >= (1<<8)) { /* error */ }
    unsigned int p1 = liquid_bdotprod_uint16(_sym_dec, HAMMING128_M1);
    unsigned int p2 = liquid_bdotprod_uint16(_sym_dec, HAMMING128_M2);
    unsigned int p4 = liquid_bdotprod_uint16(_sym_dec, HAMMING128_M4);
    unsigned int p8 = liquid_bdotprod_uint16(_sym_dec, HAMMING128_M8);
    return ((_sym_dec & 0x000f) << 0) | ((_sym_dec & 0x0070) << 1) |
           ((_sym_dec & 0x0080) << 2) |
           (p1 << 11) | (p2 << 10) | (p4 << 8) | (p8 << 4);
}

m0 = fec_hamming128_encode_symbol(s0);
m1 = fec_hamming128_encode_symbol(s1);
```
After:
```c
unsigned short int hamming128_enc_gentab[256] = {
    0x0000, 0x0111, 0x0c12, 0x0d03, 0x0414, 0x0505, 0x0806, 0x0917,
    /* ... */ };

m0 = hamming128_enc_gentab[s0];
m1 = hamming128_enc_gentab[s1];
```

## redis-112 — Bound any cache keyed by client-controlled content

### Generic form
Before:
```text
function get_script(c, text):
    s = c.map[text]
    if s == none:
        s = compile(text)
        c.map[text] = s                  // a client that puts values into the text fills the memory
    return s
```
After:
```text
function get_script(c, text, pinned):
    s = c.map[text]
    if s == none:
        s = compile(text)
        c.map[text] = s
        if not pinned:
            if c.list.count >= MAX_KEPT:
                old = pop_back(c.list)   // compiling it again is the price
                remove_key(c.map, old.text)
            push_front(c.list, s)        // the links are inside of s
            s.in_list = true
    else if s.in_list and pinned:
        unlink(c.list, s)
        s.in_list = false
    else if s.in_list:
        move_to_front(c.list, s)
    return s
// counted, half of 20,000 texts new each time: 52 instead of 10,192 scripts kept, and 1,683 more
// compilations
// a script that is running must not be freed; bound the bytes too, if texts can be large
```

## redis-113 — Let clients cache reads, and push one-shot invalidations from the server

### Generic form
Before:
```text
function client_get(client, server, key):
    return server.data[key]              // a round trip for each read
function set(server, key, value):
    server.data[key] = value
```
After:
```text
function client_get(client, server, key):    // client.local needs a limit too
    v = client.local[key]
    if v == none:
        client.local[key] = PENDING      // before the request: see on_invalidate
        v = request(server, client, key)
        if client.local[key] == PENDING:
            client.local[key] = v
    if v == PENDING:
        v = request(server, client, key)
    return v
function on_invalidate(client, key):     // also removes PENDING: that answer may be old already
    remove_key(client.local, key)
function serve_get(server, client, key):
    server.readers[key] = add_to_set(server.readers[key], client)
    return server.data[key]
function set(server, key, value):
    server.data[key] = value
    for client in take_all(server.readers, key):    // told once, until it reads the key again
        send_invalidate(client, key)     // lost connection: the client drops all it has
// counted, 5% writes, 100 keys: 998 instead of 9,500 messages for the reads
// replies and invalidations of a client must arrive in the order in which they were sent; a read
// can be old by the time the message is under way; keys that change more often than they are read
// only cost
```

## redis-114 — Replace general-purpose formatting and parsing with specialised number routines

### Generic form
Before:
```text
function append_number(out, v):
    append_formatted(out, "%u", v)   // interprets a format string on every call
```
After:
```text
function append_number(out, v):      // v unsigned 64-bit
    tmp = array(20)                  // 2^64 - 1 has 20 digits
    p = 20
    while true:
        p -= 1
        tmp[p] = 48 + (v mod 10)     // a constant divisor becomes a multiply
        v = v div 10
        if v == 0: break             // after the store, so 0 gives "0"
    out.extend(tmp[p..20])
// 2-3.5x; writing two digits at a time from a "00".."99" table gave 2.8-3.9x
// signed values: write "-", then the magnitude as unsigned
```

## redis-115 — Keep the hot path straight-line: branch hints, out-of-line slow paths, cheap asserts

### Generic form
Before:
```text
function append_number(b, x):
    if b.used + 4 > length(b.data):      // happens a few times in the life of a buffer
        grown = zeros(max(b.used + 4, length(b.data) * 2))
        grown[0..b.used] = b.data[0..b.used]
        b.data = grown
        b.log = b.log + "grown to " + number_text(length(grown)) + "\n"
    store_4(b.data, b.used, x)
    b.used += 4
```
After:
```text
function grow(b):                        // cold: never inlined, kept away from the hot code
    grown = zeros(max(b.used + 4, length(b.data) * 2))
    grown[0..b.used] = b.data[0..b.used]
    b.data = grown
    b.log = b.log + "grown to " + number_text(length(grown)) + "\n"
function append_number(b, x):            // small now, so the compiler can inline it
    if b.used + 4 > length(b.data):
        grow(b)
    store_4(b.data, b.used, x)
    b.used += 4
// timed: 2.3x faster as a call, 5.7x when inlined
```

## redis-116 — Break long dependency chains into independent streams

### Generic form
Before:
```text
acc = 0
for i in 0..n:
    acc = step(acc, data[i])      // latency-bound serial chain
```
After:
```text
a0 = a1 = a2 = a3 = 0
for i in 0..n step 4:
    a0 = step(a0, data[i]);   a1 = step(a1, data[i+1])
    a2 = step(a2, data[i+2]); a3 = step(a3, data[i+3])
acc = combine(a0, a1, a2, a3)
for each leftover element: acc = step(acc, element)
```

### Opus 88c8b307 2023-10-20 · `dnn/vec_neon.h` · `cgemv8x4`
Signal: A SIMD dot-product loop where every iteration accumulates into the same one or two vector registers.
Source: https://github.com/xiph/opus/commit/88c8b307 (BSD-3-Clause)
Before:
```c
int32x4_t acc0, acc1;
acc0 = vdupq_n_s32(0);
acc1 = vdupq_n_s32(0);
for (j=0;j<cols;j+=4)
{
   int8x16_t vw0, vw1, vx;
   vx = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j]);
   vw0 = vld1q_s8(w);
   vw1 = vld1q_s8(&w[16]);
   acc0 = vdotprod(acc0, vw0, vx);
   acc1 = vdotprod(acc1, vw1, vx);
   w += 32;
}
```
After:
```c
int32x4_t acc0, acc1, acc2, acc3;   /* all zero */
j=0;
for (;j<cols-4;j+=8)
{
   int8x16_t vw0, vw1, vw2, vw3, vx0, vx1;
   vx0 = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j]);
   vw0 = vld1q_s8(w);
   vw1 = vld1q_s8(&w[16]);
   acc0 = vdotprod(acc0, vw0, vx0);
   acc1 = vdotprod(acc1, vw1, vx0);
   vx1 = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j+4]);
   vw2 = vld1q_s8(&w[32]);
   vw3 = vld1q_s8(&w[48]);
   acc2 = vdotprod(acc2, vw2, vx1);
   acc3 = vdotprod(acc3, vw3, vx1);
   w += 64;
}
acc0 = vaddq_s32(acc0, acc2);
acc1 = vaddq_s32(acc1, acc3);
for (;j<cols;j+=4) { /* original single-step loop */ }
```

## redis-117 — Specialise the common configuration and the common prefix

### Generic form
Before:
```text
function should_discard(packet):
    for program in programs:
        for stream in program.streams:
            if stream.pid == packet.pid and wanted(stream): return false
    return true
```
After:
```text
function should_discard(packet):
    if programs.count == 1:                 # overwhelmingly common
        s = stream_of[packet.pid]
        return s is none or not wanted(s)
    return general_scan(packet)
```

## redis-119 — Check preconditions once per composite operation, not once per primitive

### Generic form
Before:
```text
function push(list, x):
    if list.read_only or len(list.data) >= list.limit: return false
    list.data.append(x)
    return true
function push_all(list, items):
    for x in items:
        if not push(list, x): return false   // the same questions for every item
    return true
```
After:
```text
function push_all(list, items):
    if list.read_only or len(list.data) + len(items) > list.limit: return false
    for x in items: list.data.append(x)      // nothing in here can change the answers
    return true
// 1.26x for 4,096 appends with three cheap checks
// differs on failure: nothing is added, where the first form adds a part
```

## redis-121 — Pay only for the strength you need in hashes and checksums

### Generic form
Before:
```text
function is_intact(block):                   // guards against accidental damage only
    return cryptographic_hash(block.data) == block.sum
```
After:
```text
function is_intact(block):
    return checksum(block.data) == block.sum          // a CRC, by instruction where there is one
// 1.5-2.0x with a table-driven CRC, 33-57x with the CPU's CRC instruction, 7-8x with a word hash
// never where someone could alter the data on purpose. Measured against SHA-256 without CPU support
```

## redis-122 — Remove library-call overhead the profiler points at, and short-circuit on identity

### Generic form
Before:
```text
function same(a, b):                         // strings with a known length
    return len(a) == len(b) and same_bytes(a, b)
```
After:
```text
function same(a, b):
    if is_same_object(a, b): return true
    return len(a) == len(b) and same_bytes(a, b)
// 2.9-3.1x when 90% of the pairs are the same object, 200-byte strings
// 0.89-0.95x when none are
```

## redis-124 — Gate hardware-dependent fast paths per architecture

### Generic form
Before:
```text
fastLoop = always on
# wide copies silently become byte copies on some targets
```
After:
```text
if user defined FAST_LOOP: keep that value
else if target in measuredFaster: FAST_LOOP = 1
else if target == riscv64 and compiler says misaligned is fast: FAST_LOOP = 1
else: FAST_LOOP = 0          # plain loop, correct everywhere
```

## redis-126 — Remove hidden per-call costs: implicit float math, big by-value copies, unneeded zeroing

### Generic form
Before:
```text
function total(steps, config):               // config: 32 words, passed by value
    s = 0
    for i in steps: s += limit(copy_of(config), i)
    return s
function limit(config, i):
    return config[i & 31]
```
After:
```text
function limit(config, i):                   // config is passed by reference
    return config[i & 31]
function total(steps, config):
    s = 0
    for i in steps: s += limit(config, i)
    return s
// 1.9-4.4x for a 256-byte struct and a callee the compiler cannot inline
// used > 0.75 * size written as 4 * used > 3 * size: 1.35x, but 0.9x with wide vectors
```

## redis-127 — Over-copy in fixed-size chunks inside a safety margin, then finish exactly

### Generic form
Before:
```text
for item in items:
  copyExact(dst + o, src + i, item.len)
  o = o + item.len;  i = i + item.len
```
After:
```text
# src has 16 readable bytes after its end
k = 0
while k < count and o + len[k] + 16 <= dstEnd:   # inside the margin
  for j in 0..len[k] step 16:
    copy16(dst + o + j, src + i + j)             # may overshoot
  o = o + len[k];  i = i + len[k];  k = k + 1
while k < count:                                 # close to the end
  copyExact(dst + o, src + i, len[k])
  o = o + len[k];  i = i + len[k];  k = k + 1
```

## redis-128 — Read time from a cheap monotonic source

### Generic form
Before:
```text
function now_us():
    t = wall_clock()                         // {sec, nsec}, corrected by time sync, can jump
    return t.sec * 1000000 + floor(t.nsec / 1000)
```
After:
```text
// at start: scale = microseconds per counter tick, calibrated against the system clock
function now_us():
    return floor(cycle_counter() * scale)    // one instruction, one multiply
// 3.8-4x per read (7 ns instead of 26 ns). The system's monotonic clock call gives only 1.1x
// check that the CPU reports a constant-rate counter, else fall back. Not convertible to wall time
```

## redis-129 — Pin the alignment of hot functions to remove layout noise

### Generic form
Before:
```text
build({ optimize: 3 })                    // code starts wherever data ends
```
After:
```text
build({
    optimize: 3,
    branches_within_32_bytes: true,       // x86-64 only
    text_section_alignment: 2 * 1024 * 1024
})
```

## redis-130 — Process a word at a time (SWAR) and skip uniform words

### Generic form
Before:
```text
function first_nonzero(data):
    i = 0
    while i < len(data) and data[i] == 0: i += 1     // one byte per step
    return i
```
After:
```text
function first_nonzero(data):
    i = 0
    while i + 8 <= len(data) and load_word(data, i) == 0: i += 8     // skip eight zero bytes
    while i < len(data) and data[i] == 0: i += 1
    return i
// 3.2x for 64 bytes, 3.6x for 4 KB; the AND of two arrays in 8-byte steps: 3.3x and 5.5-6x
// 7 bytes: 0.8-0.9x. load_word must allow any alignment. A vector search is faster where there is one
```

## redis-131 — Ship wide-vector kernels with runtime CPU dispatch and size cutoffs

### Generic form
Before:
```text
# build option, off by default
if compiled_with(wide_vectors): kernel = wide_kernel
else: kernel = baseline_kernel
run(kernel, buffer)
```
After:
```text
# once at start-up
if cpu_supports(wide_vectors): kernel = wide_kernel
else: kernel = baseline_kernel
# per buffer; both kernels give the same result
run(kernel, buffer)
```

## redis-133 — Compute on quantized data with integer SIMD

### Generic form
Before:
```text
function dot(a, b):                          // 32-bit floats
    acc = 4 vectors of 8 lanes of 0.0
    for i in 0..len(a) step 32:
        for k in 0..4: acc[k] += (8 lanes of a at i + 8 * k) * (8 lanes of b at i + 8 * k)
    return sum of all lanes
```
After:
```text
function dot(a, b):                          // a.q, b.q: signed 8-bit; value = q * scale
    acc = 8 lanes of int32(0)
    for i in 0..len(a.q) step 16:            // length is a multiple of 16
        x = widen 16 lanes of a.q at i to int16
        y = widen 16 lanes of b.q at i to int16
        acc += multiply x and y, add neighbours into 8 lanes of int32
    return float(sum of the lanes of acc) * a.scale * b.scale
// 1.2-2.1x in cache with 128 to 1,024 dimensions, 2.1-2.9x over 20,000 vectors (20 MB against 80 MB)
// the result is approximate: rescore the closest candidates with the full values
```

## redis-134 — Feed fast kernels chunks big enough to use them

### Generic form
Before:
```text
function load_records(stream):
    sum = 0
    for f in stream.fields:
        sum = crc(sum, f)                    // 3 to 17 bytes: never reaches the fast loop of crc
        handle(f)
    return sum
```
After:
```text
function load_records(stream):
    sum = 0
    for c in stream.chunks:                  // the raw 4 KB blocks as they were read
        sum = crc(sum, c)
    for f in stream.fields: handle(f)
    return sum
// 9x for fields of 3 bytes, 2.3-2.5x for 17 bytes
// the sum must cover the same bytes: cut off a trailer that is not part of it
```

## redis-135 — Interleave a batch of independent lookups, prefetching each step

### Generic form
Before:
```text
for q in queries
    node = root
    repeat height times
        node = node.child[slot(node, q)]     // full miss per level, one at a time
    out[q] = leaf_contains(node, q)
```
After:
```text
for each group of 8 queries               // finish the rest one by one
    cur[0..8] = root
    repeat height times
        for j in 0..8
            cur[j] = cur[j].child[slot(cur[j], q[j])]
            prefetch(cur[j])
    for j in 0..8: out[q[j]] = leaf_contains(cur[j], q[j])
```

## redis-136 — Prefetch the next node while working on the current one

### Generic form
Before:
```text
node = head
while node != NONE:
  if matches(node, wanted): return node   # real work per node
  node = node.next                        # miss starts only now
return NONE
```
After:
```text
node = head
while node != NONE:
  following = node.next
  if following != NONE: prefetch(following)
  if matches(node, wanted): return node   # overlaps the miss
  node = following
return NONE
# a loss when the comparison is trivial or the list is in cache
```

## redis-137 — Prefetch several levels ahead of a sequential iterator, at staggered distances

### Generic form
Before:
```text
fn scan(buckets) {                        // the misses of node and value come one by one
    let sum = 0
    for b in 0..buckets.length {
        let n = buckets[b]
        while n != null { sum += n.value.number; n = n.next }
    }
    return sum
}
```
After:
```text
fn scan(buckets) {                        // D: a distance of a few buckets; tune it
    let sum = 0, last = buckets.length
    for b in 0..last {
        if b + 2 * D < last { prefetch(buckets[b + 2 * D]) }          // the node, far ahead
        if b + D < last && buckets[b + D] != null {
            prefetch(buckets[b + D].value)                            // this node has arrived by now
        }
        let n = buckets[b]
        while n != null { sum += n.value.number; n = n.next }
    }
    return sum
}
```

## redis-139 — Prefetch a fixed, tuned distance ahead in streaming kernels

### Generic form
Before:
```text
for i in 0..stripes:
    absorb(acc, data + 64*i, key + 8*i)
```
After:
```text
for i in 0..stripes:
    prefetchForRead(data + 64*i + PREFETCH_DISTANCE)
    absorb(acc, data + 64*i, key + 8*i)
```

## redis-140 — Move blocking work off the latency-critical thread

### Generic form
Before:
```text
function on_command(l, c):
    sync(l.log)                          // all other clients wait for the disk, too
    reply(c, "ok")
function drop_file(f):
    close(f)                             // frees 10 GB: many ms
```
After:
```text
function on_command(l, c):
    lock(l.sync.mutex)                   // l.sync, l.closing: a queue and a thread for each kind
    append(l.sync.jobs, {run: sync, on: l.log, client: c.id})
    unlock(l.sync.mutex)
    signal(l.sync.wake)
function helper(l, q):
    lock(q.mutex)
    repeat:
        while len(q.jobs) == 0 and not q.stopped:
            wait(q.wake, q.mutex)
        if len(q.jobs) == 0:
            break                        // stopped, and all done
        j = pop_front(q.jobs)
        unlock(q.mutex)
        run_job(j)                       // the only part that blocks; sets j.result
        lock(l.done_mutex)
        append(l.done, j)
        unlock(l.done_mutex)
        wake_loop(l)                     // through a descriptor that the loop watches
        lock(q.mutex)
    unlock(q.mutex)
function on_loop_woken(l):
    lock(l.done_mutex)
    list = l.done
    l.done = []
    unlock(l.done_mutex)
    for j in list:
        c = l.clients[j.client]          // by number: it may have gone in the meantime
        if c != none:
            reply(c, j.result)
// simulated, 2,000 random schedules: every client that is still there gets its answer, in order,
// and the loop never waits for the disk; a sync alone takes 2 ms on an NVMe disk (timed)
```

## redis-141 — Free large structures on a background thread, chosen by an effort estimate

### Generic form
Before:
```text
function delete_key(db, key):
    v = get(db.items, key)
    if v != none:
        remove(db.items, key)
        free_all(v)                          // a list with a million nodes stops the server
```
After:
```text
function delete_key(db, key):                // on the main thread
    v = get(db.items, key)
    if v == none:
        return
    remove(db.items, key)                    // unlinked: nobody can reach it now
    if v.nodes > 64 and v.users == 1:        // users: shared objects stay with this thread
        queue_push(db.to_free, v)            // a background thread calls free_all
    else:
        free_all(v)
// time on the main thread: 0.6-0.8x for 16 nodes, 2x for 64, 40x for 1,000 (12 us -> 0.3 us)
// memory comes back later than the delete returns; v must not point into data that stays live
```

## redis-142 — Parallelise only the I/O and parsing stage, keep execution single-threaded

### Generic form
Before:
```text
function serve(clients, db):
    for c in clients:
        c.reply = format(execute(db, parse(c.input)))
```
After:
```text
function serve(pool, clients, db):       // a barrier after each step
    pool.each(4, length(clients), i => parse_one(clients[i]))
    for c in clients:                    // only this thread touches the data: no locks in the commands
        c.result = execute(db, c.command)
    pool.each(4, length(clients), i => format_one(clients[i]))
function parse_one(c):
    c.command = parse(c.input)
function format_one(c):
    c.reply = format(c.result)
// timed for parsing alone, 4 threads: 2.6 to 3.2x faster when it takes 95% of the time, 0.98 to 1.1x at 5%
```

## redis-143 — Make shared counters progressively cheaper: atomics, relaxed ordering, per-thread slots, single writers

### Generic form
Before:
```text
total.fetch_add(1, relaxed)                  // all threads write one cache line
```
After:
```text
// slots[t] is aligned to 128 bytes, and only thread t ever writes it
c = slots[t]
c.store(c.load(relaxed) + 1, relaxed)        // no read-modify-write instruction

function read_total():
    return sum over t of slots[t].load(relaxed)
// 4.5-5x on 1 thread, 64x on 4, 153-165x on 12; of this the plain store gives 4.5x
// 8-12x slower again if the slots share cache lines
// with two writers per slot counts are lost; the total is a moment's approximation
```

## redis-145 — Hand work between threads in batches and wake the peer only when it is idle

### Generic form
Before:
```text
function hand_over(peer, own, item):
    lock(peer)
    append(peer.queue, item)
    unlock(peer)
    wake(peer)                               // a system call per item
```
After:
```text
function hand_over(peer, own, item):         // own.batch = [] at the start
    append(own.batch, item)
    if len(own.batch) >= 16:
        flush(peer, own)
function flush(peer, own):                   // also at the end of every loop round
    if len(own.batch) == 0:
        return
    lock(peer)
    extend(peer.queue, own.batch)
    sleeping = peer.sleeping                 // the peer sets it under the lock, before it waits
    peer.sleeping = false
    unlock(peer)
    truncate(own.batch, 0)
    if sleeping:
        wake(peer)
// 8.8-8.9x for 20,000 items in batches of 16, a wake-up per batch
// the peer must look at the queue again after setting the flag, or a wake-up gets lost
```

## redis-146 — Spin on per-thread flags for microsecond-scale handoffs

### Generic form
Before:
```text
function hand_over(w, batch):                // coordinator
    lock(w.mutex)
    w.batch = batch
    w.pending = true
    signal(w.changed)                        // wakes a sleeping thread
    unlock(w.mutex)
function wait_done(w):
    lock(w.mutex)
    while w.pending:
        wait(w.changed, w.mutex)
    unlock(w.mutex)
```
After:
```text
function hand_over(w, batch):                // w.pending: atomic, on a cache line of its own
    w.batch = batch
    store_release(w.pending, 1)              // the worker sees the batch before the flag
    if load_ordered(w.parked) == 1:          // needs a full barrier after the store above
        unpark(w)
function wait_done(w):                       // the worker stores 0 with release when it is done
    while load_acquire(w.pending) == 1:
        cpu_pause()
// worker: spin on pending for a bounded time, then set parked, look at pending ONCE MORE, sleep
// 6-19x per round trip (510 ns -> 26 ns or more) with a free core for each thread
// with more threads than cores it is far slower: park early, or keep the condition variable
```

## redis-148 — Aggregate at the fan-in point instead of updating shared state from workers

### Generic form
Before:
```text
function run_worker(work, total):            // on several threads
    for x in work:
        process(x)
        atomic_add(total, x.size)            // all threads fight for one cache line
```
After:
```text
function run_worker(work):
    sum = 0
    for x in work:
        process(x)
        sum += x.size
    return sum                               // handed over with the result of the worker
function join_workers(sums, total):          // on one thread, after all have finished
    for s in sums:
        total.value += s
// 5.9-7.1x with 8 threads, 1.4x with one, when processing itself is nearly free
// the total is out of date until the join
```

## redis-149 — Release the global lock while blocked in the poll call

### Generic form
Before:
```text
function turn(l):                        // helpers need l.mutex to touch the data
    e = poll(l, next_timeout(l))         // holds it while it sleeps
    for x in e:
        handle(l, x)
```
After:
```text
function turn(l):
    t = next_timeout(l)                  // before the lock is given away
    unlock(l.mutex)
    e = poll(l, t)
    lock(l.mutex)
    for x in e:
        if l.open[x.id] == x.number:     // a helper may have closed it, and the id may be in use
            handle(l, x)                 // again
// simulated, 1,500 random schedules: a helper looks 3 instead of 89 times at the lock before it
// gets in, and no event reaches a connection that was closed meanwhile
```

## redis-150 — Free memory on the thread that allocated it

### Generic form
Before:
```text
function use_block(b):                       // on a worker; b was allocated by the main thread
    read(b)
    free(b)                                  // goes to the main thread's part of the heap: slow
```
After:
```text
function use_block(b, home, me):             // home.back[me]: a ring from this worker to home
    read(b)
    if ring_full(home.back[me]):
        free(b)
    else:
        ring_push(home.back[me], b)
function reclaim(home):                      // main thread, once per loop turn and before sleeping
    for ring in home.back:
        while not ring_empty(ring):
            free(ring_pop(ring))             // same thread that allocated it: the cheap path
// 0.7-1.1x with the heap of Windows, which takes frees from other threads well: measure first
// it pays with allocators that send such frees to a remote or locked part of the heap
```

## redis-151 — Optimistic concurrency: expensive work under a shared lock, short version-checked commit

### Generic form
Before:
```text
function update(s, change):
    lock_exclusive(s.lock)
    s.data = compute(s.data, change)         // 18 us, and no reader gets in
    s.version += 1
    unlock_exclusive(s.lock)
```
After:
```text
function update(s, change):
    for attempt in 0..2:
        lock_shared(s.lock)                  // next to the readers
        seen = s.version
        result = compute(s.data, change)     // must not modify s
        unlock_shared(s.lock)
        lock_exclusive(s.lock)
        if s.version == seen:
            s.data = result
            s.version += 1
            unlock_exclusive(s.lock)
            return
        unlock_exclusive(s.lock)             // somebody was faster
    lock_exclusive(s.lock)                   // stop trying: the old way always succeeds
    s.data = compute(s.data, change)
    s.version += 1
    unlock_exclusive(s.lock)
// 7 readers: 1.1-1.4x more reads with 1 writer, 10-20x with 4, whose own rate fell by 45%
// 0.9-1.2x where every thread mixes reads and writes and the work is only 0.5 us
```

## redis-152 — Get a consistent snapshot for free from process copy-on-write

### Generic form
Before:
```text
function save(db):
    for k, v in db.data:                 // nobody is served in the meantime
        write(k, v)
```
After:
```text
function save(db):
    if db.child != none:                 // one at a time
        return
    pid = fork()                         // the child sees memory as it is now
    if pid == 0:
        for k, v in db.data:
            write(k, v)
        exit(0)
    db.child = pid                       // the parent goes on; a page is copied when one of the two changes it
function on_child_exit(db, ok):
    db.child = none
    if ok:
        replace_old_file()
// simulated: the file holds the state from the start of the save although 1,000 writes came in between
// needs up to twice the memory if everything changes; the fork itself takes longer the more memory there is
```

## redis-153 — Buffer in user space so you make one syscall per block, not per field

### Generic form
Before:
```text
for field in fields: write(file, field)      // one system call each
```
After:
```text
put(bytes):
    if used + length(bytes) > capacity: flush()
    if length(bytes) >= capacity: write(file, bytes)     // too big to buffer
    else: copy bytes to buffer[used..];  used += length(bytes)
flush():
    if used > 0: write(file, buffer[0 .. used]);  used = 0
for field in fields: put(field)
flush()                                      // do not lose the tail
```

### curl 24726a437e 2023-03-30 · `lib/cf-socket.c` · `cf_socket_recv`
Signal: every read request from the layer above goes straight to a recv syscall with the caller's requested length, so a parser that first reads a small header and then the body issues many tiny syscalls
Source: https://github.com/curl/curl/commit/24726a437e (curl)
Before:
```c
static ssize_t cf_socket_recv(struct Curl_cfilter *cf, struct Curl_easy *data,
                              char *buf, size_t len, CURLcode *err)
{
  struct cf_socket_ctx *ctx = cf->ctx;
  ssize_t nread;
  nread = sread(ctx->sock, buf, len);
  if(-1 == nread) {
    int sockerr = SOCKERRNO;
    if(EWOULDBLOCK == sockerr || EAGAIN == sockerr || EINTR == sockerr)
      *err = CURLE_AGAIN;
    else
      *err = CURLE_RECV_ERROR;
  }
  return nread;
}
```
After:
```c
#define NW_RECV_CHUNK_SIZE    (64 * 1024)
#define NW_SMALL_READS        (1024)

static ssize_t cf_socket_recv(struct Curl_cfilter *cf, struct Curl_easy *data,
                              char *buf, size_t len, CURLcode *err)
{
  struct cf_socket_ctx *ctx = cf->ctx;
  ssize_t nread;
  if(ctx->buffer_recv && !Curl_bufq_is_empty(&ctx->recvbuf)) {
    nread = Curl_bufq_read(&ctx->recvbuf, (unsigned char *)buf, len, err);
  }
  else if(ctx->buffer_recv && len < NW_SMALL_READS) {
    /* small read: fill the 64K buffer with one recv, serve from it */
    ssize_t nwritten = Curl_bufq_slurp(&ctx->recvbuf, nw_in_read, &rctx, err);
    if(nwritten < 0 && Curl_bufq_is_empty(&ctx->recvbuf))
      nread = -1;
    else if(nwritten == 0)
      nread = 0;  /* eof */
    else
      nread = Curl_bufq_read(&ctx->recvbuf, (unsigned char *)buf, len, err);
  }
  else {
    /* large read: no extra copy */
    nread = nw_in_read(&rctx, (unsigned char *)buf, len, err);
  }
  return nread;
}
```

## redis-154 — Use a readiness event loop indexed by fd, on the best poller the OS offers

### Generic form
Before:
```text
function watch(lp, fd, want, handler):
    append(lp.watchers, {fd: fd, want: want, handler: handler})
function unwatch(lp, fd):
    for i in 0..len(lp.watchers):
        if lp.watchers[i].fd == fd:
            remove_at(lp.watchers, i)
            return
function turn(lp):
    ready = select_ready(lp.watchers)    // hands over and checks all of them, each time
    for w in copy_of(lp.watchers):
        if has(ready, w.fd):
            w.handler(w.fd)
```
After:
```text
function watch(lp, fd, want, handler):   // lp.slots: array indexed by the descriptor
    while fd >= len(lp.slots):           // the system gives out the lowest free number
        append(lp.slots, none)
    lp.slots[fd] = {want: want, handler: handler}
    poller_set(lp.poller, fd, want)
function unwatch(lp, fd):
    poller_set(lp.poller, fd, NOTHING)
    lp.slots[fd] = none
function turn(lp):
    for e in wait_events(lp.poller):     // only those that are ready
        s = lp.slots[e.fd]
        if s != none:                    // a handler before this one may have removed it
            s.handler(e.fd)
// lookup of the handler: 3-6x for 8 descriptors, 55x for 100, 500x for 2,000
// the array grows to the highest descriptor in use
```

## redis-156 — Gather scattered buffers into one syscall (writev)

### Generic form
Before:
```text
function send_reply(c, parts):
    for p in parts:                      // a system call, and perhaps a packet, for each part
        send_all(c.fd, p)
```
After:
```text
function send_reply(c, parts):           // c.waiting: list of {data, at}, starts empty
    for p in parts:
        if len(p) > 0:
            append(c.waiting, {data: p, at: 0})
    push_out(c)
function push_out(c):                    // also when the poller says "writable"
    while len(c.waiting) > 0:
        n = try_send_list(c.fd, view(c.waiting, 0, min(len(c.waiting), MAX_PARTS)))
        if n == WOULD_BLOCK:
            return                       // now ask the poller to report "writable"
        while n > 0:                     // it may have stopped in the middle of a part
            p = c.waiting[0]
            k = min(n, len(p.data) - p.at)
            p.at += k
            n -= k
            if p.at == len(p.data):
                pop_front(c.waiting)
// 4 parts of 100 bytes: 4-5x; 16 parts: 22x; 8 parts of 16 KB: 4x
// gluing small parts together first is as fast; from 16 KB on the list wins by 1.1-1.3x
```

## redis-157 — Read straight into the parse buffer, and adopt big payloads without copying

### Generic form
Before:
```text
function on_readable(c):                 // a value of c.want bytes is coming
    b = try_read(c.fd, 16384)
    if b == WOULD_BLOCK:
        return
    append_bytes(c.buf, b)               // copy 1
    while len(c.buf) >= c.want:          // store_value sets c.want for the next value
        v = copy_of(view(c.buf, 0, c.want))      // copy 2
        drop_front(c.buf, c.want)
        store_value(c, v)
```
After:
```text
function on_readable(c):                 // c.buf was empty when the length was parsed
    if c.want < BIG:
        read_and_copy(c)                 // the version above: copies are cheap here
        return
    n = c.want - len(c.buf)              // not a byte of the next request
    if try_read_append(c.fd, c.buf, n) == WOULD_BLOCK:   // straight to the end of c.buf
        return
    if len(c.buf) == c.want:
        v = c.buf                        // the buffer itself becomes the value
        c.buf = []                       // a new one: never touch the old one again
        store_value(c, v)
// no copy instead of two; the read calls stay the same
// a client can announce a huge size: put a limit on c.want before you make room for it
```

## redis-161 — Seed once from the OS, then generate randomness in user space

### Generic form
Before:
```text
function new_id():
    return os_random(20)                 // enters the kernel, on many systems
```
After:
```text
key = none
counter = 0
left = []
function new_id():                       // one generator per thread; seed again after a fork
    if key == none:
        key = os_random(32)
    if len(left) < 20:
        left = cipher_block(key, counter)    // 64 bytes of a stream cipher
        counter += 1
    id = view(left, 0, 20)
    left = view(left, 20, len(left))     // never hand out the same bytes twice
    return id
// 1.3-1.6x where the system's generator runs in user space already; more where it is a system call
// one whole block for each id was 0.5x: keep the rest
```

## redis-162 — Coalesce small output fragments into few, full buffers

### Generic form
Before:
```text
function reply(client, piece): client.pieces.append(copy(piece))         // an allocation for each
function flush(client):
    for p in client.pieces: send(client.fd, p)
    client.pieces.clear()
```
After:
```text
// client.buffer has SIZE bytes, client.used starts at 0
function reply(client, piece):
    at = 0
    while at < len(piece):
        if client.used == SIZE: flush(client)
        n = min(len(piece) - at, SIZE - client.used)     // a piece may be split
        copy_into(client.buffer, client.used, piece[at..at + n])
        client.used += n
        at += n
function flush(client):
    if client.used > 0: send(client.fd, client.buffer[0..client.used])
    client.used = 0
// 9x for 5,000 pieces of 1 to 30 bytes and 16 KB buffers, without counting the saved calls of send()
// send() is assumed to take everything; if it can block, add buffers to a list instead. Send large values directly
```

## redis-163 — Pipeline independent requests to pay one round trip, not N

### Generic form
Before:
```text
function get_all(c, names):
    out = []
    for k in names:
        send(c, k)
        append(out, read_reply(c))       // a round trip each
    return out
```
After:
```text
function get_all(c, names):              // no request depends on an earlier reply
    out = []
    i = 0
    while i < len(names):
        n = min(len(names) - i, 1000)    // or both sides fill up and wait for each other
        send(c, join(view(names, i, i + n)))
        for k in 0..n:
            append(out, read_reply(c))   // in the order of the requests
        i += n
    return out
// counted: 2,500 round trips -> 3; with 0.5 ms each: 1.25 s -> 2 ms
// an error in the middle does not stop the later requests
```

## redis-165 — Parse streaming input with a cursor; compact the buffer once per batch

### Generic form
Before:
```text
on input:
    append to buffer
    while newline found, searching from the buffer start:
        handle the message
        remove it from the buffer front      // moves the rest every time
```
After:
```text
on input:
    append to buffer
    start = 0                                // scan = bytes already searched
    while newline found at p, searching from scan:
        handle buffer[start .. p]
        start = p + 1;  scan = start
    if start > 0: remove buffer[0 .. start]  // once per batch
    scan = length(buffer)                    // never search the tail again
```

## redis-166 — Reuse connections and remember per-connection session state

### Generic form
Before:
```text
function call(pool, host, db, cmd):
    c = connect_new(host)
    ask(c, "select " + db)
    r = ask(c, cmd)
    close(c)
    return r
```
After:
```text
function call(pool, host, db, cmd):      // pool: host -> open connection
    for attempt in 0..2:
        c = get(pool, host)
        if c == none:
            c = connect_new(host)
            c.db = 0                     // the state of a new connection
            put(pool, host, c)
        if c.db != db:
            if ask(c, "select " + db) == LOST:
                remove(pool, host)
                continue
            c.db = db
        r = ask(c, cmd)
        if r != LOST:
            return r
        remove(pool, host)               // it was closed: once more on a new one
    return LOST                          // cmd may have run: only for those that may repeat
// simulated: 17x fewer connections
// any other state of a connection (user, settings) has to be tracked in the same way
```

## redis-167 — Resume a stream from an offset instead of resending everything

### Generic form
Before:
```text
function on_follower(s, f):
    send_snapshot(s, f)                  // the whole data set after each short break
```
After:
```text
function add_change(s, b):               // s.ring: the last bytes sent; s.end starts at 0
    for x in b:
        s.ring[s.end % len(s.ring)] = x
        s.end += 1                       // the position in the stream, never goes back
function on_follower(s, f):              // f: {history, at}, both kept by the follower
    oldest = max(s.end - len(s.ring), 0)
    if f.history != s.history or f.at < oldest or f.at > s.end:
        send_snapshot(s, f)              // another history, or too long away
        return
    out = []
    for p in f.at..s.end:
        append(out, s.ring[p % len(s.ring)])
    send(f, out)
// simulated: 76% of the reconnects need only the missing bytes
// the ring has to hold what is written during a typical break
```

## redis-168 — Write length prefixes directly when the count is cheap to compute

### Generic form
Before:
```text
function reply_matching(out, items, wanted):
    at = len(out.parts)
    append(out.parts, none)              // a place for the length, which is not known yet
    n = 0
    for x in items:
        if (x.flags & wanted) != 0:
            append(out.parts, x.text)
            n += 1
    out.parts[at] = "*" + to_text(n) + "\r\n"        // the buffer is cut in two here
```
After:
```text
function reply_matching(out, items, wanted):
    n = 0
    for x in items:                      // a cheap pass over fields that are in the cache anyway
        if (x.flags & wanted) != 0:
            n += 1
    append(out.parts, "*" + to_text(n) + "\r\n")
    for x in items:
        if (x.flags & wanted) != 0:      // exactly the same test, or the stream is broken
            append(out.parts, x.text)
            n -= 1
    if n != 0:
        fail("the list has changed in between")
// 100 items: 1.9-2.3x; 1,000: the same; 100,000 of which 2% match: 0.7x
// the gain is the buffer that is not cut: for long lists the second pass costs more than that
```

## redis-170 — Act on state changes in the same loop iteration, not on the next timer tick

### Generic form
Before:
```text
function on_event(s, e):
    s.next_step = e.step                 // done by the timer, ten times per second
function on_timer(s):
    while s.next_step != none:
        do_step(s)
        return
```
After:
```text
function on_event(s, e):
    s.next_step = e.step
    s.todo = true                        // only a mark: several events, one pass
function before_sleep(s):                // each time before the loop waits for events
    n = 0
    while s.todo and n < 10:             // a step may allow the next one at once
        s.todo = false
        do_step(s)                       // sets s.todo again if it can go on
        n += 1
    if s.todo:
        do_not_wait(s)
function on_timer(s):                    // stays, for what no event reports
    do_step(s)
// simulated, 6 steps, a timer every 100 ms: done after 0 instead of 597 ms
```

## redis-171 — Send a content hash instead of a payload the receiver already has

### Generic form
Before:
```text
function send_script(s, text):
    send_to_all(s, {run: text})          // several KB for each call
```
After:
```text
function send_script(s, text):           // s.known: hashes that ALL receivers have; at first empty
    h = strong_hash(text)
    if has(s.known, h):
        send_to_all(s, {run_hash: h})
        return
    send_to_all(s, {run: text})          // the receivers keep it under its hash
    if len(s.known) == MAX_KNOWN:
        clear(s.known)
    add(s.known, h)
function on_new_receiver(s):             // and when one restarts or drops its scripts
    clear(s.known)
// counted: 18x fewer full texts
// one receiver that lost the script gives an error: send the text again
```

## redis-172 — Parse several requests ahead of execution

### Generic form
Before:
```text
function run_pipeline(db, buf):
    at = 0
    while at < len(buf):
        r = parse_request(buf, at)
        at = r.end
        run_request(db, r)               // waits for memory: one key after the other
```
After:
```text
function run_pipeline(db, buf):
    at = 0
    while at < len(buf):
        batch = []
        while at < len(buf) and len(batch) < 16:
            r = parse_request(buf, at)
            at = r.end
            r.slot = hash_of(r.key) & (len(db.slots) - 1)
            prefetch(db.slots, r.slot)   // all of them are on their way at the same time
            append(batch, r)
        for r in batch:
            run_request(db, r)           // looks at r.slot again: the table may have grown
// lookups in a table of 512 MB 7.6-8.1x, of 16 MB 2.6-3.4x, if a request takes some 100 instructions
// tiny requests: the processor overlaps them by itself: 1.0-1.3x, and 0.7x if the table is in the cache
// parse only: a request that changes the user or the database applies to the ones after it
```

## redis-173 — Let one-way bulk streams coalesce packets (leave Nagle on)

### Generic form
Before:
```text
function accept_replica(s):
    set_option(s, "TCP_NODELAY", true)   // meant for requests, but nobody answers on this stream
    stream_changes(s)                    // many small writes in a row
```
After:
```text
function accept_replica(s, link):
    set_option(s, "TCP_NODELAY", not link.save_bandwidth)
    stream_changes(s)                    // without the option small writes wait for the last
                                         // acknowledgement and leave together
// simulated, 100 bytes every ms over a path with a round trip of 20 ms: 668 instead of 10000
// packets, 27% fewer bytes, up to 19 ms later
// data arrives up to one round trip later; on a local network this gained nothing
```

## redis-174 — Piggyback liveness on gossip instead of all-to-all heartbeats

### Generic form
Before:
```text
function each_second(me, now):
    for n in me.nodes:
        send_ping(me, n)                 // each to each: grows with the square
```
After:
```text
function each_second(me, now):           // n.seen, n.pinged start at now; n.waiting at false
    old = none
    for i in 0..5:                       // five at random, and of these the one unheard of longest
        n = me.nodes[random(len(me.nodes))]
        if not n.waiting and (old == none or n.seen < old.seen):
            old = n
    for n in me.nodes:
        if not n.waiting and (n == old or now - n.seen > TIMEOUT / 2):
            n.waiting = true
            n.pinged = now
            send_ping(me, n)             // with what I know about a few others: {id, seen}
        else if n.waiting and now - n.pinged > TIMEOUT:
            suspect(me, n)
function on_pong(n, now):
    n.waiting = false
    n.seen = now
function on_gossip(me, about, now):      // someone else has heard from it
    n = get(me.by_id, about.id)
    if n != none and not n.waiting and not n.suspected:
        n.seen = max(n.seen, min(about.seen, now))       // not while I am waiting for it myself
// simulated, 100 nodes, a timeout of 15 s: 24x fewer pings, and a dead node is noticed after 21 s
// the clocks must agree roughly; without the gossip the pings after TIMEOUT / 2 are most of the traffic
```

## redis-175 — Group commit: one write and one fsync per loop iteration, before any reply

### Generic form
Before:
```text
function on_write(server, client, cmd):
    apply(server, cmd)
    write_file(server.log, cmd)
    sync(server.log)                         // one wait for the disk per command
    reply(client, "ok")
```
After:
```text
function on_write(server, client, cmd):
    apply(server, cmd)
    append_bytes(server.buf, cmd)
    append(server.replies, client)           // nobody hears "ok" yet
function before_sleep(server):               // once per loop turn, before the loop waits
    if len(server.buf) > 0:
        write_file(server.log, server.buf)
        sync(server.log)                     // on an error: stop, and send no replies
        clear(server.buf)
    for c in server.replies:
        reply(c, "ok")
    clear(server.replies)
// counted: 43 syncs for 219 commands, 5 per loop turn on average
// a lone command gains nothing; readers may see a change that is not on disk yet
```

## redis-176 — Make durability tunable, and keep fsync off the critical thread

### Generic form
Before:
```text
function append_command(s, command):
    write(s.log, command)
    sync(s.log)                          // the only thread waits for the disk each time
```
After:
```text
function append_command(s, command):
    append(s.out, command)               // written before any answer leaves
function before_answers(s):              // once for each round of the event loop
    if len(s.out) > 0:
        write_all(s.log, s.out)
        s.out = []
        s.dirty = true
    if s.level == ALWAYS and s.dirty:
        sync(s.log)
        s.dirty = false
    if s.level == EACH_SECOND and s.dirty and now() - s.last >= 1000 and not s.helper.busy:
        s.dirty = false
        s.last = now()
        s.helper.busy = true             // the helper clears it
        in_background(sync_and_clear, s)
// counted, 4 commands in a round: 1,334 instead of 5,336 syncs with the full guarantee, 4 with the
// level "each second", where at most 1,029 ms are not safe yet
// timed: a sync takes about 2,000 us, a write without one 2, with a helper that syncs 2.8
// writing can still wait while the helper syncs the same file; when the helper is late by more than
// a second, wait for it
```

## redis-178 — Don't dirty shared pages while a fork snapshot is running

### Generic form
Before:
```text
function read_object(db, o, now):
    o.used = now                         // dirties a page that the snapshot shares: a 4 KB copy
    return o.value
function on_insert(db):
    if db.count >= len(db.table):
        grow_table(db)
```
After:
```text
function read_object(db, o, now):
    if not db.snapshot_running:
        o.used = now
    return o.value
function on_insert(db):
    if db.count >= len(db.table) and (not db.snapshot_running or db.count >= len(db.table) * 5):
        grow_table(db)                   // touches everything: put it off, but not for ever
// simulated, 100,000 reads during a snapshot: no page copied instead of all 10,000
// "last used" stands still meanwhile: do not evict by it right after a long snapshot
```

## redis-179 — Persist the in-memory encoding as-is instead of re-serializing element by element

### Generic form
Before:
```text
function save(list, out):                    // list.bytes: length, data, length, data, ...
    out.write_number(list.count)
    for item in decode(list.bytes): out.write_text(item)
function load(input):
    list = empty_list()
    for i in 0..input.read_number(): append(list, input.read_text())
    return list
```
After:
```text
function save(list, out):
    out.write_number(len(list.bytes))
    out.write_bytes(list.bytes)              // as it lies in memory: no pointers, fixed byte order
function load(input):
    bytes = input.read_bytes(input.read_number())
    if not is_well_formed(bytes): return null            // every length, when the source is not trusted
    return list_from(bytes)
// 30-35x for saving and loading 1,000 lists of 30 short texts, without the check
// the layout in memory is now a file format: give it a version number
```

## redis-180 — Store a compact snapshot followed by a log tail

### Generic form
Before:
```text
function recover(log):
    state = map()
    for e in log: apply(state, e)            // every write since the beginning
    return state
```
After:
```text
function compact(state, log):                // in the background, from time to time
    write_and_sync(new_file, entries_of(state))
    rename(new_file, snapshot_file)          // atomic; remember the log position it covers
function recover(snapshot, log):
    state = map()
    for [k, v] in snapshot.entries: state.set(k, v)
    for i in snapshot.log_position..len(log): apply(state, log[i])       // the rest only
    return state
// 14x with 50 writes per key, 2.5x with one write per key (a tail of 5% of the log)
// writes that arrive during compact() stay in the log after the position
```

## redis-181 — Compact a log without buffering new writes twice

### Generic form
Before:
```text
function start_rewrite(l):
    l.extra = []
    l.job = copy_of(l.state)             // a background job writes this out
function add_change(l, c):
    apply(l.state, c)
    append(l.log, c)
    if l.job != none:
        append(l.extra, c)               // a second time, and it stays in memory
function finish_rewrite(l):
    l.log = entries_of(l.job)
    append_all(l.log, l.extra)           // everyone waits for this
    l.job = none
```
After:
```text
function start_rewrite(l):               // l.files: a small list on disk: [base, change, ...]
    if l.job != none:
        return
    append(l.files, [])                  // from now on the changes go to a new file
    l.covered = len(l.files) - 1         // the job stands for the files before it
    save_list(l.files)
    l.job = copy_of(l.state)
function add_change(l, c):
    apply(l.state, c)
    append(l.files[len(l.files) - 1], c) // once
function finish_rewrite(l):
    base = entries_of(l.job)             // written and synced before the list names it
    l.files = concat([base], view(l.files, l.covered, len(l.files)))
    save_list(l.files)                   // one rename; the old files can go afterwards
    l.job = none
// simulated: no second copy of the changes in memory, and nothing to append at the end
// at start delete the files that the list does not name: left over from a crash
```

## redis-182 — Stream snapshots straight to the consumer, skipping the disk

### Generic form
Before:
```text
function send_snapshot(db, followers):
    f = write_file("dump", db)           // a disk that is slower than the network
    for s in followers:
        send_all(s, read_file("dump"))
```
After:
```text
function send_snapshot(db, followers):   // wait a moment first, so that more followers can join
    mark = random_bytes(40)              // the length is not known in advance
    for s in followers:
        send(s, mark)
    for block in serialize(db):
        for s in copy_of(followers):
            if not send(s, block):       // it failed, or fell too far behind
                remove(followers, s)
    for s in followers:
        send(s, mark)                    // the end; the reader compares the last 40 bytes
// simulated for 10 GB, a disk with 200 MB/s and a network with 1 GB/s: the followers have it after
// 10 instead of 60 s, if one read serves them all
// the slowest follower sets the speed; a failed transfer starts again from the beginning
```

## redis-183 — Have the snapshot child release memory it has finished with

### Generic form
Before:
```text
function child_save(db):
    for key, value in db.data:
        write(key, value)
```
After:
```text
function child_save(db):                 // in a process that will never look back
    for key, value in db.data:
        write(key, value)
        if value.size >= 2 * PAGE:       // only whole pages can be given back
            from = ceil(value.address / PAGE) * PAGE
            to = floor((value.address + value.size) / PAGE) * PAGE
            forget_memory(from, to - from)       // the parent is now the only owner: its writes copy nothing
PAGE = 4096
// simulated for writes to all values of 16 KB during the save: 3,002 instead of 4,000 pages copied, up to
// half as many for larger ones
// never in the parent: the memory reads as zeros afterwards
```

## redis-184 — Run one fork child at a time, and stop children before bulk rewrites

### Generic form
Before:
```text
function start_job(server, job):
    fork_child(job)                      // two children: every changed page is copied for both
```
After:
```text
function start_job(server, job):         // server.child: none at the start
    if server.child != none:
        server.next[job.kind] = job      // once, however often it is asked for
        return "scheduled"
    server.child = fork_child(job)
    return "started"
function on_child_exit(server):
    server.child = none
    for kind in ["save", "rewrite log"]:
        if server.next[kind] != none and server.child == none:
            start_job(server, server.next[kind])
            server.next[kind] = none
function replace_all_data(server, data):
    if server.child != none:
        kill(server.child)               // its result would be out of date, and each page would be copied
        server.child = none
    server.data = data
// counted for two jobs asked for at the same time: never more than 1 child
```

## redis-185 — Serialize numbers in binary, not as decimal text

### Generic form
Before:
```text
save: for x in numbers: write decimal_text(x) and a separator
load: split the text, parse each decimal
```
After:
```text
save: for x in numbers: write the 8 bytes of x in little-endian order
load: x[i] = the 8 bytes at i * 8
// swap bytes only on big-endian hosts
```

## redis-186 — Pack many items into each logged or replicated command

### Generic form
Before:
```text
function log_list(log, key, items):
    for x in items:
        append(log, ["RPUSH", key, x])       // name and key repeated for each item
```
After:
```text
function log_list(log, key, items):
    for i in 0..len(items) step BATCH:
        c = ["RPUSH", key]
        extend(c, items[i..min(i + BATCH, len(items))])
        append(log, c)
// 4.2-4.5x to write and replay 2,000 short items with BATCH = 64, and 17.7 KB instead of 64.9 KB
// keep BATCH bounded: a huge command blocks the replica that runs it
```

## redis-187 — Save data in the order that makes loading cheapest, with sizes up front

### Generic form
Before:
```text
function save(set, out):
    for x in set.any_order(): out.write(x)
function load(input):
    s = empty_set()                          // grows step by step, inserts at random places
    while not input.at_end(): s.insert(input.read())
    return s
```
After:
```text
function save(set, out):
    out.write(len(set))
    for x in set.in_order(): out.write(x)
function load(input):
    n = min(input.read(), MAX_RESERVE)       // the count may be false: do not trust it with memory
    s = empty_set_for(n)
    while not input.at_end(): s.insert(input.read())
    return s
// 50,000 numbers: a sorted tree loads 1.7x faster in ascending order, a hash table 1.3x with its size known
// building the tree from the bottom up is better still, but must check that the input is sorted
```

## redis-192 — Build always-on latency attribution into the system

### Generic form
Before:
```text
function run(server, command):
    server.execute(command)
```
After:
```text
function run(server, command):           // server.slow: empty; server.worst: by kind of event, empty
    t = clock()
    server.execute(command)
    d = clock() - t
    if d >= server.limit:                // microseconds, can be changed while it runs
        note(server, "command", d)
        server.slow.push({at: t, time: d, text: command.text[0..min(length(command.text), 128)]})
        if length(server.slow) > 128:
            server.slow.shift()
function note(server, event, d):         // also for forks, syncs, cleaning
    s = floor(clock() / 1000000)
    w = server.worst[event]
    if w == none or w.second != s:
        server.worst[event] = {second: s, time: d}       // keep the last 160 of them for a curve
    else:
        w.time = max(w.time, d)
// counted: 2 looks at the clock for each command; memory only for the slow ones, with a fixed limit
```

## redis-194 — Make measurement cheaper than the thing it measures

### Generic form
Before:
```text
function get_stats(s):
    n = 0
    for k in s.keys:
        n += memory_of(k)                // everything, while all requests wait
    return n
```
After:
```text
function estimate(s, random):            // by a timer
    s.at = now()
    if len(s.keys) == 0:
        s.value = 0
        return
    n = 0
    for i in 0..SAMPLES:
        n += memory_of(s.keys[random(len(s.keys))])
    s.value = n / SAMPLES * len(s.keys)
function get_stats(s):
    return {bytes: s.value, estimated_at: s.at}
// counted, 100,000 keys, SAMPLES 1,000: 100x fewer keys looked at, 2.0% off on average
// a few very large keys are easily missed: count those when they are written
```

## redis-195 — Choose thresholds with simulators and parameter sweeps, not guesses

### Generic form
Before:
```text
if n >= 2048: return long_path(in, n)   // chosen once, years ago
return short_path(in, n)
```
After:
```text
// measured per target over 16, 32, ... 4096 elements
if n >= 256: return long_path(in, n)
return short_path(in, n)
```

## redis-197 — Compute all requested percentiles in one pass over the histogram

### Generic form
Before:
```text
for p in percentiles:
    walk the histogram from the start until count reaches p
```
After:
```text
order = percentiles sorted ascending
k = 0;  seen = 0
for i in 0..buckets:
    seen += histogram[i]
    while seen >= target(order[k]):      // at least 1
        result[order[k]] = i
        k += 1
        if k == number of percentiles: return
```
