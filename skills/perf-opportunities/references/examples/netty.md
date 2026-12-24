# Before/after examples for netty cards (86 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## netty-NNN /{p=1;print;next} /^## /{p=0} p' netty.md

## netty-001 — Use linear-time search algorithms for delimiters and substrings

### Generic form
Before:
```text
function f(text, p):                 // first position of p; length(p) >= 1
    for i in range(0, length(text) - length(p) + 1):
        j = 0
        while j < length(p) and text[i+j] == p[j]: j += 1
        if j == length(p): return i        // long partial matches are compared again
    return none
```
After:
```text
function failure(p):                   // once per pattern (Knuth-Morris-Pratt)
    fail = array(length(p));  k = 0
    for i in 1..length(p):
        while k > 0 and p[i] != p[k]: k = fail[k-1]
        if p[i] == p[k]: k += 1
        fail[i] = k
    return fail
function feed(s, chunk, p, fail):      // s.k = 0 at the start, kept between reads
    for i in 0..length(chunk):
        while s.k > 0 and chunk[i] != p[s.k]: s.k = fail[s.k-1]
        if chunk[i] == p[s.k]: s.k += 1
        if s.k == length(p): s.k = 0;  return i     // index in chunk of the match's last byte
    return none
// 7-10x on runs of one byte, 17-30x over rescanning a growing buffer; on plain text 0.67x
```

## netty-003 — Design multimaps for their real access pattern (insert, look up a few, iterate once)

### Generic form
Before:
```text
function build(fields):
    m = sorted_map(compare_ignoring_case)    // several text compares per insert and lookup
    for [name, value] in fields: m.add(name, value)
    return m
```
After:
```text
function build(fields):
    h = {heads: array(16, -1), items: []}    // fixed size, items in the order of arrival
    for [name, value] in fields: add(h, name, value)
    return h
function add(h, name, value):
    x = hash_ignoring_case(name)
    h.items.append({hash: x, next: h.heads[x & 15], name: name, value: value})
    h.heads[x & 15] = len(h.items) - 1
function get_last(h, name):                  // -1: not there; go on at .next for older ones
    x = hash_ignoring_case(name)
    i = h.heads[x & 15]
    while i >= 0:
        if h.items[i].hash == x and equal_ignoring_case(h.items[i].name, name): return i
        i = h.items[i].next
    return -1
// build, 4 lookups, one pass: 3.1-3.3x for 6 fields, 3.7-3.8x for 40
// limit the number of fields or seed the hash: hostile input can put all of them in one bucket
```

## netty-004 — Match the queue to the producer/consumer topology, and avoid O(n) queue queries

### Generic form
Before:
```text
function pending(queue):                     // called on every pass of the event loop
    n = 0
    node = queue.head
    while node != none:
        n += 1                               // one cache miss per waiting task
        node = node.next
    return n
function should_run(queue):
    return pending(queue) > 0
```
After:
```text
function should_run(queue):
    return queue.head != none                // the question was only: is there any?
function push(queue, node):
    node.next = queue.head
    queue.head = node
    queue.count += 1                         // atomic when several threads push
function pending(queue):
    return queue.count                       // for the callers that need the number
// 15x for 10 waiting tasks, 12 us -> 0.2 ns for 10,000 in random memory
// under concurrent pushes the count is a snapshot, as the walk was
```

## netty-008 — Sorted arrays with binary search, plus a locality cursor where access is sequential

### Generic form
Before:
```text
function f(start, x):                // segment that holds offset x; start[0] = 0 <= x
    return upper_bound(start, x) - 1       // binary search on every access
```
After:
```text
function f(start, c, x):               // c.at: segment of the previous access, 0 at first
    i = c.at;  n = length(start)
    if start[i] <= x:
        if i + 1 == n or x < start[i+1]: return i          // same segment
        if i + 2 == n or x < start[i+2]: c.at = i + 1;  return i + 1       // next one
    c.at = upper_bound(start, x) - 1       // anywhere else
    return c.at
// sequential access: 4-5x at 64 segments, 11-13x at 100k
// random access: the failed checks made it slower (0.56-0.65x)
// give every reader its own cursor
```

## netty-010 — Allocate identifiers from a free structure, not by probing

### Generic form
Before:
```text
function take(s):                    // caller makes sure that an id is free
    while true:
        id = random_below(s.n)             // more and more misses as the space fills
        if id not in s.live: break
    s.live.add(id)
    return id
function give(s, id):
    s.live.remove(id)
```
After:
```text
function take(s):                      // s.pool: all free ids, in any order
    last = length(s.pool) - 1
    k = random_below(last + 1)             // only if ids must be hard to guess
    s.pool[k], s.pool[last] = s.pool[last], s.pool[k]
    return s.pool.pop()
function give(s, id):
    s.pool.append(id)
// one array move per id, whatever the load; the pool takes one entry per free id
// 4.5x with 1000 of 65536 ids in use, 20x at 60000, 1600x+ at 65500
// giving an id back twice corrupts the pool
```

## netty-011 — Detect cycles with O(1) memory instead of a visited set

### Generic form
Before:
```text
seen = empty set
x = start
while x exists:
    if x in seen: return CYCLE
    seen.add(x)                            # hash + allocation per step
    x = next(x)
return NO_CYCLE
```
After:
```text
slow = fast = start
loop:
    repeat 2 times:
        fast = next(fast)
        if fast is none: return NO_CYCLE
        if fast == slow: return CYCLE
    slow = next(slow)
```

## netty-012 — Run inline when already on the owning thread; enqueue (fused) only when crossing threads

### Generic form
Before:
```text
complete(v):
    executor.add(function: callback(v))
```
After:
```text
complete(v):
    if callback.allowsInline and currentExecutor() == executor:
        callback(v)
    else:
        executor.add(function: callback(v))
```

## netty-014 — Submit effect-free tasks without waking the loop

### Generic form
Before:
```text
function write_later(c, data):           // from another thread
    append(c.loop.tasks, {f: buffer_data, c: c, data: data})
    wake_up(c.loop)                      // a system call for each piece
function flush_later(c):
    append(c.loop.tasks, {f: flush_out, c: c})
    wake_up(c.loop)
```
After:
```text
function write_later(c, data):
    append(c.loop.tasks, {f: buffer_data, c: c, data: data})
                                         // has no visible effect before the flush: no wake-up
function flush_later(c):
    append(c.loop.tasks, {f: flush_out, c: c})
    if not swap(c.loop.woken, true):     // the loop resets it before it takes the tasks
        wake_up(c.loop)
// simulated, 1,500 random schedules, 4 flushes with 5 pieces each: 3.0 instead of 24 wake-ups, all
// sent in order
// each lazy task needs an eager one behind it, or it lies there until something else happens
```

## netty-015 — Hashed timing wheels for huge numbers of mostly-cancelled timeouts

### Generic form
Before:
```text
timers = ordered tree;  reset(t): remove t, insert t       // O(log n)
```
After:
```text
bucket = array[W] of linked lists, W a power of two
reset(t, deadline):
    unlink t if linked               // O(1)
    t.deadline = deadline
    link t into bucket[deadline & (W-1)]
tick(now):                           // run for every tick, skipping none
    for t in bucket[now & (W-1)]:
        if t.deadline <= now: unlink t; fire(t)   // others are in a later round
```

## netty-016 — Indexed heaps and eager removal for cancellable scheduled tasks

### Generic form
Before:
```text
cancel(t): search the heap array for t, then remove it     // O(n)
```
After:
```text
every move inside the heap also stores t.pos = its new index
cancel(t):
    i = t.pos;  last = heap.pop_back();  t.pos = none
    if last != t:
        heap[i] = last;  last.pos = i
        sift_up(i);  sift_down(last.pos)
```

## netty-018 — Order work inside an iteration so it frees resources first

### Generic form
Before:
```text
function turn(c):
    read_input(c)                        // makes more answers, although old ones wait
    run_tasks(c)
    write_output(c)
```
After:
```text
function turn(c):
    write_output(c)                      // gives memory back first
    if c.out_bytes < HIGH_MARK:
        read_input(c)
    run_tasks(c, BUDGET)                 // at most so many, or input would wait behind them
    write_output(c)                      // what fits at once does not wait for the next turn
// simulated, the peer reads slowly for a third of the time: at most 94 instead of 18470 KB wait to
// be written, for 2789 instead of 3000 reads
```

## netty-019 — Spin (busy-poll) before blocking, as an opt-in latency mode

