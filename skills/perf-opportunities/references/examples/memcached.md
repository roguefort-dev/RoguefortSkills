# Before/after examples for memcached cards (35 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## memcached-NNN /{p=1;print;next} /^## /{p=0} p' memcached.md

## memcached-001 — Replace a general-purpose map with a purpose-built hash table on your own memory

### Generic form
Before:
```text
function find(map, key):
    return map.get(key)                      // a general library map with a strong hash
```
After:
```text
function find(heads, objects, key):          // heads: a power of two, at least one per object
    i = heads[mix(key) & (len(heads) - 1)]   // index of the first object, -1 at the end
    while i != -1:
        if objects[i].key == key: return objects[i]
        i = objects[i].next                  // the link is a field of the object
    return null
// 5.4x at 1,048,576 integer keys, 7.5-7.8x at 4,096, 10x at 64; all lookups hit
// most of it is the cheap hash: a library map with a fast hash comes close; not for hostile keys
```

## memcached-003 — Pre-size structures when the final size is known, and switch growth off

### Generic form
Before:
```text
table = growable(initial_capacity)
for item in items:
    if table.full(): table.grow_and_move()   # copies everything so far
    table.insert(item)
```
After:
```text
table = with_capacity(expected_count)
for item in items:
    table.insert(item)                   # no growth on this path
# export the fill level: a low estimate must be noticed
```

## memcached-005 — Represent small option sets as a bitmask built during the scan

### Generic form
Before:
```text
function wanted(flags, queries):             // flags: the option letters of one request
    n = 0
    for q in queries:
        for c in flags:
            if c == q:
                n += 1
                break
    return n
```
After:
```text
function wanted(flags, queries):             // letters "A" (65) to "z" (122): under 64 values
    mask = 0                                 // 64-bit; built while the request is split
    for c in flags: mask |= 1 << (c - 65)
    n = 0
    for q in queries: n += (mask >> (q - 65)) & 1
    return n
// 3.8-6.1x with 8 queries for 1 to 6 flags
// about a tie (0.93-1.2x) with a single query
```

## memcached-008 — Replace timers with on-access evaluation of time-based state

### Generic form
Before:
```text
function on_tick(c, now):
    for e in c.entries:
        if e.deadline <= now: e.alive = false
function get(c, k):
    if c.entries[k].alive: return c.entries[k].value
    return none
```
After:
```text
function get(c, k, now):                     // no work per tick
    if c.entries[k].deadline > now: return c.entries[k].value
    return none
// 1,024 entries: 165-200x with 8 reads per tick, 2.3-3x with 1,024
// entries that are never read keep their memory: add eviction or a slow background sweep
```

## memcached-009 — Invalidate everything in O(1) with a cutoff timestamp or generation number

### Generic form
Before:
```text
on clear():
    for i in 0..n: slot[i] = empty       // O(n)
on access(i):
    use(slot[i])
```
After:
```text
on clear():
    generation += 1                      // O(1)
on access(i):
    if slot[i].generation != generation:
        slot[i] = empty; slot[i].generation = generation
    use(slot[i])
// a plain clear is faster when most slots are used each round
```

## memcached-013 — Classify a request up front and take the cheapest path that satisfies it

### Generic form
Before:
```text
function get(item, options):                 // options: list of one-letter flags
    lock(item)
    result = apply_options(item, options)
    unlock(item)
    return result
```
After:
```text
function get(item, options):
    heavy = false
    for o in options:
        heavy = heavy or o in MUTATING
    if not heavy:
        return apply_options(item, options)  // reference count or version check instead of the lock
    lock(item)
    result = apply_options(item, options)
    unlock(item)
    return result
// 1.35x on one thread with 95% plain reads; more when threads compete for the same item
// an option missing from MUTATING would change the item without the lock
```

## memcached-018 — Record hot-path side effects in a lossy per-thread buffer and replay them in bulk

