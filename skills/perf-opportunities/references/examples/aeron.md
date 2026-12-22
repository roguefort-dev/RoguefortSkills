# Before/after examples for aeron cards (88 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## aeron-NNN /{p=1;print;next} /^## /{p=0} p' aeron.md

## aeron-003 — Pass messages between threads as inline records in a pre-allocated byte ring

### Generic form
Before:
```text
function send(queue, bytes):
    append(queue, {data: copy(bytes)})       // two allocations, freed by the other thread
function drain(queue, handle):
    while len(queue) > 0:
        m = pop_front(queue)
        handle(m.data)
```
After:
```text
function send(r, bytes):                     // r.size: power of two; records start at multiples of 8
    need = (4 + len(bytes) + 7) & ~7
    at = r.tail & (r.size - 1)
    pad = 0
    if at + need > r.size:
        pad = r.size - at                    // does not fit before the end: skip to the start
    if r.tail + pad + need - acquire(r, "head") > r.size:
        return false                         // full: the caller waits or drops
    if pad > 0:
        store32(r.mem, at, SKIP)
        at = 0
    store32(r.mem, at, len(bytes))
    store_bytes(r.mem, at + 4, bytes)
    release(r, "tail", r.tail + pad + need)  // publishes the record
    return true
// 19x for records of 40 bytes on one thread (49 ns -> 2.6 ns)
// the reader follows the lengths, jumps to the start at SKIP, then moves head once per batch
// one writer and one reader; records larger than half the ring may never fit
```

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

## aeron-005 — Encode stream positions as one wrap-safe 64-bit number derived by shifts

### Generic form
Before:
```text
function position(segment, offset): return segment * SIZE + offset
function locate(pos): return [floor(pos / SIZE), pos % SIZE]     // SIZE read from the configuration: two divisions
```
After:
```text
// SIZE = 1 << BITS; first_id: number of the first segment, ids are 32 bits and may wrap
function position(id, offset):
    count = (id - first_id) & 0xffffffff     // right even after the ids have wrapped
    return (count << BITS) + offset          // 64-bit
function locate(pos): return [pos >> BITS, pos & (SIZE - 1)]
function is_before(a, b): return to_signed(a - b) < 0    // for ids and clocks that wrap
// 6-13x for the conversions; a size known to the compiler needs none of this
// is_before() holds only while a and b are less than half the number range apart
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

## aeron-009 — Pick the timer mechanism for the timer count: deadline fields, wheel or heap

### Generic form
Before:
```text
function poll(now):                          // n timers
    for t in timers:                         // every timer on every tick
        if t.deadline <= now: fire(t)
```
After:
```text
// few timers: keep the loop above. Else a heap or a wheel:
// many timers, any deadline: a heap ordered by deadline
function poll(now):
    while len(heap) > 0 and heap.peek().deadline <= now: fire(heap.pop())
// many timers, all less than SLOTS ticks ahead: a wheel; the tick is the resolution
function poll_wheel(now):                    // call once for each tick, skip none
    due = wheel[now % SLOTS]
    wheel[now % SLOTS] = []
    for t in due: fire(t)
// 64 timers: heap 2.4-4.6x, wheel 1.8-3.3x; 4,096: heap 2.2-4.2x, wheel 7-14x; 4: heap 0.8-1.2x
// timers with the same deadline leave a heap in no fixed order
```

## aeron-010 — Fan out with a single-writer overwriting broadcast buffer

### Generic form
Before:
```text
function send(readers, words):               // a message: a fixed number of words
    for r in readers:
        while r.write - load_acquire(r.read) == len(r.slots):
            cpu_pause()                      // one slow reader stops the sender
        r.slots[r.write % len(r.slots)] = copy(words)
        store_release(r.write, r.write + 1)
```
After:
```text
function send(ring, words):                  // the only writer; it does not know the readers
    i = ring.next % len(ring.seq)
    store_ordered(ring.seq[i], -1)           // "being written": before the first word
    for k in 0..len(words):
        store(ring.words[i][k], words[k])    // atomic single words
    store_release(ring.seq[i], ring.next)
    ring.next += 1
    store_release(ring.latest, ring.next)
function receive(ring, r, out):              // true if out holds a message; r.lost counts gaps
    if r.next == load_acquire(ring.latest):
        return false
    i = r.next % len(ring.seq)
    if load_acquire(ring.seq[i]) == r.next:
        for k in 0..len(out):
            out[k] = load(ring.words[i][k])
        if load_ordered(ring.seq[i]) == r.next:          // not overwritten meanwhile
            r.next += 1
            return true
    last = load_acquire(ring.latest) - 1     // lapped: jump to the newest message
    if last > r.next:
        r.lost += last - r.next
        r.next = last
    return false                             // the caller comes back
// one sender: 6x for 4 readers, 32x for 16; reading is 1.4-2x faster than with a lock per slot
// differs: slow readers lose messages; only for plain words, since a torn copy is thrown away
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

## aeron-024 — Stop consuming once the needed result or end-of-stream is seen

### Generic form
Before:
```text
function find_reply(queue, wanted):          // queue: messages in arrival order
    result = none
    while len(queue) > 0:
        m = decode(pop_front(queue))         // the rest of the batch is decoded and lost
        if m.id == wanted and result == none:
            result = m
    return result
```
After:
```text
function find_reply(queue, wanted):
    while len(queue) > 0:
        m = decode(pop_front(queue))
        if m.id == wanted:
            return m                         // later messages stay queued for the next poll
    return none
// 7x when the reply is the 9th of 64 messages, 2x at the middle, nothing when it is the last one
// differs: the messages behind the reply stay in the queue; the transport must allow that
```

## aeron-025 — Make the common outcome the cheap path: optimistic attempts versus pre-checks

### Generic form
Before:
```text
function poll(source):
    try_run(source)                          // throws when there is no data, which is frequent
function try_run(source):
    if source.empty:
        throw_error("no data")               // unwinds the stack, may record a trace
    handle(source)
```
After:
```text
function poll(source, counters):
    if source.empty:                         // the cheap test comes first
        counters.no_data += 1                // counted and exported, not thrown
        return
    handle(source)
// success: no difference; failure: 3 us -> 2 ns
// the other way round for an expensive test, such as "does the file exist": just open it
// and look for the reason only when that fails
```

## aeron-026 — Skip intermediate hops: round trips, re-parses and cross-thread messages

### Generic form
Before:
```text
function read_config(net, name):
    id = net.ask({kind: "find", name: name})     // one round trip
    if id == none:
        return none
    return net.ask({kind: "read", id: id})       // another one
```
After:
```text
function read_config(net, name):
    return net.ask({kind: "find and read", name: name})
function answer(server, q):              // the side that knows both does both
    if q.kind == "find":
        return get(server.ids, q.name)
    if q.kind == "read":
        return get(server.data, q.id)
    id = get(server.ids, q.name)
    if id == none:
        return none
    return get(server.data, id)
// counted: 1 instead of 2 round trips; the same goes for a message to another thread that only sends an answer back
```

## aeron-027 — Reorder steps so expensive follow-up work never sits in front of the next hot operation

### Generic form
Before:
```text
offset = tail % BLOCK
if compare_and_swap(tail_index, tail, tail + 1):
    if offset == BLOCK - 1:
        next = allocate_block()  // every other producer waits here
        publish_next_block(next)
    write_item(offset)
```
After:
```text
offset = tail % BLOCK
if offset == BLOCK - 1 and spare == null:
    spare = allocate_block()     // nobody waits yet
if compare_and_swap(tail_index, tail, tail + 1):
    if offset == BLOCK - 1:
        publish_next_block(spare)
        spare = null
    write_item(offset)
// an unused spare is kept for the retry and freed on return
```