### Generic form
Before:
```text
function wait(loop):
    if length(loop.tasks) > 0:
        return loop.poll(0)
    return loop.poll(FOREVER)            // sleeps; the next event has to wake the thread
```
After:
```text
function wait(loop):                     // loop.look: microseconds; 0 unless the user asks for it
    if length(loop.tasks) > 0:
        return loop.poll(0)
    end = now() + loop.look
    while now() < end:
        events = loop.poll(0)
        if length(events) > 0 or length(loop.tasks) > 0:
            return events
        pause()                          // the hint for the processor
    return loop.poll(FOREVER)
// measured between two threads, looking for 20 us at most: an event every 3 us is seen after 0.1 to 0.2 instead of 0.9 to 2.3 us
// no gain if events are further apart than the looking time; at one every 30 us it cost 77 to 78 % of a core instead of 11 to 12 %
// a core is busy while it looks: not on shared machines
```

## netty-020 — Read the clock once per batch, not once per item

### Generic form
Before:
```text
for item in batch:
    now = read_clock()
    handle(item, now)
```
After:
```text
now = read_clock()
for item in batch:
    handle(item, now)
// read again after a slow step or every few dozen items
```

## netty-021 — Schedule a per-key serial runner only on the empty-to-non-empty transition

### Generic form
Before:
```text
add(task):
    queue.push(task)
    pool.submit(tryDrain)             # most find the lock taken
```
After:
```text
add(task):
    queue.push(task)
    if fetchAdd(pending, 1) == 0: pool.submit(drain)
drain():
    loop:
        run(queue.pop())
        if fetchSub(pending, 1) == 1: return
```

## netty-023 — Detect a spinning poller and rebuild it

### Generic form
Before:
```text
function run(lp):
    while not lp.stopped:
        events = select(lp.poller, 1000)     // a broken poller returns at once: 100% CPU
        handle_all(events)
```
After:
```text
function run(lp):
    early = 0
    while not lp.stopped:
        start = clock_ms()
        events = select(lp.poller, 1000)
        if len(events) > 0 or clock_ms() - start >= 1000 or lp.woken:
            early = 0                        // work, a real timeout, or a wanted wakeup
        else:
            early += 1
            if early == 512:
                old = lp.poller
                lp.poller = new_poller()
                move_registrations(old, lp.poller)
                close(old)
                early = 0
        lp.woken = false
        handle_all(events)
// no gain on a healthy system; a broken poller is replaced after 512 idle loops
// a wrong count of wanted wakeups would rebuild a healthy poller again and again
```

## netty-027 — Do not produce completion results nobody will read

### Generic form
Before:
```text
function write(queue, data):
    p = {done: false, listeners: []}         // allocated for every write
    append(queue, {data: data, promise: p})
    return p
function flush(queue, out):
    for e in queue:
        append(out, e.data)
        e.promise.done = true
        for l in e.promise.listeners:
            l()
    truncate(queue, 0)
```
After:
```text
function write(queue, data, promise):        // the caller passes none for fire-and-forget
    append(queue, {data: data, promise: promise})
function flush(queue, out):
    for e in queue:
        append(out, e.data)
        if e.promise != none:
            e.promise.done = true
            for l in e.promise.listeners:
                l()
    truncate(queue, 0)
// 28-30x per queued write against a shared, reference-counted completion object
// differs: nobody learns of a failed write, so report errors in one place such as the connection
```

## netty-030 — Track which items have pending work instead of scanning all of them

### Generic form
Before:
```text
for i in 0..n:                     // every slot, every pass
    if dirty[i]: dirty[i] = false; process(i)
```
After:
```text
mark(i): bits[i/64] |= 1 << (i mod 64)
for w in 0..n/64:
    x = bits[w]; bits[w] = 0
    while x != 0:
        process(w*64 + lowest_set_bit(x))    // slot order preserved
        x = x & (x-1)
```

## netty-033 — Keep startup paths cheap: no expensive probes, regexes or reflection, and overlap slow initialisation

### Generic form
Before:
```text
function start(s):
    s.fast = s.try_it_out()              // opens sockets or writes files
    s.seed = s.collect_randomness()      // may take long on a fresh machine
    s.load()
```
After:
```text
function start(s):
    task = s.in_background(s.collect_randomness)         // needed late, so begin it first
    if s.version >= 5:                   // known since this version: no trial
        s.fast = true
    else:
        s.fast = s.try_it_out()
    s.load()
    s.seed = task.result()               // waits only for what is left
// simulated with 40 ms for the trial, 100 for the randomness and 80 for loading: ready after 100 instead of 220 ms
```

## netty-034 — Pay synchronisation once per batch: drain, swap or reserve in chunks

### Generic form
Before:
```text
function run_all(q):
    loop:
        q.lock.acquire()
        t = null
        if len(q.items) > 0: t = pop_first(q.items)
        q.lock.release()
        if t == null: return
        run(t)
```
After:
```text
function run_all(q):                      // q.spare: an empty list kept for swapping
    loop:
        q.lock.acquire()
        batch = q.items; q.items = q.spare; q.spare = batch
        q.lock.release()
        if len(batch) == 0: return
        for t in batch: run(t)            // no lock while running; producers fill the other list
        clear(batch)
// 1,000 queued items, uncontended lock: 6.8-9.7x
// one consumer only; items already in the batch can no longer be cancelled through the queue
```

## netty-036 — Inline storage for the common cardinality, overflow for the rest

### Generic form
Before:
```text
struct Map { tags*, slots*, size, capacity }
find(k):
    h = hash(k)
    return probe(tags, slots, h, k)
```
After:
```text
struct Map { union { heap pointers ; one inline slot }, size, capacity }
find(k):
    if capacity <= 1:
        if size == 1 and only_slot.key == k: return only_slot
        return NOT_FOUND
    return probe(tags, slots, hash(k), k)      # separate, not inlined
```

## netty-040 — Keep ASCII protocol text as bytes, not as wide strings

### Generic form
Before:
```text
text = decode_as_text(path_bytes)     # validates, may allocate
write(output, encode(text))
```
After:
```text
if platform stores paths as bytes:
    write(output, path_bytes)
else:
    write(output, encode(decode_as_text(path_bytes)))
# invalid text is now preserved instead of being replaced
```

## netty-046 — Grow geometrically, cap the step, and use the slack you already have

### Generic form
Before:
```text
if need > capacity:
    reallocate(need)                          // or always double: up to half wasted
```
After:
```text
if need > capacity:
    if capacity < THRESHOLD: new = capacity * 2
    else:                    new = capacity + STEP   // bounds the waste
    reallocate(max(need, new))
// at very large sizes plain doubling copies less; the cap trades time for memory
```

## netty-047 — Recycle short-lived objects through a bounded thread-local pool

### Generic form
Before:
```text
function new_task():
    return allocate_task()                   // millions per second, each lives for microseconds
function done(t):
    free_task(t)
```
After:
```text
function new_task(me):                       // me: the pool of the calling thread
    if len(me.items) == 0:
        x = exchange(me.returned, none)      // all that other threads gave back, as a chain
        while x != none:
            next = x.next
            if len(me.items) < MAX_KEPT:
                append(me.items, x)
            else:
                free_task(x)
            x = next
    if len(me.items) > 0:
        t = pop(me.items)
        reset_task(t)                        // every field, or old data shows up
        return t
    t = allocate_task()
    t.home = me
    return t
function done(t, me):
    if t.home == me:
        if len(me.items) < MAX_KEPT:
            append(me.items, t)              // no atomics on the thread that made it
        else:
            free_task(t)
        return
    loop:                                    // home must outlive its tasks
        old = load(t.home.returned)
        t.next = old
        if compare_exchange(t.home.returned, old, t):
            return
// 10-12x for an object of 96 bytes on one thread (23 ns -> 2 ns)
// a task that is given back twice is used by two owners: check for that in test builds
```

## netty-048 — Carve large chunks with a pooled size-class allocator

