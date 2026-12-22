# Before/after examples for memcached cards (80 cards)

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

## memcached-014 — Collect work from all ready sources in one loop pass, then submit once per destination

### Generic form
Before:
```text
function loop_pass(l):
    for c in ready_clients(l):
        for r in read_requests(c):
            send(backend_of(r), r)       // a call for each request
```
After:
```text
function loop_pass(l):
    used = []
    for c in ready_clients(l):
        for r in read_requests(c):
            b = backend_of(r)
            if len(b.out) == 0:
                append(used, b)
            append(b.out, r)
            if len(b.out) >= MAX_BATCH:
                send_all(b, b.out)
                b.out = []               // b may come into the list twice: harmless
    for b in used:
        if len(b.out) > 0:
            send_all(b, b.out)
            b.out = []
// counted, up to 30 ready clients and 3 backends: 1,204 instead of 6,513 calls; timed, 1.5 to 13
// messages in a call bring 1.4 to 10x less work
// answers of one client must keep their order across backends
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

## memcached-023 — Store the compact canonical form, and render text at the edge once rendering is cheap

### Generic form
Before:
```text
function store(i):
    i.suffix = " " + to_text(i.flags) + " " + to_text(i.size) + "\r\n"   // up to 20 bytes in each item
function send_header(out, i):
    put(out, i.suffix)
```
After:
```text
function store(i):                       // i.flags and i.size: 8 bytes, needed anyway
    return
function send_header(out, i):
    put(out, " ")
    put(out, to_text(i.flags))           // two digits at a time from a table
    put(out, " ")
    put(out, to_text(i.size))
    put(out, "\r\n")
// counted, random flags: 20 bytes less for each item, two numbers to format for each read
// pays when an item is read less often than it is worth to hold those bytes for it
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

## memcached-028 — Reuse fields that mean nothing in a serialised copy

### Generic form
Before:
```text
function write_out(item):
    return record_bytes({time: item.time, key: item.key, value: item.value})
function read_back(table, bytes):
    r = parse_record(bytes)
    place = hash_of(r.key) & table.mask    // the whole key again, for each record that is moved
    return place
```
After:
```text
function write_out(item):                // the time of the last use means nothing in the written copy
    return record_bytes({time: hash_of(item.key), key: item.key, value: item.value})
function read_back(table, bytes):
    r = parse_record(bytes)
    place = r.time & table.mask
    r.time = 0                           // set the real time before anybody sees the record
    return place
// timed: 1 ns instead of 9 ns for keys of 10 bytes, 22 to 34 ns for 40, 130 to 230 ns for 250
// a changed hash function makes old files unreadable: store its version in the head of the file
```

## memcached-031 — Accept a text-safe encoding at the edge, but store raw bytes

### Generic form
Before:
```text
function store(t, key_text, x):          // binary keys come as base64, 32 characters for 24 bytes
    set(t.items, key_text, x)
function fetch(t, key_text):
    return get(t.items, key_text)
```
After:
```text
function store(t, key_text, x):
    k = decode_64(key_text)              // none if it is not the one valid spelling
    if k == none:
        return "bad key"
    set(t.items, k, x)
function fetch(t, key_text):
    k = decode_64(key_text)
    if k == none:
        return none
    return get(t.items, k)
// counted: 24 instead of 32 bytes for each key, in memory and in every file and log
// timed: look-ups were 3 to 19% slower, because each one decodes; it saves memory, not time
```

## memcached-039 — Pre-build per-request contexts so the request path allocates nothing

### Generic form
Before:
```text
function handle(w, input):
    c = {request: new_request(), answer: new_answer(), buffer: allocate(4096),
         timer: new_timer(), values: {}, coroutine: create_coroutine(serve)}
    r = run(c, input)
    destroy(c)
    return r
```
After:
```text
function take_context(w):
    if len(w.ready) > 0:                 // w.ready: filled at the start, one list for each worker
        return pop(w.ready)
    return new_context()                 // more at once than ever before
function handle(w, input):
    c = take_context(w)
    r = run(c, input)                    // must not hand out parts of c
    clear(c.values)                      // only what the next request could see
    c.request.n = 0                      // the memory that has grown stays
    c.answer.n = 0
    if len(c.buffer) > 65536:            // but one giant request must not hold on to it for ever
        c.buffer = allocate(4096)
    append(w.ready, c)                   // after an error destroy c instead
    return r
// timed, a context of six parts: 87-118 ns when a ready one is taken, 204-288 when it is made for
// each request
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

## memcached-042 — Give every transient-object pool a hard cap derived from a global budget

### Generic form
Before:
```text
function get_buffer(t):
    if len(t.free) > 0:
        return pop(t.free)
    return allocate(SIZE)                // slow clients: as many as there are requests
```
After:
```text
function setup(threads, total):          // total: bytes for all threads together
    for t in threads:
        t.limit = max(1, floor(total / len(threads) / SIZE))
        t.made = 0
function get_buffer(t):
    if len(t.free) > 0:
        return pop(t.free)
    if t.made == t.limit:
        return none                      // the caller answers "busy" and counts it
    t.made += 1
    return allocate(SIZE)
