# Before/after examples for dpdk cards (43 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## dpdk-NNN /{p=1;print;next} /^## /{p=0} p' dpdk.md

## dpdk-002 — Derive the second possible bucket from the first one and the stored signature

### Generic form
Before:
```text
// entry stores both full hashes: 64 bits
second_hash = h32(hash ^ 0x5bd1e995)
first = hash & mask
second = second_hash & mask
back = hash & mask                       // needs the stored first hash
bits = 32 + 32
```
After:
```text
// entry stores 16 bits; the bucket index uses the low bits, the signature the high ones
sig = hash >>> 16
first = hash & mask
second = (first ^ sig) & mask            // another choice than before, by design
back = (second ^ sig) & mask             // same formula leads back
bits = 16
```

## dpdk-004 — Limit how far an insert may push entries around, and give overflow its own place

### Generic form
Before:
```text
// buckets of W slots; a key may lie in bucket first(key) or other(key, first(key))
b, ok = first(key), false
while not ok:                                // may run very long or for ever
    i = free_slot(T[b])
    if i >= 0:
        ok = true
    else:
        i = random(W)                        // push an entry out at once
    key, T[b][i] = T[b][i], key
    if not ok: b = other(key, b)
```
After:
```text
ok, n = false, 0
bucket, from, slot = [first(key), other(key, first(key))], [-1, -1], [-1, -1]
while n < len(bucket) and not ok:            // search in breadth, change nothing yet
    b = bucket[n]
    i = free_slot(T[b])
    if i >= 0:
        ok, at = true, n
        while from[at] >= 0:                 // move the entries, the last one first
            p, s = from[at], slot[at]
            T[b][i] = T[bucket[p]][s]
            b, i, at = bucket[p], s, p
        T[b][i] = key
    else:
        for s in 0..W:
            if len(bucket) < LIMIT:          // the bucket that this entry could go to
                bucket.push(other(T[b][s], b))
                from.push(n)
                slot.push(s)
    n += 1                                   // not ok: table unchanged, enlarge it
```

## dpdk-005 — Keep the rules in a tree beside the lookup table and rewrite only what a change affects

### Generic form
Before:
```text
// each entry stores the length of the rule that wrote it
for i in a..b:
    if t.depth[i] <= depth:                    // test every entry of the range
        t.val[i] = v
        t.depth[i] = depth
```
After:
```text
// inner: ranges of the more specific rules inside a..b, in order, from the tree
at = a
for (lo, hi) in inner:
    if lo > at: t.val.fill(v, at, lo)          // plain fill of a gap
    at = hi
if b > at: t.val.fill(v, at, b)
```

## dpdk-006 — Note who owns each block so that a delete can undo its part instead of rebuilding all

### Generic form
Before:
```text
// rebuild: clear all, then add the remaining rules again
t.root = {}
for r in rules:
    if r != gone:
        node = t.root
        for c in r:
            if not node[c]: node[c] = {}
            node = node[c]
```
After:
```text
// t.uses(node): number of rules that pass through the node, kept up to date by insert
node = t.root
for c in gone:
    child = node[c]
    t.add_uses(child, -1)
    if t.uses(child) == 0:                     // no other rule needs this branch
        delete_key(node, c)
        t.free.push(child)
        break
    node = child
```

## dpdk-007 — Let the caller give a memory budget and find the fastest structure that fits

### Generic form
Before:
```text
// fixed: at most 2 rules per part, whatever memory is available
parts = max(1, ceil(n / 2))
size = 0
for p in 0..parts: size += cost(min(2, n - (p * 2)))
```
After:
```text
// other number of parts than before, by design: as few as the budget allows
limit = max(1, n)
parts, size = 0, INF
while size > budget and (limit >= 1):
    parts = max(1, ceil(n / limit))            // build with this split
    size = 0
    for p in 0..parts: size += cost(min(limit, n - (p * limit)))
    limit = floor(limit / 2)                   // too large: split more and try again
```

## dpdk-010 — Interleave many Bloom filters so that one read tests all of them

