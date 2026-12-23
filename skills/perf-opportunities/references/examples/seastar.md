# Before/after examples for seastar cards (89 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## seastar-NNN /{p=1;print;next} /^## /{p=0} p' seastar.md

## seastar-001 — Use a power-of-two ring buffer as the default queue

### Generic form
Before:
```text
push(x):
    node = allocate();  node.value = x;  node.next = none
    link node after tail
pop():                               // queue not empty
    node = head;  head = node.next
    x = node.value;  free(node)
    return x
```
After:
```text
// capacity is a power of two
push(x):
    if size == capacity:
        new = allocate(2 * capacity)
        copy buf[head .. capacity] to new[0 ..]
        copy buf[0 .. head] to new[(capacity - head) ..]
        free(buf);  buf = new;  head = 0;  capacity = 2 * capacity
    buf[(head + size) & (capacity - 1)] = x;  size += 1
pop():                               // queue not empty
    x = buf[head]
    head = (head + 1) & (capacity - 1);  size -= 1
    return x
// growth moves elements, so pointers into the queue become invalid
```

## seastar-002 — Segment big containers into fixed-size chunks to bound contiguous allocation

### Generic form
Before:
```text
function push(list, x):
    if list.n == len(list.data): list.data = grown_copy(list.data, max(4, 2 * list.n))   // one ever larger block
    list.data[list.n] = x
    list.n += 1
function at(list, i): return list.data[i]
```
After:
```text
function push(list, x):
    if list.n == len(list.chunks) * 1024: list.chunks.append(array(1024, null))
    list.chunks[list.n >> 10][list.n & 1023] = x         // elements never move
    list.n += 1
function at(list, i): return list.chunks[i >> 10][i & 1023]
// speed is not the gain: 0.87-0.89x to append 2,000,000 words and read them, 0.5-0.6x for random access
// the gain: no request above 8 KB (apart from the list of chunks), no copy, stable addresses
// small lists waste most of a chunk: start with a small first one
```

## seastar-005 — Use a good hash, store it in the node, and compute it once for every purpose

### Generic form
Before:
```text
function rebuild(table, nodes):      // hashes every key again
    for n in nodes:
        b = hash(n.key) & (len(table) - 1)
        n.next = table[b]
        table[b] = n
```
After:
```text
function make_node(key): return {key: key, hash: hash(key), next: none}
function rebuild(table, nodes):
    for n in nodes:
        b = n.hash & (len(table) - 1)          // the stored hash; the key is not touched
        n.next = table[b]
        table[b] = n
function matches(n, key, h):         // and a cheap rejection in every lookup
    return n.hash == h and same(n.key, key)
// 21-22x for rebuilding with 38-byte keys
// costs 4 to 8 bytes per entry; pointless for integer keys
```

## seastar-006 — Tune the hash table's load factor and presize it

### Generic form
Before:
```text
function insert(table, node):                // chained: the nodes are linked from the buckets
    if table.n >= len(table.buckets): rehash(table, 2 * len(table.buckets))      // from 16 upwards
    link(table, node)
    table.n += 1
```
After:
```text
function create(expected):
    return {n: 0, buckets: slots(next_power_of_2(max(16, floor(expected / 4))))}
function insert(table, node):                // up to 4 nodes per bucket on average
    if table.n >= 4 * len(table.buckets): rehash(table, 2 * len(table.buckets))
    link(table, node)
    table.n += 1
// 1,000,000 inserts: 2.1-2.2x with both, 1.6-1.8x with the reserve alone, 1.3-1.4x with the load alone
// lookups run at 0.57-0.67x with 4 per bucket: raise the load only where inserts and memory decide
// for chained tables only; open addressing breaks down near a load of 1
```

## seastar-008 — Key aggregations by one flat serialized key, and build derived objects only on first sight

### Generic form
Before:
```text
function add(row):
    labels = sorted_map()                    // allocates for every row
    for f in FIELDS: labels.set(f, row[f])
    g = groups.get(labels)                   // compares maps field by field
    if g == null:
        g = {labels: labels, sum: 0}
        groups.set(labels, g)
    g.sum += row.value
```
After:
```text
function add(row):
    key.clear()                              // one buffer, used again for each row
    for f in FIELDS:
        key.append(row[f])
        key.append(SEPARATOR)                // must not occur in a value, else write lengths
    g = groups.get(key)
    if g == null:
        labels = sorted_map()                // only for a new group
        for f in FIELDS: labels.set(f, row[f])
        g = {labels: labels, sum: 0}
        groups.set(copy(key), g)
    g.sum += row.value
// 6x for 20,000 rows in 1,000 groups by three texts; less when most rows start a new group
```

## seastar-012 — Stream output and input incrementally instead of materializing it whole

### Generic form
Before:
```text
function report(items, out):
    text = ""
    for it in items: text += format(it)      // the whole report in memory
    out.write(text)
```
After:
```text
function report(items, out):
    buf = ""
    for it in items:
        buf += format(it)
        if len(buf) >= 65536:
            out.write(buf)                   // a good place to let other work run, too
            buf = ""
    if len(buf) > 0: out.write(buf)
// 2.8-2.9x for 100,000 lines (2.4 MB), 1.8x for 100, where writing into the buffer without a temporary helps
// an error in the middle finds the first part already sent; write in blocks, not line by line
```

## seastar-013 — Make bulk operations work per chunk, not per element

### Generic form
Before:
```text
function drop_front(q, n):           // chunks of CHUNK items; n is at most the item count
    for i in 0..n:
        q.head += 1
        if q.head == CHUNK:
            recycle(pop_first(q.chunks))
            q.head = 0
```
After:
```text
function drop_front(q, n):
    while n >= CHUNK - q.head:       // whole chunks
        n -= CHUNK - q.head
        recycle(pop_first(q.chunks))
        q.head = 0
    q.head += n
// 33-100x; the cost follows the number of chunks
// items that need a destructor must still be visited one by one
```

## seastar-015 — Poll while busy, then switch sources to wake-up mode and sleep when idle

### Generic form
Before:
```text
function run(loop):
    while not loop.stopped:
        for s in loop.sources:
            poll_source(s)               // turns for ever, also when there is nothing to do
```
After:
```text
function run(loop):
    idle_since = now()
    while not loop.stopped:
        found = false
        for s in loop.sources:
            if poll_source(s):
                found = true
        if found:
            idle_since = now()
        else if now() - idle_since >= SPIN:   // 0 on a machine that is shared or saves power
            ready = true
            for s in loop.sources:
                if not arm_wakeup(s):    // false if something came in since the last look
                    ready = false
            if ready:
                sleep_until_woken(loop)  // returns at once if the wake-up has come already
            for s in loop.sources:
                disarm_wakeup(s)
            idle_since = now()
// timed: noticed after 0.1 us instead of 1-20 us while items come every 3 us, nearly no processor
// time when idle; at a gap of 30 us the spinning costs 78% of a core and gains little
```

## seastar-016 — Bound cooperative run time with a time quota, not a task count

### Generic form
Before:
```text
function run_slice(q):
    for i in 0..100:                     // 100 tasks take 10 us or 100 ms
        t = pop_front(q.tasks)
        if t == none:
            return
        run(t)
```
After:
```text
function on_slice_timer(q):              // set to 0.5 ms from now at the start of a slice
    store(q.stop, true)
function run_slice(q):
    store(q.stop, false)
    arm_timer(q, SLICE)
    repeat:
        t = pop_front(q.tasks)
        if t == none:
            break
        run(t)                           // a long task looks at q.stop itself, once per round
        if load(q.stop):                 // one load, no call to the clock
            break
    disarm_timer(q)                      // an idle thread must not be woken by it
// simulated, 20,000 tasks of 0.1 to 300 us: the longest slice 771 instead of 1214 us, 136 instead
// of 200 slices
```

## seastar-017 — Make the "time to yield" flag nearly free to set and to check

### Generic form
Before:
```text
function run_tasks(queue, deadline):
    while len(queue) > 0:
        run(pop_front(queue))
        if clock() >= deadline:              // 24 ns per read
            return
```
After:
```text
function run_tasks(queue, expired):          // a helper thread or a timer sets the flag
    while len(queue) > 0:
        run(pop_front(queue))
        if expired.value:                    // one relaxed load, predicted
            expired.value = false            // and arm the timer for the next time slice
            return
// 206-237x per check; matters for tasks shorter than about 1 us
// the flag needs a cache line of its own that only the timer writes
```