### Generic form
Before:
```text
function on_hit(cache, e):
    cache.lock.acquire()
    move_to_front(cache, e)
    cache.lock.release()
```
After:
```text
function on_hit(ring, e):                 // one ring per thread, one writer, one reader
    if ring.tail - ring.head == len(ring.slots): return       // full: drop the hint
    ring.slots[ring.tail % len(ring.slots)] = e
    ring.tail += 1                        // release store
function replay(cache, ring):             // background thread, every few milliseconds
    end = ring.tail
    cache.lock.acquire()
    for i in ring.head..end: move_to_front(cache, ring.slots[i % len(ring.slots)])
    cache.lock.release()
    ring.head = end
// time in the request only: 8x for one thread, 52-69x for 4; the replay runs elsewhere
// for hints that may be lost; a buffered entry has to be kept alive until the replay
```

## memcached-020 — Batch deferred actions into a periodic sweep instead of a timer per item

### Generic form
Before:
```text
function later(timers, due, action):
    heap_insert(timers, due, action)      // a timer of its own for each action
function on_timer(timers, now):
    while len(timers) > 0 and timers[0][0] <= now: run(heap_remove_first(timers))
```
After:
```text
function later(list, due, action):
    append(list, [due, action])
function sweep(list, now):                // one coarse timer, for example each second
    k = 0
    for x in list:
        if x[0] <= now: run(x)
        else:
            list[k] = x; k += 1
    truncate(list, k)
// 2,000 actions, five sweeps: 8.6-8.7x
// actions run up to one period late and not in order of time; bound the work of one sweep
```

## memcached-024 — Gate optional per-object fields behind a presence bit

### Generic form
Before:
```text
function store(key, value, flags):
    r = []
    append_u32(r, flags)                     // 0 for nearly every item, yet always 4 bytes
    append(r, len(key))
    append_bytes(r, key)
    append_bytes(r, value)
    return r
function flags_of(r):
    return read_u32(r, 0)
```
After:
```text
function store(key, value, flags):
    r = []
    if flags != 0:
        append(r, HAS_FLAGS)
        append_u32(r, flags)
    else:
        append(r, 0)
    append(r, len(key))
    append_bytes(r, key)
    append_bytes(r, value)
    return r
function key_at(r):                          // the only place that knows the offsets
    if (r[0] & HAS_FLAGS) != 0:
        return 5
    return 1
function flags_of(r):
    if (r[0] & HAS_FLAGS) != 0:
        return read_u32(r, 1)
    return 0                                 // absent means the default
// 3 bytes less per item without flags, 1 more with them; the time of a read stays the same
// every reader must go through key_at: one place with the old offset reads garbage
```

## memcached-026 — Store large objects as a chain of bounded chunks

### Generic form
Before:
```text
function store(slab, value):
    b = allocate(slab, class_for(len(value)))            // classes up to the largest value
    copy_into(b, 0, value, 0, len(value))
    return b
```
After:
```text
function store(slab, value):                 // CHUNK: the largest class, for example 512 KB
    first = none
    last = none
    pos = 0
    while pos < len(value) or first == none:
        n = min(CHUNK, len(value) - pos)
        c = {data: allocate(slab, class_for(n)), size: n, next: none}
        copy_into(c.data, 0, value, pos, n)  // the last chunk takes a smaller class
        if first == none:
            first = c
        else:
            last.next = c
        last = c
        pos += n
    return first                             // small values: one chunk, no extra hop
// saves the classes above CHUNK and their half-empty pages; small values are stored as before
// a reader of a large value needs a loop or a gathered write, one step per chunk
```

## memcached-041 — Carve small objects out of the large pooled buffers

