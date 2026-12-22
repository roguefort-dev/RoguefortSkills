# Before/after examples for dragonfly cards (38 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## dragonfly-NNN /{p=1;print;next} /^## /{p=0} p' dragonfly.md

## dragonfly-001 — Give each key two buckets and a small shared overflow

### Generic form
Before:
```text
fn find(k, hash) {
    let i = hash % slots
    while used[i] {                       // long runs in a nearly full table
        if key[i] == k { return value[i] }
        i = (i + 1) % slots
    }
    return null
}
```
After:
```text
fn find(k, hash) {
    let home = hash % HOME                // buckets 0..HOME are regular, the next STASH are shared
    let places = [home, (home + 1) % HOME]
    for b in HOME..HOME + STASH { places.push(b) }
    for b in places {
        for s in 0..count[b] {
            if key[b, s] == k { return value[b, s] }
        }
    }
    return null
}
```

## dragonfly-002 — Choose the emptier of two buckets and push one entry aside if both are full

### Generic form
Before:
```text
fn insert(k, hash) {
    let b = hash % BUCKETS
    if bucket[b].length < SLOTS { bucket[b].push(k); return true }
    return false                          // the table must grow
}
```
After:
```text
fn insert(k, hash) {                      // a key of bucket b may live in b or in b + 1
    let a = hash % BUCKETS, b = (a + 1) % BUCKETS, c = (b + 1) % BUCKETS
    let to = bucket[a].length <= bucket[b].length ? a : b
    if bucket[to].length < SLOTS { bucket[to].push(k); return true }
    if bucket[c].length < SLOTS {
        let i = bucket[b].findIndex(x => home_of(x) == b)     // it may move on to c
        if i >= 0 { bucket[c].push(bucket[b][i]); bucket[b][i] = k; return true }
    }
    return false                          // now use the overflow or grow
}
```

## dragonfly-003 — Search a fixed window and do not stop at empty slots

### Generic form
Before:
```text
fn find(k) {
    let i = home_of(k)
    while slot[i] != EMPTY {              // DELETED keeps the run connected
        if slot[i] == k { return i }
        i += 1
    }
    return -1
}
fn remove(k) { let i = find(k); if i >= 0 { slot[i] = DELETED } }
```
After:
```text
fn find(k) {
    let first = home_of(k), hits = 0
    for j in 0..WINDOW { hits |= (slot[first + j] == k) << j }      // no early exit
    return hits == 0 ? -1 : first + lowest_bit(hits)
}
fn remove(k) { let i = find(k); if i >= 0 { slot[i] = EMPTY } }
```

## dragonfly-004 — Keep the hash bits that a resize will need

### Generic form
Before:
```text
fn halve(old) {                           // bucket = top bits of the hash
    let table = make_lists(old.length / 2)
    for b in 0..old.length {
        for e in old[b] { table[floor(hash_of(e.key) * table.length)].push(e) }     // loads each key
    }
    return table
}
```
After:
```text
fn halve(old) {                           // e.bits holds the next BITS hash bits after the bucket bits
    let table = make_lists(old.length / 2)
    for b in 0..old.length {
        for e in old[b] {
            e.bits = ((b & 1) << (BITS - 1)) | (e.bits >> 1)      // one bucket bit moves into the slot
            table[b >> 1].push(e)
        }
    }
    return table
}
```

## dragonfly-005 — Make the scan cursor a prefix of the hash

### Generic form
Before:
```text
fn scan_step(cursor) {                    // bucket = low bits, so a resize mixes the order
    let log2 = log2_of(table.length), b = reverse_bits(cursor, 32) & (table.length - 1)
    emit(table[b])
    let next = reverse_bits(b, log2) + 1
    return next == table.length ? 0 : next * 2 ** (32 - log2)
}
```
After:
```text
fn scan_step(cursor) {                    // bucket = high bits of a 32-bit hash
    let width = 2 ** 32 / table.length
    let b = floor(cursor / width)
    emit(table[b])
    return b + 1 == table.length ? 0 : (b + 1) * width
}
```

## dragonfly-006 — Use a plain list instead of a map for a few keys