### Generic form
Before:
```text
function allocate(c, n):
    return system_allocate(n)
function release(c, b):
    system_free(b)
```
After:
```text
function allocate(c, n):                 // c: of this thread; c.shared: slabs with a lock
    k = class_of(n)                      // sizes of 16, 32, 48, .. 128, 160, 192, 224, 256, 320, ..
    if length(c.cache[k]) > 0:
        return take_last(c.cache[k])
    b = take_slot(c.shared, k)           // from a chunk of some megabytes
    return b
function release(c, b):
    if length(c.cache[b.class]) < 32:    // no more than this waits here
        append(c.cache[b.class], b)
    else:
        give_slot(c.shared, b)
function class_of(n):                    // number of the smallest class that holds n
    if n <= 128:
        return max(0, ((n + 15) >> 4) - 1)
    g = 31 - leading_zeros(n - 1)        // 2^g < n <= 2^(g + 1), four classes between them
    return 8 + (g - 7) * 4 + (((n - 1) >> (g - 2)) & 3)
// timed inside a fixed region against first fit: 2.7 to 6.4x faster with 100 living blocks, 20 to 44x with
// 1,000 to 3,000; against taking any hole that fits 123 to 220x with 50,000;
// 1.1 to 2.5x faster than its slabs alone (4 to 7x with sizes to 64 KB)
// took 1.1 to 4x the memory that was asked for
```

## netty-052 — Accumulate data as a list of segments behind one logical buffer

### Generic form
Before:
```text
function on_read(body, chunk):
    extend(body.bytes, chunk)                // copy, and copy again when the array grows
function byte_at(body, i):
    return body.bytes[i]
```
After:
```text
function on_read(body, chunk):               // body: {parts: [], ends: [], length: 0, last: 0}
    if len(chunk) > 0:
        append(body.parts, chunk)            // the buffer is kept, not copied
        body.length += len(chunk)
        append(body.ends, body.length)
function byte_at(body, i):                   // i below the total length
    k = body.last                            // most reads continue in the same part
    while i >= body.ends[k]:
        k += 1
    while k > 0 and i < body.ends[k - 1]:
        k -= 1
    body.last = k
    return body.parts[k][i - (body.ends[k] - len(body.parts[k]))]
// one pass over 64 chunks, part by part: 4.7-45x at 8 KB each, 1.5-1.6x at 64 bytes
// byte_at itself is slower than an array access; consumers that need contiguous memory gain nothing
```

## netty-053 — Hand consumers the memory you already have

### Generic form
Before:
```text
function checksum(b):                    // b: {memory, from, to}
    copy = b.memory[b.from..b.to]        // a new array for each call
    return crc_of(copy, 0, len(copy))
function compress(b):
    r = deflate(b.memory[b.from..b.to])
    return r                             // and the caller copies it into its own buffer
```
After:
```text
function checksum(b):
    return crc_of(b.memory, b.from, b.to - b.from)
function compress(b, out):               // returns false if out has no room: nothing is used up then
    limit = deflate_bound(b.to - b.from)
    if out.size - out.to < limit:
        return false
    out.to += deflate_into(b.memory, b.from, b.to - b.from, out.memory, out.to)
    return true
// read from the code, a buffer that is compressed and checked: 0 instead of 3 copies around the
// two calls
```

## netty-054 — Copy at absolute offsets instead of creating temporary view objects

### Generic form
Before:
```text
function copy_part(to, at, from, start, n):
    a = view(to, at, at + n)             // two objects for one copy
    b = view(from, start, start + n)
    a.set(b)
```
After:
```text
function copy_part(to, at, from, start, n):
    if n <= 32:
        for i in 0..n:                   // offsets counted from the start of both
            to[at + i] = from[start + i]
    else:
        to.set(view(from, start, start + n), at)
// timed in JavaScript: 4.8 to 8.8x faster with 4 bytes, 2 to 2.9x with 16; with 64 bytes the loop is slower
// (0.8x) and with 1,024 far slower (0.06 to 0.09x), so views stay for longer copies
```

## netty-055 — Allocate in the memory kind the final consumer needs

### Generic form
Before:
```text
function send_text(socket, text):
    b = new_block("managed", length(text))
    b.write(text)
    socket.write(b)                      // the system cannot read it: copied into native memory first
function check_text(crypto, text):
    b = new_block("native", length(text))
    b.write(text)
    return crypto.check(b)               // this library works on arrays: copied back
```
After:
```text
function send_text(socket, text):
    b = socket.pool.take("native", length(text))         // from a pool: making native memory is slow
    b.write(text)
    socket.write(b)
    socket.pool.give_back(b)
function check_text(crypto, text):
    b = new_block(crypto.wants, length(text))    // "managed" or "native": what the last user works on
    b.write(text)
    return crypto.check(b)
// counted: 0 instead of 1 extra copy in both cases
// without a pool a single small block is cheaper to copy than to make
```

## netty-056 — Reuse callback, task and future objects; offer allocation-free call shapes

### Generic form
Before:
```text
function request_flush(channel):
    if channel.flush_queued:
        return
    channel.flush_queued = true
    enqueue(make_task(flush_now, channel))   // allocates a task for each request
function flush_now(channel):
    channel.flush_queued = false
    channel.flushes += 1
```
After:
```text
function open(channel):
    channel.flush_task = none
function request_flush(channel):
    if channel.flush_queued:
        return                               // the one task must not be queued twice
    channel.flush_queued = true
    if channel.flush_task == none:
        channel.flush_task = make_task(flush_now, channel)
    enqueue(channel.flush_task)
function flush_now(channel):
    channel.flush_queued = false
    channel.flushes += 1
// 9x for queue and run, when the task itself does almost nothing
```

## netty-058 — Parse and format without temporary strings

### Generic form
Before:
```text
function same_number(n, text): return to_string(n) == text
```
After:
```text
function same_number(n, text):               // n: unsigned 32 bits
    if len(text) == 0 or len(text) > 10: return false
    if text[0] == "0" and len(text) > 1: return false      // to_string never writes "01"
    v = 0                                    // 64 bits, so ten digits cannot overflow
    for c in text:
        if c < "0" or c > "9": return false
        v = v * 10 + digit(c)
    return v == n
// 9-15x for numbers of 1 to 10 digits, half of them equal
```

## netty-059 — Share immutable instances for markers, empty results and defaults

### Generic form
Before:
```text
for i in 0..n:
  objects[i] = new_object()
  if is_discarded(i):
    clear(objects[i])                  // nobody will look at it
  else:
    initialise(objects[i], i)
```
After:
```text
PLACEHOLDER = one cleared, immutable object
for i in 0..n:
  if is_discarded(i):
    objects[i] = PLACEHOLDER
  else:
    objects[i] = new_object()
    initialise(objects[i], i)
// writers must test: objects[i] is PLACEHOLDER
```

### Opus 40603b2f 2010-08-25 · `libcelt/modes.c` · `celt_mode_create`
Signal: A factory function that finds a matching entry in a table of constant objects and then mallocs and memcpy's it into a fresh instance that is never modified.
Source: https://github.com/xiph/opus/commit/40603b2f (BSD-3-Clause)
Before:
```c
const CELTMode *m = NULL;
CELTMode *mode = NULL;
for (i=0;i<TOTAL_MODES;i++)
{
   if (Fs == static_mode_list[i]->Fs &&
       frame_size == static_mode_list[i]->shortMdctSize*static_mode_list[i]->nbShortMdcts)
   {
      m = static_mode_list[i];
      break;
   }
}
if (m == NULL)
   return NULL;
mode = (CELTMode*)celt_alloc(sizeof(CELTMode));
CELT_COPY(mode, m, 1);
mode->marker_start = MODEPARTIAL;
/* ... */
return mode;
```
After:
```c
for (i=0;i<TOTAL_MODES;i++)
{
   if (Fs == static_mode_list[i]->Fs &&
       frame_size == static_mode_list[i]->shortMdctSize*static_mode_list[i]->nbShortMdcts)
   {
      return (CELTMode*)static_mode_list[i];
   }
}
if (error)
   *error = CELT_BAD_ARG;
return NULL;
```

## netty-060 — Predict the next buffer size from recent history

### Generic form
Before:
```text
function next_capacity(): return 1024        // for every read
// loop: buf = allocate(next_capacity()); n = read(buf); stop when n < len(buf)
```
After:
```text
size = 1024; small = 0
function next_capacity(): return size
function after_read(n):                      // n bytes arrived in a buffer of `size`
    if n == size:
        size = min(size * 4, 65536)          // full: grow at once
        small = 0
    else if n * 2 <= size:
        small += 1
        if small == 2:                       // shrink only after two small reads in a row
            size = max(size / 2, 1024)
            small = 0
    else: small = 0
// with about 180 ns per read call: 3.9-5.8x for 100 KB messages, 2.8-4.3x for 200 and 60,000 bytes in turn
// 1.0x for 300-byte messages; a fixed 64 KB is as fast on large ones, but 2.0-2.7x slower on small ones
```