### Generic form
Before:
```text
filter = lists(S)
for (k, s) in keys: for j in 0..K:
    filter[s][(h32(k) + (j * h32(k ^ 77))) % B] = 1
hits = 0
for s in 0..S:                                 // S * K reads at S * K addresses
    all = 1
    for j in 0..K: all = all & (filter[s][(h32(q) + (j * h32(q ^ 77))) % B] | 0)
    hits = hits | (all << s)
```
After:
```text
word = zeros(B)                                // word[p]: bit s belongs to filter s
for (k, s) in keys: for j in 0..K:
    p = (h32(k) + (j * h32(k ^ 77))) % B
    word[p] = word[p] | (1 << s)
hits = -1
a, b = h32(q), h32(q ^ 77)
for j in 0..K: hits = hits & word[(a + (j * b)) % B]          // K reads for all sets
hits = hits & ((2 ** S) - 1)
```

## dpdk-018 — Decide once at set-up whether a wider memory read is safe

### Generic form
Before:
```text
// the first field is one byte long, so read one byte
out = []
at = fields[0].offset
for p in packets: out.push(p[at])
```
After:
```text
// at set-up: are all 4 bytes from the first field on inside bytes that the fields need anyway?
at, end = fields[0].offset, fields[0].offset
for f in fields:                               // sorted by offset
    if f.offset <= end: end = max(end, f.offset + f.size)
wide = end - at >= 4
// hot loop
out = []
for p in packets:
    if wide: out.push(load32(p, at) & 255)     // little endian; decided once, same for all
    else: out.push(p[at])
```

## dpdk-024 — Do not wait for a confirmation that can only be positive

### Generic form
Before:
```text
out = []
for x in ops:
    DEV.used += 1
    DEV.waits += 1                             // full round trip each time
    good = DEV.used <= DEV.size                // the only possible error: full
    if not good: DEV.used -= 1
    out.push(good)
```
After:
```text
out = []
mine = 0                                       // used places of our reserved share
for x in ops:
    DEV.used += 1
    if mine < RESERVED:                        // cannot fail
        mine += 1
        out.push(true)
    else:
        DEV.waits += 1                         // shared places: ask
        good = DEV.used <= DEV.size
        if not good: DEV.used -= 1
        out.push(good)
```

## dpdk-027 — Process a burst first and replace all consumed buffers afterwards in one step

### Generic form
Before:
```text
calls, refilled = 0, 0
for i in 0..n:
    // take item i out of its slot, then replace the buffer at once
    pool.pop()
    calls += 1                                 // pool access per item
    refilled += 1
```
After:
```text
calls, gaps = 0, 0
for i in 0..n: gaps += 1                       // only take items out
refilled = 0
if gaps >= MIN or gaps == n:                   // enough gathered (or end of the test)
    pool.splice(len(pool) - gaps, gaps)        // one pool access for all
    calls += gaps > 0 ? 1 : 0
    refilled = gaps
// if the pool is empty, keep the gaps and try again in the next call
```

## dpdk-036 — Tie each queue position to a fixed slot so that the index array never changes

### Generic form
Before:
```text
free = Array.from({ length: N }, (_, i) => i)
ring, slot, got, ringWrites = zeros(N), zeros(N), [], 0
for v in 0..steps:
    s = free.pop()                             // any free slot
    slot[s] = v
    ring[v % N] = s                            // shared line changes hands
    ringWrites += 1
    got.push(slot[ring[v % N]])
    free.push(s)
```
After:
```text
ring = Array.from({ length: N }, (_, i) => i)  // written once
slot, got, ringWrites = zeros(N), [], 0
for v in 0..steps:
    slot[v % N] = v
    got.push(slot[ring[v % N]])                // reader's copy of ring stays valid
```

## dpdk-038 — Remember a property that all queued objects share in the queue instead of reading it from an object

### Generic form
Before:
```text
back, misses = 0, 0
for objs in bursts:
    if len(objs) > 0:
        pool = objs[0].pool                    // cold header, only for this field
        misses += 1
        pool.free += len(objs)
        back += len(objs)
```
After:
```text
back, misses = 0, 0
known = null                                   // field in the queue structure
for objs in bursts:
    if len(objs) > 0:
        if known == null:
            known = objs[0].pool               // once in the life of the queue
            misses += 1
        known.free += len(objs)
        back += len(objs)
```