## aeron-028 — Coalesce small messages into one transmission unit up to a size cap

### Generic form
Before:
```text
function send_loop(q, conn):
    loop:
        m = wait_and_pop(q)
        write(conn, m)                   // a call for every small message
```
After:
```text
function send_loop(q, conn):
    loop:
        m = wait_and_pop(q)              // sleeps only if nothing is there
        out = [m]
        size = len(m)
        while q.count > 0 and size + len(q.first) <= MAX_UNIT:    // no waiting for more
            m = pop_front(q)
            append(out, m)
            size += len(m)
        write_all(conn, out)             // one call; a message larger than MAX_UNIT goes alone
// timed, messages of 100 bytes over TCP on one machine, a call costs about 10 us: at 1,000,000 a
// second 13 messages in a call and 10x less work,
// median age 21 us, where one call for each falls behind for good; at 10,000 a second the same as
// one call for each
// it never waits, so batches form only when messages come faster than they are sent
```

## aeron-029 — Batch naturally: drain what is available, then publish progress or flush once

### Generic form
Before:
```text
function drain(ring):
    count = 0
    while ring.head < ring.tail:
        handle(ring.items[ring.head & MASK])
        ring.head += 1                    // published after every item; producers poll this line
        count += 1
    return count
```
After:
```text
function drain(ring):
    h = ring.head
    end = min(ring.tail, h + LIMIT)       // what is there now; never waits for more
    for i in h..end: handle(ring.items[i & MASK])
    if end > h: ring.head = end           // one release store for the batch
    return end - h
// 1,024 small items: 5-6x; 7-12x while a producer polls the head
// a long batch keeps producers waiting for space: LIMIT well below the ring size
```

## aeron-030 — Bound the work per cycle, and tune the bound per path

### Generic form
Before:
```text
function duty_cycle(l):
    for s in l.sources:
        while s.count > 0:
            handle(pop_front(s))         // one busy source, and the others wait
```
After:
```text
function duty_cycle(l):                  // returns the amount of work: 0 means it may rest
    done = 0
    for i in 0..len(l.sources):
        s = l.sources[(l.start + i) % len(l.sources)]
        for k in 0..s.limit:             // larger where a call costs much, smaller where others wait
            if s.count == 0:
                break
            handle(pop_front(s))
            done += 1
    l.start = (l.start + 1) % max(len(l.sources), 1)    // not always the same one first
    return done
// simulated, a burst of 1,500 from one source: the others wait at most 5 instead of 1,501 steps
// a limit that is too small pays the fixed cost of a round for little work
```

## aeron-031 — Run secondary work at a lower rate: every Nth cycle, on idle, or on a deadline

### Generic form
Before:
```text
loop:
    work = poll_data()
    poll_control()                        // four queues and a clock read, nearly always nothing
```
After:
```text
since = 0                                 // iterations since the last slow tick
function iterate():
    work = poll_data()
    since += 1
    if work == 0 or since >= 16:          // on idle at once, under load every 16th time
        since = 0
        if poll_control() > 0: since = 16 // found something: look again next time
    return work
// busy data path of a few ns per item: 14.6x
// a control message waits up to 16 iterations; anything urgent stays in the fast path
```

## aeron-032 — Coalesce updates to shared or remote state with hysteresis and publish-once

### Generic form
Before:
```text
function on_consumed(consumer, position):
    consumer.position = position
    store_release(consumer.shared_position, position)        // the producer reads this line
```
After:
```text
function on_consumed(consumer, position):    // published starts at the shared position
    consumer.position = position
    if position - consumer.published >= consumer.window / 4:
        publish(consumer)
function on_idle(consumer):                  // nothing left to read, or a timeout
    if consumer.position != consumer.published:
        publish(consumer)                    // or a small rest would block the producer forever
function publish(consumer):
    store_release(consumer.shared_position, consumer.position)
    consumer.published = consumer.position
// 0.8-1.1x between two threads with a window of 1,024: the producer looked only when it was full
// 0.7-0.9x with a threshold of 7/8 of the window, as the producer then waits
// it is meant for updates that cost a message or a system call
```

## aeron-033 — Spread bulk maintenance across cycles in proportion to throughput

### Generic form
Before:
```text
function on_term_full(buf):
    for i in 0..len(buf): buf[i] = 0      // the whole buffer in one step, producers wait
```
After:
```text
function housekeeping(buf, state, consumed):      // each cycle; both positions only grow
    end = min(consumed, state.cleaned + MAX_SLICE)
    for p in state.cleaned..end: buf[p % len(buf)] = 0        // one or two bulk fills
    state.cleaned = end
// longest step for 16 MB, slices of 64 KB: 400-450x shorter; the total work is the same
// must keep up with the producer: watch consumed - cleaned, and never let the producer pass it
```

## aeron-034 — Move data in contiguous blocks, not message by message

### Generic form
Before:
```text
function forward(log, pos, limit, out):   // each record starts with its length, header included
    while pos < limit and length_at(log, pos) > 0:
        n = length_at(log, pos)
        append_block(out, log[pos..pos + n])      // one copy and one publish per record
        pos += n
    return pos
```
After:
```text
function forward(log, pos, limit, out):
    end = pos
    while end < limit and length_at(log, end) > 0:
        end += length_at(log, end)                // stops at the last complete record
    if end > pos: append_block(out, log[pos..end])
    return end
// 64 KB of 32-byte records: 2.9x; of 1 KB records: 0.91x, the copies dominate
// the gain grows with the cost of an append (a write call); the receiver must accept raw records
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

## aeron-039 — Design shared-memory control blocks line by line

### Generic form
Before:
```text
function new_ring(size):                 // one block of memory that a writer and a reader share
    return {tail: 0, head: 0, data: zeros(size)}    // both counters in one cache line
function offer(r, x):
    if load(r, "tail") - load(r, "head") == length(r.data):    // fetches the line that the reader
        return false                                           // has just changed
    r.data[load(r, "tail") & (length(r.data) - 1)] = x
    store(r, "tail", load(r, "tail") + 1)
    return true
function poll(r):
    if load(r, "head") == load(r, "tail"):
        return none
    x = r.data[load(r, "head") & (length(r.data) - 1)]
    store(r, "head", load(r, "head") + 1)
    return x
```
After:
```text
function new_ring(size):                 // size: a power of two
    r = {tail: 0, seen_head: 0, pad_1: zeros(14), data: zeros(size)}    // written by the writer only
    r.head, r.seen_tail, r.pad_2 = 0, 0, zeros(14)    // 128 bytes further on: by the reader only
    return r
function offer(r, x):
    if r.tail - r.seen_head == length(r.data):
        r.seen_head = load(r, "head")    // the other side's line, only when the ring looks full
        if r.tail - r.seen_head == length(r.data):
            return false
    r.data[r.tail & (length(r.data) - 1)] = x
    store(r, "tail", r.tail + 1)         // makes the item visible
    return true
function poll(r):
    if r.head == r.seen_tail:
        r.seen_tail = load(r, "tail")
        if r.head == r.seen_tail:
            return none
    x = r.data[r.head & (length(r.data) - 1)]
    store(r, "head", r.head + 1)
    return x
// timed between two fixed cores: 1.6 to 2.3x faster for each item
// padding while both sides still read both counters each time gave only 1 to 1.35x
// one writer and one reader; a line pair for each writer costs 256 bytes in each block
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