## seastar-018 — Check for preemption once per loop iteration or await, not at every step

### Generic form
Before:
```text
function sum_all(blocks):
    total = 0
    for b in blocks:
        for x in b:
            maybe_yield()                // a test at every step
            total += x
    return total
```
After:
```text
function sum_all(blocks):                // blocks: about 10 to 100 us of work each
    total = 0
    for b in blocks:
        for x in b:
            total += x
        if load(thread.need_yield):      // set by a timer; once in each round of the outer loop
            yield_now()
    return total
// counted, 50 blocks of 1,000 numbers: 50 instead of 50,000 tests; the inner loop can be vectorised
// again
```

## seastar-020 — Schedule task groups by proportional share with virtual runtime

### Generic form
Before:
```text
function pick(groups):
    for g in groups:
        if len(g.items) > 0:
            return g                         // the first group takes the whole machine
    return none
```
After:
```text
function pick(groups, state):                // g.runtime and state.floor start at 0
    best = none
    for g in groups:
        if len(g.items) > 0:
            if best == none or g.runtime < best.runtime:
                best = g
    if best != none:
        state.floor = max(state.floor, best.runtime)
    return best
function charge(g, used):                    // after each slice
    g.runtime += used / g.shares
function add_item(g, x, state):
    if len(g.items) == 0:                    // was idle: no credit for the time it slept
        g.runtime = max(g.runtime, state.floor)
    append(g.items, x)
// simulated, shares of 1,000 and 200: 5,000 and 1,000 slices of 6,000
// a group that slept starts at the floor, so it cannot claim the past
```

## seastar-021 — Give urgent and just-readied work a front-of-queue lane

### Generic form
Before:
```text
function wake(q, t):
    append(q.tasks, t)                   // behind 1,000 others, its data leaves the cache
```
After:
```text
function wake(q, t, urgent):             // urgent: frees memory, or takes a value just made ready
    if urgent:
        append(q.front, t)
        store(q.stop, true)              // long loops end their turn
    else:
        append(q.tasks, t)
function next(q):
    if len(q.front) > 0 and q.run < 16:  // not for ever: the others must go on, too
        q.run += 1
        return pop_front(q.front)
    q.run = 0
    if len(q.tasks) > 0:
        return pop_front(q.tasks)
    return pop_front(q.front)            // none if both are empty
// simulated, 1,000 tasks waiting: an urgent one starts after at most 4 other tasks instead of about
// 1,000, and the others go on even if urgent ones never stop
```

## seastar-022 — Carry the scheduling class across threads, shards and RPC automatically

### Generic form
Before:
```text
function call_other(w, f, x):
    send(w.inbox, {f: f, x: x})          // runs there in the default class
function run_message(w, m):
    m.f(m.x)
```
After:
```text
function call_other(w, f, x):
    send(w.inbox, {f: f, x: x, class: thread.class})   // the class of the caller goes along
function run_message(w, m):
    old = thread.class
    thread.class = m.class               // new tasks and further calls take it over
    m.f(m.x)
    thread.class = old
// counted, a call that makes another call on a third thread: both run in the class of the first
// caller, before both ran in whatever class was set there
// a refill of a cache that all classes share should get a class of its own
```

## seastar-026 — Push unavoidable preparatory work onto idle-priority threads

### Generic form
Before:
```text
function start_server(s):
    s.memory = map_memory(SIZE)          // the first touch of each page falls into a request
    serve(s)
```
After:
```text
function start_server(s):
    s.memory = map_memory(SIZE)
    s.stop = false
    start_thread(touch_pages, s, IDLE_PRIORITY)
    serve(s)                             // correct also where the helper has not been yet
function touch_pages(s):
    p = 0
    while p < SIZE and not load(s.stop):
        fetch_or(s.memory[p], 0)         // makes the page present and changes nothing, even if a
        p += PAGE                        // request writes to it at this moment
// simulated, 2,000 random schedules: no write of a request is lost; counted: a first touch costs a
// page fault, and those of pages the helper has reached no longer fall into requests
```

## seastar-027 — Bound every queue and make producers pay for overflow

### Generic form
Before:
```text
produce(item):
    while queue.is_full(): wait()
    queue.push(item)
```
After:
```text
produce(item):
    if queue.is_full():
        process(item)          // back-pressure without waiting
    else:
        queue.push(item)
// items may finish in a different order
```

## seastar-031 — Pay nothing for features that are off or data that is empty

### Generic form
Before:
```text
function export_metrics(histograms, out):
    for h in histograms:
        for i in 0..len(h.buckets):
            write_line(out, h.name, i, h.buckets[i])     // hundreds of lines of zeros
```
After:
```text
function export_metrics(histograms, out):
    for h in histograms:
        if h.count == 0:                     // never filled
            continue
        for i in 0..len(h.buckets):
            write_line(out, h.name, i, h.buckets[i])
// 9.5x when 90 of 100 histograms of 24 buckets are empty
// differs: an empty series is absent instead of zero, so alerts must accept missing data
```

## seastar-033 — Drop work that has already expired before doing it

### Generic form
Before:
```text
function drain(queue, now, results):
    while len(queue) > 0:
        r = pop_front(queue)
        answer = process(r)                  // also for callers that gave up long ago
        if r.deadline >= now:
            append(results, answer)
        else:
            append(results, "timeout")
```
After:
```text
function drain(queue, now, results):
    while len(queue) > 0:
        r = pop_front(queue)
        if r.deadline < now:
            append(results, "timeout")       // still an answer, but without the work
        else:
            append(results, process(r))
// 1.9x at 50% expired, 8x at 90%, no cost at 0%
// not for requests with side effects that already began
```

## seastar-034 — Compute only what the caller asked for

### Generic form
Before:
```text
function free_memory(allocator):
    s = collect_statistics(allocator)        // fills every field, behind a call
    return s.free_memory
```
After:
```text
function free_memory(allocator):
    return allocator.free_pages * PAGE_SIZE
// 8.3x against a snapshot over 24 size classes
// read a full snapshot when several fields have to agree with each other
```

## seastar-039 — Pack the discriminant into values the payload can never take

### Generic form
Before:
```text
result = { present: flag, position: word }
if result.present:
    use(result.position)
```
After:
```text
// stored = position + 1, so 0 is free to mean "absent"
result = stored word
if result != 0:
    use(result - 1)
```

## seastar-040 — Link metadata with 32-bit indices instead of pointers

### Generic form
Before:
```text
Descriptor:
  start      # 8-byte pointer
  committed  # 8-byte size
  key1, key2 # 16 bytes

start_of(d): return d.start
```
After:
```text
Descriptor:
  start_words   # 4 bytes: (start - address of d) / 8
  committed_kb  # 2 or 4 bytes, in page units
  key1          # key2 = rotate(key1, 13)

start_of(d): return address_of(d) + d.start_words * 8
```

## seastar-042 — Keep big objects off small stacks, and size stacks to their need

### Generic form
Before:
```text
function serve(connection):              // runs on a fiber with a stack of its own
    buffer = zeros(65536)                // in the frame, so every stack needs 256 KB
    n = receive(connection, buffer)
    return handle(buffer[0..n])
```
After:
```text
SHARED = zeros(65536)                    // one for each thread
function serve(connection):              // now 16 KB of stack are enough; measure the deepest call
    n = receive(connection, SHARED)
    return handle(SHARED[0..n])          // must not switch to another fiber while it uses the buffer
// timed: 1.7x faster to start and end a fiber, 1.3x faster to switch among 2,000, equal among 10
// 256 KB of addresses of which only a little was committed at first: 4x slower to start, because every
// new page faults
// keep a guard page below each stack: a small one that overflows destroys other data
```

## seastar-043 — Give each core a private heap and find a pointer's owner from its address

### Generic form
Before:
```text
release(p):
    lock(heap)
    push(heap.free, p)
    unlock(heap)
```
After:
```text
release(p):
    owner = address(p) >> OWNER_SHIFT
    if owner == my_core:
        push(heap[owner].free, p)        # plain memory
    else:
        atomic_push(heap[owner].inbox, p)
take():
    h = heap[my_core]
    if empty(h.free): h.free = atomic_exchange(h.inbox, empty)
    if empty(h.free): return NONE        # get a new chunk
    return pop(h.free)
```