## dpdk-039 — Steer a linear hash to a wanted value by looking up the difference

### Generic form
Before:
```text
found = key
while (hash(found) & ((1 << bits) - 1)) != want:       // about 2^bits hashes
    found = found + 1
```
After:
```text
// change[d], built once: a field value whose hash alone has the low bits d,
// for hashes with hash(a ^ b) = hash(a) ^ hash(b)
d = (hash(key) ^ want) & ((1 << bits) - 1)
found = key ^ change[d]
```

## dpdk-040 — Answer prefix lookups with a direct table that covers almost every rule in one read

### Generic form
Before:
```text
// rules by prefix length, one map per length; 16-bit keys here
result = 0                                  // 0 = no rule
n = 16
while n >= 1 and result == 0:
    m = t.by_length[n]
    k = ip >>> (16 - n)
    if m.has(k): result = m.get(k)          // up to 16 searches
    n -= 1
```
After:
```text
// first: 256 entries for the high 8 bits; blocks: 256 entries each for the low 8 bits
// entry = value * 2, or block number * 2 + 1
e = t.first[ip >>> 8]
if (e & 1) != 0:                            // only for rules longer than 8 bits
    e = t.blocks[((e >>> 1) * 256) + (ip & 255)]
result = e >>> 1
```

## dpdk-052 — Assume that a whole batch goes to the same place, and hand it over without copying

### Generic form
Before:
```text
for x in items:
    d = dest(x)
    G.lists[d].push(x)                         // one append per item
    G.copies += 1
```
After:
```text
run = 0
while run < len(items) and dest(items[run]) == G.guess: run += 1
if run == len(items) and len(G.lists[G.guess]) == 0:
    G.lists[G.guess] = items                   // swap pointers, nothing copied
else:
    for k in 0..run: G.lists[G.guess].push(items[k])          // block copy
    G.copies += run
    for k in run..len(items):
        G.guess = dest(items[k])               // next batch starts with the last one
        G.lists[G.guess].push(items[k])
        G.copies += 1
// the caller must not reuse the items array while the list owns it
```

## dpdk-056 — Feed a hash or checksum instruction the widest pieces it accepts

### Generic form
Before:
```text
crc = 0
at = 0
while at + 4 <= len(bytes):
    crc = step(crc, bytes, at, 4)           // step: one instruction, n input bytes
    at += 4
while at < len(bytes):
    crc = step(crc, bytes, at, 1)
    at += 1
```
After:
```text
crc = 0
at = 0
while at + 8 <= len(bytes):
    crc = step(crc, bytes, at, 8)           // half as many dependent steps
    at += 8
for n in [4, 2, 1]:                         // at most one of each
    if at + n <= len(bytes):
        crc = step(crc, bytes, at, n)
        at += n
```

## dpdk-065 — Keep a running average in scaled integers and update it with shifts

### Generic form
Before:
```text
avg = len(xs) > 0 ? xs[0] : 0
for x in xs:
    avg = avg * (1 - (1 / (2 ** n)))           // floating point per sample
    avg += x / (2 ** n)
```
After:
```text
s = len(xs) > 0 ? xs[0] << n : 0               // average * 2^n, starts at the first sample
for x in xs: s = s - (s >> n) + x              // rounding differs by a few low bits
avg = s / (2 ** n)                             // only when read
```

## dpdk-066 — Extend 32-bit time stamps in software by watching for wrap-around

### Generic form
Before:
```text
out = []
for t in stamps:                               // t: low 32 bits, C.now: real time
    C.at += 1
    full = C.readFull()                        // device register per item
    hi = floor(full / (2 ** 32))
    if (full % (2 ** 32)) < t: hi -= 1         // wrapped after the stamp was taken
    out.push((hi * (2 ** 32)) + t)
```
After:
```text
out, now = [], null                            // now: last full time
for t in stamps:                               // less than half a wrap from one to the next
    C.at += 1
    if now == null: now = C.readFull()         // first use or after a long pause
    d = (t - now % (2 ** 32) + 2 ** 32) % (2 ** 32)
    if d >= 2 ** 31: d -= 2 ** 32              // a stamp that comes late goes back
    now += d
    out.push(now)
```