## aeron-042 — Order fields by size and pad variable-length data so every field is naturally aligned

### Generic form
Before:
```text
function layout(fields):                 // in the order they were thought of
    at = 0
    for f in fields:
        f.at = at
        at += f.size
    return at
```
After:
```text
function layout(fields):                 // fixed fields; sizes 1, 2, 4, 8
    sort_by_size_descending(fields)
    at = 0
    for f in fields:
        f.at = at                        // always a multiple of f.size, without a hole
        at += f.size
    return round_up(at, 8)
function put_text(out, at, text):        // length, text, then up to 3 bytes of padding
    put_u32(out, at, len(text))
    copy_into(out, at + 4, text)
    return at + 4 + round_up(len(text), 4)       // the next length is aligned again
// counted, random fields: none misaligned instead of 38%, for 22% more bytes at the end of the
// record
```

## aeron-043 — Align buffers and records to cache lines, and size allocations to allocator bins

### Generic form
Before:
```text
function make_buffer(records, size):     // size: for example 72 bytes
    return {memory: allocate(records * size), start: 0, step: size}
function place_of(b, i):
    return address_of(b.memory) + b.start + i * b.step
```
After:
```text
function round_up(x, unit):              // unit: a power of two
    return (x + unit - 1) & -unit
function make_buffer(records, size):
    step = round_up(size, 64)
    m = allocate(records * step + 63)    // 63 bytes more, so an aligned start always fits
    return {memory: m, start: round_up(address_of(m), 64) - address_of(m), step: step}
function place_of(b, i):
    return address_of(b.memory) + b.start + i * b.step
// timed, records of 64 bytes read in random order: 1 to 1.35x faster when aligned, no gain while
// all fit in the first cache; copies of 64 bytes 3.6x, of 1,500 bytes and more 1.0x
// padding 72 to 128 bytes was slower than leaving them packed with 1 million records (0.8x)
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

## aeron-056 — Keep primitives unboxed

### Generic form
Before:
```text
function total(boxes):                       // list of pointers to heap integers
    s = 0
    for b in boxes:
        s += b.value                         // one cache miss per element once they are scattered
    return s
```
After:
```text
function total(values):                      // plain array of integers
    s = 0
    for v in values:
        s += v
    return s
// 15-35x for 1,000,000 values in random heap order, 1.2-6x for 1,000 in cache
```

## aeron-058 — Allocate and copy only on the branch that needs it, and drop references early

### Generic form
Before:
```text
function on_message(m, my_id):               // m: raw message with a sender id and an error text
    text = decode_text(m)                    // allocates a string for every message
    if m.id != my_id:
        return none
    return text
```
After:
```text
function on_message(m, my_id):
    if m.id != my_id:
        return none
    return decode_text(m)                    // only for the messages that use it
// 15x when 1 message in 16 is for this client, nothing when all of them are
// skipping a copy of 48 bytes without allocation gained 1.3x or nothing
```

## aeron-060 — In C and C++, never construct, copy or relocate what you may not need

### Generic form
Before:
```text
function buffer_for(map, key):
    b = make_buffer(1024)                    // built before anyone knows whether it is needed
    if not has(map, key):
        map[key] = b
    else:
        free(b)
    return map[key]
```
After:
```text
function buffer_for(map, key):
    if not has(map, key):                    // or one call that takes a constructor function
        map[key] = make_buffer(1024)
    return map[key]
// 5x for 1,000 calls with 20 different keys
```

## aeron-064 — Copy invariant values and OS query results into the hot object

### Generic form
Before:
```text
function total(ctx, sizes):
    s = 0
    for x in sizes:
        if x <= ctx.config().limits.max: s += x   // a lock, a counted reference and two pointers each time
    return s
```
After:
```text
function make_handler(ctx):
    return {max: ctx.config().limits.max}         // fixed after setup, so read it once
function total(h, sizes):
    s = 0
    for x in sizes:
        if x <= h.max: s += x
    return s
// 12-16x over a locked, counted configuration object, 270x over reading an environment variable
// 1.25-1.6x over two plain pointer loads. If the value can change, refresh it on that event
```

## aeron-065 — Let a single writer keep derived state locally and update it incrementally

### Generic form
Before:
```text
function append(shared, n):                  // n <= SEGMENT; returns the stream position of the record
    count = shared.active.load(acquire)
    used = shared.tail[count % 3].load(acquire)
    if used + n > SEGMENT:
        count += 1
        used = 0
        shared.active.store(count, release)
    shared.tail[count % 3].store(used + n, release)
    return count * SEGMENT + used
```
After:
```text
// me = {count: 0, slot: 0, begin: 0, used: 0}, private to the only writer
function append(shared, n):
    if me.used + n > SEGMENT:
        me.count += 1
        me.slot = (me.slot + 1) % 3
        me.begin += SEGMENT
        me.used = 0
        shared.active.store(me.count, release)
    at = me.begin + me.used
    me.used += n
    shared.tail[me.slot].store(me.used, release)   // readers still see every step
    return at
// 1.7-1.8x per append, nobody else on the lines. Wrong as soon as there is a second writer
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

## aeron-073 — Remove layers of indirection on the hot path

### Generic form
Before:
```text
function wrapper_item(w, x): return w.inner.item(x)       // layer between library and consumer
function closure_item(c, x): return c.method(c.wrapper, x)
function drain(items, closure):              // closure: method wrapper_item, wrapper around the consumer
    total = 0
    for x in items: total += closure_item(closure, x)     // closure, then wrapper, then consumer
    return total
```
After:
```text
function drain(items, consumer):             // the consumer implements the callback interface itself
    total = 0
    for x in items: total += consumer.item(x)             // one indirect call
    return total
// 1.4-1.6x for a tiny callback behind two layers
// no gain when the callback's own work or its store-to-load chain takes longer than a call
```

## aeron-075 — Choose the cheapest dispatch form for the case count and frequency

### Generic form
Before:
```text
function handle(msg):
    switch msg.type:                         // a jump table over all types
        DATA: on_data(msg)
        ACK: on_ack(msg)
        ...
```
After:
```text
function handle(msg):
    if msg.type == DATA: return on_data(msg) // the most frequent one first
    switch msg.type:
        ACK: on_ack(msg)
        ...
// 0.9x with six tiny handlers, 95% of the messages of the first type; 0.86x when all are equally common
// the processor predicts the jump of a table just as well. The test helps where a switch is slow in itself:
// boxed values, type tests one after another, or a first handler that gets inlined only this way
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

## aeron-080 — Decide invariant choices once at construction, not on every call

### Generic form
Before:
```text
function on_item(c, x):                      // c.managed never changes after construction
    now = c.clock.now()                      // manual mode carries a dummy clock that returns 0
    if c.managed and now > c.deadline:
        c.count = 0
        c.deadline = now + PERIOD
    c.count += x
    return c.count
```
After:
```text
function make_counter(managed, clock):       // decide once
    if managed: return {count: 0, deadline: 0, clock: clock, on_item: managed_item}
    return {count: 0, on_item: manual_item}
function manual_item(c, x):
    c.count += x
    return c.count
function managed_item(c, x):
    now = c.clock.now()
    if now > c.deadline:
        c.count = 0
        c.deadline = now + PERIOD
    c.count += x
    return c.count
