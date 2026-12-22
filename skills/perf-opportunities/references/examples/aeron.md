# Before/after examples for aeron cards (20 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## aeron-NNN /{p=1;print;next} /^## /{p=0} p' aeron.md

## aeron-004 — Pad to the end of a buffer instead of splitting a record across the wrap

### Generic form
Before:
```text
function transfer(ring, records):            // ring size: a power of two
    mask = len(ring) - 1
    at = 0
    out = []
    for r in records:
        ring[at & mask] = len(r)
        for i in 0..len(r): ring[(at + 1 + i) & mask] = r[i]     // may wrap in the middle
        n = ring[at & mask]
        copy = array(n, 0)                                       // so the reader joins the parts
        for i in 0..n: copy[i] = ring[(at + 1 + i) & mask]
        out.append(copy)
        at += 1 + n
    return out
```
After:
```text
function transfer(ring, records):            // records are much smaller than the ring
    at = 0
    out = []
    for r in records:
        if at + 1 + len(r) > len(ring):
            if at < len(ring): ring[at] = -1                     // padding: the reader restarts at 0
            at = 0
        ring[at] = len(r)
        for i in 0..len(r): ring[at + 1 + i] = r[i]              // one block copy
        n = ring[at]
        out.append(copy_of(ring[at + 1..at + 1 + n]))            // the reader can use it in place
        at += 1 + len(r)
    return out
// 3.6x for records of about 16 bytes, 2.8x for 64, 2.1-2.2x for 1,024, reader working in place
// up to one record of space is lost per lap
```

## aeron-006 — Remove from unordered arrays by swapping in the last element; compact after the pass

### Generic form
Before:
```text
function f(a):
    i = 0
    while i < length(a):
        if expired(a[i]): a.pop(i)         // shifts the whole tail
        else: i += 1
    return a
```
After:
```text
function f(a):                         // order of a does not matter
    i = 0
    while i < length(a):
        if expired(a[i]):
            a[i] = a[-1]                   // last element fills the hole
            a.pop()                        // drop the last slot; look at a[i] again
        else: i += 1
    return a
// anything that stores an element's index must be updated for the moved one
// no gain when almost nothing expires in a short array; 20x+ from 1000 elements, half expired
```

## aeron-007 — Bound every scan by what can actually contain a match

### Generic form
Before:
```text
function find(slots, id):            // 1,024 slots, most of them never used
    for i in 0..len(slots):
        if slots[i].used and slots[i].id == id: return i
    return -1
```
After:
```text
function find(t, id):                // t.high: one past the highest slot ever used
    for i in 0..t.high:
        if t.slots[i].used and t.slots[i].id == id: return i
    return -1
function insert(t, i, id):
    t.slots[i] = {used: true, id: id}
    t.high = max(t.high, i + 1)
// 21-27x with 20 slots used out of 1,024; a tie with 900 used
// freed slots may be reused in any order, but high must cover every live one
```

## aeron-011 — Reassemble out-of-order data by placing it at its offset, then scan one gap at a time

### Generic form
Before:
```text
held = map()                         // packets that came early: offset -> bytes
function receive(s, offset, data):   // s.out grows only in order; fixed packet boundaries
    held.put(offset, data)
    while held.has(len(s.out)):
        p = held.get(len(s.out))
        held.remove(len(s.out))
        extend(s.out, p)
```
After:
```text
function receive(s, offset, data):   // s.buf is preallocated for the whole window
    copy(s.buf, offset, data, 0, len(data))
    s.high = max(s.high, offset + len(data))
    s.got[offset / PACKET] = true
    while s.tail < s.high and s.got[s.tail / PACKET]:
        s.tail = min(s.tail + PACKET, s.high)  // buf[0..tail] is complete
// 43-48x in order, 46x with 10% late, over 300x shuffled, against an ordered map
// PACKET is the fixed packet size (only the last may be shorter); check offset + length against the window
```

## aeron-012 — Reassemble fragments per known source with a next-offset check

### Generic form
Before:
```text
function on_piece(buffers, session, p):      // p: {first, last, at, data}
    b = buffers.get(session)                 // a hash lookup per piece
    if b == null:
        b = {data: [], next: 0}
        buffers.set(session, b)
    return collect(b, p)
```
After:
```text
function on_piece(b, p):                     // one buffer: this source only sends one stream
    if p.first:
        b.data = []
        b.next = p.at
    if p.at != b.next: return null           // a gap, or the start was missed: drop it
    b.data.extend(p.data)
    b.next = p.at + len(p.data)
    return if p.last then b.data else null
// 2.4-3.3x for messages of 4 pieces with 256 bytes each
// several sources at once need a buffer each
```