## dpdk-068 — Keep the usage order of a small bucket as a permutation in one machine word

### Generic form
Before:
```text
time = [4, 3, 2, 1]                            // one stamp per entry
now = 4
out = []
for u in ops:                                  // u: used entry
    now += 1
    time[u] = now
    old = 0
    for k in 1..4: if time[k] < time[old]: old = k            // search the oldest
    out.push(old)
```
After:
```text
order = 0x0123                                 // 4 fields of 4 bits; 16 fields with 64 bits
out = []
for u in ops:
    x = order ^ (u * 0x1111)                   // the field that holds u becomes 0
    p = ctz((x - 0x1111) & ~x & 0x8888) - 3    // lowest bit of that field, no search
    low = order & ((1 << p) - 1)               // older than u: stay
    high = (order >> p) >> 4                   // newer than u: one field down
    order = (u << 12) | (high << p) | low      // u goes to the top
    out.push(order & 15)                       // oldest
```

## dpdk-069 — Inline the hot function so that a constant count turns its copy loop into straight code

### Generic form
Before:
```text
out = []
part = min(n, cache.len)                    // unknown at compile time
for i in 0..part: out.push(cache.objs[cache.len - 1 - i])
cache.len = cache.len - part
if part < n: out = out.concat(slow_get(cache, n - part))
```
After:
```text
out = []
if n <= cache.len:                          // after inlining n is a literal
    cache.len = cache.len - n
    for i in 0..n: out.push(cache.objs[cache.len + n - 1 - i])   // fully unrolled
else:
    part = cache.len
    cache.len = 0
    for i in 0..part: out.push(cache.objs[part - 1 - i])
    out = out.concat(slow_get(cache, n - part))
```

## dpdk-079 — Run many searches side by side and give a finished slot the next job at once

### Generic form
Before:
```text
// groups of W words; state 0 = idle, states < 0 = final result
results, rounds = [], 0
for g in 0..len(words) step W:
    size = min(W, len(words) - g)
    longest = 0
    for k in 0..size:
        s, p = start, 0
        while s >= 0:
            s = next(s, words[g + k][p])
            p += 1
        results.push(-s)
        longest = max(longest, p)
    rounds += longest                          // the group takes as long as its longest word
```
After:
```text
results, rounds, fresh, active = zeros(len(words)), 0, 0, 0
state, job, pos = filled(W, -1), filled(W, -1), zeros(W)
while fresh < len(words) or active > 0:
    for k in 0..W:
        if state[k] < 0:                       // slot finished: store, refill
            if job[k] >= 0: results[job[k]] = -state[k]
            state[k], job[k], pos[k] = 0, -1, 0
            if fresh < len(words):
                state[k], job[k] = start, fresh
                fresh += 1
    for k in 0..W: state[k] = next(state[k], (words[job[k]] || "")[pos[k]])   // one vector step
    for k in 0..W: pos[k] += 1
    active = job.filter(j => j >= 0).length
    rounds += 1
```

## dpdk-083 — Load values that are used as pointers or scalars with scalar loads, not through a vector

### Generic form
Before:
```text
out = []
for i in 0..len(ptrs) step 2:
    v = ptrs.slice(i, i + 2)                   // vector load of two pointers
    p0 = v[0]                                  // move out of the vector register
    p1 = v[1]
    out.push(mem[p0])
    if i + 1 < len(ptrs): out.push(mem[p1])
```
After:
```text
out = []
for i in 0..len(ptrs) step 2:
    p0 = ptrs[i]                               // two scalar loads
    out.push(mem[p0])
    if i + 1 < len(ptrs):
        p1 = ptrs[i + 1]
        out.push(mem[p1])
```

## dpdk-086 — Pack small nodes densely instead of giving each its own cache line