// 1.6x in manual mode; the managed mode keeps its cost
// a call site that sees both variants goes through an indirect call, which can eat the gain
```

## aeron-082 — Account for garbage-collector write barriers on reference stores

### Generic form
Before:
```text
function on_message(s, m):
    s.leader = m.leader                  // nearly always the same object as before
```
After:
```text
function on_message(s, m):
    if s.leader != m.leader:             // compares two addresses
        s.leader = m.leader              // the runtime notes each store of a reference in a table
// counted, 1 message in 1,000 from another leader: 19 instead of 10,000 stores of a reference
// only for references in runtimes with a generational collector, not for numbers
```

## aeron-083 — Pick the spin-loop instruction deliberately: PAUSE hint or a true no-op

### Generic form
Before:
```text
function wait_until(place, v):           // a wait that lasts less than a microsecond
    while load(place.value) != v:
        no_operation()
```
After:
```text
function wait_until(place, v):
    while load(place.value) != v:
        cpu_relax()                      // PAUSE on x86, YIELD on ARM
// timed, two threads that take turns: with 48 busy threads on 24 cores 0.07 to 0.10 instead of
// 0.3 us for a round trip; with enough cores no difference
```

## aeron-084 — Read time from the cheapest clock source that meets the precision need

### Generic form
Before:
```text
function stamp(record):
    record.time_ms = precise_wall_clock_ms()     // reads and scales the hardware counter
    return record
```
After:
```text
function stamp(record):
    record.time_ms = coarse_wall_clock_ms()      // the value the kernel stored at its last tick
    return record
// 7x per read (about 3 ns instead of 20 ns)
// differs: the value lags by up to one tick (1-16 ms), so never use it to measure short intervals
```

## aeron-086 — Treat compiler flags as a performance and correctness policy

### Generic form
Before:
```text
function build_options():
    return ["-O3", "-ffast-math"]        // fast-math: "not a number" is assumed never to occur
function count_bad(values):
    n = 0
    for x in values:
        if x != x:                       // the compiler removes this test, so n stays 0
            n += 1
    return n
```
After:
```text
function build_options():
    return ["-O2", "-fno-omit-frame-pointer"]    // a profiler can follow the calls everywhere
function count_bad(values):
    n = 0
    for x in values:
        if x != x:                       // true only for "not a number"
            n += 1
    return n
// timed: frame pointers cost 6% in tiny recursive calls, 0 to 7% in ordinary loops
// tried with one compiler: with fast-math the count was 0 of 1; allow it for single files that need it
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

## aeron-089 — Map each ordering requirement to the cheapest instruction on each ISA

### Generic form
Before:
```text
atomic_store(my_slot.epoch, new_epoch)   // relaxed
full_fence()
// loads of shared pointers follow
```
After:
```text
if target is x86:
    atomic_exchange(my_slot.epoch, new_epoch)   // locked: store + full barrier
else:
    atomic_store(my_slot.epoch, new_epoch)
    full_fence()
// loads of shared pointers follow
```

## aeron-090 — Publish a record by writing its length word last with a release store

### Generic form
Before:
```text
function send(item):
    lock(mutex)
    queue.push(item)
    unlock(mutex)
function receive():
    lock(mutex)
    item = queue.pop_front()                 // null when empty
    unlock(mutex)
    return item
```
After:
```text
// one producer, one consumer; log is all zeros; w and r are private to one side each
function send(item):                         // len(item) > 0
    store_bytes(log, w + 8, item)            // plain stores
    store_atomic(log, w, len(item), release) // makes everything above visible
    w += 8 + round_up(len(item), 8)
function receive():
    n = load_atomic(log, r, acquire)
    if n == 0: return null                   // not there yet
    item = read_bytes(log, r + 8, n)
    r += 8 + round_up(n, 8)
    return item
// 31-36x for 240,000 items of 8 bytes between two threads (the mutex suffers from an eager consumer)
// before the space is used again it must be zeroed, and the producer must know the consumer is past it
```

## aeron-091 — Claim space with one fetch-and-add on a packed word; let the overflowing claimer handle rotation

### Generic form
Before:
```text
function append(log, data):                  // several producers
    lock(log.mutex)
    at = log.tail
    write_record(log, at, data)
    log.tail = at + round_up(len(data) + 8, 8)
    unlock(log.mutex)
```
After:
```text
// log.tail is atomic; the record's length word is 0 until the record is complete
function append(log, data):
    size = round_up(len(data) + 8, 8)
    at = log.tail.fetch_add(size, relaxed)   // the space is ours; it never has to be tried again
    if at + size <= log.capacity:
        write_record(log, at, data)          // the length word last, with release
        return true
    if at < log.capacity: write_padding(log, at, log.capacity - at)      // exactly one producer gets here
    return false                             // the caller goes on in the next log
// records of 64 bytes: 1.7-2.6x with 4 threads, 2.1x with 12, 1.4x with one
// a compare-and-swap loop: 1.6x with one thread, 1.5x with 4, 1.0-1.5x with 12
// the first version has no end check. A producer that dies between the add and the write stops the readers
```

## aeron-092 — Make readers wait-free: stop at the first unpublished record, never spin on a writer

### Generic form
Before:
```text
function read_all(ring, state):              // state.pos: the next position to read
    n = 0
    while state.pos < load_acquire(ring.claimed):
        i = state.pos % len(ring.slots)
        while load_acquire(ring.seq[i]) != state.pos:
            cpu_pause()                      // stuck for as long as the writer of this slot is
        handle(ring.slots[i])
        state.pos += 1
        n += 1
    return n
```
After:
```text
function read_ready(ring, state):            // ring.seq[i]: position of the record in slot i, at first -1
    n = 0
    while n < len(ring.slots):               // bounded by the capacity, not by the claimed tail
        i = state.pos % len(ring.slots)
        if load_acquire(ring.seq[i]) != state.pos:
            break                            // claimed but not written yet: come back later
        handle(ring.slots[i])
        state.pos += 1                       // writers may reuse the slot once pos is published
        n += 1
    return n                                 // 0: do other work, or idle
// no gain in speed while writers never stop halfway: the caller only stops waiting for them
// a writer that dies after its claim leaves a hole: a timeout has to fill it
```

## aeron-098 — Run work as duty-cycle agents that report honest work counts to a pluggable idle strategy

### Generic form
Before:
```text
function run(agent):
    while not agent.stopped:
        agent.do_work()
        sleep_us(1000)                       // also after a pass that found work
```
After:
```text
function run(agent):
    idle = 0                                 // passes in a row without work
    while not agent.stopped:
        n = agent.do_work()                  // returns how many items it handled
        if n > 0:
            idle = 0
            continue
        idle += 1
        if idle <= 100:
            cpu_pause()
        else if idle <= 110:
            yield_now()
        else:
            sleep_us(min(1 << min(idle - 111, 10), 1000))     // 1, 2, 4 ... 1000 us
// simulated, work arriving in bursts: mean delay 481 us -> 1.5 us, still asleep for 80% of the time
// the thresholds depend on the machine: make them settings
```

## aeron-099 — Order each cycle by priority and rotate the starting point for fairness