## seastar-044 — Reduce the common allocation to a free-list pop, and let the rare cases fail into the slow path

### Generic form
Before:
```text
function take(size):
    lock(pool_mutex)
    c = size_class(size)
    if pool.free[c] == none:
        refill(pool, c)
    o = pool.free[c]
    pool.free[c] = o.next
    unlock(pool_mutex)
    return o
```
After:
```text
function take(t, size):                  // t: state of this thread; an empty state has empty lists,
    c = (size + 15) >> 4                 // so a new thread needs no test of its own
    if c < CLASSES:
        o = t.free[c]
        if o != none:                    // the usual case: no lock, one test
            t.free[c] = o.next
            return o
    return take_slow(t, size)            // large, empty list or first use; not inlined
function give(t, o):
    if o.owner != t:
        return give_foreign(o)           // goes to an atomic list of its owner
    o.next = t.free[o.class]
    t.free[o.class] = o
// counted, 5,000 random calls: 550 take the slow path; timed: 1.4-1.6 instead of 22-24 ns of the
// Windows allocator, 3.1-3.4 instead of 44-45 with 8 threads, 510-680 for a pool behind one lock
```

## seastar-045 — Use segregated size classes that keep internal waste bounded

### Generic form
Before:
```text
function class_size(n):                      // 16 < n: next power of two
    s = 16
    while s < n:
        s *= 2
    return s
```
After:
```text
function class_size(n):                      // 16 < n; four classes per doubling
    top = floor_log2(n - 1)
    step = 1 << (top - 2)
    return ceil(n / step) * step             // shifts and masks, no search
// sizes 17 to 8,016: 8.5% waste inside blocks against 35%
// computing it took 0.25-1.6 ns, a search through the list of sizes 8.7-9.3 ns
// differs by design: other sizes. More classes also mean more partly used pools
```

## seastar-046 — Size the slabs that feed each class from waste you can actually get

### Generic form
Before:
```text
function span_for(size):
    return max(4, ceil(size / PAGE))     // objects of 9 KB waste 7 of 16 KB
```
After:
```text
function span_for(size):                 // in pages; the page allocator can give only powers of two
    p = 1
    while p <= MAX_SPAN:
        n = floor((p * PAGE) / size)
        waste = p * PAGE - n * size
        if n >= 4 and waste * 8 <= p * PAGE:     // at most 1/8 lost
            return p
        p = p * 2
    return max(1, next_power_of_two(ceil(size / PAGE)))  // also when memory is tight
// counted, sizes from 8 bytes to 16 KB: 3.8% lost on average instead of 6.2%
```

## seastar-047 — Allocate large blocks from buddy spans, shrink in place, and fall back before failing

### Generic form
Before:
```text
function allocate(h, n):
    b = first_fit(h.free, n)             // walks a list, and freeing has to search the neighbours
    return b
```
After:
```text
function allocate(h, k):                 // 2^k pages; h.free[k]: set of addresses of free spans
    j = k
    while j <= h.max and len(h.free[j]) == 0:
        j += 1
    if j > h.max:
        return none
    at = take_any(h.free[j])
    while j > k:
        j -= 1
        add(h.free[j], at + (1 << j))    // the upper half stays free
    return at
function release(h, at, k):
    while k < h.max and has(h.free[k], at ^ (1 << k)):
        remove(h.free[k], at ^ (1 << k)) // the buddy differs in one bit
        at = at & ~(1 << k)
        k += 1
    add(h.free[k], at)
function shrink(h, at, k, want):         // gives the tail back, moves nothing
    while k > want:
        k -= 1
        add(h.free[k], at + (1 << k))
// counted, 50,000 random steps: at most 8 steps for each call, and all halves merge again when
// everything is free
```

## seastar-049 — Tag the pool, not each object

### Generic form
Before:
```text
function is_sampled(p):
    return header_of(p).sampled              // eight bytes in front of every object
```
After:
```text
function is_sampled(p):                      // sampled objects come from pages of their own
    return page_tag[p >> 12]                 // one byte per 4 KB page
// 2.3-3.3x when the objects take 80 MB, nothing when they fit in the cache
// and no header per object; each tag needs its own pools, so keep the tags few
```

## seastar-051 — Build output as a list of fragments that reference the data, but batch them

### Generic form
Before:
```text
function reply(items):
    out = buffer()
    for x in items:
        append_bytes(out, header(x))
        append_bytes(out, x.value)           // copies every payload
        append_bytes(out, "\r\n")
    return [out]
```
After:
```text
function reply(items):
    out = []                                 // pieces for one gather write
    small = buffer()                         // headers and separators, copied together
    for x in items:
        append_bytes(small, header(x))
        if len(x.value) < 200:
            append_bytes(small, x.value)     // cheaper to copy than to describe
        else:
            append(out, small)
            append(out, x.value)             // referenced: must not change until it is sent
            small = buffer()
        append_bytes(small, "\r\n")
    append(out, small)
    return out
// 4-5x for values of 1 KB, 40x or more for 20 KB; 0.85-1.4x for 100 bytes, hence the limit
```

## seastar-052 — Put variable-length tails and header headroom inside the object

### Generic form
Before:
```text
function make_packet(payload):
    return {fragments: [clone(payload)]}
function prepend(packet, header):
    insert_at(packet.fragments, 0, clone(header))    // an allocation per protocol layer
function content(packet):
    return join_fragments(packet.fragments)
```
After:
```text
function make_packet(payload):               // one allocation: free space, then the payload
    bytes = array(HEADROOM + len(payload))
    copy(bytes, HEADROOM, payload)
    return {bytes: bytes, start: HEADROOM}
function prepend(packet, header):            // HEADROOM >= all headers together
    assert(packet.start >= len(header))
    packet.start -= len(header)
    copy(packet.bytes, packet.start, header)
function content(packet):
    return packet.bytes[packet.start..len(packet.bytes)]     // contiguous
// 6x for 200 bytes with 3 headers
// when the space runs out, fall back to an extra fragment instead of the assert
```

## seastar-053 — Use a single-thread, intrusive refcount when objects never cross threads

### Generic form
Before:
```text
// block: {atomic strong, atomic weak, value}
function clone(p): atomic_add(p.strong, 1, relaxed); return p
function drop(p):
    if atomic_sub(p.strong, 1, release) == 1:          // returns the old count
        fence(acquire); destroy(p)
```
After:
```text
// block: {count, value}; every reference stays on the thread that made it
function clone(p): p.count += 1; return p
function drop(p):
    p.count -= 1
    if p.count == 0: destroy(p)
// 4.5x for a clone and a drop without any contention
// one copy that slips to another thread is a data race: enforce the rule by type or by a debug check
```

## seastar-054 — Remove the heap allocation from each operation on hot paths

### Generic form
Before:
```text
function send_one(out, x):
    list = [x]                           // made only because the function wants a list
    send_all(out, list, 0, 1)
function send_all(out, list, from, to):
    for i in from..to:
        append(out, list[i])
```
After:
```text
function send_one(out, items, i):        // items: where the value lives already
    send_all(out, items, i, i + 1)       // a view of one element
function send_all(out, list, from, to):
    for i in from..to:
        append(out, list[i])
// timed: 22 to 30x faster, 20 to 33 ns less for each call; the view must not outlive the value
```

## seastar-059 — Cap the size of any single allocation

### Generic form
Before:
```text
function add_all(q, items):
    for x in items:
        if q.count == len(q.data):
            q.data = grow(q.data, len(q.data) * 2)       // copies 64 MB, needs 128 MB in a row
        q.data[q.count] = x
        q.count += 1
function at(q, i):
    return q.data[i]
```
After:
```text
function add_all(q, items):                  // q.chunks starts empty, q.count at 0
    for x in items:
        if q.count == len(q.chunks) * CHUNK:
            append(q.chunks, array(CHUNK))   // CHUNK: a power of two, 128 KB of elements
        q.chunks[floor(q.count / CHUNK)][q.count % CHUNK] = x
        q.count += 1
function at(q, i):                           // one more load
    return q.chunks[floor(i / CHUNK)][i % CHUNK]
// longest append of 4M elements: 2.3-3.1 ms -> under 0.02 ms, and no big piece of memory
// slower otherwise: 0.85x for appending all, 0.5x for random reads
```