### Generic form
Before:
```text
function get_response(pool):
    return zeroed(malloc(RESPONSE_SIZE))
function release(pool, r):
    free(r)
```
After:
```text
function get_response(pool):                 // pool.free: bundles with a free slot, [] at the start
    if len(pool.free) == 0:
        append(pool.free, {memory: take_buffer(), mask: (1 << SLOTS) - 1, listed: true})
    b = pool.free[len(pool.free) - 1]        // one 16 KB network buffer holds SLOTS objects
    i = lowest_bit(b.mask)
    b.mask = b.mask xor (1 << i)
    if b.mask == 0:
        pop(pool.free)
        b.listed = false
    return {bundle: b, slot: i}              // reset the header fields only, not the whole object
function release(pool, r):
    r.bundle.mask = r.bundle.mask | (1 << r.slot)
    if not r.bundle.listed:
        append(pool.free, r.bundle)
        r.bundle.listed = true
// 11x with 100 responses of 160 bytes alive
// a bundle whose slots are all free can go back to the buffer pool; one straggler keeps it
```

## memcached-045 — Choose when to carve a fresh page: lazy bump pointer or one-time pre-split

### Generic form
Before:
```text
addPage(page):
    for i in 0..CAP: push(free, page + i*ITEM)    # touches every item
take():
    return pop(free)                              # NONE when empty
```
After:
```text
addPage(page):                  # called only when carved == CAP
    current = page; carved = 0
take():
    if free is not empty: return pop(free)
    if carved == CAP: return NONE
    item = current + carved*ITEM
    carved += 1
    return item
# initially carved = CAP; an extra test per take, no page pre-touch
```

## memcached-049 — Don't zero memory that is already zero, but do wipe memory that might not be

### Generic form
Before:
```text
p = allocate(n)
fill(p[0..n], 0)                             // writes every page
```
After:
```text
p = allocate_zeroed(n)                       // large blocks come from the system already zeroed
// 1 MB: 7x when a sixteenth of it is used, 1.5-1.7x when one byte per page is touched; 64 MB: 16x and 1.3x
// 4 KB: 0.85-0.88x, there the allocator must clear a recycled block itself
```

## memcached-056 — Use a segmented LRU with lazy, flag-based promotion

### Generic form
Before:
```text
on hit(e):
    unlink(e); push_front(list, e)       // four pointer writes per hit
on evict():
    return pop_back(list)
```
After:
```text
on hit(e):   e.active = 1                 // no relink
on insert(e): push_front(hot, e)
on evict():
    while hot over its share:
        e = pop_back(hot); move e to (e.active ? warm : cold); e.active = 0
    while warm over its share:
        e = pop_back(warm); move e to (e.active ? warm : cold); e.active = 0
    e = pop_back(cold)
    if e.active: e.active = 0; push_front(warm, e); retry
    return e
```

## memcached-058 — Keep one eviction list per size class

### Generic form
Before:
```text
function evict(c):                       // free one chunk of this size class
    for i in 0..len(lru):                    // one list for all classes, oldest first
        if lru[i].class == c:
            e = lru[i]
            lru.splice(i, 1)
            return e
    return null
```
After:
```text
function evict(c):
    if len(lru_of[c]) == 0: return null
    return lru_of[c].pop_front()         // one list per class, oldest first; O(1) when linked
// 3.6x with 8 equally common classes, 9.5x for a class that holds 1 item in 512 (8,192 items, building included)
// the same victim as before; but a class with old items never helps a full one: move memory between classes
```

## memcached-059 — Reuse already-dead entries before allocating or evicting live ones

### Generic form
Before:
```text
function take_slot():
    e = lru.pop_front()                      // the oldest entry, still useful perhaps
    table.delete(e.key)
    return e
```
After:
```text
function take_slot(now):
    n = min(5, len(lru))
    at = 0
    for i in 0..n:                           // only a few: a deep search rarely finds one
        if lru[i].expires <= now:
            at = i
            break
    e = lru.splice(at, 1)[0]
    table.delete(e.key)
    return e
// 0.97-0.99x, and only 0.2% fewer misses with half of the entries short-lived: the oldest one is mostly dead anyway
// may help when expired entries sit behind live ones at the old end. lru must not be empty
```