## netty-061 — Damp grow/shrink and create/destroy oscillation with hysteresis

### Generic form
Before:
```text
on_empty(c):
  destroy(c)                    # and create again on the next alloc
```
After:
```text
on_empty(c):
  if c.expire == 0:             # not already waiting
    c.expire = ROUNDS
    note_retired_range(c.bucket)

on_use(c): c.expire = 0

every_heartbeat():
  for c in retired containers:
    c.expire -= 1
    if c.expire == 0: destroy(c)
# the container lives longer than before, by design
```

## netty-062 — Bound pools, adapt them to the environment, and measure that they pay

### Generic form
Before:
```text
function withList(work) {
  const list = new List(); // grows from nothing each time
  return work(list);
}
```
After:
```text
// pool: one per thread. The result must not refer to the list.
function withList(work) {
  const list = pool.pop() ?? new List();
  list.n = 0; // empty, but the memory stays
  try {
    return work(list);
  } finally {
    const keep = pool.length < 4 && list.cap <= 65536;
    if (keep) pool.push(list); // otherwise it is freed
  }
}
```

## netty-064 — Bump-pointer chunks sized from observed request sizes

### Generic form
Before:
```text
nodes = []
for n in sizes: nodes.append(allocate(n))    // one general-purpose allocation each
use(nodes)
for p in nodes: free(p)
```
After:
```text
CHUNK = 65536
chunks = []; at = CHUNK
function bump(n):                            // n <= CHUNK
    n = round_up(n, 16)                      // keeps every piece aligned
    if at + n > CHUNK:
        chunks.append(allocate(CHUNK))
        at = 0
    p = last(chunks) + at
    at += n
    return p
nodes = []
for n in sizes: nodes.append(bump(n))
use(nodes)
for c in chunks: free(c)                     // everything at once
// 2,000 pieces: 24-25x for 1 to 48 bytes, 1.8x for 1 to 400
// one piece that lives on keeps its whole chunk: group pieces by lifetime
```

## netty-072 — Cache derived forms (hash, string, address) on the object

### Generic form
Before:
```text
function hash_of(o): return hash(o.bytes)
function set_byte(o, i, v): o.bytes[i] = v
```
After:
```text
function hash_of(o):
    if not o.has_hash:
        o.hash = hash(o.bytes)
        o.has_hash = true
    return o.hash
function set_byte(o, i, v):
    o.bytes[i] = v
    o.has_hash = false
// byte-wise hash, 64 objects: 9-10x with 16 bytes, 230x with 200 bytes
// a tie or a small loss (0.83-1.0x) when the bytes change before every read; costs 9 to 16 bytes per object
```

## netty-075 — Memoize per-type metadata and capabilities

### Generic form
Before:
```text
function fire(chain, event):
    for h in chain:
        if overrides(type_of(h), event):     // looks at the methods of the type, each time
            call(h, event)
```
After:
```text
function add_handler(chain, h):          // MASKS: type -> bits; weak keys, so types can unload
    t = type_of(h)
    if not MASKS.has(t):
        m = 0
        for e in 0..EVENTS:
            if overrides(t, e):
                m |= 1 << e
        MASKS.set(t, m)
    h.mask = MASKS.get(t)
    append(chain, h)
function fire(chain, event):
    for h in chain:
        if (h.mask >> event) & 1 == 1:
            call(h, event)
// counted, 500 events through 20 handlers of 5 types: 60 instead of 10,000 looks at the methods of
// a type
```

## netty-077 — Keep one instance per thread of expensive, non-thread-safe objects

### Generic form
Before:
```text
function digest(data):
    h = create_digest()                      // finds the provider and allocates, each time
    update(h, data)
    return finish(h)
```
After:
```text
function digest(data):
    h = thread_local.digest                  // no lock, and no two threads share one
    if h == none:
        h = create_digest()
        thread_local.digest = h
    reset(h)                                 // the last user may have stopped halfway
    update(h, data)
    return finish(h)
// counted, 300 calls in one thread: 1 instead of 300 objects created
// with thousands of threads use a bounded pool instead
```

## netty-078 — Cache results of expensive deterministic operations, including failures and in-flight work

### Generic form
Before:
```text
function get(c, key):
    r = c.done[key]
    if r == none:
        r = compute(key)                 // a failure is computed again by everyone
        if not r.failed:
            c.done[key] = r
    return r
```
After:
```text
function get(c, key):                    // c.done: key -> a result that may still be under way
    r = c.done[key]
    if r != none and (r.until > now() or not r.ready):
        wait_until_ready(r)
        return r
    r = {ready: false, until: 0}         // from the test to here without a pause, or under a lock
    c.done[key] = r
    x = compute(key)
    r.value = x.value
    r.failed = x.failed
    r.until = FOREVER
    if x.failed:
        r.until = now() + SHORT          // a failure that may pass is not kept for ever
    r.ready = true                       // last; wakes those that wait
    return r
// counted, 4 callers for one key at the same time: 1 instead of 4 computations, also when it fails
// needs a limit on the number of entries
```

## netty-083 — Test exact classes before interface types on hot, multi-core paths

### Generic form
Before:
```text
function handle(m):                      // each question may write into the class, which all threads share
    if has_interface(m, REQUEST):
        on_request(m)
    if has_interface(m, CONTENT):
        on_content(m)
```
After:
```text
function handle(m):
    full = class_of(m) == FullRequest    // the usual class, which is both; one comparison, no write
    if full or has_interface(m, REQUEST):   // the question stays for all other classes
        on_request(m)
    if full or has_interface(m, CONTENT):
        on_content(m)
// measured in a model of the one-entry memory that Java 8 to 22 keep in each class: 3.6 to 4.0x with 1 thread, 8.9 to 34x with 4, 10 to 143x with 12
// one interface alone that is asked for again and again costs little
```

## netty-084 — Make expected errors cheap: preallocated, stackless or lazily created exceptions

### Generic form
Before:
```text
function fail_pending(writes):
    for w in writes:
        w.error = new_error("channel closed", capture_stack())   // walks all frames, allocates
```
After:
```text
CLOSED = freeze(new_error("channel closed", null))      // one shared, immutable, without a stack
function fail_pending(writes):
    for w in writes: w.error = CLOSED
// 1.3 microseconds per error becomes under 1 ns
// differs: no stack trace. Put the place of the failure into the message, and keep real traces for bugs
```

## netty-085 — Do not use exceptions for control flow on hot paths; use explicit checks and resumable state

### Generic form
Before:
```text
function read_all(b):
    out = []
    repeat:
        try_result = call_catching(read_or_throw, b)  // "not enough data" arrives as an exception
        if try_result.failed: return out
        out.append(try_result.value)
```
After:
```text
function read_all(b):
    out = []
    while b.available() >= 4:                // the ordinary end of the data, asked for
        out.append(b.read4())
    return out
// 90-110x when 5% of the calls end that way, 1,400x and more when all do
// 1.0x when none do: a throw that never happens costs nothing
```

## netty-088 — Compare and hash byte strings a word at a time

### Generic form
Before:
```text
for i in 0..n:
    if a[i] != b[i]: return false
return true
```
After:
```text
i = 0
while i + 8 <= n:
    if load8(a, i) != load8(b, i): return false   // 8 bytes per compare, early exit
    i += 8
compare the remaining bytes
return true
```

## netty-090 — Flatten dispatch chains: precomputed capability bits and hand-inlined hops

### Generic form
Before:
```text
function read_event(handlers, x):
    for h in handlers: x = h.on_read(x)      // most of them only pass it on
    return x
```
After:
```text
READS = 1
function read_event(handlers, x):            // h.mask: worked out once, when the handler was added
    for h in handlers:
        if (h.mask & READS) != 0: x = h.on_read(x)
    return x
// 2.0-3.1x with 8 handlers of which 6 only pass the event on
// about 1x, once 1.5x, when all of them do work
```

## netty-091 — Keep reflection off hot paths: direct type tests, cached lookups, method handles, compile-time stubs