### Generic form
Before:
```text
LINE = 64
at = []
step = ceil(header / LINE) * LINE + ceil(size / LINE) * LINE
if (step / LINE) % 2 == 0: step += LINE        // spread over memory channels
for i in 0..n: at.push(ceil(header / LINE) * LINE + (i * step))
```
After:
```text
at = []
step = header + (ceil(size / 8) * 8)           // only the alignment the fields need
for i in 0..n: at.push(header + (i * step))    // places differ by design
```

## dpdk-091 — Fold a second-level block back into its parent entry when all its values are equal

### Generic form
Before:
```text
// after a change in block number t.first[h] >>> 1: the block stays forever
unused = h
```
After:
```text
e = t.first[h]
if (e & 1) != 0:
    base = (e >>> 1) * 4                       // blocks of 4 entries here
    i = 1
    while i < 4 and t.blocks[base + i] == t.blocks[base]:
        i += 1
    if i == 4:                                 // uniform: one read is enough from now on
        t.first[h] = t.blocks[base]
        t.free.push(e >>> 1)                   // with concurrent readers: release later
```

## dpdk-093 — Place the per-thread data of all modules together for each thread

### Generic form
Before:
```text
// lines that one thread touches when it uses each module once
lines = 0
for s in sizes: lines += ceil(s / LINE) + 1    // own padded record plus a guard line
shared = false                                 // no line belongs to two threads
```
After:
```text
at = 0
offsets = []
for s in sizes:                                // done once per module at start
    offsets.push(at)
    at += s
area = ceil(at / LINE) * LINE                  // one area per thread
lines = ceil(at / LINE)                        // packed: far fewer lines per thread
// address(t, module) = base + t * area + offsets[module]
owner = {}
shared = false
for t in 0..T: for o in offsets:
    l = floor(((t * area) + o) / LINE)
    if owner[l] != undefined and owner[l] != t: shared = true
    owner[l] = t
```

## dpdk-095 — Write results straight into the caller’s array and keep only the surplus in a side buffer

### Generic form
Before:
```text
stage = []
for x in found: stage.push(x)                  // everything through the buffer
out = []
while len(out) < want and len(stage) > 0:
    out.push(stage.shift())
```
After:
```text
out, stage = [], []
for x in found:
    if len(out) < want: out.push(x)            // direct
    else: stage.push(x)                        // for the next call, served first
// a call that finds old items in the stage has to return these first
```

## dpdk-100 — Keep free objects in their ready-to-use state

### Generic form
Before:
```text
seen = []
writes = 0
for (links, parts) in touch:                   // one get and one release per entry
    obj = pool.pop()
    obj.refs, obj.parts, obj.next = 1, 1, null // on every get, on a cold line
    writes += 3
    seen.push([obj.refs, obj.parts, obj.next])
    obj.next, obj.parts = links, parts         // use
    pool.push(obj)
```
After:
```text
seen = []
writes = 0
for (links, parts) in touch:                   // pool objects have refs 1, parts 1, next null
    obj = pool.pop()
    seen.push([obj.refs, obj.parts, obj.next])
    obj.next, obj.parts = links, parts         // use
    if obj.parts != 1:                         // near the front; links are only set if parts > 1
        obj.parts, obj.next = 1, null          // still cached: restore both
        writes += 2
    pool.push(obj)
```

## dpdk-101 — Sort free blocks into lists by size class so that each block in a list is large enough

### Generic form
Before:
```text
// class k holds sizes in (4^k, 4^(k+1)]
function class_of(s): return ceil(log(max(s, 4)) / log(4) - 0.000001) - 1
classes = lists(16)
for s in free: classes[class_of(s)].push(s)
got, steps = null, 0
for k in class_of(wanted)..16:
    for s in classes[k]:
        steps += 1                             // wanted = 4096: all of (1024, 4096] sit here
        if s >= wanted and got == null: got = s
```
After:
```text
// class k holds sizes in [4^k, 4^(k+1)): a common power-of-two size opens its class
function class_of(s): return floor(log(max(s, 4)) / log(4) + 0.000001)
classes = lists(17)
for s in free: classes[class_of(s)].push(s)
got, steps = null, 0
for k in class_of(wanted)..17:
    for s in classes[k]:
        steps += 1                             // wanted = 4096: smaller ones are elsewhere
        if s >= wanted and got == null: got = s
```