// counted, a budget of 1 MB for 4 threads: 16 buffers of 16 KB for each, a burst of 100 gets 84
// refusals instead of memory without end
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

## memcached-047 — Allocate a large object piece by piece as data arrives, and fit the last piece

### Generic form
Before:
```text
function store_large(size):
    chunks = []
    left = size
    while left > 0:
        append(chunks, allocate_chunk(MAX_CHUNK))    // all before the first byte arrives
        left -= MAX_CHUNK
    return chunks
```
After:
```text
function next_chunk(item):               // called when the last chunk is full; item.left: bytes to come
    if item.left == 0:
        return none
    n = min(item.left, MAX_CHUNK)
    c = allocate_chunk(class_for(n))     // the last one only as large as needed
    if c == none:
        c = allocate_chunk(MAX_CHUNK)
    if c == none:
        return none                      // out of memory: the caller drops the item
    append(item.chunks, c)
    item.left -= n
    return c
// counted, items up to 5,000 bytes, chunks of 1 KB: 7% of the memory unused instead of 18%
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

## memcached-051 — Rebalance memory between size classes by moving whole pages

### Generic form
Before:
```text
function allocate(s, class):
    if len(s.free[class]) > 0:
        return pop(s.free[class])
    return evict_oldest(s, class)        // the pages of the other classes stay theirs for ever
```
After:
```text
function move_page(s, from, to):         // when `to` evicts young items and `from` has old ones
    if s.pages[from] <= 1:
        return false
    page = oldest_page(s, from)
    for c in page.chunks:                // the chunks leave the free list too
        if c.used:
            evict(s, c)
        else:
            remove_free(s.free[from], c)
    s.pages[from] -= 1
    s.pages[to] += 1
    split_into(s.free[to], page, to)
    return true
// simulated with a separate cache model, two classes, the load moves from one to the other: 88%
// instead of 29% hits
```

## memcached-052 — Rescue live objects during page moves, and keep a global pool of free pages

### Generic form
Before:
```text
function empty_page(s, page, class):
    for c in page.chunks:
        if c.used:
            evict(s, c)                  // recently used ones as well
```
After:
```text
function empty_page(s, page, class):     // the free chunks of this page were taken from the list before
    for c in page.chunks:
        if c.used:
            if len(s.free[class]) > 0:
                d = pop(s.free[class])   // lies in another page of the class
                copy_item(d, c)
                relink(s, c, d)          // under the lock of the item: index and list point to d now
                c.used = false
            else:
                evict(s, c)
    append(s.empty_pages, page)          // any class can take it
// counted, pages of 8 chunks, 70% in use: 8% instead of 100% of the items in the page lost
```

## memcached-053 — Decide page moves from windowed eviction and age statistics, with hysteresis

### Generic form
Before:
```text
function choose_move(classes):
    return class_with_most(classes, "evictions")        // since the start: reacts late, or to one burst
```
After:
```text
function every_second(s):                // s.window: the last 10 looks at all classes
    push_and_drop_oldest(s.window, snapshot_and_reset(s))
    young = none
    old = none
    for c in s.classes:                  // age[c]: how old the evicted items were, over the window
        if evictions(s.window, c) > 0 and (young == none or age(s.window, c) < age(s.window, young)):
            young = c
        if s.pages[c] > 2 and (old == none or age(s.window, c) > age(s.window, old)):
            old = c                      // age without evictions: age of the oldest item
    if young == none or old == none or age(s.window, young) >= age(s.window, old) * 0.8:
        s.votes = 0
        return none
    if young != s.last_young:
        s.votes = 0
        s.last_young = young
    s.votes += 1
    if s.votes < 3:
        return none                      // the same answer three times in a row
    return {from: old, to: young}
// simulated: no page moved in 500 seconds of equal load with noise, the first one 4 seconds after
// one class falls behind
```

## memcached-055 — Resize the memory limit at runtime and give freed pages back to the OS

### Generic form
Before:
```text
function set_limit(s, bytes):
    return "restart needed"
```
After:
```text
function set_limit(s, pages):
    s.limit = max(pages, s.minimum)
function every_moment(s):                // the mover of pages; one page at a time
    if s.total > s.limit:
        page = pop(s.empty_pages)
        if page == none:
            page = empty_oldest_page(s)  // moves or evicts its items; none: try again later
        if page != none:
            give_to_system(page)
            s.total -= 1
function new_page(s):
    if len(s.empty_pages) > 0 and s.total <= s.limit:
        return pop(s.empty_pages)
    if s.total >= s.limit:
        return none                      // the caller evicts
    s.total += 1
    return map_page()
// counted, from 50 pages to 2 and back up while running: 48 pages returned to the system one at a
// time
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

## memcached-061 — Keep eviction from getting stuck on pinned or leaked entries