### Generic form
Before:
```text
function cycle(sources, room):               // room: items that the output can take now
    for s in sources:                        // the first sources always win
        while room > 0 and len(s) > 0:
            send(pop_front(s))
            room -= 1
```
After:
```text
start = 0
function cycle(sources, control, room):
    while len(control) > 0:                  // short and rare: before any bulk data
        run_command(pop_front(control))
    if len(sources) == 0:
        return
    start = (start + 1) % len(sources)       // another source goes first in each cycle
    for k in 0..len(sources):
        s = sources[(start + k) % len(sources)]
        while room > 0 and len(s) > 0:
            send(pop_front(s))
            room -= 1
// simulated, 4 sources that always have work: 100/0/0/0% of the output -> 25% each
// costs one modulo per cycle; no gain in throughput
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

## aeron-102 — Apply backpressure at the front door when internal queues fill

### Generic form
Before:
```text
function accept(commands, stage):
    while len(commands) > 0:
        c = pop_front(commands)              // accepted, so it has to go somewhere
        while len(stage.queue) == stage.capacity:
            cpu_pause()                      // the whole loop stands still, heartbeats too
        append(stage.queue, c)
```
After:
```text
function accept(commands, stage):            // only this thread adds to stage.queue
    n = 0
    while len(commands) > 0 and len(stage.queue) < stage.capacity:
        append(stage.queue, pop_front(commands))
        n += 1
    return n                                 // the rest stays unread and slows its producer down
// no gain in speed: the loop stays free for timers and replies while a stage is full
// producers need a timeout of their own, or they wait for ever
```

## aeron-103 — Make the threading model configurable: dedicated threads, shared threads or the caller's thread

### Generic form
Before:
```text
function start(config):
    start_thread(x => run_forever(receiver()))   // always three threads
    start_thread(x => run_forever(sender()))
    start_thread(x => run_forever(controller()))
```
After:
```text
function start(config):                  // each part: one function that does a little work and returns how much
    parts = [receiver(), sender(), controller()]
    if config.threads == "own":          // shortest delay, three cores
        for p in parts:
            start_thread(run_forever, p)
        return none
    all = {step: x => step_all(parts)}
    if config.threads == "shared":       // one core
        start_thread(run_forever, all)
        return none
    return all                           // no thread: the program calls all.step() in its own loop
function step_all(parts):
    n = 0
    for p in parts:
        n += p.step()                    // none of them may wait
    return n
// counted: 3, 1 or 0 threads with the same parts
// a slow part delays the others; messages between parts go through a queue in all modes, to keep one order
```

## aeron-109 — Keep storage metadata work off the critical path: roll after writing, grow geometrically, never dirty pages on reads

### Generic form
Before:
```text
function write_block(r, b):
    if r.at + len(b) > SEGMENT:
        close(r.file)
        r.file = new_segment()           // create and preallocate: this block waits for it
        r.at = 0
    write_file_at(r.file, r.at, b)
    r.at += len(b)
```
After:
```text
function write_block(r, b):              // r.spare starts as none; len(b) <= SEGMENT
    if r.at + len(b) > SEGMENT:
        if r.spare == none:
            r.spare = new_segment()      // the gap was too short: as before
        close(r.file)
        r.file = r.spare
        r.spare = none
        r.at = 0
    write_file_at(r.file, r.at, b)
    r.at += len(b)
function after_write(r):                 // once the sender has been told that b is stored
    if r.spare == none and SEGMENT - r.at < MARGIN:
        r.spare = new_segment()          // MARGIN: a few blocks
// simulated, 5 ms to make a segment: the slowest block 5.1 ms -> 0.1 ms, the same total work
// at the end one spare segment may be left over: delete it on close
```

## aeron-110 — Delete storage incrementally and optimistically

### Generic form
Before:
```text
function delete_all(paths):              // the loop stands still for the whole list
    for p in paths:
        if file_exists(p):
            rename_file(p, p + ".del")
            delete_file(p + ".del")
```
After:
```text
function delete_all(a, paths):           // a.doomed starts empty
    append_all(a.doomed, paths)
function each_cycle(a):                  // one file per turn of the loop
    if len(a.doomed) == 0:
        return false
    p = pop_front(a.doomed)
    if not delete_file(p) and file_exists(p):    // look closer only after a failure
        append(a.doomed, p)              // in use: try again later
    return true
// counted: 3 calls per file -> 1, and at most 2 in one turn instead of 3 for each file
// the space comes back later: show the length of the list, and take more per turn when disk is short
```

## aeron-113 — Make failover and elections fast: skip pointless waits, overlap teardown, react to transport events

### Generic form
Before:
```text
function on_timer(node, now):
    if now >= node.election_ends:        // always the full time
        count_votes(node)
function on_leader_lost(node, now):
    for c in node.connections:
        c.close_and_wait()
    node.election_ends = now + 1000
```
After:
```text
function on_vote(node, now):
    needed = floor(node.size / 2) + 1
    if length(node.votes) >= needed and all_reachable_have_voted(node):  // more time changes nothing
        become_leader(node)
function on_leader_lost(node, leader, now):      // called as soon as the connection reports it
    remove(node.reachable, leader)       // it will not vote
    for c in node.connections:
        if c.peer == leader:
            c.start_close()              // the others stay; wait for the end later, beside the election
    node.election_ends = now + 1000      // still the latest moment
// simulated for 3 nodes and 2 ms for a message: a leader after 4 instead of 1,000 ms
// the majority is always needed; keep random delays before a candidate stands
```

## aeron-114 — Use a memory-mapped shared log as the IPC channel

### Generic form
Before:
```text
function send(pipe, message):
    pipe.write(message)                  // a system call and a copy; the reader does the same
function receive(pipe):
    return pipe.read(16)
```
After:
```text
function send(ring, message):            // ring: words of one file that both processes have mapped
    at = (ring.sent % ring.slots) * 17   // 16 words and a length, 0 in an empty slot
    while load_acquire(ring.words, at) != 0:
        pause()                          // full; also look if the reader still lives
    ring.words[at + 1..at + 17] = message
    store_release(ring.words, at, 16)    // last: the message is complete
    ring.sent += 1
function receive(ring):
    at = (ring.taken % ring.slots) * 17
    while load_acquire(ring.words, at) == 0:
        pause()
    x = copy_of(ring.words[at + 1..at + 17])
    store_release(ring.words, at, 0)
    ring.taken += 1
    return x
// timed between two threads with a map each: 24 to 255x faster one way, 32 to 244x there and back
// both sides keep a core busy; ring.sent belongs to the writer, ring.taken to the reader
```

## aeron-117 — Skip the readiness-notification layer when there are only a few sockets

### Generic form
Before:
```text
function poll_once(poller, sockets):     // a thread that never sleeps
    for s in ready_now(poller, 0):       // one system call only to learn: nothing
        b = try_receive(s)
        if b != WOULD_BLOCK:
            handle(s, b)
```
After:
```text
function poll_once(poller, sockets):     // up to FEW sockets are not even registered
    if len(sockets) <= FEW:
        for s in sockets:
            b = try_receive(s)
            if b != WOULD_BLOCK:
                handle(s, b)
        return
    for s in ready_now(poller, 0):
        b = try_receive(s)
        if b != WOULD_BLOCK:
            handle(s, b)
// idle pass with 1 socket: 2.7-3x; with 4: 0.8x; with 16: 0.4x, so FEW is 1-3 here
// only for a thread that polls anyway: one that wants to sleep needs the poller
```

## aeron-118 — Connect UDP sockets that have a single fixed peer

### Generic form
Before:
```text
function open_sender(peer):
    return {s: udp_socket(), peer: peer}
function send_packet(c, data):
    return send_to(c.s, data, c.peer)    // checks the address and finds the route each time
```
After:
```text
function open_sender(peer):              // only for one peer that does not change
    c = {s: udp_socket()}
    connect(c.s, peer)                   // no packet goes out: it only fixes the address
    return c
function send_packet(c, data):
    return send(c.s, data)               // may also report that the peer refused earlier ones