### Generic form
Before:
```text
function total(o):
    s = 0
    for name in field_names(type_of(o)):    // asks the runtime again for every object
        x = field_value(o, name)
        if is_number(x):
            s += x
    return s
```
After:
```text
READERS = new_map()                      // type: the names of its number fields
function total(o):
    names = get(READERS, type_of(o))
    if names == none:
        names = []
        for name in field_names(type_of(o)):
            if field_is_number(type_of(o), name):    // must depend on the type alone
                append(names, name)
        set(READERS, type_of(o), names)
    s = 0
    for name in names:
        s += field_value(o, name)
    return s
// timed in JavaScript: 2x faster; a test for the one common type and direct access to its fields 10x
// the map keeps types alive that are loaded and dropped at run time: use weak keys there
```

## netty-092 — Access memory by raw address with wide loads, and keep a safe fallback chain

### Generic form
Before:
```text
function read_u64(b):                        // big-endian
    v = 0
    for i in 0..8: v = (v << 8) | read_byte(b)        // bounds check and cursor update, eight times
    return v
```
After:
```text
function read_u64(b):
    if len(b.data) - b.at < 8: fail()        // one check for the whole field
    v = load_word(b.data, b.at)              // unaligned, in the machine's (little-endian) order
    b.at += 8
    return swap_bytes(v)
// 45x, or 171x with wide vectors, for reading 8,192 fields through checked single-byte reads
// where unaligned loads are not allowed, keep the byte form as a fallback
```

## netty-093 — Cheaper check arithmetic: fold several range tests into one sign test, detect overflow by wrapping

### Generic form
Before:
```text
fn check(offset, length, capacity) {      // 32-bit signed, capacity >= 0
  if offset < 0 { return false }
  if length < 0 { return false }
  if offset > capacity { return false }
  return length <= capacity - offset
}
```
After:
```text
fn check(offset, length, capacity) {      // 32-bit signed, capacity >= 0
  let end = offset + length               // must wrap on overflow
  // the sign bit of the "or" is set if any of the parts is negative;
  // two valid parts that overflow give a negative end
  return (offset | length | end | (capacity - end)) >= 0
}
```

## netty-094 — Make per-access safety checks switchable with a constant flag

### Generic form
Before:
```text
function get(buffer, i):
    if atomic_load(buffer.ref_count) == 0: fail("already released")
    if i < 0 or i >= len(buffer.data): fail("out of range")
    return buffer.data[i]
```
After:
```text
CHECKS = build_flag("checks", true)          // a compile-time constant
function get(buffer, i):
    if CHECKS:                               // false: the compiler removes the whole block
        if atomic_load(buffer.ref_count) == 0: fail("already released")
        if i < 0 or i >= len(buffer.data): fail("out of range")
    return buffer.data[i]
// checks off: 1.7-1.9x for 8 reads, 4x for a loop over 1,000 bytes, 13x with wide vectors
// a wrong index then reads foreign memory: only for trusted code that is tested with the checks on
```

## netty-095 — Power-of-two arithmetic with bit operations: clz for log2, masks instead of modulo

### Generic form
Before:
```text
function log2_floor(v):
    n = 0
    while v > 1: v >>= 1; n += 1
    return n
slot = hash % table_size
```
After:
```text
function log2_floor(v):              # v is 32-bit
    return 31 - count_leading_zeros(v | 1)
# table_size is a power of two
slot = hash & (table_size - 1)
```

## netty-096 — Write multi-byte constants and integers with one wide store

### Generic form
Before:
```text
function write_record(out, id, len): // 16-bit id, 32-bit length, CR LF
    out.append(id >> 8)              // every append tests capacity and moves the index
    out.append(id & 255)
    out.append(len >> 24)
    out.append((len >> 16) & 255)
    out.append((len >> 8) & 255)
    out.append(len & 255)
    out.append(13)
    out.append(10)
```
After:
```text
function write_record(out, id, len): // id and len unsigned
    p = length(out)
    grow(out, 8)                     // one capacity test
    store_be64(out, p, (id << 48) | (len << 16) | 0x0D0A)      // unsigned 64-bit
// 5.2-5.4x
// if the byte stores go through a plain pointer, the compiler merges them by itself
```

## netty-097 — Word-wide bit processing: XOR masks and bit buffers per 32 or 64 bits

### Generic form
Before:
```text
function mask(data, key):            // repeating 4-byte key
    for i in 0..length(data):
        data[i] = data[i] xor key[i & 3]
```
After:
```text
function mask(data, key):
    k = load_le32(key, 0)
    k = k | (k << 32)                // the key twice, unsigned 64-bit
    i = 0
    while i + 8 <= length(data):
        store_le64(data, i, load_le64(data, i) xor k)
        i += 8
    while i < length(data):          // up to 7 bytes; i is a multiple of 8, so the key lines up
        data[i] = data[i] xor key[i & 3]
        i += 1
// 1.25-1.4x at 13 bytes, 13-23x from 1 KB
// when resuming in the middle of a frame, rotate the key by the offset first
```

## netty-098 — Match short known tokens as packed integer constants

### Generic form
Before:
```text
WORDS = ["GET ", "POST", "PUT ", "HEAD"]
function method(buf, p):
    for k in 0..4:
        i = 0
        while i < 4 and buf[p + i] == byte(WORDS[k], i): i += 1
        if i == 4: return k
    return none
```
After:
```text
// constants are the 4 bytes read in little-endian order, worked out at compile time
function method(buf, p):             // p + 4 <= length(buf)
    w = load_le32(buf, p)
    switch w:
        case 0x20544547: return 0    // "GET "
        case 0x54534F50: return 1    // "POST"
        case 0x20545550: return 2    // "PUT "
        case 0x44414548: return 3    // "HEAD"
    return none                      // other methods and other letter case: general path
// 1.4-3.3x with 7 tokens; when one token dominates, a chain of 4-byte compares
// in order of frequency was 1.4-2x faster than the switch
```

## netty-100 — Do not rely on escape analysis on hot paths: hoist captured callbacks and avoid temporary views

### Generic form
Before:
```text
function on_readable(c, n):
    submit(c.queue, make_callback(c), n)    // a new object that remembers c, for every event
```
After:
```text
function open_connection(queue):
    c = {queue: queue, received: 0}
    c.done = make_callback(c)            // one object for the life of the connection
    return c
function on_readable(c, n):
    submit(c.queue, c.done, n)           // what differs between events is passed along
// timed in JavaScript: 1.8x faster, 60 to 100 instead of 133 to 163 bytes of garbage for each event
// only if the callback holds nothing that belongs to a single event
```

## netty-101 — Make configuration and singletons compile-time constants

### Generic form
Before:
```text
function lookup(x):
    if setting("check_bounds"):          // read and tested at each call, though it never changes
        verify(x)
    return shared_table()[x & 15]        // tests each time whether the table was made
```
After:
```text
CHECK_BOUNDS = setting("check_bounds")   // fixed when the program is built or started
TABLE = shared_table()
function lookup(x):
    if CHECK_BOUNDS:                     // a constant false removes the test and the call
        verify(x)
    return TABLE[x & 15]
// timed: 1.7 to 2.3x faster, up to 13x where the loop then runs in lanes
// loading both once in front of the loop gives the same, and the switch can still change at run time
```

## netty-102 — Remove divides, multiplies and data-dependent branches from the critical path

### Generic form
Before:
```text
function bucket(x, size): return floor(x / size)         // size: fixed at start-up, unknown to the compiler
```
After:
```text
// at start-up, for 0 <= x < 2^20 and 1 <= size <= 2^20: m = floor(2^40 / size) + 1
function bucket(x, m): return high_part(x * m)           // the 64-bit product shifted right by 40
// 3.1x for size 1,200; a size known at compile time gets 3.6x, for the compiler does the same
// exact only in the stated range: check every x once in a test before using other widths
```

## netty-103 — Decode variable-length integers branch-free, a word at a time

### Generic form
Before:
```text
loop over bytes: accumulate 7 bits, branch on the continuation bit of each byte
```
After:
```text
w = load 4 bytes little-endian at p       // needs 4 readable bytes (pad or bytewise tail)
stop = (not w) and 0x80808080
if stop == 0: handle 5-byte case
len = (count_trailing_zeros(stop) + 1) / 8
w = w and low_bytes_mask(len)
v = (w and 0x7F) | ((w >> 1) and 0x3F80) | ((w >> 2) and 0x1FC000) | ((w >> 3) and 0xFE00000)
p += len
// wins when lengths are unpredictable; branchy unrolled decode wins when one length dominates
```

## netty-104 — Shape loops by hand: fuse passes the compiler will not merge, split loops that defeat it