### Generic form
Before:
```text
function find_victim(list):
    e = list.tail
    for i in 0..TRIES:
        if e == none:
            return none
        if e.references == 0:
            return e
        e = e.previous                   // the same few entries in use, on each call
    return none                          // out of memory, although the rest is free
```
After:
```text
function find_victim(list):              // move_to_head counts as a use for the order only
    e = list.tail
    tries = TRIES
    moves = MANY                         // far more than TRIES
    while e != none and tries > 0 and moves > 0:
        next = e.previous
        if e.references == 0:
            return e
        if now() - e.used >= REPAIR_AGE and REPAIR:    // hours: a reference that was lost
            report_leak(e)
            e.references = 0
            return e
        move_to_head(list, e)            // out of the way of the next search
        moves -= 1
        e = next
    return none
// counted, the 50 oldest of 1,000 entries in use: 0 instead of 100 of 100 requests for room fail
// taking a reference that is still used corrupts memory: a very long age, a message, and off by
// default
```

## memcached-062 — Keep short-lived entries in their own unpromoted list

### Generic form
Before:
```text
function store(c, e):
    push_front(c.hot, e)                 // travels through all lists, though it dies in a minute
function make_room(c):
    return evict_from(c.cold)
```
After:
```text
function store(c, e):
    if e.expires - now() <= SHORT:
        push_front(c.temporary, e)       // never moved, never promoted
    else:
        push_front(c.hot, e)
function make_room(c):
    n = 0
    while c.temporary.tail != none and c.temporary.tail.expires <= now():
        n += free_entry(c.temporary, c.temporary.tail)
    if n > 0:
        return n
    return evict_from(c.cold)
// simulated, 60% of the entries live for 50 steps: 7,749 instead of 19,799 moves between lists,
// 1000 instead of 428 of 1,000 places hold something alive
// the list is in order of storing, so one long life at its end holds the others back: keep SHORT
// small
```

## memcached-063 — Size recency segments by idle age, not only by fixed percentages

### Generic form
Before:
```text
function balance(c):
    while c.warm.count > c.total * 40 / 100:
        move_tail(c.warm, c.cold)        // the share is held even if nobody asks for them
```
After:
```text
function balance(c):
    cold_age = 0
    if c.cold.tail != none:
        cold_age = now() - c.cold.tail.used
    while c.warm.count > 0:
        idle = now() - c.warm.tail.used
        if c.warm.count <= c.total * 40 / 100 and idle <= cold_age * FACTOR:
            break
        move_tail(c.warm, c.cold)
// simulated, 1,000 entries, 380 popular keys fall out of use and a loop over 800 others begins: 0
// instead of 1000 misses per 1,000 afterwards
// the ages need a clock that is fine enough
```

## memcached-064 — Promote from a slower tier only for proven-hot entries, and only a sample of them

### Generic form
Before:
```text
function on_read_from_disk(m, e, data):
    store_in_memory(m, e, data)          // each single read pushes something out
```
After:
```text
function on_read_from_disk(m, e, data):  // after the answer went out
    if not e.linked or e.hits < 2 or now() - e.used > RECENT:
        return
    m.count += 1
    if m.count % RATE != 0:
        return
    if try_lock(e.lock):                 // busy: another read will bring the chance again
        if e.linked:
            store_in_memory(m, e, data)
        unlock(e.lock)
// counted, half of 10,000 reads for entries that are read only once: 801 instead of 10,000 copies
// into memory, none of them for those
// with a high RATE a new popular entry stays on the disk for longer
```

## memcached-065 — Keep the cache warm across restarts with a file-backed arena and one-pass pointer fixup

### Generic form
Before:
```text
function start(m):
    m.index = {}                         // empty: every request goes to the store behind it
```
After:
```text
function start(m, saved):                // saved: the arena in a file in memory, mapped again
    m.index = {}
    if saved == none or saved.version != VERSION or not saved.closed:
        return                           // other layout, or not shut down in order: start empty
    saved.closed = false
    delta = m.base - saved.base          // the new address minus the old one
    saved.base = m.base
    for item in saved.items:             // one pass here instead of a sum on each access
        if item.next != 0:
            item.next += delta
        if item.linked:
            m.index[item.key] = item
// modelled: all 43 linked entries answer after the restart instead of none, for one pass over the
// arena
// set closed only when the program ends in order; clear pages that are used again, the file is not
// zeroed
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

## memcached-074 — Pay for alignment fix-ups only on platforms that need them

### Generic form
Before:
```text
function get_field(b, at):
    r = copy(b[at..at + 32])             // aligned copy, on every machine
    return aligned_u32(r, 0)
```
After:
```text
function get_field(b, at):               // both tests are answered by the compiler
    if UNALIGNED_LOADS_WORK:             // x86-64, ARMv8
        return load_u32(b, at)
    if at % 4 == 0:
        return aligned_u32(b, at)
    return b[at] + b[at + 1] * 256 + b[at + 2] * 65536 + b[at + 3] * 16777216
// timed on x86-64: 0.37 to 0.5 instead of 0.45 to 0.6 ns for the copy of 32 bytes, and 0.75 to
// 1.0 ns byte by byte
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

## memcached-093 — Prefer blocking mutexes to trylock spin loops