## seastar-060 — Decide explicitly whether freed memory is kept or returned

### Generic form
Before:
```text
function on_empty(q, chunk):
    free_memory(chunk)                   // a queue that goes 0, 1, 0, 1 allocates each time
```
After:
```text
function on_empty(q, chunk):
    if q.closing or q.spare != none:
        free_memory(chunk)
    else:
        q.spare = chunk                  // one, not all that were ever needed
function new_chunk(q):
    if q.spare != none:
        c = q.spare
        q.spare = none
        return c
    return allocate(CHUNK)
function close(q):
    q.closing = true
    if q.spare != none:
        free_memory(q.spare)
        q.spare = none
// counted, a queue that is filled and emptied 1,000 times: 1 allocation instead of 1,000, at most
// one chunk kept
```

## seastar-065 — Let caches use all free memory and evict on allocator pressure

### Generic form
Before:
```text
function insert(c, key, value):
    if c.size + size_of(value) > FIXED_LIMIT:    // memory next door may be free, or used up
        evict(c, size_of(value))
    add_entry(c, key, value)
```
After:
```text
function insert(c, key, value):
    add_entry(c, key, value)             // may use all that nobody else needs
function allocate(heap, n):
    if heap.free - n < LOW:
        want = HIGH - (heap.free - n)    // more than this one needs, so it stays rare
        for r in heap.reclaimers:        // asked in turn: caches, spare buffers
            if want <= 0:
                break
            want -= r.give_back(want)    // says how much it really gave; must not allocate
    if heap.free < n:
        return none
    heap.free -= n
    return take_memory(heap, n)
// simulated, others need most of the memory for a fifth of the time: 419 instead of 764 misses per
// 1,000, and 0 instead of 8 requests of the others fail
// memory that is shared with other programs of the machine needs a signal from the system instead
```

## seastar-067 — Take one snapshot for many readers, and rebuild metadata only when dirty

### Generic form
Before:
```text
function report(names):
    out = []
    for n in names:
        text = read_status()                 // produces the whole text for each value
        out.append(value_in(text, n))
    return out
```
After:
```text
function report(names):
    text = read_status()                     // one consistent snapshot per report
    out = []
    for n in names: out.append(value_in(text, n))
    return out
// 6.3x for 10 values from a source that formats 60 lines, 1.0x for one value
// 1.08x when reading is only a copy of the text: the search decides there
```

## seastar-074 — Keep dynamic dispatch off the hot path

### Generic form
Before:
```text
function run(tasks, backend):
    done = 0
    for t in tasks:
        if backend.need_yield(): break       // virtual call: the backend decides how to test
        done += t
    return done
```
After:
```text
// every backend publishes the same record {head, tail}; "yield" means head != tail
function run(tasks, monitor):
    done = 0
    for t in tasks:
        if volatile_load(monitor.head) != volatile_load(monitor.tail): break
        done += t
    return done
// 2.3-2.5x for 1,000 tiny tasks. Backends keep virtual calls for the rare steps (arm, reset)
// each backend must keep the shared layout: check it at compile time
```

## seastar-075 — State the facts the compiler cannot prove: noexcept, noreturn, removed dead checks

### Generic form
Before:
```text
class Address {
    constructor(host) { this.host = host; }
    copy() { copies.n += 1; return new Address(this.host); }
}
let q = hosts.map(h => new Address(h))
let grown = q.map(x => x.move ? x.move() : x.copy())
```
After:
```text
class Address {
    constructor(host) { this.host = host; }
    copy() { copies.n += 1; return new Address(this.host); }
    move() {                                 // declared as non-throwing
        let h = this.host;
        this.host = null;
        return new Address(h);
    }
}
let q = hosts.map(h => new Address(h))
let grown = q.map(x => x.move ? x.move() : x.copy())
```

## seastar-076 — Reduce generic state handling to byte copies and constructions the compiler can see through

### Generic form
Before:
```text
function copy(dst, src):             // tagged value: tag plus three words
    dst.tag = src.tag
    if src.tag == FULL: dst.words = src.words
    else if src.tag == SMALL: dst.words[0] = src.words[0]
```
After:
```text
function copy(dst, src):             // plain bytes only, 32 in all
    copy_fixed(dst, src, 32)         // constant size: one or two vector moves, no branch
// 6-7x with mixed tags, 1.1-1.7x when the tag is always the same
// only for types with no owner or destructor; also copies stale bytes of unused fields
```

## seastar-077 — Use cheap callable wrappers: inline storage, move-only, shared thunks, or no erasure

### Generic form
Before:
```text
struct Task: result; callback pointer
setCallback(f): task.callback = allocateAndConstruct(f)
```
After:
```text
struct Task: result; area[64]; invoke function
setCallback(f):
    if sizeOf(f) <= 64: target = constructAt(task.area, f)
    else: target = allocateAndConstruct(f)
    task.invoke = callerFor(f, target)
```

## seastar-078 — Batch calls to the same code for instruction-cache locality

### Generic form
Before:
```text
function serve(requests, stages):
    for r in requests:
        for f in stages:                 // each request pulls all the code through the cache
            f(r)
```
After:
```text
function serve(requests, stages):        // requests: those that wait now, at most 64
    for f in stages:
        for r in requests:
            if not r.failed:             // a stage may end a request early
                f(r)
// timed, stages of 32 functions, 64 requests: 164 instead of 276 ns for each request and stage
// with 32 stages, 164 instead of 190 to 215 with 8, the same with 2
// only if the requests do not depend on each other; the first one waits for the whole group
```

## seastar-080 — Give hot callers a narrow, specialized entry point

### Generic form
Before:
```text
function free_memory():
    s = collect_stats()                      // fills a record of 40 counters
    return s.free
```
After:
```text
function free_memory():
    return volatile_load(counters.free)      // reads the one field
// 2.3-2.9x for a snapshot of 40 counters in one array; more when they are spread over CPUs or modules
// use the snapshot when several values must belong together
```

## seastar-082 — Software-prefetch a batch of pointers ahead of processing

### Generic form
Before:
```text
for i in 0..n:
    sum += table.probe(q[i])
```
After:
```text
for i in 0..n:
    if i + D < n: prefetch(table.slot_address(q[i + D]))   // D tuned, here 8
    sum += table.probe(q[i])
```

## seastar-083 — Switch user-level contexts with register-only primitives

### Generic form
Before:
```text
fn switch_to(from, to) {
  from.registers = cpu.registers
  from.signal_mask = system_swap_mask(to.signal_mask)   // kernel, every time
  cpu.registers = to.registers
}
```
After:
```text
fn start(context, entry) {
  create_with_portable_routine(context, entry)          // kernel, once per stack
}
fn switch_to(from, to) {                                // same mask in all contexts
  from.registers = cpu.registers
  cpu.registers = to.registers
}
```

## seastar-085 — Accumulate in a wider type to take carry handling out of the inner loop

### Generic form
Before:
```text
function checksum(b):                // ones'-complement sum of 16-bit words; even length
    s = 0
    for i in 0..length(b) step 2:
        s += load_le16(b, i)
        if s > 0xFFFF: s = s - 0xFFFF          // end-around carry on every word
    return s
```
After:
```text
function checksum(b):                // length a multiple of 4 (pad with zeros)
    s = 0                            // unsigned 64-bit: room for 2^32 words
    for i in 0..length(b) step 4:
        s += load_le32(b, i)         // no carry test, so the loop vectorises
    while s > 0xFFFF:
        s = (s & 0xFFFF) + (s >> 16)           // fold once at the end
    return s
// 1.7-1.9x at 64 bytes, 8-26x from 4 KB
```

## seastar-086 — Avoid hidden temporaries in operators and idioms

### Generic form
Before:
```text
function sum_all(vectors):
    t = vectors[0]
    for k in 1..len(vectors): t = add(t, vectors[k])  // a new vector for every "+"
    return t
```
After:
```text
function sum_all(vectors):
    t = copy_of(vectors[0])                  // the only new vector
    for k in 1..len(vectors):
        for i in 0..len(t): t[i] += vectors[k][i]
    return t
// 2.8-2.9x for five vectors of 4 numbers, where the allocations dominate
// 1.03-1.08x for vectors of 1,024
```