### Generic form
Before:
```text
function copy_plain(src):            // copy up to the first quote or backslash
    out = [];  i = 0
    while i < length(src) and src[i] != 34 and src[i] != 92:
        out.append(src[i])           // the store keeps the loop byte by byte
        i += 1
    return out
```
After:
```text
function copy_plain(src):
    i = 0                            // loop 1 only searches, 8 bytes at a time
    while i + 8 <= length(src):
        w = load_le64(src, i)
        if (has_zero(w xor 0x2222222222222222) | has_zero(w xor 0x5C5C5C5C5C5C5C5C)) != 0: break
        i += 8
    while i < length(src) and src[i] != 34 and src[i] != 92: i += 1
    return list(src[0..i])           // step 2 is one bulk copy
function has_zero(x):                // unsigned 64-bit; not 0 if some byte of x is 0
    return u64(x - 0x0101010101010101) & u64(~x) & 0x8080808080808080
// 2.8x at 40 bytes, 4.8x at 1000, no gain at 8
// fusing two passes that both vectorise (copy, then check) gave 0.76-1.9x
```

### Opus 3d152a5d 2008-04-15 · `libcelt/vq.c` · `alg_quant`
Signal: A function prologue containing several consecutive loops over the same N that each set or read one array.
Source: https://github.com/xiph/opus/commit/3d152a5d (BSD-3-Clause)
Before:
```c
for (j=0;j<N;j++) {
   if (X[j]>0) signx[j]=1; else signx[j]=-1;
}
sum = 0;
for (j=0;j<N;j++)
   sum = MAC16_16(sum, P[j],P[j]);
Rpp = ROUND16(sum, NORM_SHIFT);
for (i=0;i<N;i++)
   y[i] = 0;
for (i=0;i<N;i++)
   iy[i] = 0;
```
After:
```c
sum = 0;
for (j=0;j<N;j++) {
   if (X[j]>0) signx[j]=1; else signx[j]=-1;
   iy[j] = 0;
   y[j] = 0;
   sum = MAC16_16(sum, P[j],P[j]);
}
Rpp = ROUND16(sum, NORM_SHIFT);
```

### Opus 7cef98ec 2021-07-06 · `dnn/nnet.c` · `compute_gru_a_input`
Signal: a buffer initialised by a memcpy and then updated by several consecutive loops that each add another array of the same length.
Source: https://github.com/xiph/opus/commit/7cef98ec (BSD-3-Clause)
Before:
```c
RNN_COPY(gru_a_input, gru_a_condition, 3*GRU_A_STATE_SIZE);
accum_embedding(&gru_a_embed_sig, gru_a_input, last_sig);
accum_embedding(&gru_a_embed_pred, gru_a_input, pred);
accum_embedding(&gru_a_embed_exc, gru_a_input, last_exc);

/* accum_embedding: */
for (i=0;i<layer->dim;i++)
   output[i] += layer->embedding_weights[input*layer->dim + i];
```
After:
```c
compute_gru_a_input(gru_a_input, gru_a_condition, GRU_A_STATE_SIZE,
                    &gru_a_embed_sig, last_sig, &gru_a_embed_pred, pred, &gru_a_embed_exc, last_exc);

void compute_gru_a_input(float *output, const float *input, int N, const EmbeddingLayer *layer1, int val1,
                         const EmbeddingLayer *layer2, int val2, const EmbeddingLayer *layer3, int val3) {
   int i;
   for (i=0;i<3*N;i++) {
      output[i] = input[i] + layer1->embedding_weights[val1*layer1->dim + i]
                           + layer2->embedding_weights[val2*layer2->dim + i]
                           + layer3->embedding_weights[val3*layer3->dim + i];
   }
}
```

## netty-106 — Bound long uninterruptible operations, and remove the workaround when the runtime fixes it

### Generic form
Before:
```text
function copy_bytes(to, from, n):
    copy_memory(to, 0, from, 0, n)       // 1 GB in one go: no other thread can be stopped for a pause
```
After:
```text
function copy_bytes(to, from, n):        // a runtime that can only stop threads between two calls
    at = 0
    while at < n:
        m = min(n - at, 1048576)
        copy_memory(to, at, from, at, m)
        at += m
// calculated at 10 GB per second: another thread waits at most 0.1 ms instead of 100 ms for a
// copy of 1 GB
```

## netty-107 — Inline tiny bulk operations below a size threshold

### Generic form
Before:
```text
clear(p, n):
  bulkFill(p, 0, n)                # fixed call overhead, any n
```
After:
```text
SMALL = 64                         # benchmark per runtime
clear(p, n):
  if n > SMALL: bulkFill(p, 0, n); return
  i = 0
  while i + 8 <= n: store8(p + i, 0);  i = i + 8
  while i < n: store1(p + i, 0);  i = i + 1
# check the output: some compilers turn the loops back into the call
```

## netty-114 — Read shared state once per operation: one volatile snapshot instead of many reads

### Generic form
Before:
```text
for step in operation:
    use(cfg_a.load(seq_cst), cfg_b.load(seq_cst), cfg_c.load(seq_cst))        // may mix old and new
```
After:
```text
c = config.load(acquire)                     // pointer to an immutable object with a, b and c
for step in operation:
    use(c.a, c.b, c.c)

function change(new):  config.store(new, release)            // a new object, never edited in place
// 2.7-3.2x with 4 steps, on 1, 4 and 12 threads
// the old object may be freed only when no operation uses it any more (garbage collector, epochs,
// reference counts); a change shows only in the next operation
```

## netty-115 — Lifecycle state as one atomic integer with CAS transitions instead of locks

### Generic form
Before:
```text
function submit(task):
    lock(m); running = (state == STARTED); unlock(m)
    if not running: return reject(task)
    enqueue(task)
```
After:
```text
function submit(task):
    if state.load(acquire) != STARTED: return reject(task)
    enqueue(task)

function shutdown():
    if state.compare_exchange(STARTED, STOPPING, acq_rel): begin_shutdown()   // one caller wins
// the check: 5-8x on 1 thread, 200-430x on 4, 420-590x on 12
// in both versions the state can change before enqueue: drain the queue once more after stopping
```

## netty-117 — Indexed thread-local storage: one array load instead of a hash probe

### Generic form
Before:
```text
function get_local(thread, variable):
    if not has(thread.map, variable.name):   // hash, probe, compare
        thread.map[variable.name] = variable.initial
    return thread.map[variable.name]
```
After:
```text
count = 0
function make_variable(initial):             // at program start, under a lock
    count += 1
    return {index: count - 1, initial: initial}
function get_local(thread, variable):        // thread.slots = [] at the start
    while len(thread.slots) <= variable.index:
        append(thread.slots, UNSET)
    if thread.slots[variable.index] == UNSET:
        thread.slots[variable.index] = variable.initial
    return thread.slots[variable.index]
// 15x against a hash map with a strong hash function
// indexes are never reused, so make variables once per program, not per object
```

## netty-120 — Stripe shared resources and use tryLock-and-move-on instead of blocking

### Generic form
Before:
```text
fn find_work(sources, start) {         // returns one job, or NONE if all are empty
  for k in 0..sources.length {
    let source = sources[(start + k) % sources.length]
    let answer = try_take(source)
    while answer == BUSY { answer = try_take(source) }
    if answer != EMPTY { return answer }
  }
  return NONE
}
```
After:
```text
fn find_work(sources, start) {         // may pick a different job, by design
  loop {
    let saw_busy = false
    for k in 0..sources.length {
      let answer = try_take(sources[(start + k) % sources.length])
      if answer == BUSY {
        saw_busy = true
      } else if answer != EMPTY {
        return answer
      }
    }
    if !saw_busy { return NONE }
    pause()                            // tell the CPU this is a retry loop
  }
}
```

## netty-121 — Embed atomics in the owning object: field updaters or VarHandles instead of Atomic* wrappers

### Generic form
Before:
```text
function new_buffer(data):
    return {data: data, refs: new_atomic(1)}         // a second object, with a header of its own
function retain(b):
    atomic_add(b.refs, 1)                    // b, then the pointer, then the counter
```
After:
```text
function new_buffer(data):
    return {data: data, refs: 1}             // a plain field that is only used atomically
function retain(b):
    atomic_add_field(b, "refs", 1)           // field updater, VarHandle, or an embedded atomic
// 1.2x for random access to 1M counters, whose addresses the processor could compute early
// saves an allocation and some 16-24 bytes per object as well
// in languages where atomics are plain members already, there is nothing to do
```