### Generic form
Before:
```text
function lock_item(l):
    while not try_lock(l):               // all cores spin if the owner has lost its own
        cpu_relax()
```
After:
```text
function lock_item(l):
    for k in 0..SPINS:                   // 0 to 100: measure with more threads than cores
        if try_lock(l):
            return
        cpu_relax()
    lock(l)                              // sleeps until it is free
// timed on 24 cores: 100 instead of 700 to 1,070 ns for each step with 96 threads, 95 instead of
// 300 to 360 with 24; with 4 threads and very short steps spinning with growing pauses is up to
// 2x faster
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

## memcached-098 — Move housekeeping to background threads and keep a bounded inline fallback

### Generic form
Before:
```text
function insert(c, key, value):
    while c.free_bytes < SIZE:
        clean_up(c)                      // the whole housekeeping, inside one request
    return store_item(c, key, value)
```
After:
```text
function insert(c, key, value):
    if c.free_bytes < LOW_MARK:
        wake(c.cleaner)                  // before memory runs out
    for i in 0..5:                       // the cleaner may be too slow: help, but only a little
        if c.free_bytes >= SIZE:
            return store_item(c, key, value)
        drop_oldest(c)
    return "out of memory"
function cleaner(c):
    repeat:
        wait_for_wake(c)
        while c.free_bytes < HIGH_MARK:
            if not drop_oldest(c):
                break                    // nothing left to drop
// simulated, 30,000 inserts: a request drops at most 1 old items instead of 1000; even while the
// cleaner stands still for 2,000 inserts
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

## memcached-104 — Run garbage collection between requests, not during them

### Generic form
Before:
```text
function handle(vm, request):
    return run(vm, request)              // the collector runs whenever its threshold is passed
```
After:
```text
function handle(vm, request):
    stop_collector(vm)
    r = run(vm, request)
    if memory(vm) > HARD_LIMIT:
        collect_all(vm)                  // a single request must not take all the memory
    return r
function between_requests(vm):           // nobody waits now
    over = memory(vm) - vm.goal
    if over > 0:
        collect_step(vm, 1 + over * MAX_STEPS / vm.goal)    // more, the further it is behind
// simulated, 5,000 requests with 20-80 KB of garbage each: 0 instead of 245 MB are collected while
// a request runs
```

## memcached-105 — Trigger maintenance from a periodic tick or a trylock signal, not a per-operation counter

### Generic form
Before:
```text
function insert(t, key, value):
    put(t, key, value)
    n = fetch_add(t.count, 1) + 1        // one counter for all threads
    if n > 1.5 * t.buckets:
        start_growing(t)
```
After:
```text
function insert(me, t, key, value):
    put(t, key, value)
    me.count += 1                        // each thread its own, needed for the statistics anyway
function each_second(t, threads):
    n = 0
    for w in threads:
        n += w.count
    if n > 1.5 * t.buckets and not t.growing:
        start_growing(t)                 // sets t.growing until it is done
// counted: no shared counter in the path of the 400 inserts, and 8 looks at the total; the table
// grew as often as needed
// a burst between two looks makes chains longer for a second: choose the interval by the fastest
// rate
```

## memcached-106 — Let foreground operations help a stuck background task

### Generic form
Before:
```text
function get(c, key):
    o = c.map[key]
    if o != none:
        o.refs += 1                      // the page is being emptied, but o is always in use
    return o
```
After:
```text
function get(c, key):                    // under the lock of the entry, as in the version before
    o = c.map[key]
    if o != none and o.page == c.moving_page:
        remove_key(c.map, key)           // counts as a miss; the last user frees the memory
        o.unlinked = true
        return none
    if o != none:
        o.refs += 1
    return o
function put_back(c, o):
    o.refs -= 1
    if o.unlinked and o.refs == 0:
        release(o)
// simulated, an entry that is always in use: its page is free 1 step after the first read, before
// it was not after 5,000; costs one extra miss for each entry of the page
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

## memcached-108 — Spread periodic scans over time and sleep until the earliest deadline

### Generic form
Before:
```text
function check_timeouts(all):
    for c in all:                        // 100,000 connections at one go, each second
        if now() - c.last > TIMEOUT:
            close(c)
```
After:
```text
function check_timeouts(all):            // on a thread of its own
    repeat:
        earliest = now() + TIMEOUT       // nothing new can be due before that
        for i in 0..len(all):
            if stopping():
                return
            c = all[i]
            if c.open:
                due = c.last + TIMEOUT
                if due <= now():
                    ask_owner_to_close(c)              // who looks at c.last once more
                else:
                    earliest = min(earliest, due)
            if i % 1000 == 999:
                sleep(1)                 // ms: others get the processor and the cache
        sleep(max(earliest - now(), 1000))
// simulated, 5000 silent connections: each is closed at most 1.0 s late; a scan stops after every
// 1,000 entries, and there are 34 scans in 400 s instead of 400
```

## memcached-109 — Give background retries a total time budget with a per-item cap

### Generic form
Before:
```text
function drain(items):
    for x in items:
        for i in 0..3:                   // gives up after three quick tries
            if try_write(x):
                break