### Generic form
Before:
```text
let fields = new_map()
for i in 0..names.length {
    if !fields.has(names[i]) { fields.set(names[i], values[i]) }
}
let out = wanted.map(w => fields.has(w) ? fields.get(w) : null)
```
After:
```text
let out = wanted.map(w => {               // names is short; the first equal name counts
    for i in 0..names.length {
        if names[i].length == w.length && names[i] == w { return values[i] }
    }
    return null
})
```

## dragonfly-008 — Count distinct short pieces to guess if data will compress

### Generic form
Before:
```text
let packed = compress(data)
let out = packed.length < data.length ? packed : data
```
After:
```text
let rank = new_array(256, 0), windows = data.length - 5
for i in 0..windows {
    let h = hash_window(data, i, 6)                         // 6 bytes at i, 32-bit hash
    let r = lowest_bit((h >>> 8) | (1 << 24)) + 1
    rank[h & 255] = max(rank[h & 255], r)
}
let empty = 0, sum = 0
for r in rank { sum += 2 ** (0 - r); empty += r == 0 ? 1 : 0 }
let distinct = 0.7183 * 256 * 256 / sum
if distinct <= 640 && empty > 0 { distinct = 256 * ln(256 / empty) }      // better for small counts
let out = data
if windows > 0 && distinct < LIMIT * windows { let p = compress(data); if p.length < data.length { out = p } }
```

## dragonfly-013 — Merge many sorted lists in pairs, not one after another

### Generic form
Before:
```text
let out = []
for l in lists { out = merge_two(out, l) }        // copies out again and again
```
After:
```text
let level = lists.slice()
while level.length > 1 {
    let next = []
    for i in 0..level.length step 2 {
        next.push(i + 1 < level.length ? merge_two(level[i], level[i + 1]) : level[i])
    }
    level = next
}
let out = level.length > 0 ? level[0] : []
```

## dragonfly-015 — Track the most frequent keys in a small fixed table

### Generic form
Before:
```text
fn touch(k) { exact.set(k, (exact.has(k) ? exact.get(k) : 0) + 1) }      // one entry for each key
```
After:
```text
fn touch(k) {
    let h = hash(k)
    for row in 0..ROWS {
        let c = cells[row, (h >>> (row * 8)) % WIDTH]
        if c.count == 0 { c.tag = h; c.key = k; c.count = 1 }
        else if c.tag == h { c.count += 1 }
        else if random() < 1.08 ** (0 - c.count) {
            c.count -= 1
            if c.count == 0 { c.tag = h; c.key = k; c.count = 1 }
        }
    }
}
```

## dragonfly-016 — Keep free ranges in two orders

### Generic form
Before:
```text
fn allocate(size) {
    let best = -1
    for i in 0..ranges.length {           // looks at every free range
        if ranges[i].size >= size && (best < 0 || ranges[i].size < ranges[best].size) { best = i }
    }
    return best < 0 ? -1 : take(ranges, best, size)
}
```
After:
```text
fn allocate(size) {                       // by_size is sorted by size, then start
    let i = first_at_least(by_size, size)
    if i == by_size.length { return -1 }
    let r = by_size[i]
    remove(r)                             // from both orders
    if r.size > size { insert({ start: r.start + size, size: r.size - size }) }
    return r.start
}
fn release(start, size) {                 // by_start finds both neighbours directly
    let left = ends_at(start), right = starts_at(start + size)
    if left != null { remove(left); start = left.start; size += left.size }
    if right != null { remove(right); size += right.size }
    insert({ start: start, size: size })
}
```

## dragonfly-020 — Register a lock only when another task could see it

### Generic form
Before:
```text
fn run_short(tx) {                        // one owner thread, many tasks
    register(tx.keys)                     // a table write for each key
    tx.run()
    unregister(tx.keys)
}
```
After:
```text
fn run_short(tx) {
    if running != null && !running.registered {
        register(running.keys); running.registered = true      // on behalf of the paused one
    }
    if running != null || !all_free(tx.keys) { return wait_in_queue(tx) }
    running = tx
    tx.run()                              // may pause and let other tasks in
    running = null
    if tx.registered { unregister(tx.keys); tx.registered = false }
}
```

## dragonfly-025 — Skip expensive storage for entries that expire soon