## memcached-060 — Bound the victim search and skip anything busy

### Generic form
Before:
```text
function find_victim(list):
    it = list.tail
    while it != none:
        if it.refs == 0:
            return it
        it = it.prev                         // passes every pinned item, with the lock held
    return none
```
After:
```text
function find_victim(list):
    it = list.tail
    tries = 5
    while it != none and tries > 0:
        if it.refs == 0:
            return it
        next = it.prev
        move_to_head(list, it)               // pinned: out of the way for the next search
        it = next
        tries -= 1
    return none                              // the caller fails or goes over its limit a little
// 200x or more per search with 1,000 pinned items at the tail in random memory, nothing without them
// differs: may return none although a free item exists further up
```

## memcached-073 — Put wide fields on their natural alignment

### Generic form
Before:
```text
function bump_all(memory, picks):            // record of 13 bytes: flag (1), counter (8), size (4)
    for i in picks:
        at = 13 * i + 1                      // the counter often crosses a cache line
        store64(memory, at, load64(memory, at) + 1)
    s = 0
    for i in picks: s += load64(memory, 13 * i + 1)
    return s
```
After:
```text
function bump_all(memory, picks):            // record of 16 bytes: counter (8), size (4), flag (1), 3 unused
    for i in picks:
        at = 16 * i
        store64(memory, at, load64(memory, at) + 1)
    s = 0
    for i in picks: s += load64(memory, 16 * i)
    return s
// 1.1-1.2x for random reads and additions, up to 3.4x for a full scan with wide vectors
// a tie (0.99x) for a full scan without them; the records grow by 23%
```

## memcached-081 — Use atomics to avoid a lock, but drop them once a lock already covers the field

### Generic form
Before:
```text
lock(item.lock)
item.finished = true
unlock(item.lock)
lock(global_lock)
atomic_decrement(remaining)
schedule_next()
unlock(global_lock)
```
After:
```text
lock(global_lock)              // protects finished + remaining
item.finished = true
remaining -= 1
schedule_next()
unlock(global_lock)
```

## memcached-085 — Per-worker hand-off queues with intrusive links

### Generic form
Before:
```text
function hand_over(pool, conn):              // from the accepting thread
    lock(pool.mutex)                         // one queue for all workers
    append(pool.queue, {conn: conn})         // allocates a node
    unlock(pool.mutex)
```
After:
```text
function hand_over(worker, conn):            // each worker has a queue of its own
    conn.next = none                         // link inside the object: one queue at a time
    lock(worker.mutex)                       // only this producer and this worker use it
    if worker.tail == none:
        worker.head = conn
    else:
        worker.tail.next = conn
    worker.tail = conn
    unlock(worker.mutex)
function take_all(worker):                   // a chain, oldest first; none if empty
    lock(worker.mutex)
    c = worker.head
    worker.head = none
    worker.tail = none
    unlock(worker.mutex)
    return c                                 // read c.next before c is handed on
// 5x per item from one producer to four workers (400-480 ns -> 80-100 ns)
// the choice of the worker is final: one that gets slow items falls behind
```

## memcached-088 — Let the owner thread keep the accounting, and tolerate a small overshoot

### Generic form
Before:
```text
function start(owner, bytes):
    if atomic_add(owner.used, bytes) + bytes > owner.limit:
        atomic_sub(owner.used, bytes)
        return false
    return true
function finish(owner, bytes):               // on any thread
    atomic_sub(owner.used, bytes)            // the line travels between the cores
```
After:
```text
function start(owner, bytes):                // on the owner thread, like all accounting
    if owner.used + bytes > owner.limit:
        collect(owner)                       // look at returned items before refusing
        if owner.used + bytes > owner.limit:
            return false
    owner.used += bytes
    return true
function finish(owner, item):                // on any thread: the item goes home anyway
    queue_push(owner.returned, item)
function collect(owner):                     // also once per turn of the owner's loop
    loop:
        item = queue_pop(owner.returned)     // none if empty
        if item == none:
            return
        owner.used -= item.bytes
// 60x for the count while four threads change it, 3.5x with one thread
// used is too high until items come home: fine for a soft limit, not for a quota
```