```
After:
```text
function drain(items):
    end = now() + TOTAL                  // for the whole phase
    lost = 0
    for x in items:
        stop = min(now() + PER_ITEM, end)
        repeat:
            if try_write(x):
                break
            if now() >= stop:            // at least one try for each item
                lost += 1                // count it: a budget hides that the disk is too slow
                break
            sleep(1)
    return lost
// simulated, 200 items, a disk that refuses for 12 of every 40 ms and 4 items that never succeed:
// 196 instead of 172 are written, in 199 ms
```

## memcached-117 — Suspend a request on slow I/O, batch the submissions, resume on completion

### Generic form
Before:
```text
function handle(c, keys):
    for k in keys:
        v = memory_get(k)
        if v == none:
            v = flash_read(k)            // 100 microseconds; all connections of this thread wait
        c.send(v)
```
After:
```text
function handle(c, keys):
    r = {c: c, slots: zeros(length(keys)), missing: 0}
    batch = []
    for i in 0..length(keys):
        r.slots[i] = memory_get(keys[i])
        if r.slots[i] == none:           // keeps its place in the answer
            r.missing += 1
            append(batch, {request: r, i: i, key: keys[i]})
    if r.missing == 0:
        finish(r)
        return
    c.pause()                            // no new request from it; the thread serves others
    submit(batch)                        // all with one call
function on_flash_read(job, value):      // back in the thread of the connection
    r = job.request
    r.slots[job.i] = value
    r.missing -= 1
    if r.missing == 0:
        finish(r)
        r.c.resume()
function finish(r):
    for v in r.slots:
        r.c.send(v)
// simulated for requests of 10 keys, 5 of them on flash: 1 instead of 5 waits, none of them in the thread
```

## memcached-119 — Tier cold values to flash, keeping a tiny in-RAM pointer header

### Generic form
Before:
```text
function make_room(cache):
    item = cache.oldest()
    cache.remove(item.key)
```
After:
```text
function make_room(cache):               // cache.items: by key
    item = cache.oldest()
    if length(item.value) < 512 or not cache.flash.has_room():
        cache.remove(item.key)           // the header would cost as much as it saves
        return
    p = cache.flash.append(item.value)   // collected in memory, written in blocks of several MB
    item.value = none
    item.at = {page: p.page, version: p.version, offset: p.offset, size: p.size}
function read(cache, key):
    item = get(cache.items, key)
    if item == none:
        return none
    if item.at == none:
        return item.value
    v = cache.flash.read(item.at)        // exactly one access; none if the page has got a new version
    if v == none:
        cache.remove(key)
    return v
// computed for keys of 40 and values of 4,000 bytes: 100 instead of 4,060 bytes of memory for each cold entry
```

## memcached-120 — Write flash append-only through page buffers, and invalidate with page versions

### Generic form
Before:
```text
function store_item(s, item):
    ref = {at: s.end, size: len(item)}
    write_file_at(s.file, s.end, item)   // many small writes
    s.end += len(item)
    return ref
function free_page(s, page):
    for k in keys_in_page(s, page):      // all references into the page have to be found
        remove(s.refs, k)
```
After:
```text
function store_item(s, item):            // len(item) is at most PAGE
    if len(s.buf) + len(item) > PAGE:
        write_file_at(s.file, s.page * PAGE, s.buf)      // one large write
        s.page = take_free_page(s)
        s.buf = []
    ref = {page: s.page, version: s.versions[s.page], at: len(s.buf), size: len(item)}
    append_bytes(s.buf, item)
    return ref
function load_item(s, ref):
    if s.versions[ref.page] != ref.version:
        return none                      // the page has been used again: a miss
    if ref.page == s.page:
        return view(s.buf, ref.at, ref.at + ref.size)    // not on the device yet
    return read_file_at(s.file, (ref.page * PAGE) + ref.at, ref.size)
function free_page(s, page):             // not the page that is being filled
    s.versions[page] += 1                // all references to it are dead now
// one write per page instead of one per item; freeing a page no longer depends on what is in it
// items in s.buf are lost in a crash; live items in a freed page have to be stored again first
```

## memcached-121 — Place data in separate write streams by expected lifetime

### Generic form
Before:
```text
function place(s, item):
    write_to(s.open_page, item)          // short-lived next to long-lived: no page gets empty
```
After:
```text
function place(s, item):                 // s.open: one open page per kind
    if item.moved_before:
        kind = OLD                       // it has survived a clean-up: likely to stay
    else if item.expires_in < SHORT:
        kind = SHORT_LIVED               // these pages die as a whole
    else:
        kind = NORMAL
    write_to(s.open[kind], item)
// simulated with known lifetimes, 80% short-lived: 15,000 items copied -> none
// each kind keeps a page open: only a few kinds
```

## memcached-123 — Flush to the slower tier ahead of need, driven by a free-memory watermark

### Generic form
Before:
```text
function allocate_item(m, n):
    while m.free < n:
        demote_oldest(m)                 // a write to the slow tier while a client waits
    m.free -= n
    return n