## dpdk-103 — Count what is really there before you allocate for a full burst

### Generic form
Before:
```text
objs = alloc(n)                                // always the full burst
got = 0
while got < n and got < len(ready) and ready[got]:
    objs[got].filled = true
    got += 1
free(objs.slice(got))                          // often nearly all of them
```
After:
```text
avail = 0
while avail < n and avail < len(ready) and ready[avail]: avail += 1
got = 0
if avail > 0:
    objs = alloc(avail)
    while got < avail:
        objs[got].filled = true
        got += 1
```

## dpdk-107 — Mark your part as done, then let one thread sweep up all finished parts

### Generic form
Before:
```text
// s.done[i] = size of the finished block that starts at slot i, 0 while in work
function finish(s, start, n):
    while load_acquire(s, 'tail') != start:     // earlier blocks first
        pause()
    store_release(s, 'tail', start + n)
```
After:
```text
function finish(s, start, n):
    store_release(s.done, start, n)
    while true:
        if not cas(s, 'busy', 0, 1): return            // someone else is sweeping (acquire)
        t = s.tail
        while load_acquire(s.done, t) != 0:            // done[] ends with a 0
            t = t + s.done[t]
        store_release(s, 'tail', t)
        store_release(s, 'busy', 0)
        full_barrier()                                 // look again: a block may have
        if load_acquire(s.done, t) == 0: return        // finished during the sweep
```

## dpdk-114 — Reject with an unordered load first and use the ordered load only for candidates

### Generic form
Before:
```text
at, ordered = -1, 0
for i in 0..len(b.sig):
    ref = load_acquire(b.ref, i)           // ordered for every entry
    ordered += 1
    if b.sig[i] == sig and ref != 0 and keys[ref] == key:
        at = ref
        break
```
After:
```text
at, ordered = -1, 0
for i in 0..len(b.sig):
    if load_relaxed(b.sig, i) != sig: continue
    ref = load_acquire(b.ref, i)           // only for candidates
    ordered += 1
    if ref != 0 and keys[ref] == key:      // catches stale signatures
        at = ref
        break
```

## dpdk-115 — Let lock-free readers repeat a miss only if entries were moved meanwhile

### Generic form
Before:
```text
// a reader-writer lock: every reader writes to the lock word
function find(t, key, a, b):
    while t.writer: pause()
    fetch_add(t, 'readers', 1)
    hit = t.slot[a] == key
    if not hit: hit = t.slot[b] == key
    fetch_add(t, 'readers', -1)
    return hit
function move(t, a, b):
    t.writer = true
    while t.readers > 0: pause()
    t.slot[b], t.slot[a] = t.slot[a], 0
    t.writer = false
```
After:
```text
function find(t, key, a, b):
    while true:
        seen = load_acquire(t, 'moves')
        if load_acquire(t.slot, a) == key: return true
        if load_acquire(t.slot, b) == key: return true
        // the loads above must finish before this one
        if load_acquire(t, 'moves') == seen: return false
function move(t, a, b):                              // one writer at a time
    store_release(t.slot, b, t.slot[a])              // copy first
    store_release(t, 'moves', t.moves + 1)
    // and the counter must be visible before the old place is cleared
    store_release(t.slot, a, 0)
```

## dpdk-125 — Load a group of flags in any order and count only the valid ones without a gap

### Generic form
Before:
```text
function take(at, out):                        // number of valid entries from at
    for k in 0..G:
        if load_acquire(F, at + k) == 0: return k         // each load waits for the one before
        out[k] = load_relaxed(D, at + k)
    return G
```
After:
```text
function take(at, out):                        // out has room for G entries
    if load_relaxed(F, at) == 0: return 0
    bits = 0
    for k in 0..G:                             // all loads may be in flight at once
        bits = bits | (load_relaxed(F, at + k) << k)
    // here one acquire fence: flags before data
    for k in 0..G:                             // always G, so no loop of changing length
        out[k] = load_relaxed(D, at + k)       // behind the first gap: not valid, ignored
    return min(G, ctz(~bits))                  // stop at the first gap
```

