# Before/after examples for seastar cards (18 cards)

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