## seastar-087 — Delete checks and fast paths that cannot matter

### Generic form
Before:
```text
t = clip(a + b, low, high)       // cannot exceed the range
u = clip(a - b, low, high)
level = clip(constant_expression, 0, 95)
```
After:
```text
assert low <= a + b <= high      // debug builds only
assert low <= a - b <= high
t = a + b
u = a - b
level = 95
```

## seastar-088 — Use bulk library calls where instrumentation would check every element

### Generic form
Before:
```text
function clear_stack(stack):             // in a test build every store is checked or not optimised
    for i in 0..length(stack):
        stack[i] = 0
```
After:
```text
function clear_stack(stack):
    fill_bytes(stack, 0)                 // one library call: checked once for the whole range
// timed: 93x faster in a build without optimisation (65 to 0.7 us for 128 KB), equal in a normal build
// not measured with an address checker, where each store costs a check as well
```

## seastar-089 — Keep the async result in one canonical slot; allocate only when something must wait

### Generic form
Before:
```text
function begin(io, x):
    s = {value: none, ready: false, then: none}      // shared block on the heap, for every result
    if io.has(x):
        s.value = io.take(x)
        s.ready = true
    else:
        io.wait(x, s)                    // sets the value and calls s.then later
    return s
function use(s, f):
    if s.ready:
        f(s.value)
    else:
        s.then = f
```
After:
```text
function begin(io, x):
    if io.has(x):
        return {value: io.take(x), wait: none}       // returned by value, no heap
    s = {then: none}
    io.wait(x, s)
    return {value: none, wait: s}
function use(r, f):
    if r.wait == none:
        f(r.value)
    else:
        r.wait.then = f
// timed: 18 to 23x faster when every result is there at once, 3.1 to 3.6x when 10% come later,
// 0.98 to 1.1x when all of them do
```

## seastar-090 — Run continuations of ready values inline; yield only at loop and await boundaries

### Generic form
Before:
```text
next():
    saveContext(); prepareSuspend()
    if channel.hasItem(): cancelSuspend(); restoreContext()
    else: suspend()
    return channel.take()
```
After:
```text
next():
    if channel.hasItem(): return channel.take()
    saveContext(); prepareSuspend()
    if channel.hasItem(): cancelSuspend(); restoreContext()   # raced
    else: suspend()
    return channel.take()
```

## seastar-091 — Combinators: check readiness first, build shared state only on the slow path

### Generic form
Before:
```text
function when_all(list):
    s = {left: len(list), results: filled(len(list), none), done: new_promise()}
    for i in 0..len(list):
        on_ready(list[i], s, i)          // one more object for each, also for those that are ready
    return s.done
```
After:
```text
function when_all(list):
    k = 0
    while k < len(list) and list[k].ready:
        k += 1
    if k == len(list):
        out = []
        for f in list:
            append(out, f.value)         // a value or an error, as in the slow way
        return ready_with(out)
    if len(list) == 1:
        return map_to_list(list[0])
    return when_all_slow(list)
// counted, 95% of the operations are ready at once, lists of 3: 7.2x fewer objects
// both ways must give errors in the same order: test them against each other
```

## seastar-092 — Remove async hops: fuse continuations, drop wrappers, de-futurize synchronous code

### Generic form
Before:
```text
function handle(queue, x, out):
    queue.later(() => parse_step(queue, x, out))
function parse_step(queue, x, out):
    y = parse(x)
    queue.later(() => check_step(queue, y, out))
function check_step(queue, y, out):
    z = check(y)
    queue.later(() => append(out, z))
```
After:
```text
function handle(queue, x, out):          // no step waits for anything: one task does all of them
    queue.later(() => all_steps(x, out))
function all_steps(x, out):
    append(out, check(parse(x)))
// timed with 4 short steps: 3.1 to 4.3x faster
// other tasks run in between less often: keep a split where the steps are long
```

## seastar-093 — Embed the wake-up record in memory that already exists

### Generic form
Before:
```text
function start_wait(object, kind):
    record = allocate({object: object, kind: kind})  // one for every wait
    register(record)
function on_wake(record):
    object, kind = record.object, record.kind
    release(record)
    handle(object, kind)
```
After:
```text
// at most one wait of each kind is open per object
// the object must live until all its waits have ended
function create():
    object = allocate(Object)
    for kind in 0..KINDS:                // the records are a part of the object
        object.records[kind] = {object: object, kind: kind}
    return object
function start_wait(object, kind):
    register(address_of(object.records[kind]))
function on_wake(record):
    handle(record.object, record.kind)
```

## seastar-094 — One reusable task per async loop, not one continuation per iteration

### Generic form
Before:
```text
function loop(queue, s):
    if s.i == s.n:
        s.finished = true
        return
    ready = step(s, s.i)
    s.i += 1
    if ready:
        run_now(() => loop(queue, s))    // a new continuation for every step
    else:
        queue.later(() => loop(queue, s))
```
After:
```text
function loop(queue, s):                 // s.task: one object, made once: () => loop(queue, s)
    while s.i < s.n:
        ready = step(s, s.i)
        s.i += 1
        if not ready or (s.i % 256 == 0 and s.i < s.n):  // let others run now and then
            queue.later(s.task)
            return
    s.finished = true
// timed for loops of 200 steps: 15 to 21x faster when each step waits, 16 to 20x when one in ten does
```

## seastar-095 — Wait for N operations with one continuation, starting from the last

### Generic form
Before:
```text
function wait_all(list, w):
    w.left = len(list)
    for f in list:
        f.waiter = w                     // one wake-up of w for each of them
function on_wake(w):
    w.left -= 1
    if w.left == 0:
        finish(w)
```
After:
```text
function wait_all(list, w):
    w.list = list
    on_wake(w)
function on_wake(w):                     // from the last to the first
    while len(w.list) > 0:
        f = w.list[len(w.list) - 1]
        if not f.ready:
            f.waiter = w                 // only this one
            return
        pop(w.list)                      // all that became ready meanwhile fall out here
    finish(w)
// counted, 32 operations that end in random order: 3.8 wake-ups instead of 32
// for one thread: with several, ready and waiter have to be tested and set in one step
```

## seastar-096 — Carry errors as values through async chains; never throw to convert

### Generic form
Before:
```text
function outer(x):
    try_call(() => inner(x), e => throw_error(wrap(e)))   // caught and thrown again at every level
    return LAST.value
```
After:
```text
function outer(x):                       // inner returns {ok, value, error} and never throws
    r = inner(x)
    if not r.ok:
        return {ok: false, value: none, error: wrap(r.error)}
    return r                             // the caller must look at ok: let the compiler warn if it does not
// timed over 4 levels: 0.96 to 1.4x without errors, 14 to 22x faster with 1% errors, 326 to 405x with 100%
```

## seastar-097 — Hand results along a chain by relinking, and run the successor next

### Generic form
Before:
```text
onStepDone(inner, outer):
    inner.setCallback(function(v): outer.complete(v))    # chain grows
```
After:
```text
onStepDone(inner, outer):
    if outer.hasCallback:
        inner.setCallback(outer.takeCallback())
    else:
        outer.forwardTo = inner       # later callbacks go to inner
# the state change must be atomic
```

## seastar-099 — Let nested coroutine frames live inside the caller (heap allocation elision)

### Generic form
Before:
```text
function outer(heap, x):                 // each asynchronous call puts its frame on the heap
    f = heap.new_frame()
    f.x = x
    f.a = inner(heap, x + 1)
    r = f.a ^ f.x
    heap.free(f)
    return r
function inner(heap, x):
    f = heap.new_frame()
    f.x = x * 3
    r = f.x + 1
    heap.free(f)
    return r
```
After:
```text
function outer(heap, x):                 // awaited at once and finished before the caller goes on:
    f = heap.new_frame()                 // the inner frame is a field of the outer one
    f.x = x
    f.a = inner_in(f, x + 1)
    r = f.a ^ f.x
    heap.free(f)
    return r
function inner_in(f, x):
    f.inner_x = x * 3
    return f.inner_x + 1
// timed for 5 nested calls whose frames all lie in the caller: 104 to 187x faster (115 to 201 ns before)
// Rust does this by itself unless a call is boxed; in C++ it depends on the compiler, so count allocations in a test
```