// 1.07-1.10x per packet on loopback, Windows
// packets from any other address are dropped from now on
```

## aeron-119 — Pre-fault memory-mapped buffers at setup, at the real page size

### Generic form
Before:
```text
function make_buffer(n):
    return map_memory(n)                 // the first touch of each page enters the kernel
```
After:
```text
function make_buffer(n):                 // before the threads that are in a hurry start
    m = map_memory(n)
    for i in 0..n step PAGE_SIZE:        // the page size that this mapping really has
        volatile_write(m, i, 0)          // the compiler must not drop it
    return m
// first touch 225 ns per page, later 47 ns: that cost moves to the start
// all of the memory is taken at once; not for buffers that mostly stay empty
```

## aeron-120 — Create and size large files with one metadata call, not by writing zeros

### Generic form
Before:
```text
function make_file(path, n):
    f = create_file(path)
    left = n
    while left > 0:
        write_file(f, view(ZEROS, 0, min(left, len(ZEROS))))
        left -= min(left, len(ZEROS))
    return f
```
After:
```text
function make_file(path, n):
    f = create_file(path)
    set_file_size(f, n)                  // reads as zeros; the blocks come with the first write
    return f
// 32 MB: 110-190x against blocks of 4 KB, 36x against 1 MB
// the disk can still be full at the first write: reserve the blocks if that must not happen
```

## aeron-121 — Choose sparse or fully allocated files per use, and size buffers to their traffic

### Generic form
Before:
```text
function create_segment(path, size):
    f = create_file(path)
    write_zeros(f, size)                 // every stream, also one that sends little
    return f
```
After:
```text
function create_segment(path, size, stream):
    f = create_file(path)
    if stream.sparse:
        mark_sparse(f)                   // blocks are assigned when they are first written
        set_size(f, size)
    else:
        set_size(f, size)
        allocate_blocks(f, size)         // so that a full disk shows now and not during a write
    return f
// timed on Windows, 256 MB: 0.3 ms to create instead of 60 with zeros, and 0.1-0.2 ms for the first
// distant write to the sparse file
// on Windows a file that is only set to its size writes zeros up to the first distant write: 50-65
// ms
```

## aeron-122 — Map one contiguous, page-aligned file instead of many small mappings

### Generic form
Before:
```text
function open_buffers(files, name, sizes):
    out = []
    for i in 0..length(sizes):
        append(out, files.map(name + "." + i, 0, sizes[i]))
    return out
```
After:
```text
function open_buffers(files, name, sizes):
    at = 0
    starts = []
    for s in sizes:
        append(starts, at)
        at += ceil(s / PAGE) * PAGE      // no page is shared by two buffers
    all = files.map(name, 0, at)
    out = []
    for i in 0..length(sizes):
        append(out, view(all, starts[i], sizes[i]))
    return out
PAGE = 4096
// timed for 24 buffers of 64 KB, from open to close: 2.6 to 6.6x faster; reading them afterwards 0.84 to 1.3x
// one buffer can no longer grow by itself
```

## aeron-123 — Share one reference-counted mapping per file across all users in a process

### Generic form
Before:
```text
fn open(path)
    if path not in cache
        cache[path] = map_file(path)    // strong reference: never released
    return cache[path]
```
After:
```text
fn open(path)
    if path in cache
        mapping = upgrade(cache[path])  // NONE if all users are gone
        if mapping != NONE
            return mapping
    mapping = map_file(path)
    cache[path] = weak(mapping)         // does not keep it alive
    return mapping
```

## aeron-124 — Read large bounded chunks into a reusable buffer for sequential scans

### Generic form
Before:
```text
function scan(f, size):                  // records: a 4-byte length, then the bytes
    at = 0
    while at < size:
        n = read_u32(read_file_at(f, at, 4), 0)
        handle(read_file_at(f, at + 4, n))   // two system calls per record
        at += 4 + n
```
After:
```text
function scan(f, size):
    cap = CHUNK                          // e.g. 1 MB
    buf = []                             // reused: bytes that are read and not handled yet
    at = 0
    while at < size or len(buf) > 0:
        b = read_file_at(f, at, min(cap - len(buf), size - at))
        at += len(b)
        append_bytes(buf, b)
        p = 0
        while p + 4 <= len(buf) and p + 4 + read_u32(buf, p) <= len(buf):
            n = read_u32(buf, p)
            handle(view(buf, p + 4, p + 4 + n))
            p += 4 + n
        if p == 0:
            if len(b) == 0:
                fail("the file ends inside a record")
            if len(buf) == cap:
                cap = cap * 2            // a record that is larger than the buffer
        drop_front(buf, p)               // the rest of a record moves to the front
// from the file cache: 93x for records of 1 KB, 1,500x for 28 bytes
// not for a few records at random places
```

## aeron-129 — Do not dirty mapped pages you only need to read

### Generic form
Before:
```text
function describe(file, at, request, out):       // a tool that only looks; file: mapped for reading and writing
    file[at] = request                   // the first field of the record is free for this
    out.send(file[at..at + SIZE])
```
After:
```text
function open_to_look(system, path):
    return system.map(path, "read only")         // a write by mistake now stops the program at once
function describe(file, at, request, out):
    record = copy_of(file[at..at + SIZE])
    record[0] = request                  // changes the copy; the page stays clean
    out.send(record)
// measured on Windows for 8,192 records in pages of their own: the pass 23 to 56 times as fast, 11 to 15 times with the time to write the pages back
// whoever has to change the file, for example to raise a counter in it, needs a mapping of its own for that
```

## aeron-131 — Size kernel socket buffers against the window and MTU, and verify what the OS granted

### Generic form
Before:
```text
function open_socket(size):
    s = new_socket()
    set_receive_buffer(s, size)          // the system may silently give less
    return s
```
After:
```text
function open_socket(size, window, mtu):
    s = new_socket()
    set_receive_buffer(s, size)
    got = get_receive_buffer(s)          // some systems report twice the usable size
    if got < window:
        fail("receive buffer is smaller than the window: raise the system limit")
    if window < mtu:
        fail("window is smaller than one packet")
    return s
// simulated, a limit of 208 KB and a window of 1 MB: 80% of a full window could be lost, now it
// stops at the start
```

### curl 5ed274d0b7 2009-10-01 · `lib/connect.c` · `Curl_sndbufset`
Signal: a socket setup that unconditionally sets the send buffer size to a fixed value, shrinking it when the operating system or administrator had already configured a larger one
Source: https://github.com/curl/curl/commit/5ed274d0b7 (curl)
Before:
```c
void Curl_sndbufset(curl_socket_t sockfd)
{
  int val = CURL_MAX_WRITE_SIZE + 32;
  setsockopt(sockfd, SOL_SOCKET, SO_SNDBUF, (const char *)&val, sizeof(val));
}
```
After:
```c
void Curl_sndbufset(curl_socket_t sockfd)
{
  int val = CURL_MAX_WRITE_SIZE + 32;
  int curval = 0;
  int curlen = sizeof(curval);

  if (getsockopt(sockfd, SOL_SOCKET, SO_SNDBUF, (char *)&curval, &curlen) == 0)
    if (curval > val)
      return;

  setsockopt(sockfd, SOL_SOCKET, SO_SNDBUF, (const char *)&val, sizeof(val));
}
```

### curl 1ba1dba76a 2018-07-19 · `lib/transfer.c` · `readwrite_upload`
Signal: an upload loop that writes to a socket with whatever static send buffer size it was created with, never adjusting it to the backlog the OS reports as ideal for the current path
Source: https://github.com/curl/curl/commit/1ba1dba76a (curl)
Before:
```c
result = Curl_write(conn, conn->writesockfd,
                    k->upload_fromhere, /* buffer pointer */
                    k->upload_present,  /* buffer size */
                    &bytes_written);    /* actually sent */