### Generic form
Before:
```text
for e in entries {
    if e.size >= MIN_SIZE { writes += 1; store(e) }
}
```
After:
```text
for e in entries {
    let short_lived = e.end != 0 && e.end - now < MIN_LIFE
    if e.size >= MIN_SIZE && (!short_lived || memory_is_short) { writes += 1; store(e) }
}
```

## dragonfly-026 — Grow a table by splitting one segment, not by copying the table

### Generic form
Before:
```text
fn insert(k) {
    if size == table.length * SLOTS {
        let old = table
        table = make_buckets(old.length * 2)
        for b in old { for_each(b, x => table[hash(x) % table.length].push(x)) }
    }
    table[hash(k) % table.length].push(k)
    size += 1
}
```
After:
```text
fn insert(k) {                            // directory has 1 << depth entries
    let s = directory[top_bits(hash(k), depth)]
    while s.keys.length == CAPACITY {     // keys with equal hashes must have another way out
        if s.depth == depth { directory = directory.flatMap(x => [x, x]); depth += 1 }
        let d = s.depth + 1, right = { depth: d, keys: s.keys.filter(x => (top_bits(hash(x), d) & 1) == 1) }
        s.keys = s.keys.filter(x => (top_bits(hash(x), d) & 1) == 0)
        s.depth = d
        for i in 0..directory.length {
            if directory[i] == s && ((i >> (depth - d)) & 1) == 1 { directory[i] = right }
        }
        s = directory[top_bits(hash(k), depth)]
    }
    s.keys.push(k)
}
```

## dragonfly-031 — Walk over a range once and delete it in one step

### Generic form
Before:
```text
let out = []
while out.length < k && list.length > 0 {
    let at = find_by_rank(list, 0)        // a new search for each entry
    out.push(list[at])
    list.splice(at, 1)                    // and a new repair
}
```
After:
```text
let out = []
let at = find_by_rank(list, 0), end = min(at + k, list.length)
for i in at..end { out.push(list[i]) }
if end > at { list.splice(at, end - at) }
```

## dragonfly-032 — Use the position in a bucket as the age of an entry

### Generic form
Before:
```text
fn hit(e) {                               // one doubly linked list for the whole cache
    e.prev.next = e.next
    e.next.prev = e.prev
    e.next = head.next; e.prev = head
    head.next.prev = e; head.next = e
}
fn victim() { return tail.prev.key }
```
After:
```text
fn hit(b, s) {                            // slot 0 is the most valuable place
    if s > 0 {
        let t = slot[b, s - 1]
        slot[b, s - 1] = slot[b, s]
        slot[b, s] = t
    }
}
fn victim(b) { return slot[b, SLOTS - 1] }
```

## dragonfly-039 — Copy to disk early but keep the memory until it is needed

### Generic form
Before:
```text
fn offload(e) { write_disk(e); e.memory = null }
fn free_memory() {                        // called when memory is short
    let e = coldest(hot)
    hot.delete(e)
    offload(e)                            // must wait for the disk now
}
fn read(e) {
    if e.memory == null { e.memory = read_disk(e); hot.add(e) }
    return e.memory
}
```
After:
```text
fn offload(e) { write_disk(e); hot.delete(e); cool.add(e) }      // early, in the background
fn free_memory() {
    let e = coldest(cool)
    cool.delete(e)
    e.memory = null                       // immediate: the disk has a copy
}
fn read(e) {
    if e.memory == null { e.memory = read_disk(e); hot.add(e) }
    if cool.has(e) { cool.delete(e); hot.add(e); forget_disk(e) }      // no disk access
    return e.memory
}
```

## dragonfly-040 — Write a hint in the home bucket when an entry goes to the overflow

### Generic form
Before:
```text
fn find_overflow(home, k, hash) {
    for e in stash {                      // every miss pays for this
        if e.key == k { return e.value }
    }
    return null
}
```
After:
```text
fn find_overflow(home, k, hash) {
    for h in hints[home] {                // at most 4 hints: fingerprint and position
        if h.tag == (hash & 255) && stash[h.at].key == k { return stash[h.at].value }
    }
    if unhinted[home] == 0 { return null }      // every overflowed entry has a hint
    for e in stash {
        if e.key == k { return e.value }
    }
    return null
}
```