## netty-122 — Split reference count: plain increments by the owner, atomic decrements by anyone

### Generic form
Before:
```text
function retain():  refs.fetch_add(1, relaxed)               // only ever called by the owner
function release():                          // any thread
    if refs.fetch_sub(1, acq_rel) == 1: free(this)
```
After:
```text
up = 1                                       // plain integer, touched by the owner only
shared = atomic 0                            // minus the releases so far, until the owner detaches

function retain():  up += 1
function release():                          // before detach the old value is <= 0: never frees
    if shared.fetch_sub(1, acq_rel) == 1: free(this)
function detach():                           // owner, once; no retain() afterwards
    n = up
    if shared.fetch_add(n, acq_rel) + n == 0: free(this)
// 2-2.6x for retain + release on 1 to 12 threads
// the owner's own reference is one of up, so it still calls release(); freed exactly once in 300 races
```

## netty-126 — Pass plain numbers across the boundary: addresses, byte arrays, error codes, packed results

### Generic form
Before:
```text
function read_file(file, n):             // f(objects) -> objects: each one is looked up and pinned
    r = native.read(file, make_buffer(n))
    if r.error != none:
        fail(r.error.text)               // a text made in the other language
    return r.data
```
After:
```text
function read_file(file, buffer, n):     // buffer.address: memory that does not move, kept alive by the caller
    r = native.read(file.number, buffer.address, n)
    if r < 0:                            // a negative number is an error
        fail(error_text(-r))             // made here, and only now
    return r
// counted: 3 numbers in and 1 out instead of 2 objects in and 1 to 3 made; two small results fit into one number
```

## netty-128 — Preallocate native scratch memory per I/O thread, size it to the real limit, allocate it as one block

### Generic form
Before:
```text
function send_all(t, parts):
    v = allocate(len(parts) * 16)        // the array for the system call, made for each call
    for i in 0..len(parts):
        v[i] = {address: parts[i].address, size: len(parts[i])}
    sent = write_vector(v, len(parts))
    free(v)
    return sent
```
After:
```text
function send_all(t, parts):             // t.vector: one for each thread, IOV_MAX entries
    sent = 0
    i = 0
    while i < len(parts):
        n = min(len(parts) - i, IOV_MAX) // the system takes no more in one call
        want = 0
        for k in 0..n:
            t.vector[k] = {address: parts[i + k].address, size: len(parts[i + k])}
            want += len(parts[i + k])
        got = write_vector(t.vector, n)
        sent += got
        if got < want:
            return sent                  // the socket is full
        i += n
    return sent
// counted: 0 allocations instead of 1 for each call, and lists longer than IOV_MAX work
// not across a point where another task of this thread can run: it would use the same array
```

## netty-130 — Attach finalizers and cleaners only when needed, and know what native release costs on your runtime

### Generic form
Before:
```text
function make_block(size, cleaner):
    b = {bytes: new_bytes(size), handle: none}
    cleaner.watch(b)                     // each one costs, and is collected later
    return b
```
After:
```text
function make_block(size, cleaner):      // plain memory: the collector frees it alone
    return {bytes: new_bytes(size), handle: none}
function make_native_block(size, cleaner):
    b = {bytes: none, handle: allocate_native(size)}
    if CHECK_FOR_LEAKS:                  // on in tests; the owner has to free the block in any case
        cleaner.watch(b)
    return b
// measured in node with small objects: making and collecting them is 5.1 to 8.1 times as fast if one in 100 is watched instead of all
// without a watcher a forgotten block is lost until the program ends
```

## netty-132 — Let the kernel pick buffers: multishot requests with provided buffer rings

### Generic form
Before:
```text
function give_back(ring, id):
    submit(ring, {kind: PROVIDE, id: id})    // a request and a completion for each buffer
```
After:
```text
// free.slots: COUNT entries, a power of two, never more buffers than that; one writer
function give_back(free, id):
    free.slots[free.tail & (COUNT - 1)] = id
    free.tail += 1                       // seen only by this side
function publish(free):                  // once after each batch
    store_release(free, free.tail)       // the other side takes entries up to here
```

## netty-138 — Mirror kernel state in user space and skip syscalls that change nothing

### Generic form
Before:
```text
poll():
    if completions not empty: return take()
    enterKernel(GET_EVENTS)              # usually finds nothing
    return takeOrNone()
```
After:
```text
poll():
    if completions not empty: return take()
    if (load(ring.flags) & (WORK_PENDING | OVERFLOW)) == 0:
        return NONE
    enterKernel(GET_EVENTS)
    return takeOrNone()
```

## netty-140 — Bound queued output with water marks and stop reading when behind

### Generic form
Before:
```text
function send(c, b):
    append(c.queue, b)                   // a slow receiver: grows without limit
    c.queued += len(b)
```
After:
```text
function send(c, b):                     // c.open starts as true
    append(c.queue, b)
    c.queued += len(b)
    if c.open and c.queued > HIGH:
        c.open = false
        stop_reading(c.source)           // what is read there turns into output here
function on_written(c, n):
    c.queued -= n
    if not c.open and c.queued < LOW:    // well below HIGH, or it switches all the time
        c.open = true
        start_reading(c.source)
// simulated, a receiver at a tenth of the speed: 65 KB queued at most instead of 9,000
// LOW must be enough to keep the line busy until new input has come
```

## netty-141 — Copy small payloads, pass large ones by reference

### Generic form
Before:
```text
function add_reply(out, value):          // copies a value of 1 MB as well
    append_bytes(out.buf, value.bytes)
function flush(c, out):
    write_all(c.fd, out.buf)
    clear(out.buf)
```
After:
```text
function add_reply(out, value):          // out.parts starts empty
    n = len(out.parts)
    if len(value.bytes) < LIMIT:         // measure it: about 1-16 KB
        if n == 0 or out.parts[n - 1].owner != none:
            append(out.parts, {bytes: [], owner: none})
            n += 1
        append_bytes(out.parts[n - 1].bytes, value.bytes)
    else:
        value.refs += 1                  // must stay as it is until it has been sent
        append(out.parts, {bytes: value.bytes, owner: value})
function flush(c, out):
    write_gathered(c.fd, out.parts)      // one call for all the parts
    for p in out.parts:
        if p.owner != none:
            release(p.owner)
    clear(out.parts)
// through a local socket: 1.2x for values of 1 MB, 1.1x for 16-64 KB, nothing for 4 KB and less
// whoever changes a value with other references has to make a copy first
```

## netty-145 — Program the kernel timer only when the earliest deadline moves

### Generic form
Before:
```text
add(t):
    heap.push(t); armKernelTimer(heap.top)
remove(t):
    heap.remove(t); armKernelTimer(heap.top)
```
After:
```text
add(t):
    heap.push(t)
    if armed == NONE or heap.top < armed:
        armed = heap.top; armKernelTimer(armed)
remove(t): heap.remove(t)                 # may wake once too early
onTimer():
    armed = NONE; run due items
    if heap not empty: armed = heap.top; armKernelTimer(armed)
```

## netty-152 — Parse wire formats with index scans, not regexes, splits or temporary strings

### Generic form
Before:
```text
for pair in split(query, '&'):
    parts = split(pair, '=')             // array and strings per pair
    use(parts[0], parts[1])
```
After:
```text
start = 0;  eq = none
for i in 0..=length(query):
    if i == length(query) or query[i] == '&':
        k = eq if set, else i
        use(query[start .. k], k < i ? query[k+1 .. i] : empty)     // views
        start = i + 1;  eq = none
    else if query[i] == '=' and eq is none: eq = i
```

## netty-156 — Coalesce protocol frames and batch control messages

### Generic form
Before:
```text
function flush(c, writes):               // writes: {stream, data} in order
    for w in writes:
        send_frame(c, w.stream, w.data)  // 9 bytes of header for perhaps 10 of data
```
After:
```text
function flush(c, writes):
    i = 0
    while i < len(writes):
        s = writes[i].stream
        data = writes[i].data
        i += 1
        if i < len(writes) and writes[i].stream == s:
            data = copy_of(data)
            while i < len(writes) and writes[i].stream == s and len(data) + len(writes[i].data) <= MAX_FRAME:
                append_bytes(data, writes[i].data)
                i += 1
        send_frame(c, s, data)
// counted, 2 streams with small writes: 1.8x fewer frames
// copies the bytes: a list of buffers for one write call avoids that
```

## netty-157 — Fill TLS records: copy small plaintext writes together before encrypting