if(result)
  return result;
/* ... */
```
After:
```c
#if defined(WIN32) && defined(SIO_IDEAL_SEND_BACKLOG_QUERY)
static void win_update_buffer_size(curl_socket_t sockfd)
{
  int result;
  ULONG ideal;
  DWORD ideallen;
  result = WSAIoctl(sockfd, SIO_IDEAL_SEND_BACKLOG_QUERY, 0, 0,
                    &ideal, sizeof(ideal), &ideallen, 0, 0);
  if(result == 0) {
    setsockopt(sockfd, SOL_SOCKET, SO_SNDBUF,
               (const char *)&ideal, sizeof(ideal));
  }
}
#else
#define win_update_buffer_size(x)
#endif

result = Curl_write(conn, conn->writesockfd,
                    k->upload_fromhere, k->upload_present, &bytes_written);
if(result)
  return result;

win_update_buffer_size(conn->writesockfd);
/* ... */
```

## aeron-132 — Grow memory-mapped index files geometrically

### Generic form
Before:
```text
function add_entry(m, x):
    if m.used == m.size:
        m.size += STEP
        set_file_size(m.f, m.size)
        m.base = map_again(m)
    m.base[m.used] = x
    m.used += 1
```
After:
```text
function add_entry(m, x):                // m.size starts above 1
    if m.used == m.size:
        m.size += min(floor(m.size / 2), MAX_STEP)
        set_file_size(m.f, m.size)
        m.base = map_again(m)            // all pointers into the old mapping are dead now
    m.base[m.used] = x
    m.used += 1
// counted for 20,000 entries: 312 remaps -> 15
// up to a third of the file is unused; MAX_STEP bounds that for large files
```

## aeron-135 — Back-pressure producers with a shared position limit, bounded by buffer geometry

### Generic form
Before:
```text
function offer(p, rec):                  // p.end: end of the last record in the ring
    lock(p.mutex)
    low = INFINITY
    for r in p.readers:
        low = min(low, r.position)       // written by other threads all the time
    ok = p.end + len(rec) <= low + SIZE
    if ok:
        copy_into(p.ring, p.end % SIZE, rec)
        p.end += len(rec)
    unlock(p.mutex)
    return ok
```
After:
```text
function offer(p, rec):                  // one writer; p.limit starts at WINDOW
    if p.end + len(rec) > load(p.limit): // one value that changes rarely
        return false                     // does not wait: the caller decides what to do
    copy_into(p.ring, p.end % SIZE, rec)
    store(p.end_shown, p.end + len(rec)) // the readers go up to here
    p.end += len(rec)
    return true
function each_cycle(p):                  // on a housekeeping thread, or now and then by the writer
    low = INFINITY
    for r in p.readers:
        low = min(low, load(r.position))
    limit = low + WINDOW                 // WINDOW: at most SIZE
    if limit > load(p.limit):
        store(p.limit, limit)
// 4 readers, records of 64 bytes: 2.9-5.6x sooner
// a caller that only tries again at once takes the core that a reader may need
```

## aeron-136 — Do not let the slowest receiver throttle a fan-out group

### Generic form
Before:
```text
function window_end(g):                  // how far the sender may go
    end = INFINITY
    for r in g.receivers:
        end = min(end, r.position + r.window)
    return end                           // one receiver that hangs stops all the others
```
After:
```text
function window_end(g, now):             // r.behind starts at INFINITY
    end = INFINITY
    top = -INFINITY
    for r in g.receivers:
        top = max(top, r.position + r.window)
    for r in g.receivers:
        limit = r.position + r.window
        if top - limit < TOO_FAR:        // less than one window, or nobody ever is that far
            r.behind = INFINITY          // keeps up, or has caught up again
        else if r.behind == INFINITY:
            r.behind = now
        if r.behind == INFINITY or now - r.behind < PATIENCE:
            end = min(end, limit)        // only these may slow the sender down
    return end
// simulated, 5 receivers, one of them stops: the others go on after PATIENCE, not when it is back
// the one left behind loses data and has to ask for it, or start over
```

## aeron-137 — Delay NAKs only when many receivers might send them

### Generic form
Before:
```text
function on_gap(r, from, to, now):
    send_nak(r, from, to)                // 1,000 receivers miss the same packet: 1,000 of these
```
After:
```text
function on_gap(r, from, to, now):       // r.nak starts as none
    delay = 0                            // a single receiver has nobody to wait for
    if r.group > 1:                      // r.group: about how many receive this
        x = random_real()
        delay = r.rtt * log2(1 + x * (r.group - 1))      // few go early, most go late
    r.nak = {from: from, to: to, at: now + delay}
function on_nak_of_other(r, from, to, now):
    if r.nak != none and from <= r.nak.from and to >= r.nak.to:
        r.nak.at = now + r.rtt * 4       // somebody has asked: wait for the answer
function on_filled(r):
    r.nak = none
function on_timer(r, now):
    if r.nak != none and now >= r.nak.at:
        send_nak(r, r.nak.from, r.nak.to)
        r.nak.at = now + r.rtt * 4       // that may get lost as well
// simulated, 1,000 receivers that miss the same packet: 1 request instead of 1,000
// it costs time: the packet comes after 1.6 instead of 1 round trip on average
```

## aeron-138 — Bound and deduplicate retransmissions

### Generic form
Before:
```text
function on_resend_request(s, at, n, now):
    send_range(s, at, n)                 // a huge gap, or five receivers with the same gap
```
After:
```text
function on_resend_request(s, at, n, now):   // s.active: a few {at, end, until}
    if at < s.sent - MAX_AGE or at >= s.sent:
        return                           // too old to be worth it, or never sent
    n = min(n, 2 * s.window, s.sent - at)    // the rest is asked for again
    free = none
    for a in s.active:
        if now >= a.until:
            free = a
        else if at < a.end and a.at < at + n:
            return                       // these bytes are on their way already
    if free == none:
        return
    free.at = at
    free.end = at + n
    free.until = now + LINGER            // longer than a round trip
    send_range(s, at, n)
// simulated, 5 receivers with the same gap: 5x fewer bytes sent, but the gap took 16 ms to close, not 6
// LINGER below the round trip sends twice; far above it a lost answer waits too long
```

## aeron-140 — Size datagrams to the real path MTU

### Generic form
Before:
```text
FRAME = 4096                             // the size of a page
function packets(size):
    return ceil(size / (FRAME - 32))     // 32 bytes of header in each
```
After:
```text
ROUTES = {internet: 1408, jumbo: 8960, same_host: 65504}         // what passes without being cut, tunnels included
function packets(size, route):
    return ceil(size / (ROUTES[route] - 32))
// computed at 1 % loss: a frame of 4,096 bytes is cut into 3 packets and lost if one of them is: 3.0 instead of 1.0 %
// smaller frames cost more headers and calls: larger ones wherever the whole way allows them
```

## aeron-141 — Make connection setup event-driven, not timer-driven

### Generic form
Before:
```text
function on_timer(c, now):               // every 100 ms
    if c.address != none and not c.connected:
        c.send("hello")
```
After:
```text
function on_address(c, address, now):    // the moment from which it is possible
    c.address = address
    c.send("hello")
    c.last_hello = now