## dragonfly-052 — Reduce a whole word of a CRC with shifts and XOR

### Generic form
Before:
```text
let crc = 0                               // polynomial x^16 + x^12 + x^5 + 1
for i in 0..data.length {
    crc = ((crc << 8) & 0xffff) ^ table[(crc >> 8) ^ data[i]]
}
```
After:
```text
let crc = 0, words = data.length >> 2
for w in 0..words {
    let q = (crc << 16) ^ big_endian_32(data, 4 * w)
    q ^= (q >>> 4) ^ (q >>> 11) ^ (q >>> 16)          // multiply by the reciprocal ...
    q ^= (q >>> 8) ^ (q >>> 22)                       // ... one factor at a time
    q ^= q >>> 16
    crc = (q ^ (q << 5) ^ (q << 12)) & 0xffff         // rest = low bits of q times the polynomial
}
for i in 4 * words..data.length {
    crc = ((crc << 8) & 0xffff) ^ table[(crc >> 8) ^ data[i]]
}
```

## dragonfly-057 — Put a colliding entry into an empty neighbour bucket

### Generic form
Before:
```text
fn insert(b, x) {
    chain[b].push(x)                      // allocates a node on each collision
}
fn find(b, x) { return chain[b].includes(x) }
```
After:
```text
fn insert(b, x) {                         // chain has one spare bucket at each end, 1 <= b <= n
    for at in [b, b - 1, b + 1] {
        if chain[at].length == 0 { chain[at].push(x); return }
    }
    chain[b].push(x)
}
fn find(b, x) {
    return chain[b].includes(x) || chain[b - 1].includes(x) || chain[b + 1].includes(x)
}
```

## dragonfly-059 — Replace an 8-byte pointer by a 4-byte segment and offset

### Generic form
Before:
```text
let place = memory_of(address)            // 8 bytes per reference
let out = place
```
After:
```text
fn shorten(address) {                     // segments are aligned to SEGMENT = 2^23 bytes
    let base = address - address % SEGMENT
    if !index.has(base) { index.set(base, bases.length); bases.push(base) }
    return index.get(base) * 2 ** 20 + (address % SEGMENT) / 8      // fits in 32 bits
}
fn resolve(ref) {
    return bases[floor(ref / 2 ** 20)] + (ref % 2 ** 20) * 8
}
let out = memory_of(resolve(shorten(address)))
```

## dragonfly-062 — Do not store an allocator pointer in every small container

### Generic form
Before:
```text
fn make_node(value, pool) {
    return { value: value, pool: pool }           // 8 more bytes in each node
}
fn free_node(node) { node.pool.free(node.value) }
```
After:
```text
fn make_node(value, pool) { return { value: value } }
fn free_node(node) { current_pool().free(node.value) }     // one variable per thread
```

## dragonfly-066 — Separate the links of a graph from its large vectors

### Generic form
Before:
```text
fn add(id, vector) {
    nodes.set(id, { links: [], vector: vector.slice() })      // a second copy of the data
}
fn distance_to(id, q) { return distance(nodes.get(id).vector, q) }
```
After:
```text
fn add(id, vector) {                      // the owner must not move or change the vector
    nodes.set(id, { links: [], vector: vector })              // only its address
}
fn distance_to(id, q) { return distance(nodes.get(id).vector, q) }
```

## dragonfly-073 — Remove from a pool only what was never used in the last period

### Generic form
Before:
```text
fn take() { return pool.length > 0 ? pool.pop() : create() }
fn give(x, now) { pool.push(x) }          // stays at the size of the highest peak
```
After:
```text
fn take() {
    let x = pool.length > 0 ? pool.pop() : create()
    low = min(low, pool.length)
    return x
}
fn give(x, now) {
    pool.push(x)
    if now - window_start >= WINDOW {
        if low > 0 { pool.pop() }         // low objects were idle all the time
        low = pool.length; window_start = now
    }
}
```

## dragonfly-082 — Represent a key lock by two counters