### Generic form
Before:
```text
function write_plain(c, data):
    send(c.fd, encrypt(c, data))         // 22-29 bytes and a fixed cost for each record
```
After:
```text
function write_plain(c, data):           // c.plain holds up to RECORD (16,384) bytes
    at = 0
    while at < len(data):
        n = min(RECORD - len(c.plain), len(data) - at)
        append_bytes(c.plain, view(data, at, at + n))
        at += n
        if len(c.plain) == RECORD:
            flush_plain(c)
function flush_plain(c):                 // also at the end of each message
    if len(c.plain) > 0:                 // an empty record would be sent as well
        send(c.fd, encrypt(c, c.plain))
        clear(c.plain)
// counted: only full records and one per flush; no gain for one write per flush
// bytes wait in c.plain until somebody flushes
```

## netty-160 — Skip an optional encoding when it saves too little

### Generic form
Before:
```text
function write_header(out, value):
    b = huffman(value)                   // for "GET" and "200" as well
    write_length(out, len(b), CODED)
    append_bytes(out, b)
```
After:
```text
function write_header(out, value):
    if len(value) >= 32:                 // below that it saves a few bytes at most
        b = huffman(value)
        if len(b) < len(value):
            write_length(out, len(b), CODED)
            append_bytes(out, b)
            return
    write_length(out, len(value), PLAIN)
    append_bytes(out, value)
// 9 of 10 values are shorter than 32 bytes: these are only copied, for 2-6 bytes more each
// on a slow or expensive line every byte counts: set the threshold to 0
```

## netty-161 — Validate at the trust boundary once, not on every hop

### Generic form
Before:
```text
function add_header(out, name, value):
    if not all_allowed(name) or not all_allowed(value): return false     // each character, each time
    out.append([name, value])
    return true
```
After:
```text
// text: {bytes, checked}; checked is set by check() and lost with any change
function check(text):
    if not text.checked: text.checked = all_allowed(text.bytes)
    return text.checked
function add_header(out, name, value):
    if not check(name) or not check(value): return false
    out.append([name, value])
    return true
// 2.2-3.4x for values of 40 characters that were checked before, copy included
// constants get checked = true when they are built. Never set it for input from outside: line breaks in a value
// let an attacker add headers of their own
```

## netty-162 — Keep wire data as bytes and let producers write into the destination

### Generic form
Before:
```text
function forward(request, out):
    name = to_text(request.name_bytes)   // decoded, only to be encoded again
    body = to_text(request.body_bytes)
    append_all(out, to_bytes(name + ": " + body))
```
After:
```text
function forward(request, out):          // for fields that nobody here looks at
    append_all(out, request.name_bytes)
    append_all(out, COLON)
    append_all(out, request.body_bytes)
// counted: 41 instead of 106 bytes handled; timed: assembling a message from pieces of bytes 23 to
// 41x faster than formatting and joining text, up to 500 bytes of body
// bytes that are no valid text pass through unchanged, where the first version replaced them: check
// them if they may do harm
```

## netty-163 — Size per-connection protocol buffers from the exact protocol overhead

### Generic form
Before:
```text
function encrypt_buffer(n):
    return new_buffer(16384 + 2048)      // for 50 bytes too, and for each connection
```
After:
```text
function encrypt_buffer(n):              // n: bytes that are waiting to be encrypted
    records = max(ceil(n / 16384), 1)    // a record holds at most 2^14 bytes
    return new_buffer(n + records * 22)  // header 5, content type 1, tag 16: TLS 1.3 with AES-GCM
// computed for messages of 50-2,000 bytes: 18x less memory
// other versions and ciphers add up to 90 bytes: take the number from the specification
```

## netty-164 — Inside codecs: read bits in wide chunks, decode with multi-bit tables, hash well

### Generic form
Before:
```text
function decode(bits, tree, n):
    out = []
    at = 0
    for i in 0..n:
        node = 0
        repeat:
            node = tree[node][bit_at(bits, at)]
            at += 1
            if node < 0:
                break
        append(out, -1 - node)
    return out
```
After:
```text
function decode(bits, table, n):         // table[the next 11 bits] = {symbol, length}
    out = []
    at = 0
    while length(out) < n:
        w = load64(bits, at >> 3)        // highest bit first; needs 8 readable bytes behind the end
        used = at & 7
        while used + 11 <= 64 and length(out) < n:
            e = table[bits_of(w, used, 11)]
            append(out, e.symbol)
            used += e.length
        at += used - (at & 7)
    return out
// timed for codes of up to 11 bits, 3 on average: 1.2 to 3.8x faster than bit by bit
// and 1.1 to 1.2x faster than the same table with an input that is refilled byte by byte
```

## netty-166 — Distribute stream bandwidth with a fair-queuing scheduler, not tree walks

### Generic form
Before:
```text
function write_some(streams, budget):
    list = copy_of(streams)
    sort_by(list, "id")                  // all streams, also those that have nothing to send
    total = 0
    for s in list:
        if s.pending > 0:
            total += s.weight
    left = budget
    for s in list:
        if s.pending > 0:
            n = min(ceil(budget * s.weight / total), s.pending, left)
            send_data(s, n)
            s.pending -= n
            left -= n
```
After:
```text
function add_data(q, s, n):              // q.heap: smallest s.time first; the times start at 0
    s.pending += n
    if not s.queued:
        s.queued = true
        s.time = max(s.time, q.time)     // no credit for the time without data
        heap_push(q.heap, s)
function write_some(q, budget):
    while budget > 0 and len(q.heap) > 0:
        s = heap_pop(q.heap)             // the one that is furthest behind its share
        q.time = s.time
        n = min(QUANTUM, s.pending, budget)      // QUANTUM: e.g. 1024 bytes
        send_data(s, n)
        s.pending -= n
        budget -= n
        s.time += floor(n * 256 / s.weight)      // weight: 1 to 256
        if s.pending > 0:
            heap_push(q.heap, s)
        else:
            s.queued = false
// counted, 10 of 1,000 streams have data: a write of 16 KB takes 16 steps, not a pass over all 1,000
// all streams busy and a large budget: more pieces, so choose QUANTUM no smaller than a frame
```

## netty-167 — Use constant-time comparison only where secrecy needs it

### Generic form
Before:
```text
function find_header(list, name):
    for h in list:
        if equal_in_constant_time(h.name, name):     // reads every byte of every name
            return h.value
    return none
```
After:
```text
function find_header(list, name):
    for h in list:
        if h.name == name:               // public: may stop at the first difference
            return h.value
    return none
function token_is_valid(given, secret):  // secret: here the time must tell nothing
    if len(given) != len(secret):
        return false
    x = 0
    for i in 0..len(secret):
        x = x | (given[i] ^ secret[i])
    return x == 0
// 12 header fields: 1.8x
// when in doubt, treat it as a secret
```

## netty-173 — Sample diagnostics and keep their bookkeeping lock-free

### Generic form
Before:
```text
for each allocation:
    lock; records.append(details); unlock
```
After:
```text
for each allocation:
    n = thread_local_count + 1
    thread_local_count = n
    if (n & (INTERVAL - 1)) == 0:        // INTERVAL is a power of two
        lock; records.append(details); unlock
// can miss rare events; keep a mode that records everything
```

## netty-174 — Capture expensive diagnostic detail only when it will be reported

### Generic form
Before:
```text
function note_use(b):
    b.last = names_of(stack())           // text for every frame, at every use
function report(b):
    return b.last
```
After:
```text
function note_use(b):
    b.last = stack()                     // only the addresses
function report(b):                      // only for a buffer that was lost
    if b.last == none:
        return none
    return names_of(b.last)
// timed for a stack of 20 calls: 13 to 14x faster; a number for the place in the code instead of
// a stack is another 80x faster, but does not tell who called
```

## netty-176 — Keep metrics off the contended path

### Generic form
Before:
```text
function allocate(pool, n, thread):
    add_atomic(pool.used, 0, n)          // one number for all threads
    return take(pool, n)
function used(pool):
    return pool.used[0]
```
After:
```text
function allocate(pool, n, thread):
    add_atomic(pool.used, thread % 8, n) // cells in cache lines of their own
    return take(pool, n)
function used(pool):                     // rare: add the cells up, no lock
    return sum(pool.used)
// timed: 4.1 to 5.3x faster with 8 threads, no difference with 1
// a count that follows from rarer events (blocks made and freed) needs no cells: the same gain
```