## aeron-014 — Allocate free ids with one insert-and-test and a bitset, skipping reserved ranges arithmetically

### Generic form
Before:
```text
function take(s):                    // caller makes sure that an id is free
    while s.next in s.live: s.next = (s.next + 1) mod s.n      // a hash probe per try
    s.live.add(s.next)                     // and one more to insert
    return s.next
function give(s, id):
    s.live.remove(id)
```
After:
```text
function take(s):                      // s.free: one bit per id, 64 per word; at least one set
    while s.free[s.at] == 0: s.at = (s.at + 1) mod length(s.free)      // 64 ids per step
    id = 64 * s.at + ctz(s.free[s.at])
    s.free[s.at] &= s.free[s.at] - 1
    return id
function give(s, id):
    s.free[id div 64] |= 1 << (id mod 64)
// set no bits beyond the last id, and clear those of a reserved range at the start
// 5x with 1000 of 65536 ids in use, 14x at 60000, 60x at 65500
// at that last level a pool of free ids was 13x faster again; ids are reused soon after release
// if a set must stay, add() that reports "was new" saves the separate contains()
```

## aeron-017 — Compute values only inside the branch that uses them

### Generic form
Before:
```text
function handle(records):
    s = 0
    for r in records:
        d = format_date(r.nanoseconds)       // a loop over years and several divisions
        if r.bad: s += d
        else: s += 1
    return s
```
After:
```text
function handle(records):
    s = 0
    for r in records:
        if r.bad: s += format_date(r.nanoseconds)
        else: s += 1
    return s
// 53-55x when 1% of the records use the value, 1.7-1.9x at 50%
// a tie (0.99-1.01x) when every record uses it
```

## aeron-023 — Check that the result can be accepted before doing the expensive work

### Generic form
Before:
```text
function send_all(messages, ring):
    rejected = 0
    for m in messages:
        encoded = encode(m)
        if not ring.has_room(m):             // room is known before encoding
            rejected += 1
            continue
        ring.append(encoded)
    return rejected
```
After:
```text
function send_all(messages, ring):
    rejected = 0
    for m in messages:
        if not ring.has_room(m):
            rejected += 1
            continue
        ring.append(encode(m))
    return rejected
// 6-12x when 90% are rejected, 1.08-1.14x at 10%, a tie when nothing is rejected
// has_room must use an upper bound of the encoded size, or be asked again after encoding
```

## aeron-037 — Lay out fields by which thread uses them and how often

### Generic form
Before:
```text
Container:
  prev, next            # list links, rarely used
  remote_list           # written by other threads
  item_size, flags
  owner, free, used     # hot, spread over two lines
  local_free
```
After:
```text
Container:
  owner, free, used, local_free     # hot: allocate and free
  item_size, start_offset, capacity
  # next cache line
  remote_list                       # written by other threads
  prev, next, heap                  # slow path only
```

## aeron-038 — Write shared cache lines only when something actually changed

### Generic form
Before:
```text
// flag shares a cache line with data that other threads read
function mark_dirty():
    flag.store(1, release)                   // takes the line away from every reader
```
After:
```text
function mark_dirty():
    if flag.load(relaxed) != 1:
        flag.store(1, release)
// 1.0x on 1 thread, 1.8-1.9x on 4, 8.5-8.8x on 12, when the flag is nearly always set already
// skipping the store also skips its release ordering: a reader that uses the flag to see data
// written before this call needs the store (or a fence)
```

## aeron-040 — Flatten pointer chains on hot paths

### Generic form
Before:
```text
function total(objs, order):         // object -> wrapper -> buffer -> value
    s = 0
    for i in order:
        s += objs[i].wrapper.buffer.value     // three loads, each waits for the one before
    return s
```
After:
```text
function total(objs, order):         // the value is embedded in the object at build time
    s = 0
    for i in order:
        s += objs[i].value
    return s
// 3x with 1,000 objects in cache, 10-11x with 1 million visited in random order
// every write to the value must now go to the object itself: no second owner may keep the old buffer
```

## aeron-041 — Read and write messages in place with flyweights over raw bytes

### Generic form
Before:
```text
function price_of(msg):                      // id, quantity, price, then two strings
    order = decode(msg)                      // builds an object with two strings
    return order.price
```
After:
```text
const PRICE_AT = 12
function price_of(msg): return load64_little_endian(msg, PRICE_AT)   // message at least 20 bytes long
// 90-93x for one field of a 53-byte message
// when nearly all fields are used, or used many times, decoding once is as good
```

## aeron-047 — Reserve space in the destination and encode in place (claim, write, commit)