```
After:
```text
function allocate_item(m, n):
    if m.free < LOW:
        wake(m.demoter)
    while m.free < n:
        demote_oldest(m)                 // only when the worker cannot keep up
    m.free -= n
    return n
function demoter(m):                     // worker, runs when woken; HIGH is above LOW
    while m.free < HIGH and len(m.items) > 0:
        demote_oldest(m)
// simulated: 5,000 slow writes inside allocations -> 0
// the reserve is memory that holds no data: LOW only has to cover the time that the worker needs
```

## memcached-124 — Drive devices independently instead of striping them

### Generic form
Before:
```text
function write_block(disks, block):
    part = length(block) / length(disks)
    for i in 0..length(disks):
        disks[i].write(block[i * part..(i + 1) * part])  // as slow as the slowest of them
```
After:
```text
function write_block(disks, block):
    best = none
    for d in disks:                      // each has its own pages and its own queue
        if d.has_free_page and (best == none or d.queue < best.queue):
            best = d
    if best == none:
        return none                      // drop it: this is a cache
    best.write(block)
    return best                          // remember where it is
// simulated for 4 disks that each pause for 1 of 100 ms: 1.0 instead of 3.9 % of the writes meet a pause
// one broken disk loses its part of the entries
```

## memcached-125 — Let pipelined requests suppress uninteresting replies

### Generic form
Before:
```text
function get_many(c, keys_wanted):
    out = new_map()
    for k in keys_wanted:
        r = ask(c, {op: "get", key: k})  // a reply for each miss too
        if r.found:
            put(out, k, r.value)
    return out
```
After:
```text
function get_many(c, keys_wanted):
    batch = []
    for i in 0..len(keys_wanted):
        append(batch, {op: "get_quiet", key: keys_wanted[i], tag: i})    // a miss: no reply
    append(batch, {op: "nothing", tag: -1})      // always answered: marks the end
    send_batch(c, batch)
    out = new_map()
    loop:
        r = read_reply(c)
        if r.tag == -1:
            return out
        put(out, keys_wanted[r.tag], r.value)
// one round trip instead of one per key, and no bytes for misses
// the tags cost a few bytes per request
```

## memcached-126 — Move read-modify-write and fetch-plus-touch onto the server

### Generic form
Before:
```text
function add_visit(c, key):
    v = ask(c, "get", key, 0)
    ask(c, "set", key, v + 1)            // two round trips; two clients at once: one gets lost
```
After:
```text
function add_visit(c, key):
    ask(c, "incr", key, 1)
function on_incr(s, key, n):             // on the server, where the value is
    lock(s.mutex)
    v = n
    if has(s.map, key):
        v = get(s.map, key) + n
    put(s.map, key, v)
    unlock(s.mutex)
    return v
// 1 round trip instead of 2, and no update gets lost
// the same goes for append, compare-and-set, and get with a new end date; retries may count twice
```

## memcached-127 — Return only what the client asked for, and skip the payload if the client already has it

### Generic form
Before:
```text
function get_item(c, key):               // c.local: key -> {version, value}
    r = ask(c, {op: "get", key: key})    // value, flags, age, size: all of it, each time
    put(c.local, key, {version: r.version, value: r.value})
    return r.value
```
After:
```text
function get_item(c, key):
    have = get(c.local, key)
    if have == none:
        have = {version: -1, value: none}
    r = ask(c, {op: "get", key: key, unless_version: have.version})
    if r.same:
        return have.value                // the reply was a header only
    put(c.local, key, {version: r.version, value: r.value})
    return r.value
function on_get(items, r):               // on the server
    x = get(items, r.key)
    if x != none and x.version == r.unless_version:
        return {same: true}
    if x == none:
        return {same: false, version: -2, value: none}
    return {same: false, version: x.version, value: x.value}
// simulated, 5% writes on 20 keys: 77% of the replies carry no value
// no gain if values are smaller than the header or change between two reads
```

## memcached-128 — Prevent thundering herds inside the cache protocol

### Generic form
Before:
```text
function on_get(items, key, now):
    x = get(items, key)
    if x == none or now >= x.expires:
        return {state: "miss"}           // 1,000 clients compute the same value now
    return {state: "hit", value: x.value}
```
After:
```text
function on_get(items, key, now):        // one owner thread per key, or its lock
    x = get(items, key)
    if x == none:
        x = {value: none, expires: 0, won_until: 0, token: 0}
        put(items, key, x)
    if now < x.expires:
        return {state: "hit", value: x.value}
    if now >= x.won_until:
        x.won_until = now + WIN_TIME     // if the winner dies, another one gets a turn
        x.token = next_number()          // never used twice, not even after a delete
        return {state: "win", token: x.token}    // you compute it
    return {state: "wait", value: x.value}   // use the old value, or ask again soon
function on_set(items, key, token, value, expires):
    x = get(items, key)
    if x != none and x.token == token:   // else: a late winner, or the key was deleted
        x.value = value
        x.expires = expires
        x.won_until = 0
// simulated, 5 clients per ms, 20 ms to compute: 600 computations -> 6
// "wait" may hand out an old value: the caller has to accept that or ask again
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

