# Before/after examples for seastar cards (6 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## seastar-NNN /{p=1;print;next} /^## /{p=0} p' seastar.md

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