## dpdk-130 — Visit waiting stages in dependency order so that merging stages get full batches

### Generic form
Before:
```text
wait = zeros(len(next))                        // wait[n]: items at stage n
wait[0] = total
queue = [0]                                    // order of arrival
done, visits = zeros(len(next)), 0
while len(queue) > 0:
    n = queue.shift()
    items = wait[n]
    wait[n] = 0
    done[n] += items
    visits += 1
    for (to, share) in next[n]:                // share: fraction that goes there
        if wait[to] == 0: queue.push(to)
        wait[to] += items * share
```
After:
```text
wait = zeros(len(next))                        // stages numbered: inputs come first
wait[0] = total
done, visits = zeros(len(next)), 0
ready = 1                                      // one bit per stage (up to 31 here)
while ready != 0:
    n = ctz(ready)                             // lowest number = earliest stage
    ready = ready & (ready - 1)
    items = wait[n]
    wait[n] = 0
    done[n] += items
    visits += 1
    for (to, share) in next[n]:                // share: fraction that goes there
        ready = ready | (1 << to)
        wait[to] += items * share
```

## dpdk-132 — Adjust each polling interval until a call finds the wanted amount of work

### Generic form
Before:
```text
found, calls = 0, 0
last = 0
for t in 1..=T:                                // shortest interval all the time
    if t - last >= LO or t == T:
        found += (t - last) * rate
        last = t
        calls += 1
```
After:
```text
found, calls = 0, 0
last, period = 0, LO
for t in 1..=T:
    if t - last >= period or t == T:
        got = (t - last) * rate
        found += got
        last = t
        calls += 1
        if got < TARGET: period = min(HI, period + 1)         // slowly longer
        else if got > TARGET: period = max(LO, period - 4)    // quickly shorter
```

## dpdk-135 — Work out a translated address from the known region instead of asking the system each time

### Generic form
Before:
```text
out = []
for o in objs:
    out.push(ask(o.addr))                      // system call per object
```
After:
```text
for r in regions: r.delta = ask(r.start) - r.start          // once per region
out = []
for o in objs:
    out.push(o.addr + o.region.delta)          // the object knows its region
```

## dpdk-138 — Touch device registers once per burst, and never read one in the hot path

### Generic form
Before:
```text
D.tail = 0
for p in pkts:
    D.reads += 1                               // register read, waits for the bus
    D.ring[D.tail] = p + D.flags
    D.tail += 1
    D.writes += 1                              // announce each entry
```
After:
```text
flags = D.flags                                // read once at set-up, kept in memory
at = 0
for p in pkts:
    D.ring[at] = p + flags
    at += 1
D.tail = at
if at > 0: D.writes += 1                       // after a write barrier, once
D.reads += 0
```

## dpdk-140 — When a queue is full, collect all finished entries and try again before giving up

### Generic form
Before:
```text
sent, dropped, used, finished = 0, 0, 0, 0
for (want, done) in steps:                     // done: finished by the device since
    finished = min(used, finished + done)
    n = min(finished, want)                    // takes back only what it needs
    used -= n
    finished -= n
    ok1 = min(want, CAP - used)
    used += ok1
    sent += ok1
    dropped += want - ok1
```
After:
```text
sent, dropped, used, finished = 0, 0, 0, 0
for (want, done) in steps:
    finished = min(used, finished + done)
    used -= finished                           // takes back everything
    finished = 0
    ok1 = min(want, CAP - used)
    used += ok1
    sent += ok1
    dropped += want - ok1                      // only if really full
// before trying again one would also wake the device
```

## dpdk-142 — Join small items of the same flow before a stage whose cost is per item

### Generic form
Before:
```text
out, calls = [], 0
for x in items:
    calls += 1
    stage(x.flow, x.data, out)                 // full cost per small item
```
After:
```text
out, calls = [], 0
open = {}                                      // flow -> group of this burst
order = []
for x in items:
    g = open[x.flow]
    if g and g.next == x.seq and (g.size + len(x.data)) <= LIMIT:
        g.parts.push(x.data)                   // chain, no copy
        g.next, g.size = x.seq + len(x.data), g.size + len(x.data)
    else:
        g = { flow: x.flow, parts: [x.data], next: x.seq + len(x.data), size: len(x.data) }
        open[x.flow] = g
        order.push(g)
for g in order: stage(g.flow, g.parts.join(""), out)          // one call per group
```