### Generic form
Before:
```text
fn acquire(id, k, write) {
    let entry = holders.has(k) ? holders.get(k) : []
    let free = true
    for h in entry { if (h.write || write) { free = false } }      // walks all holders
    entry.push({ id: id, write: write })
    holders.set(k, entry)
    return free
}
```
After:
```text
fn acquire(id, k, write) {                // owner thread only; count starts at zero
    let f = fingerprint(k)
    let free = count[f, 1] == 0 && (!write || count[f, 0] == 0)
    count[f, write ? 1 : 0] += 1          // also if not free: later ones see this intent
    return free
}
```

## dragonfly-083 — Take a global number only for work that spans several owners

### Generic form
Before:
```text
fn schedule(tx) {
    tx.number = fetch_add(counter, 1)     // shared by all threads
    for o in tx.owners { enqueue(o, tx) }
}
```
After:
```text
fn schedule(tx) {
    if tx.owners.length > 1 {
        tx.number = fetch_add(counter, 1)
    } else {
        tx.number = last_number[tx.owners[0]]      // behind everything already queued there
    }
    for o in tx.owners { enqueue(o, tx) }
}
```

## dragonfly-084 — Send a run of commands to their owners in one step

### Generic form
Before:
```text
for c in commands { replies.push(visit(owner_of(c), [c])[0]) }       // one round trip each
```
After:
```text
let lists = [], order = [], taken = zeros(OWNERS)
for o in 0..OWNERS { lists.push([]) }
fn flush() {
    let done = []
    for o in 0..OWNERS { done.push(lists[o].length > 0 ? visit(o, lists[o]) : []) }     // in parallel
    for o in order { replies.push(done[o][taken[o]]); taken[o] += 1 }
    for o in 0..OWNERS { lists[o] = []; taken[o] = 0 }
    order = []
}
for c in commands {
    let o = owner_of(c)                   // -1: the command needs several owners
    if o < 0 { flush(); replies.push(run_alone(c)) } else { lists[o].push(c); order.push(o) }
}
flush()
```

## dragonfly-086 — Bind a connection to the thread it talks to most

### Generic form
Before:
```text
fn handle(c, key) {
    if owner_of(key) != c.home { hops += 2 }      // there and back, for each request
    return read(key)
}
```
After:
```text
fn handle(c, key) {
    let o = owner_of(key)
    if o != c.home && !c.moved {
        c.home = o                        // unregister the socket here, register it there
        c.moved = true                    // at most once: do not jump back and forth
        moves += 1
    }
    if o != c.home { hops += 2 }
    return read(key)
}
```

## dragonfly-090 — Allow many writers together if only readers and writers conflict

### Generic form
Before:
```text
fn enter(kind) {
    if kind == WRITE { while active > 0 || writing { wait() } writing = true }
    else { while writing { wait() } active += 1 }
}
fn leave(kind) { if kind == WRITE { writing = false } else { active -= 1 } }
```
After:
```text
fn enter(kind) {                          // each function body is one critical section
    if active > 0 && mode != kind {
        waiting[kind] += 1
        while mode != kind { wait() }
        waiting[kind] -= 1
    } else { mode = kind }
    active += 1
}
fn leave(kind) {
    active -= 1
    let other = 1 - kind
    if active == 0 && waiting[other] > 0 { mode = other }     // wake that group
}
```

## dragonfly-091 — Take a consistent snapshot with a version number per bucket

### Generic form
Before:
```text
fn snapshot() {
    let frozen = buckets.map(b => copy_of(b))     // a full copy, or a fork
    for b in frozen { emit(b); pause() }
}
fn write(b, k, v) { buckets[b].set(k, v) }
```
After:
```text
fn save(b, epoch) {                       // no pause between the test and the emit
    if version[b] < epoch { version[b] = epoch; emit(copy_of(buckets[b])) }
}
fn snapshot() {
    active = next_number()
    for b in 0..buckets.length { save(b, active); pause() }
    active = 0
}
fn write(b, k, v) {                       // the same thread owns the buckets
    if active > 0 { save(b, active) }
    buckets[b].set(k, v)
    version[b] = max(version[b], active)
}
```

## dragonfly-092 — Give each background write a number and drop outdated results