## seastar-100 — Amortize producer/consumer switches: buffered generators and direct transfer

### Generic form
Before:
```text
function next(g):                        // one switch to the producer for each item
    if g.done:
        return none
    x = g.resume()
    if x == none:
        g.done = true
    return x
```
After:
```text
function next(g):                        // g.buffer = [], g.at = 0 at the start
    if g.at == length(g.buffer):
        if g.done:
            return none
        g.buffer = []
        g.at = 0
        while length(g.buffer) < 16 and not g.done:      // runs inside the producer, without switches
            x = g.produce()
            if x == none:
                g.done = true
            else:
                append(g.buffer, x)
        if length(g.buffer) == 0:
            return none
    g.at += 1
    return g.buffer[g.at - 1]
// timed with 16 numbers: 8.1 to 15x faster than a switch for each
// up to 15 items are made too early: hand over a part of the buffer when the producer has to wait
```

## seastar-101 — Count the moves in generic plumbing

### Generic form
Before:
```text
function pass(layers, x):                // x: a large value
    for f in layers:
        x = f(copy_of(x))                // each layer takes the value and gives it back
    return x
```
After:
```text
function pass(layers, x):                // changed in place; the caller gives x away
    for f in layers:
        f(x)
    return x
// timed through 4 layers that are not inlined: 5.5 to 14x faster for 32 and 128 bytes, 12 to 19x for 512
// nobody may keep a reference to x while it is changed
```

## seastar-103 — Pay for generic code only where it is used: compile-time and instantiation diet

### Generic form
Before:
```text
// header: every file that uses it compiles the body again
generic fn format_core<CHAR>(buffer, pattern, args) { ... 500 lines ... }
```
After:
```text
// header
generic fn format_core<CHAR>(buffer, pattern, args) { ... }
extern template format_core<char>          // do not generate here
// library source file, compiled once
template format_core<char>
```

## seastar-104 — Shrink dependency fan-out: header diet and no static constructors

### Generic form
Before:
```text
fn build_user_file() {                    // needs only the names of the options
  let api = include("engine")            // options, function classes, kernels, registry
  return api.sort_options
}
```
After:
```text
fn build_user_file() {
  let api = include("options")           // plain settings, no other includes
  return api.sort_options
}
```

## seastar-105 — Partition state per core and communicate only by explicit messages

### Generic form
Before:
```text
function add(s, key, n):
    lock(s.mutex)                        // all threads share one map
    s.map[key] = (s.map[key] or 0) + n
    unlock(s.mutex)
```
After:
```text
function add(me, workers, key, n):       // each worker owns the keys with its number
    w = workers[hash(key) % len(workers)]
    if w == me:
        apply(me, key, n)                // no lock: nobody else touches this map
    else:
        send(w.inbox, {key: key, n: n})  // collected and sent in groups if no answer is needed
function turn(me):                       // often, also while its own work is long
    repeat:
        m = receive(me.inbox)            // none if it is empty
        if m == none:
            return
        apply(me, m.key, m.n)
function apply(me, key, n):
    me.map[key] = (me.map[key] or 0) + n
// timed, 4-12 threads, an update: one lock 144-185 ns, 64 parts with a lock each 9-24, owners
// 4.2-10 with a message each and 1.6-4.9 with 32 updates in a message
// a key that everybody uses keeps one worker busy; updates of several owners are not atomic
```

## seastar-106 — Batch cross-core messages so one index write publishes many items

### Generic form
Before:
```text
for v in items:
    ring.push(v)                     // one index write per item
```
After:
```text
producer:
    local.append(v)
    if local is full, or going idle:
        wait until the ring has room for local
        copy local into the ring slots
        store_release(tail, tail + local.size);  local.clear()
consumer:
    n = load_acquire(tail) - head
    copy n items out;  store_release(head, head + n)
    process the n copies
```

## seastar-110 — One single-producer/single-consumer ring per pair of cores

### Generic form
Before:
```text
function send(cores, from, to, x):
    lock(cores[to].mutex)                    // all senders meet here
    append(cores[to].inbox, x)
    unlock(cores[to].mutex)
```
After:
```text
function send(rings, from, to, x):           // rings[to][from]: one writer, one reader
    q = rings[to][from]
    if q.write - load_acquire(q.read) == len(q.slots):
        return false                         // full: keep x in a list on this side
    q.slots[q.write % len(q.slots)] = x
    store_release(q.write, q.write + 1)      // no compare-and-swap anywhere
    return true
function receive(rings, me):                 // polls one ring per core
    n = 0
    for q in rings[me]:
        end = load_acquire(q.write)
        while q.read < end:
            x = q.slots[q.read % len(q.slots)]
            store_release(q.read, q.read + 1)
            handle(x)
            n += 1
    return n
// 8x with three senders (55-61 ns -> 7-8 ns per item)
// memory and polling grow with the square of the number of cores
```

## seastar-112 — Asymmetric memory barriers: keep the frequent side fence-free

### Generic form
Before:
```text
reader():                       rare():
    slot = p                        retired = unlink()
    fullFence()                     fullFence()
    if shared == p: use(p)          if no slot == retired: free(retired)
```
After:
```text
reader():                       rare():
    slot = p                        retired = unlink()
    compilerBarrier()               barrierOnAllThreads()
    if shared == p: use(p)          if no slot == retired: free(retired)
```

## seastar-117 — Batch I/O submissions and completion accounting per loop iteration, but bound the delay

### Generic form
Before:
```text
function start_io(q, r):
    submit(q.ring, [r])                  // a system call per request
```
After:
```text
function start_io(q, r):
    append(q.waiting, r)
    if len(q.waiting) >= 64:
        send_off(q)
function send_off(q):                    // at the end of each loop pass, before any sleep
    if len(q.waiting) > 0:
        submit(q.ring, q.waiting)
        q.waiting = []
// counted: 1 call per pass or per 64 requests instead of 1 per request
// a request waits until the end of the pass: send a lone urgent one at once
```

## seastar-119 — Cap in-flight device requests at the knee, sized by Little's law

### Generic form
Before:
```text
function request(d, r):
    start_on_device(r)                   // hundreds at once: they queue inside the device
function on_done(d, r):
    r.finish()
```
After:
```text
function request(d, r):                  // d.running starts at 0; d.fg and d.bg are queues
    if r.urgent:
        append(d.fg, r)
    else:
        append(d.bg, r)
    fill(d)
function on_done(d, r):
    d.running -= 1
    fill(d)                              // first, so that the device does not run dry
    r.finish()
function fill(d):                        // LIMIT: requests per second * seconds per request
    while d.running < LIMIT and len(d.fg) + len(d.bg) > 0:
        if len(d.fg) > 0:
            r = pop_front(d.fg)          // passes everything that still waits here
        else:
            r = pop_front(d.bg)
        d.running += 1
        start_on_device(r)
// simulated, bursts of 80 behind 4 parallel units: urgent requests wait 14 instead of 79 on average
// the bulk requests take as long as before; a LIMIT that is too low leaves the device idle
```

## seastar-122 — Read completions straight from the shared ring; skip the syscall

### Generic form
Before:
```text
function reap(r, out):
    n = system_call_get_events(r, out)   // also when nothing has finished
    return n
```
After:
```text
function reap(r, out):                 // r: ring shared with the kernel; only this thread takes from it
    head = r.head                        // nobody else writes it; SIZE: a power of 2
    tail = load_acquire(r.tail)          // the events before tail are complete
    n = 0
    while head != tail and n < MAX:
        append(out, r.events[head % SIZE])
        head = (head + 1) & 0xffffffff
        n += 1
    if n > 0:
        store_release(r.head, head)      // once: now the kernel may use the places again
    return n
// simulated with random schedules: every event once and in order; no system call instead of 1 for
// each look
// check the version of the ring first, and keep the system call for kernels with another layout
```

## seastar-124 — Keep the disk busy ahead of the consumer, and adapt the depth to how it consumes