## memcached-089 — Split global limits into per-worker budgets

### Generic form
Before:
```text
function begin():                            // used = atomic(0)
    if used.fetch_add(1, acq_rel) < LIMIT: return true
    used.fetch_sub(1, acq_rel)               // one shared word for all threads
    return false
function finish(): used.fetch_sub(1, acq_rel)
```
After:
```text
// per thread: mine = 0, share = floor(LIMIT / threads); the first LIMIT % threads get one more
// needs LIMIT >= threads, or some threads may never start anything
function begin():
    if mine >= share: return false
    mine += 1                                // plain memory, no other thread touches it
    return true
function finish(): mine -= 1                 // on the thread that called begin()
// 12-14x with 4 threads, 9-10x with 12, 4.2x with one
// refuses work when this thread is full although others have room: for evenly spread load only
```

## memcached-090 — Take each lock once per operation, and take the heavy path only when needed

### Generic form
Before:
```text
lock(m)
v = table.get(key)
unlock(m)
lock(m)
table.put(key, v + 1)                        // an update made in between is lost
unlock(m)
```
After:
```text
lock(m)
e = table.find(key)
if e exists: e.value += 1                    // one lookup, one lock, nothing lost
unlock(m)
// 1.8-2x on 1 and 4 threads, 1.5-1.6x on 12
// keep slow work out of the merged section: it now holds the lock during both steps
```

## memcached-092 — Pick lock-stripe bits as a subset of the bucket bits so one stripe covers a split

### Generic form
Before:
```text
function move_bucket(t, b):                  // while the table doubles from t.size buckets
    lock(t.all)                              // the lock index says nothing about buckets
    split_bucket(t, b)
    unlock(t.all)
```
After:
```text
function lock_of(t, hash):                   // len(t.locks) <= t.size, both powers of two
    return t.locks[hash & (len(t.locks) - 1)]
function move_bucket(t, b):                  // bucket b splits into b and b + t.size
    m = lock_of(t, b)                        // the low bits agree, so one lock covers all three
    lock(m)
    split_bucket(t, b)
    t.moved[b] = true                        // lookups read it under the same lock
    unlock(m)
// no gain in speed: the other stripes stay usable while buckets move, instead of none
// breaks silently if there are ever more locks than buckets, or if the index uses other bits
```

## memcached-097 — Dispatch to the shallowest queue, reading depths without a lock

### Generic form
Before:
```text
function pick(workers, state):               // state.next starts at 0
    w = state.next
    state.next = (w + 1) % len(workers)      // also when this one is busy with a long job
    return w
```
After:
```text
function pick(workers, state):
    n = len(workers)
    best = state.next
    for k in 0..n:                           // many workers: compare two random ones instead
        w = (state.next + k) % n
        d = load(workers[w].depth)           // no lock: an old value does no harm
        if d == 0:
            best = w
            break
        if d < load(workers[best].depth):
            best = w
    state.next = (best + 1) % n              // ties go round
    return best
// simulated, 4 workers, 1 job in 20 is 20 times longer: mean time 57 -> 24, longest 605 -> 346
// round robin is as good when all jobs cost the same
```

## memcached-099 — Pace background work adaptively: short sleeps while productive, exponential backoff when idle or stuck