### Generic form
Before:
```text
fn store_later(k) {
    lock(k)                               // changes to k must wait for the disk
    start_write(k, data.get(k), place => { on_disk.set(k, place); unlock(k) })
}
fn change(k, v) { wait_unlocked(k); on_disk.delete(k); data.set(k, v) }
```
After:
```text
fn store_later(k) {
    let mine = numbers.get(k) + 1
    numbers.set(k, mine)
    start_write(k, data.get(k), place => {
        if numbers.get(k) == mine { on_disk.set(k, place) } else { free_place(place) }
    })
}
fn change(k, v) {                         // does not wait
    numbers.set(k, numbers.get(k) + 1)
    on_disk.delete(k)
    data.set(k, v)
}
```

## dragonfly-094 — Run queued work early if it shares nothing with the work before it

### Generic form
Before:
```text
fn next_ready(queue) {
    if queue.length > 0 && queue[0].armed { return 0 }
    return -1                             // the head waits, so all wait
}
```
After:
```text
fn next_ready(queue) {
    if queue.length > 0 && queue[0].armed { return 0 }
    for i in 1..queue.length {            // free: no key of it was in use when it was queued
        if queue[i].armed && queue[i].free { return i }
    }
    return -1
}
```

## dragonfly-095 — Return a pooled object before you start to wait

### Generic form
Before:
```text
fn load_script(text) {
    let tool = borrow()
    let id = compile_with(tool, text)
    wait_for_log(id)                      // long, and the tool is still ours
    give_back(tool)
    return id
}
```
After:
```text
fn load_script(text) {
    let tool = borrow()
    let id = compile_with(tool, text)
    give_back(tool)
    wait_for_log(id)
    return id
}
```

## dragonfly-097 — Use a fence of bytes instead of waiting for an empty queue

### Generic form
Before:
```text
fn flushed(fence) { return pushed == written }     // others keep pushing
fn begin_wait() { return 0 }
```
After:
```text
fn begin_wait() { return pushed }         // both counters only grow
fn flushed(fence) { return written >= fence }
```

## dragonfly-099 — Force a rest when background work has used its share

### Generic form
Before:
```text
fn tick(now) {                            // called again at once while work is left
    step()
    return now
}
```
After:
```text
fn tick(now) {                            // returns the time after the call
    if now < rest_until { return now }
    let after = now + step()              // step returns the time it took
    burst += after - now
    if burst >= MAX_BURST {
        rest_until = after + REST
        burst = 0
    }
    return after
}
```

## dragonfly-101 — Refuse background work when its queue is long

### Generic form
Before:
```text
fn maybe_store(e) {
    pending += 1                          // without a limit
    start_write(e)
}
```
After:
```text
fn maybe_store(e) {
    if pending >= DEPTH {
        skipped += 1                      // shows that the disk is too slow
        return
    }
    pending += 1
    start_write(e)                        // lowers pending at completion
}
```

## dragonfly-112 — Write one file for each data owner in parallel

### Generic form
Before:
```text
let file = []
for step in 0..longest(parts) {
    for p in parts { if step < p.length { wait_for_turn(); file.push(p[step]) } }
}
let files = [file]
```
After:
```text
let files = []
for p in parts { files.push([]) }
parallel for i in 0..parts.length {
    for x in parts[i] { files[i].push(x) }        // no waiting for others
}
```

## dragonfly-116 — Store ASCII text with seven bits per character

### Generic form
Before:
```text
let out = text.slice()                    // one byte per character
```
After:
```text
let out = []                              // precondition: every byte is below 128
let whole = text.length - text.length % 8
for i in 0..whole step 8 {
    for j in 0..7 {                       // the last character fills the free top bits
        out.push((text[i + j] >> j) | ((text[i + j + 1] << (7 - j)) & 255))
    }
}
for i in whole..text.length { out.push(text[i]) }
```

## dragonfly-118 — Allocate task stacks from small pages and only as large as needed

### Generic form
Before:
```text
fn resident(stacks) {                     // stacks from the general heap with large pages
    let pages = new_set()
    for s in stacks {
        for a in s.base..s.base + s.used { pages.add(floor(a / LARGE)) }
    }
    return pages.size * LARGE
}
```
After:
```text
fn resident(stacks) {                     // the same stacks from memory with small pages
    let pages = new_set()
    for s in stacks {
        for a in s.base..s.base + s.used { pages.add(floor(a / SMALL)) }
    }
    return pages.size * SMALL
}
```