### Generic form
Before:
```text
function visit(f, blocks):               // too deep for a slow consumer, or not deep enough
    asked = 0
    window = []
    for i in 0..len(blocks):
        while asked < len(blocks) and len(window) < DEPTH:
            append(window, start_read(f, blocks[asked]))
            asked += 1
        handle(finish_read(pop_front(window)))
```
After:
```text
function visit(f, blocks):
    depth = 1
    calm = 0                             // blocks in a row that were there in time
    asked = 0
    window = []
    for i in 0..len(blocks):
        while asked < len(blocks) and len(window) < depth:
            append(window, start_read(f, blocks[asked]))
            asked += 1
        r = pop_front(window)
        if is_done(r):
            calm += 1
            if calm == 32:
                depth = max(1, depth - 1)    // slowly down
                calm = 0
        else:
            depth = min(depth * 2, MAX_DEPTH)    // the consumer has to wait: fast up
            calm = 0
        handle(finish_read(r))
// simulated against a depth of 8: 1.7x for a fast consumer, 1.0x for a slow one with 4 buffers, not 8
// a fixed depth is simpler if the speed of the consumer is known
```

## seastar-125 — Shape requests to the device: real alignment, saturation length, maximum size

### Generic form
Before:
```text
function read_range(d, offset, n):
    for p in 0..ceil(n / 4096):
        submit_read(d, offset + p * 4096, 4096)     // a fixed guess
```
After:
```text
function read_range(d, offset, n):       // d.align: asked from the device; d.best: size at which
                                         // the measured throughput stops growing; d.max: its limit
    size = min(d.best, d.max) / d.align * d.align          // both are at least d.align
    pos = offset / d.align * d.align     // whole numbers: rounded down
    end = (offset + n + d.align - 1) / d.align * d.align
    while pos < end:
        k = min(size - pos % size, end - pos)       // later requests start at multiples of size
        submit_read(d, pos, k)
        pos += k
// timed, NVMe, not cached, one request at a time: 0.2 GB/s with 4 KB, 5.6-6 GB/s with 4 MB; with 8
// at a time 7 GB/s from 256 KB on
// larger requests delay the small ones that wait behind them
```

## seastar-126 — Do not read what you will throw away

### Generic form
Before:
```text
function skip(s, n):
    while n > 0:
        b = read_some(s, min(n, 65536))  // reads it all, only to drop it
        if len(b) == 0:
            return
        n -= len(b)
```
After:
```text
function skip(s, n):                     // s.buf: read but not used; s.at: file position behind it
    k = min(n, len(s.buf))
    drop_front(s.buf, k)
    n -= k
    if n >= FAR:                         // e.g. 256 KB: a seek that is worth it
        s.at = min(s.at + n, s.size)
        return
    while n > 0:
        b = read_some(s, min(n, 65536))
        if len(b) == 0:
            return
        n -= len(b)
// counted, one skip in five is long: 2.4x fewer bytes read
// a compressed stream cannot seek: there it has to read
```

## seastar-127 — Share one device across threads without a coordinator: lock-free token rovers

### Generic form
Before:
```text
function try_start(p, cost, now):        // all threads fight for this lock
    lock(p.mutex)
    p.tokens = min(BURST, p.tokens + ((now - p.last) * RATE))
    p.last = now
    ok = p.tokens >= cost                // nobody keeps the order here
    if ok:
        p.tokens -= cost
    unlock(p.mutex)
    return ok
```
After:
```text
function take_place(p, cost):            // p.taken starts at 0, p.released at BURST
    return fetch_add(p.taken, cost) + cost   // one atomic step: my place in the line
function may_start(p, place, now):       // poll it; first come, first served
    last = load(p.last)
    if now - last >= STEP and compare_exchange(p.last, last, now):
        room = load(p.taken) + BURST - load(p.released)      // unused time is not saved up
        fetch_add(p.released, min((now - last) * RATE, max(room, 0)))
    return place <= load(p.released)
// 8 threads: 6x (360 ns -> 60 ns); one thread: 1.9x
// a place that is taken has to be used: a caller who gives up holds up nobody but wastes its cost
```

## seastar-128 — Ask the kernel not to block, and retry elsewhere when it would

### Generic form
Before:
```text
function read(loop, file, at, n):
    return system_read(file, at, n)      // stops the whole loop if the data is not in memory
```
After:
```text
function read(loop, file, at, n, done):
    r = system_read_no_wait(file, at, n)
    if r != "would wait":
        done(r)                          // data, or the end of the file
        return
    loop.helper.run(system_read, [file, at, n], done)    // a thread that may wait
// simulated for 1,000 reads of which 5 % need the disk, 0.1 ms each: the loop stops for 0 instead of 5 ms
// if nearly everything needs the disk, the first attempt is wasted: go to the helper directly
```

## seastar-131 — Know where the filesystem serialises, and serialise those operations yourself

### Generic form
Before:
```text
function submit(file, op):
    file.system.start(op)                // a write past the end waits in the system for all others: this thread stops
```
After:
```text
function submit(file, op):               // file.running, file.alone: 0 and false; file.queue: empty
    append(file.queue, op)
    start_what_can_start(file)
function start_what_can_start(file):
    while length(file.queue) > 0 and not file.alone:
        op = file.queue[0]               // strictly in order: nobody starves
        alone = op.kind == "sync" or (op.kind == "write" and op.at + op.size > file.size)
        if alone and file.running > 0:
            return
        file.queue.shift()
        file.running += 1
        file.alone = alone
        file.system.start(op)
function on_done(file, op):
    file.running -= 1
    file.alone = false
    if op.kind == "write":
        file.size = max(file.size, op.at + op.size)
    start_what_can_start(file)
// simulated for 200 mixed operations: the system never has to hold one back
// only for file systems that lock in this way
```

## seastar-133 — Throttle on a smoothed dispatch/completion ratio, not an instantaneous one

### Generic form
Before:
```text
function cost(io):
    if io.started - io.finished > 100:   // a short burst is enough
        return 10
    return 1
```
After:
```text
function every_tick(io):                 // io.ratio: 1 at the start
    if io.finished_now > 0:
        io.ratio = 0.95 * io.ratio + 0.05 * (io.started_now / io.finished_now)
    else if io.started_now > 0:
        io.ratio = 0.95 * io.ratio + 0.05 * 2
    io.started_now, io.finished_now = 0, 0
function cost(io):
    if io.ratio > 1.1:
        return 1 + (io.ratio - 1.1) * 10 // rises slowly with the overload
    return 1
// simulated: a burst in one tick leaves the cost at 1; a disk that finishes half of what is started raises it to 10
```

## seastar-136 — Steer each connection to the core that owns its state

### Generic form
Before:
```text
function connect(core, server):
    return open_tcp(core.address, any_port(), server)    // answers arrive at whatever core the card picks
```
After:
```text
function connect(core, server):          // the card picks by a hash of addresses and ports: compute it before
    port = core.next_port
    while card_hash(server, core.address, port) % CORES != core.id:
        port += 1                        // about as many tries as there are cores
        if port > 65535:
            port = 1024
    core.next_port = port + 1
    if core.next_port > 65535:
        core.next_port = 1024
    return open_tcp(core.address, port, server)
CORES = 8
// simulated with 8 cores: no packet changes the core instead of about 7 of 8
// needs the key and the table of the card; spread can be uneven when there are few connections
```

## seastar-138 — Push per-byte and per-packet work to the NIC

### Generic form
Before:
```text
function send(card, data):
    for i in 0..length(data) step 1448:
        p = data[i..min(i + 1448, length(data))]
        card.send(header(i, p), p, checksum(p))  // reads every byte
```
After:
```text
function send(card, data):               // card.can_cut: asked at the start
    size = 1448
    if card.can_cut:
        size = 64 * 1024 - 100           // one header; the card cuts, numbers and adds the checksums
    for i in 0..length(data) step size:
        p = data[i..min(i + size, length(data))]
        if card.can_cut:
            card.send_and_cut(header(i, p), p, 1448)
        else:
            card.send(header(i, p), p, checksum(p))
// counted for 1 MB: 16 instead of 691 packets on the way through the program, and no byte read
// recordings of the traffic then show packets that never existed on the line
```

## seastar-142 — Frame RPC messages for the host, not for tradition