### Generic form
Before:
```text
function maintain(crawler):
    while not crawler.stopped:
        crawler.scan_some()
        sleep_us(100000)                     // too slow after a burst, too often at night
```
After:
```text
function maintain(crawler):
    pause = 1000
    while not crawler.stopped:
        n = crawler.scan_some()              // items reclaimed
        if n > 0:
            pause = 1000                     // more to get: stay close behind
        else:
            pause = min(pause * 2, 1000000)
        sleep_us(pause)
// simulated with 5 busy seconds in 60: 5,000 passes while busy instead of 50, then 49 instead of 550
// after a long sleep, new work is noticed up to 1 s late
```

## memcached-102 — Scan incrementally with a cursor that survives concurrent changes

### Generic form
Before:
```text
function scan(table, visit):
    lock(table.mutex)                        // everybody waits until the whole table is done
    for x in table.items:
        visit(x)
    unlock(table.mutex)
```
After:
```text
function scan(table, visit):                 // table.items: a linked list
    mark = {is_mark: true}                   // others that walk the list have to skip marks
    lock(table.mutex)
    list_push_front(table.items, mark)
    loop:
        x = list_next(table.items, mark)     // none at the end
        if x == none:
            break
        list_move_after(table.items, mark, x)
        if not x.is_mark:
            visit(x)                         // may remove x
        unlock(table.mutex)                  // real code: after 10 or 100 items
        lock(table.mutex)                    // x may be gone now, mark never is
    list_remove(table.items, mark)
    unlock(table.mutex)
// the lock is held for one item at a time; the whole scan takes longer
// items added at the front during the scan are not visited
```

## memcached-103 — Schedule scans by their predicted yield

### Generic form
Before:
```text
function each_minute(list, now):
    return scan(list, now)                   // walks everything, mostly in vain
```
After:
```text
function each_minute(list, now):             // list.histogram: 60 zeros, list.next_scan = 0
    ready = 0
    for m in 0..60:
        if list.scanned_at + m < now:
            ready += list.histogram[m]       // expired by now, as seen by the last scan
    if ready <= list.seen / 100 and now < list.next_scan:
        return 0
    list.histogram = array(60)
    list.seen = len(list.items)
    list.scanned_at = now
    list.next_scan = now + MAX_WAIT          // the forecast knows nothing about newer items
    return scan(list, now)                   // counts items that expire in minute m in histogram[m]
// 4.4-5x over 60 minutes with 20,000 items of which 10% expire
// differs: dead items stay until the next scan, so readers must check the expiry themselves
```

## memcached-107 — Record finished sub-units so retry passes skip them

### Generic form
Before:
```text
function empty_page(page):
    while true:
        busy = 0
        for i in 0..len(page):
            if not try_move(page[i]):        // locks and checks, also for finished entries
                busy += 1
        if busy == 0:
            return
```
After:
```text
function empty_page(page):
    done = array(len(page), false)
    while true:
        busy = 0
        for i in 0..len(page):
            if not done[i]:
                if try_move(page[i]):
                    done[i] = true
                else:
                    busy += 1
        if busy == 0:
            return
// 8.3x with 1,000 entries when one stays busy for 20 rounds
// a finished entry must not come back: nothing new may be placed on the page
```

## memcached-129 — Tokenize once, in place, into a compact offset index

### Generic form
Before:
```text
tokens = split(line, ' ')                // allocates and copies each token
```
After:
```text
tokens = fixed array of (offset, length), 16 bits each;  n = 0
inside = false
for i in 0..length(line):
    if line[i] == ' ':
        if inside: tokens[n] = (start, i - start);  n += 1;  inside = false
        if n == capacity: stop
    else if not inside: start = i;  inside = true
if inside: tokens[n] = (start, length(line) - start);  n += 1
// the line is not changed, so it can be forwarded as is
```

## memcached-130 — Use a fixed-size binary header with explicit lengths