## memcached-131 — Detect the protocol from the first byte, per connection

### Generic form
Before:
```text
function on_message(c, data):
    if looks_like_binary(data):          // asked for each request
        return handle_binary(c, data)
    return handle_text(c, data)
```
After:
```text
function on_readable(c):                 // the handler of a new connection
    b = peek(c, 1)                       // stays in the buffer
    if len(b) == 0:
        return                           // nothing yet; the end is reported as an event of its own
    c.on_readable = read_text
    if b == MAGIC:                       // a byte that no text request can start with
        c.on_readable = read_binary
    c.on_readable(c)                     // this input, and from now on directly
// counted: one test for each connection instead of one for each request; no second port and no
// round trip to agree on the protocol
```

## memcached-133 — Offer a connectionless transport for small fan-out reads

### Generic form
Before:
```text
function read_many(client, servers, keys):       // a connection from every client to every server
    for s in servers:
        client.connections[s].send(keys[s])
    return client.collect(servers)
```
After:
```text
function answer(server, id, value, to):  // UDP: nothing is kept for a client
    parts = max(1, ceil(length(value) / PART))
    for i in 0..parts:                   // each fits into one packet
        server.send(to, {id: id, i: i, parts: parts, data: value[i * PART..min((i + 1) * PART, length(value))]})
function on_packet(client, p):           // client.open: requests by number
    r = get(client.open, p.id)
    if r == none or r.data[p.i] != none: // too late, or twice
        return none
    r.data[p.i] = p.data
    r.missing = (r.missing ?? p.parts) - 1
    if r.missing > 0:
        return none
    remove(client.open, p.id)
    return concat(r.data)                // after a time without an answer: treat it as not found
PART = 1392                              // 1,400 with the header
// computed for 1,000 clients: a server keeps 0 instead of 1,000 connections
// only for small answers in a closed network: all parts must arrive, and forged senders turn servers into weapons
```

## memcached-135 — Shed connection overload explicitly instead of spinning or hanging

### Generic form
Before:
```text
function on_incoming(l):
    fd = accept(l.fd)
    if fd == TOO_MANY_FILES:
        return                           // still readable: the loop runs in circles
    open_conn(l, fd)
```
After:
```text
function on_incoming(l):                 // l.count starts at 0, l.paused at false
    fd = accept(l.fd)
    if fd == TOO_MANY_FILES:
        l.paused = true
        stop_polling(l.fd)               // nothing to be done before something closes
        return
    if l.count >= l.limit:               // set it below the system's limit
        send(fd, "ERROR too many connections\r\n")
        close(fd)                        // the client knows at once, and can go elsewhere
        return
    l.count += 1
    open_conn(l, fd)
function on_closed(l):                   // whatever else gives back a descriptor, too
    l.count -= 1
    if l.paused:
        l.paused = false
        start_polling(l.fd)
// simulated: no useless turns of the loop while it is full; before, all of them
// others may use up the descriptors: a timer should end the pause as well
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

## memcached-137 — Pipeline many requests over a few persistent upstream connections

### Generic form
Before:
```text
function on_request(b, r):
    s = connect_new(b)                   // or: wait for the reply before the next request
    send_all(s, r.bytes)
    r.on_reply(read_reply(s))
    close(s)
```
After:
```text
function on_request(b, r):               // b.queue in the order sent, b.written starts at 0
    if len(b.queue) >= MAX_DEPTH:
        r.on_reply(none)                 // fail now, rather than wait behind all of them
        return
    append(b.queue, r)                   // r.at: bytes of it already sent, starts at 0
    push_out(b)
function push_out(b):                    // also when the socket becomes writable
    while b.written < len(b.queue):      // entries before b.written are out completely
        r = b.queue[b.written]
        n = try_send(b.fd, view(r.bytes, r.at, len(r.bytes)))
        if n == WOULD_BLOCK:
            return
        r.at += n
        if r.at == len(r.bytes):
            b.written += 1
function on_reply(b, reply):             // the server answers in order: it is for the first
    r = pop_front(b.queue)
    b.written -= 1
    r.on_reply(reply)
// no connection set-up and no round trip of waiting per request
// one slow reply holds up all behind it; a lost connection fails the whole queue
```

## memcached-138 — Give each worker its own upstream sockets instead of a central I/O thread

### Generic form
Before:
```text
function ask_upstream(worker, request):
    IO.queue.push(request)               // one thread for all sockets: wakes it, and is woken by it
function on_answer(request, answer):
    request.worker.queue.push(answer)
IO = {queue: none}
```
After:
```text
function ask_upstream(worker, request):
    s = worker.sockets[request.server]
    if s == none:
        s = connect(request.server)
        worker.sockets[request.server] = s
        worker.poller.add(s)
    append(s.waiting, request)
    s.send(request.data)
function on_answer(worker, s, answer):   // answers come in the order of the requests
    worker.finish(s.waiting.shift(), answer)