### Generic form
Before:
```text
function send_call(c, id, args):
    body = pack(args)
    c.write(big_endian(id))              // three small packets, or a wait for Nagle's algorithm
    c.write(big_endian(length(body)))
    c.write(body)
```
After:
```text
function send_call(c, id, args):         // on connect: no delay for small packets
    m = make_buffer(8 + packed_size(args))
    put_u32(m, 0, length(m) - 8)         // length first: the reader takes the rest in one call
    put_u32(m, 4, id)                    // low byte first, fixed in the protocol: what nearly all machines use
    pack_into(m, 8, args)
    c.write(m)
// counted: 1 instead of 3 writes, 1 instead of 2 blocks of memory
```

## seastar-146 — Cut notifications and cache contention on producer/consumer rings

### Generic form
Before:
```text
function push(q, x):                     // one producer; the ring has room
    q.ring[q.tail.value % SIZE] = x
    store(q.tail, q.tail.value + 1)
    kick(q)                              // an interrupt or a system call for each item
function run(q):
    while keep_running(q):
        wait_for_kick(q)
        take_all(q)
```
After:
```text
function push_all(q, items):             // q.tail, q.head and q.wake_at start at 0
    old = q.tail.value
    n = old
    for x in items:
        q.ring[n % SIZE] = x
        n += 1
    store(q.tail, n)
    w = load(q.wake_at)                  // after the store, never before it
    if w >= old and w < n:               // it wants to hear about one of these
        kick(q)
function run(q):                         // the consumer
    while keep_running(q):
        while load(q.tail) != q.head:
            take(q, q.ring[q.head % SIZE])
            q.head += 1
        store(q.wake_at, q.head)         // "wake me for the item with this number"
        if load(q.tail) == q.head:       // looks once more: it may have come just before
            wait_for_kick(q)             // a kick that came earlier is remembered
// simulated at 90% load: 11x fewer kicks; an idle consumer still gets one for each item
// the stores and loads of tail and wake_at must be sequentially consistent, or one gets lost
```

## seastar-147 — Size packet buffer pools by role, and refill in batches

### Generic form
Before:
```text
function make_pools(card):
    pool = make_pool(4096)
    return {receive: pool, send: pool}   // a slow receiver takes the buffers away from the sender
function on_free(card, buffer):
    card.give(buffer)                    // a write to the card for each
```
After:
```text
function make_pools(card):               // how many are held at once: ring + bursts + what the program keeps
    return {receive: make_pool(card.receive_ring * 2 + 1024), send: make_pool(card.send_ring + 256)}
function on_free(card, buffer):
    append(card.free, buffer)
    if length(card.free) >= 64:
        card.give_many(card.free)        // one write to the card
        card.free = []
// counted for 6,400 packets: 100 instead of 6,400 writes to the card
// sizes are guesses: count how often a pool runs dry
```

## seastar-149 — Delay ephemeral port choice until connect

### Generic form
Before:
```text
function connect_from(address, server):
    s = open_tcp()
    s.bind(address, 0)                   // picks a port that is free for all servers at once
    s.connect(server)
    return s
```
After:
```text
function connect_from(address, server):
    s = open_tcp()
    if address != ANY:                   // without a wish there is no need to bind
        s.set("bind address, no port", true)     // Linux; go on if it is unknown
        s.bind(address, 0)
    s.connect(server)                    // now the port only has to be free for this server
    return s
ANY = "0.0.0.0"
// simulated with 28,000 ports and 3 servers: 84,000 instead of 28,000 connections at the same time
```

## seastar-150 — Use standard precomputed crypto parameters

### Generic form
Before:
```text
function on_start(tls):
    tls.dh = generate_dh_group(2048)     // searches for a large prime with certain properties
```
After:
```text
function on_start(tls):
    tls.dh = "ffdhe2048"                 // a group from a standard (RFC 7919), part of the library
// measured with OpenSSL: under 0.1 ms instead of 2 to 52 seconds
// better still, elliptic curves; never use a group that nobody has checked
```

## seastar-151 — Build each protocol element once, and skip bodies that cannot exist

### Generic form
Before:
```text
function reply(conn, request, r):
    conn.log(r.version + " " + r.status + " " + r.reason)
    conn.write(r.version + " " + r.status + " " + r.reason)
    conn.write("\r\n")
    conn.write(r.body)
```
After:
```text
function reply(conn, request, r):
    line = r.version + " " + r.status + " " + r.reason
    conn.log(line)
    out = line + "\r\n"
    if has_body(request, r):
        out = out + r.body
    conn.write(out)
function has_body(request, r):
    return request.method != "HEAD" and r.status >= 200 and r.status != 204 and r.status != 304
// counted: 1 instead of 3 writes, the line is built once
// different on purpose: no body where the protocol allows none; the reader needs the same rule
```

## seastar-153 — Detect event-loop stalls cheaply, and capture where they happen

### Generic form
Before:
```text
function loop(tasks):
    while not tasks.is_empty():
        tasks.next().run()               // one that runs for 300 ms delays all others, and nobody knows which
```
After:
```text
function loop(tasks, watch):
    while not tasks.is_empty():
        watch.count += 1                 // all that it costs
        tasks.next().run()
function on_signal(watch):               // timer of this thread, every 25 ms of its processor time
    if watch.count != watch.seen:
        watch.seen = watch.count         // something has finished since: fine
        return
    if watch.reported != watch.count:    // still the same task: once for each
        watch.reported = watch.count
        write_stack_addresses()          // no allocation, no lock: this interrupts anything; names later
// simulated for 1,000 tasks of which one runs for 300 ms: exactly that one is reported
```

## seastar-154 — Sample allocations instead of tracking each one

### Generic form
Before:
```text
for each allocation of size s:
    lock; records.append(details); unlock
```
After:
```text
for each allocation of size s:
    left = thread_local_left - s
    if left >= 0:
        thread_local_left = left         // the usual case: subtract and test
    else:
        thread_local_left = -ln(random in (0, 1]) * MEAN_BYTES
        lock; records.append(details); unlock
```

## seastar-155 — Use tracepoints that cost almost nothing when disabled

### Generic form
Before:
```text
function handle(t, req):
    if t.on:
        append(t.lines, "read " + text(req.id) + " offset " + text(req.offset))
    return req.offset + 1
function show(t):
    return t.lines
```
After:
```text
POINTS = ["read %1 offset %2"]           // texts are fixed when the program is built
function handle(t, req):
    if t.on:                             // off: a load, a test, a branch that is always predicted
        append(t.records, [0, req.id, req.offset])    // on: numbers only
    return req.offset + 1
function show(t):                        // in the tool that reads the trace
    out = []
    for r in t.records:
        append(out, fill_in(POINTS[r[0]], r[1], r[2]))
    return out
// timed: off the same as any other test of a flag; on 92 to 105x faster than making the text
```

## seastar-156 — Export metrics incrementally; never build the whole report in one go

### Generic form
Before:
```text
function export_all(families, out):
    text = []
    for f in families:
        for s in f.series:
            append(text, format(s))
    write_to(out, text)                  // the whole report in memory, and nothing else runs meanwhile
```
After:
```text
function export_all(families, out):
    for f in families:
        text = []
        for s in f.series:
            append(text, format(s))
        write_to(out, text)              // the stream has a buffer of fixed size
        yield_if_needed()                // other tasks; families must not be removed meanwhile
// counted, 200 families of 1 to 100 series: 108x less text in memory at once
// values of different families are from slightly different times
```

## seastar-157 — Make the per-series export path allocation-free and do repeated work once

### Generic form
Before:
```text
function export_all(series, out):
    for s in series:
        labels = []
        for l in s.labels:
            append(labels, l[0] + "=\"" + escaped(l[1]) + "\"")
        append(out, s.name + "{" + join(labels, ",") + "} " + text(s.value) + "\n")
```
After:
```text
function make_series(name, labels):      // once; keep: the text that never changes
    parts = []
    for l in labels:
        append(parts, l[0] + "=\"" + escaped(l[1]) + "\"")
    return {head: name + "{" + join(parts, ",") + "} ", value: 0, used: false}
function export_all(series, out):        // out: a growing buffer of bytes
    for s in series:
        if s.used:                       // on purpose: a series that never counted is left out
            append(out, s.head)
            append(out, text(s.value))
            append(out, "\n")
// timed: 22 to 69x faster than a string for each line, 1.8 to 3.3x of it from the labels alone;
// with 90% unused series left out 270 to 312x. Alerts that expect a 0 must know about that
```