### Generic form
Before:
```text
function next_request(buf, p):               // "set <key> 0 0 <length>\r\n<data>\r\n"
    end = find(buf, p, "\n")                 // null: wait for more input
    if end == null: return null
    words = split(buf[p..end - 1], " ")
    n = parse_integer(words[4])
    if end + 1 + n + 2 > len(buf): return null
    return {key: words[1], data: buf[end + 1..end + 1 + n], next: end + 1 + n + 2}
```
After:
```text
// header of 6 bytes: operation, key length, data length (4 bytes, little endian); then key and data
function next_request(buf, p):
    if len(buf) - p < 6: return null
    k = buf[p + 1]
    n = read_u32(buf, p + 2)
    if n > MAX_DATA: return fail("too large")
    end = p + 6 + k + n                      // cannot overflow thanks to the limit
    if end > len(buf): return null
    return {key: buf[p + 6..p + 6 + k], data: buf[p + 6 + k..end], next: end}
// 13-26x for framing requests with 100 bytes of data; 8% fewer bytes
// keys may hold any byte, up to 255 of them. Harder to read in a trace, and clients must change
```

## memcached-136 — Index connection state by file descriptor

### Generic form
Before:
```text
function on_event(fd):
    c = connections.get(fd)                  // a hash map
    if c != null: handle(c)
```
After:
```text
// connections: an array of pointers; the system hands out the smallest free number, so it stays dense
function on_accept(fd, c):
    if fd >= len(connections): connections.resize(max(fd + 1, 2 * len(connections)), null)
    connections[fd] = c
function on_event(fd):
    if fd < len(connections) and connections[fd] != null: handle(connections[fd])
function on_close(fd):
    connections[fd] = null                   // before close(fd): the number can come back at once
    close(fd)
// 36-38x for the lookup alone with 1,000 connections (7.6 ns against 0.2 ns), against a map with a strong hash
// 8 bytes for each possible number. With several threads the array must not move: reserve it for the limit
```

## memcached-142 — Distribute keys with cheap, stable hashing, and co-locate related keys

### Generic form
Before:
```text
pick(key): return key mod servers       // nearly all keys move on resize
```
After:
```text
pick(key, servers):                     // no table
    b = -1;  j = 0
    while j < servers:
        b = j
        key = wrapping(key * 2862933555777941757 + 1)
        j = floor((b + 1) * 2^31 / ((key >> 33) + 1))
    return b                            // -1 when there are no servers
// servers can only be added or removed at the end of the list
// with key tags, hash only the tag so related keys share a server
```

## memcached-144 — Rate-limit with a lazily refilled, tick-quantized token bucket

### Generic form
Before:
```text
function on_timer(clients):                  // every 10 ms, for 100,000 clients
    for c in clients:
        c.tokens = min(c.tokens + c.rate, c.burst)
function allow(c, n, now):
    if c.tokens < n:
        return false
    c.tokens -= n
    return true
```
After:
```text
function allow(c, n, now):                   // now: ticks of 10 ms; c.tokens starts at c.burst
    passed = now - c.time
    if passed > 0:
        c.tokens = min(c.tokens + (passed * c.rate), c.burst)        // rate: tokens per tick
        c.time = now                         // whole ticks only: no fraction gets lost
    if c.tokens < n:
        return false                         // n above burst never passes
    c.tokens -= n
    return true
// no pass over all clients (24-32 us for 100,000 of them, 100 times per second)
// allow itself is slower: 0.5 ns -> 0.8 ns
```

## memcached-145 — Log by writing compact binary records into per-thread buffers drained by a background formatter

### Generic form
Before:
```text
log(event):
    lock
    append(output, format(event))        // formatting on the request path
    unlock
```
After:
```text
log(event):                              // one ring per thread, one writer
    if write_pos - load_acquire(read_pos) == CAPACITY: dropped += 1;  return
    ring[write_pos % CAPACITY] = { event id, raw fields }
    store_release(write_pos, write_pos + 1)
background thread:
    for each ring:
        end = load_acquire(write_pos)
        for r in read_pos..end: append(output, format(ring[r % CAPACITY]))
        store_release(read_pos, end)
```