## dpdk-143 — Split a large item late, with new small headers that point into the shared data

### Generic form
Before:
```text
wire, copied = [], 0
for at in 0..len(data) step M:
    piece = head + ":" + at + ":" + data.slice(at, at + M)    // copies the payload
    copied += min(M, len(data) - at)
    wire.push(piece)
```
After:
```text
buf = { data: data, refs: 0 }
pieces = []
for at in 0..len(data) step M:
    buf.refs += 1                              // piece = own header + view
    pieces.push([head + ":" + at + ":", { buf: buf, from: at, size: min(M, len(data) - at) }])
// the device gathers both parts of each piece itself
wire = pieces.map(p => p[0] + p[1].buf.data.slice(p[1].from, p[1].from + p[1].size))
// after sending: refs -= 1 per piece, free the buffer at 0
```

## dpdk-145 — Describe a request of several parts in a side table and use only one queue slot

### Generic form
Before:
```text
queue, parts, dropped = [], [], 0
for r in reqs:                                 // r: list of pieces
    if len(queue) + len(r) <= CAP: for x in r: queue.push(x)          // slot per piece
    else: dropped += 1
for x in queue: parts.push(x)
```
After:
```text
queue, parts, dropped = [], [], 0
for r in reqs:
    if len(queue) < CAP: queue.push({ table: r })             // one slot
    else: dropped += 1
for q in queue: for x in q.table: parts.push(x)
// same result while nothing is dropped; this form drops later
```

## dpdk-147 — Slide a duplicate window by clearing whole words of a bit ring

### Generic form
Before:
```text
win, top, passed = filled(W, 0), 0, []            // win[i]: number top - i was seen
for s in seqs:
    if s > top:
        for k in 0..min(s - top, W): win.unshift(0), win.pop()      // shift all bits
        top = s
    fresh = s > 0 and (s + W) > top and win[top - s] == 0
    if fresh: win[top - s] = 1
    passed.push(fresh)
```
After:
```text
N = 2 ** ceil(log(floor(W / 32) + 2) / log(2))       // words, power of two, one spare
ring, top, passed = zeros(N), 0, []
for s in seqs:
    fresh = s > 0 and (s + W) > top
    if s > top:
        steps = min((s >>> 5) - (top >>> 5), N)       // usually 0 or 1
        for k in 1..=steps: ring[((top >>> 5) + k) & (N - 1)] = 0
        top = s
    w, bit = (s >>> 5) & (N - 1), 1 << (s & 31)
    if fresh and (ring[w] & bit) != 0: fresh = false
    if fresh: ring[w] = ring[w] | bit
    passed.push(fresh)
```

## dpdk-150 — Register memory with a device in whole large pages

### Generic form
Before:
```text
lo = floor(start / SMALL) * SMALL
hi = ceil((start + size) / SMALL) * SMALL
entries = new Set(touches.map(a => floor(a / SMALL)))          // translations needed
covered = touches.every(a => a >= lo and a < hi)
```
After:
```text
// memory must really be backed by pages of size BIG and belong to us
lo = floor(start / BIG) * BIG
hi = ceil((start + size) / BIG) * BIG
entries = new Set(touches.map(a => floor(a / BIG)))
covered = touches.every(a => a >= lo and a < hi)
```

## dpdk-152 — Let a polling function report that it found nothing, and leave such calls out of the load figure

### Generic form
Before:
```text
work, clock, reads = 0, 0, 0
for p in polls:
    start = clock
    clock += p.cycles                          // call the service
    reads += 2                                 // clock read before and after
    if p.items > 0: work += clock - start      // needs knowledge the caller does not have
```
After:
```text
work, clock, reads = 0, 0, 0
for p in polls:
    start = clock
    reads += 1
    clock += p.cycles
    result = p.items > 0 ? 0 : -1              // the service says "nothing done"
    if result != -1:
        reads += 1
        work += clock - start
```