function on_timer(c, now):               // still needed: the message can be lost
    if c.address != none and not c.connected and now - c.last_hello >= 100:
        c.send("hello")
        c.last_hello = now
// simulated for addresses that arrive at any time: the first message leaves after 0 instead of 50 ms on average
```

## aeron-142 — React to socket pushback instead of retrying into it

### Generic form
Before:
```text
function send_to_all(s, packet):
    for p in s.peers:                    // peer 0 always goes first
        while try_send(p, packet) == WOULD_BLOCK:
            cpu_pause()                  // the queue of the socket is full: no use to insist
```
After:
```text
function send_to_all(s, packet):         // s.first and s.done start at 0
    while s.done < len(s.peers):
        i = (s.first + s.done) % len(s.peers)
        if try_send(s.peers[i], packet) == WOULD_BLOCK:
            read_control_messages(s)     // window updates may be waiting there
            return false                 // call again with the same packet: goes on at peer i
        s.done += 1
    s.done = 0
    s.first = (s.first + 1) % max(len(s.peers), 1)
    return true
// no gain in speed: peer 0 no longer has an advantage, and a full queue does not burn a core
```

## aeron-143 — Encode liveness and gap-filling as the smallest possible frame

### Generic form
Before:
```text
function send_idle(s):
    send(s, frame(HEARTBEAT, zeros(MTU - HEADER)))
function pad(s, n):
    send(s, frame(PADDING, zeros(n)))    // the end of the buffer, unused
```
After:
```text
function send_idle(s):
    send(s, header(DATA, s.position, 0))           // length 0: "I am alive, and this far"
function pad(s, n):
    send(s, header(PADDING, s.position, n))        // only says how much is left out
    s.position += n
function on_frame(r, h):
    r.last_seen = now()
    if h.kind == PADDING:
        r.position += h.length           // no bytes follow
    else if h.length > 0:
        r.position += take_payload(r, h.length)
// counted with a header of 24 bytes and packets of 1,408: a sign of life takes 24 bytes, whatever
// the amount left out
```

## aeron-144 — Start congestion windows like TCP and signal window changes immediately

### Generic form
Before:
```text
function on_start(c):
    c.window = 1                         // packets on the way
function on_ack(c, n):                   // for every packet that has arrived
    c.window += n
```
After:
```text
function on_start(c):
    c.window = 10                        // what TCP does
function on_ack(c, n):
    before = c.window
    c.window += n
    if c.window != before:
        c.send_window()                  // now, not at the next timer
// computed for 100 packets without loss: 4 instead of 7 round trips
// a larger start pushes other connections aside when the line is narrow
```

## aeron-147 — Diagnostics must never back-pressure or disrupt the data path

### Generic form
Before:
```text
function trace(t, e):
    b = encode(e)                        // done even when there is no room
    while not has_room(t.ring, len(b)):
        wait()                           // the data path waits for the reader of the log
    put(t.ring, b)
```
After:
```text
function trace(t, e):
    n = encoded_size(e)
    at = claim(t.ring, n)                // none if there is no room
    if at == none:
        fetch_add(t.dropped, 1)          // and the reader shows the number
        return
    encode_into(t.ring, at, e)
    publish(t.ring, at)
// simulated, bursts of 100 events, a reader for 40 of them: 0 waits instead of 60, 60% dropped and
// counted
```

## aeron-148 — Record each distinct error once with a count

### Generic form
Before:
```text
function on_error(l, e):
    append(l.lines, to_text(now()) + e.type + e.message + e.trace)       // a million times the same
```
After:
```text
function on_error(l, e, now):            // l.by_key: empty at first
    k = e.type + e.place                 // no numbers, names or ids: those differ each time
    x = get(l.by_key, k)
    if x == none:
        if len(l.by_key) == MAX_KINDS:
            l.others += 1                // a key that was badly chosen must not fill the memory
            return
        x = {count: 0, first: now, last: now, text: e.message + e.trace}
        put(l.by_key, k, x)
    x.count += 1
    x.last = now
// counted, a storm of 100,000 errors of 12 kinds: 12 texts are built instead of 100,000
// only the first message is kept: write the ids of a few later ones somewhere as well
```

## aeron-149 — Expose telemetry as shared-memory counters aggregated in place

### Generic form
Before:
```text
function on_event(shared, bytes):
    add_atomic(shared, 0, 1)             // slots in memory that other programs read
    add_atomic(shared, 1, bytes)
function end_of_turn(shared):
    return
```
After:
```text
EVENTS = 0                               // plain numbers of this thread
BYTES = 0
function on_event(shared, bytes):
    EVENTS += 1
    BYTES += bytes
function end_of_turn(shared):            // the turn may end without any event
    if EVENTS > 0:
        add_atomic(shared, 0, EVENTS)
        add_atomic(shared, 1, BYTES)
        EVENTS, BYTES = 0, 0
// timed: 4 to 5.2x faster with 8 threads that share the slots, nothing with 1 (0.97 to 1.0x)
// readers see the numbers of the last whole turn
```

## aeron-150 — Track loop cycle time and stalls on every agent

### Generic form
Before:
```text
function run_agent(a):
    while a.running:
        do_work(a)                       // a stall shows up later, somewhere else
```
After:
```text
function run_agent(a):                   // a.max and a.slow: counters that other programs can read
    last = now()
    while a.running:
        do_work(a)
        t = now()                        // one reading for each round
        d = t - last
        last = t                         // from round to round: also sees what lies between them
        if d > a.max:
            store(a.max, d)
        if d > LIMIT:                    // LIMIT: above the usual idle time
            store(a.slow, a.slow + 1)    // only this thread writes it
// counted, 1,000 rounds with 3 stalls: found all 3 and the longest one, 1,000 clock readings
```

## aeron-151 — Let operators exclude the noisiest events from broad logging categories

### Generic form
Before:
```text
function make_mask(kinds, wanted):       // wanted: names of whole groups
    mask = []
    for k in kinds:
        append(mask, has(wanted, k.group))
    return mask
```
After:
```text
function make_mask(kinds, wanted, except):    // except: single events that are too many
    mask = []
    for k in kinds:                      // once, when the settings change
        append(mask, has(wanted, k.group) and not has(except, k.name))
    return mask
function on_event(log, mask, kind, make):
    if mask[kind]:                       // all that an unwanted event costs
        append(log, make())
// timed: all groups on, the two noisiest events (90%) left out: 17 to 20x faster than making and matching
// each text, 1.2 to 1.5x faster than matching the name first
```

## aeron-152 — Build the log writer as a garbage-free, batched pipeline

### Generic form
Before:
```text
function drain(log, events):
    for e in events:
        line = "[" + text(e.time) + "] " + e.name + " " + text(e.value) + "\n"
        write(log, line)                 // a call into the system for each line
```
After:
```text
function drain(log, events):             // log.buffer is kept; piece: adds text to it, makes no object
    log.used = 0
    for e in events:
        piece(log, "[")
        piece_number(log, e.time)
        piece(log, "] ")
        piece(log, e.name)
        piece(log, " ")
        piece_number(log, e.value)
        piece(log, "\n")
        if log.used >= 65536:            // the buffer has room for one line more than this
            write(log, take(log))
    if log.used > 0:                     // a round without events writes nothing
        write(log, take(log))
// timed, 100 lines at a time: 11 to 13x faster with short lines, 6 to 9.3x with long ones or escapes
// what is still in the buffer is lost in a crash: write it out on the way down
```