// counted: no change of thread instead of 2 for each request
// connections = workers x servers: keep the shared thread where servers allow few
```

## memcached-140 — Fail fast on unhealthy or overloaded upstreams

### Generic form
Before:
```text
function send_request(b, r):
    if not b.connected:
        connect(b)                       // each request waits for the time limit of a dead server
    append(b.queue, r)
```
After:
```text
function send_request(b, r):
    if b.bad or len(b.queue) >= MAX_QUEUE:
        return fail(r)                   // at once, so the client can go elsewhere
    append(b.queue, r)
function on_error(b):
    for r in take_all(b.queue):
        fail(r)
    b.errors += 1
    if b.errors >= 3:
        b.bad = true
        b.pause = min(max(b.pause * 2, 100), 30000)
        run_after(b.pause * random(0.5, 1), probe, b)
    else:
        connect_in_background(b)
function probe(b):                       // connects and asks for the version, without a request
    if try_probe(b):
        b.bad = false
        b.errors = 0
        b.pause = 0
    else:
        on_error(b)
// simulated, a server away for 19 of 40 s, a time limit of 3 s: a request takes 0.2 instead of 1313
// ms on average; 8 probes, back in use at most 30 s later
```

## memcached-141 — Return from a fan-out as soon as the answer is known

### Generic form
Before:
```text
function on_reply(q, r):                 // q asks several copies at once
    append(q.replies, r)
    if len(q.replies) == q.count:        // as slow as the slowest of them
        q.finish(first_hit(q.replies))
```
After:
```text
function on_reply(q, r):                 // q.seen starts at 0, q.done at false
    q.seen += 1
    if q.done:
        return
    if r.found or q.seen == q.count:     // a miss counts only when all have missed
        q.done = true
        q.finish(r)
// simulated, one reply in ten is slow: 91 -> 16 ms on average
// no gain for keys that nobody has: these still wait for the last reply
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

## memcached-147 — Fan out by rendering once and copying into a buffer per consumer

### Generic form
Before:
```text
function log(watchers, rec):
    for w in watchers:
        if w.wants(rec.kind):
            append_text(w.buffer, format(rec))           // formatted again for each of them
```
After:
```text
function log(watchers, rec):
    text = none
    for w in watchers:
        if w.wants(rec.kind):
            if text == none:
                text = format(rec)       // only if somebody wants it, and then once
            if len(w.buffer) + len(text) > w.limit:
                w.skipped += 1           // a slow reader loses records, the others do not
            else:
                append_text(w.buffer, text)
// counted, 4 watchers that each take half of the kinds: 2.1x fewer calls of format
// many watchers and long records: share one buffer with a reference count instead
```

## memcached-148 — Maintain statistics incrementally instead of scanning on demand

### Generic form
Before:
```text
function size_stats(cache):
    lock(cache.mutex)                    // everybody waits while millions of items are visited
    bins = filled(BINS, 0)
    for x in cache.items:
        bins[floor(x.size / 32)] += 1
    unlock(cache.mutex)
    return bins
```
After:
```text
function link_item(cache, x):            // with the lock that these two need anyway
    append(cache.items, x)
    x.counted = cache.tracking
    if x.counted:
        cache.bins[floor(x.size / 32)] += 1
function unlink_item(cache, x):
    remove_value(cache.items, x)
    if x.counted:                        // not if it came before tracking was turned on
        cache.bins[floor(x.size / 32)] -= 1
function size_stats(cache):
    return copy_of(cache.bins)
// the question takes as long as copying the bins, however many items there are
// what came before tracking was turned on is missing; turn it on at the start to have it all
```

## memcached-149 — Make bulk introspection non-blocking, bounded and lean

### Generic form
Before:
```text
function dump(c, out):
    lock(c.mutex)
    for i in c.items:
        write_socket(out, describe(i))   // a slow client stops every request
    unlock(c.mutex)
```
After:
```text
function dump(c, out):                   // c.items: slots; they are reused, not moved
    limit = len(c.items)                 // what is added later is not part of the dump
    at = 0
    while at < limit:
        text = []
        lock(c.mutex)
        for k in at..min(at + BATCH, limit):
            if c.items[k] != none:
                append(text, describe(c.items[k]))
        unlock(c.mutex)
        at += BATCH
        if len(text) > 0:
            write_socket(out, text)      // no lock held
// simulated, 10,000 items, BATCH 100, 1 ms for a write: the longest time with the lock 0.1 ms
// instead of 8,580
// not a picture of one moment: an item can change between two batches
```

## memcached-151 — Shrink limits in debug builds so rare performance paths get exercised

### Generic form
Before:
```text
BATCH = 1024                             // parts in one call
function flush(q):
    while length(q) > 0:
        send(q[0..min(BATCH, length(q))])
        q = q[min(BATCH, length(q))..]
```
After:
```text
BATCH = 1024
if DEBUG:
    BATCH = 3                            // the second turn of the loop now runs in every test
function flush(q):
    while length(q) > 0:
        send(q[0..min(BATCH, length(q))])
        q = q[min(BATCH, length(q))..]
// counted for tests with lists of up to 100 parts: 97 of 101 sizes instead of none need more than one call
// such values must not get into the finished program or into measurements
```