### Generic form
Before:
```text
tmp = array(max_out(n))
made = process(tmp, 0, input, n)
for i in 0..made:                 # extra copy
    append(queue, tmp[i])
```
After:
```text
start = length(queue)
reserve(queue, max_out(n))        # grow once if needed
made = process(queue, start, input, n)   # write in place
commit(queue, start + made)       # publish the real count
```

## aeron-048 — Gather multi-part messages straight into the destination

### Generic form
Before:
```text
function append(dst, parts):                 // for example a header and a body
    tmp = []
    for p in parts: tmp.extend(p)
    dst.extend(tmp)
```
After:
```text
function append(dst, parts):
    n = 0
    for p in parts: n += len(p)
    dst.reserve(len(dst) + n)
    for p in parts: dst.extend(p)            // each part goes straight to its place
// 9.6x for 16 + 64 bytes and 6.8-8.3x for 16 + 1,024, where the temporary is an allocation
// 0.82-0.88x at 64 KB: the copy itself decides there
```

## aeron-051 — Iterate plain arrays by index; replace them copy-on-write when membership changes

### Generic form
Before:
```text
function visit_all():
    lock(m)
    copy = clone(items)                      // so that visit() runs without the lock
    unlock(m)
    for x in copy: visit(x)
function add(x):
    lock(m); items.append(x); unlock(m)
```
After:
```text
function visit_all():
    lock(m)
    list = items                             // counted reference to an immutable array
    unlock(m)
    for i in 0..len(list): visit(list[i])
function add(x):
    lock(m)
    items = immutable(items + [x])           // a new array; readers keep the old one alive
    unlock(m)
// 4.3x for 4 items, 2.1x for 64, one thread
// each change copies the whole array: only for lists that change rarely
```

## aeron-066 — Check against a local snapshot of another thread's value, and refresh it only when exhausted

### Generic form
Before:
```text
// one producer, one consumer; CAP is a power of two
push(x):
    w = loadRelaxed(writePos)
    if w - loadAcquire(readPos) == CAP: return false   // remote line
    ring[w & (CAP - 1)] = x
    storeRelease(writePos, w + 1)
    return true
```
After:
```text
// seenRead belongs to the producer and starts at 0
// positions only grow; they wrap only when indexing
push(x):
    w = loadRelaxed(writePos)
    if w - seenRead == CAP:                // looks full
        seenRead = loadAcquire(readPos)    // remote line, rare
        if w - seenRead == CAP: return false
    ring[w & (CAP - 1)] = x
    storeRelease(writePos, w + 1)
    return true
// the consumer keeps its own copy of writePos in the same way
```

## aeron-070 — Replace loops and maths with a small precomputed table indexed by a bit intrinsic

### Generic form
Before:
```text
digits = 1
while v >= 10:
    v = v / 10; digits += 1
```
After:
```text
pow10 = [0, 10, 100, 1000, ...]
bits = WORD_BITS - leading_zeros(v | 1)
guess = (bits * 1233) >> 12          // bits * log10(2)
digits = guess + 1
if v < pow10[guess]: digits -= 1
```

## aeron-078 — Use branch-free integer idioms: leading-zero counts and wrap-safe comparisons

### Generic form
Before:
```text
function digits(x):                  // decimal digits of an unsigned 32-bit value
    n = 1
    while x >= 10:
        x = x div 10
        n += 1
    return n
```
After:
```text
P10 = [0, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
function digits(x):
    bits = 32 - count_leading_zeros_32(x | 1)     // "| 1" gives 0 one digit
    t = (bits * 1233) >> 12          // bits * log10(2), rounded down
    if x >= P10[t]: t += 1           // compiles to an add of the compare
    return t
// 2-19x with mixed lengths
// slower (0.5-0.9x) when every value has one digit
```

## aeron-087 — Give every mutable value exactly one writer, then drop the atomics

### Generic form
Before:
```text
atomic_add(stats.count, 1)
```
After:
```text
store_relaxed(stats.count, load_relaxed(stats.count) + 1)    # one writer only
```

## aeron-101 — Do expensive work before claiming shared space

### Generic form
Before:
```text
lock(log)
slot = log.claim(len(msg))
slot.checksum = checksum(msg)                // everyone waits for this
copy(msg, slot.data)
unlock(log)
```
After:
```text
c = checksum(msg)                            // depends on the message only
lock(log)
slot = log.claim(len(msg))
slot.checksum = c
copy(msg, slot.data)
unlock(log)
// with 165 ns of checksum: 1.0x on 1 thread, 4x on 4, 1.9x on 12
// msg must not change in between; parts that depend on the claimed position stay inside
```
