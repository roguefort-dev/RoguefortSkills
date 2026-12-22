# Before/after examples for crossbeam cards (31 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## crossbeam-NNN /{p=1;print;next} /^## /{p=0} p' crossbeam.md

## crossbeam-001 — Look at the head and take it only if it is ready

### Generic form
Before:
```text
bag = pop(garbage_queue)
if bag == NONE:
    return NONE
if global_epoch - bag.epoch >= 2:
    return bag
push_front(garbage_queue, bag)       // not yet: put it back
return NONE
```
After:
```text
loop:
    node = first_node(garbage_queue)
    if node == null:
        return NONE
    if global_epoch - node.bag.epoch < 2:
        return NONE                  // nothing removed, nothing written
    if compare_and_swap_head(garbage_queue, node, node.next):
        return node.bag
```

## crossbeam-003 — Remember the highest level in use and start searches there

### Generic form
Before:
```text
search(list, key):
    level = MAX_LEVELS
    while level > 0:                 // mostly empty levels at the top
        level = level - 1
        advance_on(list, level, key)
```
After:
```text
search(list, key):
    level = list.highest_used        // hint, only ever raised
    while level > 0 and list.head.next[level - 1] == null:
        level = level - 1            // skip levels that are empty now
    while level > 0:
        level = level - 1
        advance_on(list, level, key)
// insert with height h, before linking: highest_used = max(highest_used, h)
```

## crossbeam-007 — In long loops refresh the critical section, and write only if something has changed

### Generic form
Before:
```text
for i in 0..count:
    if i % 100 == 0:
        leave()
        enter()                      // store and full fence every time
    process(i)
```
After:
```text
for i in 0..count:
    if i % 100 == 0:                 // hold no protected pointers here
        now_epoch = atomic_load(global_epoch) | ACTIVE
        if load_relaxed(my_epoch) != now_epoch:
            store_release(my_epoch, now_epoch)
    process(i)
```

## crossbeam-008 — Give up an optional global scan as soon as it cannot succeed or someone else is doing it

### Generic form
Before:
```text
try_advance():
    all_current = true
    for thread in registry:
        if thread is active and thread.epoch != global_epoch:
            all_current = false
    if all_current:
        global_epoch = global_epoch + 1
```
After:
```text
try_advance():
    for thread in registry:
        if scan was disturbed by a rival scanner:
            return                   // the rival finishes the job
        if thread is active and thread.epoch != global_epoch:
            return                   // cannot succeed now, retry later
    global_epoch = global_epoch + 1
```

## crossbeam-010 — Enter the expensive section only when the count really reaches zero

### Generic form
Before:
```text
release(node):
    guard = enter_protected_region()     // full fence every time
    if atomic_fetch_sub(node.references, 1) == 1:
        guard.defer(free, node)
    leave_protected_region(guard)
```
After:
```text
release(node):
    if atomic_fetch_sub(node.references, 1) == 1:    // release ordering
        acquire_fence()
        guard = enter_protected_region()
        guard.defer(free, node)
        leave_protected_region(guard)
```

## crossbeam-012 — Batch small deferred frees, but push large ones out at once

### Generic form
Before:
```text
retire(buffer):
    local_bag.append(buffer)
    if local_bag is full:
        hand_over(local_bag)
```
After:
```text
retire(buffer):
    local_bag.append(buffer)
    if local_bag is full or size_of(buffer) >= LARGE:   // for example 1 KiB
        hand_over(local_bag)
        try_collect()
```

## crossbeam-018 — Do not issue a second full fence when a neighbouring step has just executed one

### Generic form
Before:
```text
front = atomic_load(q.front)
full_fence()
enter_protected_region()             // contains a full fence itself
back = atomic_load(q.back)
```
After:
```text
front = atomic_load(q.front)
if already_protected():              // nested: entering will not fence
    full_fence()
enter_protected_region()             // otherwise this fence orders both loads
back = atomic_load(q.back)
```

## crossbeam-021 — Rely on address dependency instead of an acquire load when following a published pointer

### Generic form
Before:
```text
node = load_acquire(list.head)
while node != null:
    visit(node.value)
    node = load_acquire(node.next)
```
After:
```text
load_consume(address):
    if target is ARM and not race_checking:
        value = load_relaxed(address)
        compiler_barrier()
        return value
    return load_acquire(address)

node = load_consume(list.head)
while node != null:
    visit(node.value)                // address depends on node
    node = load_consume(node.next)
```

## crossbeam-022 — Use the address of a live local object as a unique identifier

### Generic form
Before:
```text
operation_id = atomic_fetch_add(global_counter, 1)
register(queue, operation_id)
```
After:
```text
token = local_object()               // at least 1 byte, stays in place
operation_id = address_of(token)     // unique while token is alive
register(queue, operation_id)
wait()
unregister(queue, operation_id)      // before token goes out of scope
```

## crossbeam-025 — Pack a flag below a counter and compare counters by wrapping signed distance

### Generic form
Before:
```text
// two fields, unsigned distance
if a.count >= b.count:
    distance = a.count - b.count
else:
    distance = b.count - a.count     // loses the direction
expired = distance > 1
```
After:
```text
// word = (count << 1) | flag; arithmetic wraps at the word size
distance = as_signed(a.word - (b.word & ~1)) >> 1    // arithmetic shift
expired = distance >= 2
// a's flag falls out in the shift. Valid while the true distance is below a
// quarter of the word range. A negative distance now counts as not expired,
// where the old form gave a wrong "expired".
```

## crossbeam-026 — Let the compiler choose a native atomic by size and alignment and fall back to a lock only otherwise

### Generic form
Before:
```text
load(cell):                          // any type
    lock(lock_for(address_of(cell)))
    value = cell.data
    unlock(lock_for(address_of(cell)))
    return value
```
After:
```text
load(cell):                          // conditions decided at compile time
    if size_of(T) == 0:
        return the only value of T
    for W in (1, 2, 4, 8) bytes where the target has atomics:
        if size_of(T) == W and align_of(T) >= W:
            return bits_to_T(atomic_load_integer(cell, W))
    return load_with_lock(cell)
```

## crossbeam-031 — Store the variant tag in the handle and point straight at the concrete object

### Generic form
Before:
```text
handle = pointer to shared
shared = { counts, tag, union_of_all_variants }

send(handle, item):
    switch handle.shared.tag:        // load through the pointer
        ARRAY: array_send(handle.shared.array, item)
        LIST: list_send(handle.shared.list, item)
```
After:
```text
handle = { tag, pointer to concrete }

send(handle, item):
    switch handle.tag:               // already in a register
        ARRAY: array_send(handle.concrete, item)
        LIST: list_send(handle.concrete, item)
```

## crossbeam-034 — Store a small constant in the low bits of the reference count

### Generic form
Before:
```text
node.height = height                 // 8 bytes with padding
node.references = 1

if atomic_fetch_sub(node.references, 1) == 1:
    free(node, node.height)
```
After:
```text
HEIGHT_BITS = 5                      // heights 1..=32 stored as height - 1
ONE = 1 << HEIGHT_BITS
node.word = (1 * ONE) | (height - 1)

old = atomic_fetch_sub(node.word, ONE)
if (old >> HEIGHT_BITS) == 1:
    free(node, (old & (ONE - 1)) + 1)
```

## crossbeam-036 — Let the slot bits decide which reader frees a shared block

### Generic form
Before:
```text
enter_protected_region()         // full fence on every operation
read_item(block, i)
if i == LAST:
    retire_later(block)          // freed after all threads moved on
leave_protected_region()
```
After:
```text
// after reading item i; LAST = SLOTS - 1, all bits start at 0
if i == LAST:
    destroy_from(block, 0)
else if (atomic_fetch_or(block.bits[i], READ) & DESTROY) != 0:
    destroy_from(block, i + 1)

destroy_from(block, start):
    for k in start..LAST:        // LAST itself was read by the initiator
        if (atomic_fetch_or(block.bits[k], DESTROY) & READ) == 0:
            return               // reader k takes over
    free(block)
```

## crossbeam-038 — Hand over a message through the waiting thread's own stack

### Generic form
Before:
```text
packet = allocate_packet()
packet.lock = new_lock()
packet.message = item
enqueue(senders, packet)
sleep_until_paired()
wait_until_taken(packet)
free(packet)
```
After:
```text
packet = local_object()              // on the sleeper's stack
packet.message = item
packet.ready = 0
enqueue(senders, address_of(packet))
sleep_until_paired()                 // the peer now owns packet.message
while atomic_load(packet.ready) == 0:
    backoff()
// peer: item = packet.message, then atomic_store(packet.ready, 1), its last access
```

## crossbeam-039 — Put both sides' counts and the shared state into one allocation, and let the second side free it

### Generic form
Before:
```text
clone_sender(h):
    atomic_fetch_add(h.shared.senders, 1)
    atomic_fetch_add(h.shared.owners, 1)

drop_sender(h):
    if atomic_fetch_sub(h.shared.senders, 1) == 1:
        disconnect(h.shared)
    if atomic_fetch_sub(h.shared.owners, 1) == 1:
        free(h.shared)
```
After:
```text
clone_sender(h):
    atomic_fetch_add(h.shared.senders, 1)

drop_sender(h):                      // drop_receiver is the mirror image
    if atomic_fetch_sub(h.shared.senders, 1) == 1:
        disconnect(h.shared)
        if atomic_swap(h.shared.destroy, true):
            free(h.shared)           // the other side ended before us
```

## crossbeam-044 — Give every ring slot a turn number so producers and consumers claim slots without a lock

### Generic form
Before:
```text
lock(ring)
if tail - head == capacity:
    unlock(ring)
    return false
slots[tail & (capacity - 1)].value = item
tail = tail + 1
unlock(ring)
return true
```
After:
```text
// capacity: power of two, >= 2. Start: tail = head = 0, slots[i].stamp = i
tail = atomic_load(tail_index)
loop:
    slot = slots[tail & (capacity - 1)]
    stamp = atomic_load(slot.stamp)
    if stamp == tail and compare_and_swap(tail_index, tail, tail + 1):
        slot.value = item
        atomic_store(slot.stamp, tail + 1)    // now readable
        return true
    if stamp < tail:
        return false    // full, or the reader of this slot has not finished yet
    tail = atomic_load(tail_index)
// pop: ready when stamp == head + 1; afterwards it stores stamp = head + capacity
```

## crossbeam-045 — Read the other side's index only when the slot itself suggests full or empty

### Generic form
Before:
```text
tail = atomic_load(tail_index)
head = atomic_load(head_index)     // line owned by the consumers
if tail - head == capacity:
    return FULL
if atomic_load(slots[tail & mask].stamp) != tail:
    return RETRY
return CAN_CLAIM
```
After:
```text
tail = atomic_load(tail_index)
if atomic_load(slots[tail & mask].stamp) == tail:
    return CAN_CLAIM               // consumer line not touched
full_fence()
head = atomic_load(head_index)
if tail - head == capacity:
    return FULL
return RETRY                       // stale tail, or a peer in mid-operation
```

## crossbeam-048 — Choose the wait according to why the attempt failed

### Generic form
Before:
```text
loop:
    result = try_once()
    if result == DONE:
        return
    spin_or_yield(step)          // same treatment for both causes
    step = step + 1
```
After:
```text
loop:
    result = try_once()
    if result == DONE:
        return
    if result == LOST_RACE:      // someone else made progress
        pause(1 << min(step, 6))
    else:                        // PEER_UNFINISHED: wait for that thread
        if step <= 6:
            pause(1 << step)
        else:
            yield_time_slice()
    step = step + 1
```

## crossbeam-050 — Record a fact that can no longer change in your own word and skip the shared check

### Generic form
Before:
```text
// one receive; head and tail count items, BLOCK items per block
full_fence()
tail = atomic_load(tail_index)
if head == tail:
    return EMPTY
claim(head)
```
After:
```text
if not more_blocks:              // bit kept beside head, cleared at each new block
    full_fence()
    tail = atomic_load(tail_index)
    if head == tail:
        return EMPTY
    if head / BLOCK != tail / BLOCK:
        more_blocks = true       // rest of this block is known to be filled or claimed
claim(head)
```

## crossbeam-052 — Finish a stalled peer's last step instead of waiting for it

### Generic form
Before:
```text
loop:
    last = atomic_load(tail)
    if atomic_load(last.next) != null:
        pause()                  // wait until the other thread moves tail
        continue
    if compare_and_swap(last.next, null, node):
        atomic_store(tail, node)
        return
```
After:
```text
loop:
    last = atomic_load(tail)
    next = atomic_load(last.next)
    if next != null:
        compare_and_swap(tail, last, next)   // help, then try again
        continue
    if compare_and_swap(last.next, null, node):
        compare_and_swap(tail, last, node)   // may already have been done
        return
```

## crossbeam-054 — Let one compare-and-swap decide which of many events wakes a waiter

### Generic form
Before:
```text
lock(global_select_lock)
if waiter.result == NONE:
    waiter.result = my_source
    wake(waiter)
    won = true
else:
    won = false
unlock(global_select_lock)
```
After:
```text
// waiter.state is WAITING while the wait is open; ids are never WAITING
won = compare_and_swap(waiter.state, WAITING, my_source)
if won:
    wake(waiter)
// timeout uses the same claim: compare_and_swap(waiter.state, WAITING, TIMED_OUT)
```

## crossbeam-055 — Claim the next tick with one atomic step, then sleep without holding anything

### Generic form
Before:
```text
loop:
    due = atomic_load(next_due)
    t = now()
    if t >= due and compare_and_swap(next_due, due, t + period):
        return due
    if t < due:
        sleep(due - t)           // everybody sleeps for the same tick
```
After:
```text
loop:
    due = atomic_load(next_due)
    t = now()
    if compare_and_swap(next_due, due, max(due, t) + period):
        if t < due:
            sleep(due - t)       // this tick already belongs to us
        return due
// differs by design: the following due time no longer drifts with wake-up delay
```

## crossbeam-056 — When a full ring should drop its oldest item, overwrite it in one combined step

### Generic form
Before:
```text
push_latest(ring, item):
    while not ring.push(item):       // full
        ring.pop()                   // drop oldest, then race for the gap
```
After:
```text
// single-threaded view; shared version: claim tail by compare-and-swap,
// then advance head, swap the value and publish the slot's new stamp
push_latest(ring, item):
    slot = ring.tail % capacity
    if ring.tail - ring.head == capacity:
        ring.head = ring.head + 1    // the slot at tail holds the oldest item
    ring.values[slot] = item
    ring.tail = ring.tail + 1
```

## crossbeam-057 — Use an expensive exchange only when owner and thief could meet on the last item

### Generic form
Before:
```text
pop(q):                              // owner, newest item
    lock(q)
    if q.back == q.front:
        unlock(q)
        return EMPTY
    q.back = q.back - 1
    item = q.items[q.back & mask]
    unlock(q)
    return item
```
After:
```text
pop(q):                              // owner only; indices are signed
    back = q.back - 1
    atomic_store(q.back, back)       // announce, then look
    full_fence()
    front = atomic_load(q.front)
    if back < front:                 // was empty
        atomic_store(q.back, back + 1)
        return EMPTY
    item = q.items[back & mask]
    if back == front:                // last item: a thief may want it too
        if not compare_and_swap(q.front, front, front + 1):
            item = EMPTY
        atomic_store(q.back, back + 1)
    return item
```

## crossbeam-059 — Cut a batch at the block boundary so that one exchange claims all of it

### Generic form
Before:
```text
taken = 0
while taken < wanted:
    item = pop(q)                    // one contended exchange per item
    if item == EMPTY:
        break
    out[taken] = item
    taken = taken + 1
```
After:
```text
head = atomic_load(q.head)
offset = head % BLOCK
available = min(atomic_load(q.tail) - head, BLOCK - offset)
count = min(available, wanted)
if count > 0 and compare_and_swap(q.head, head, head + count):
    for i in 0..count:
        out[i] = take_slot(q.head_block, offset + i)
else:
    count = 0                        // empty or lost race: caller decides
// may return fewer than wanted at a block boundary
```

## crossbeam-061 — After a failed unlink go on from the link you were given instead of restarting

### Generic form
Before:
```text
if curr is marked:
    (swapped, seen) = compare_and_swap(pred.next, curr, succ)
    if swapped:
        curr = succ
    else:
        pred = list_head             // start again
        curr = atomic_load(list_head.next)
```
After:
```text
if curr is marked:
    (swapped, seen) = compare_and_swap(pred.next, curr, succ)
    if swapped:
        curr = succ
    else if seen has its removed mark set:   // pred itself was removed
        pred = list_head
        curr = atomic_load(list_head.next)
    else:
        curr = seen                  // somebody else unlinked it; carry on
```

## crossbeam-062 — Delete by setting a spare pointer bit, and unlink during later traversals

### Generic form
Before:
```text
remove(list, node):
    lock(list)
    prev = list.head
    while prev.next != node:         // linear search for the predecessor
        prev = prev.next
    prev.next = node.next
    unlock(list)
```
After:
```text
remove(node):
    atomic_fetch_or(node.next, 1)    // addresses are even

traverse(list):
    prev = list.head
    curr = atomic_load(prev.next)
    // for each curr != null:
    //   succ = atomic_load(curr.next)
    //   if (succ & 1) != 0: unlink curr from prev by compare-and-swap
    //   else: visit(curr), then prev = curr
    //   curr = succ without the mark
```

## crossbeam-064 — Do not raise the version when a locked section changed nothing

### Generic form
Before:
```text
compare_and_set(cell, expected, new):
    old = lock_for_write(cell)
    same = (cell.data == expected)
    if same:
        cell.data = new
    atomic_store(cell.version, old + 2)    // readers retry in any case
    return same
```
After:
```text
compare_and_set(cell, expected, new):
    old = lock_for_write(cell)
    same = (cell.data == expected)
    if same:
        cell.data = new
        atomic_store(cell.version, old + 2)
    else:
        atomic_store(cell.version, old)    // unlock, nothing changed
    return same
```

## crossbeam-066 — Split a read-mostly lock into shards: read one, write all

### Generic form
Before:
```text
read():
    read_lock(lock)
    value = data
    read_unlock(lock)

write(new):
    write_lock(lock)
    data = new
    write_unlock(lock)
```
After:
```text
SHARDS = 8                           // power of two, each cache-line padded
read():
    shard = shards[thread_index & (SHARDS - 1)]
    read_lock(shard)
    value = data
    read_unlock(shard)

write(new):
    for i in 0..SHARDS:              // same order in every writer
        write_lock(shards[i])
    data = new
    for i in 0..SHARDS:
        write_unlock(shards[SHARDS - 1 - i])
```

## crossbeam-071 — Report a lost race to the caller instead of retrying inside

### Generic form
Before:
```text
steal(victim):
    loop:
        head = atomic_load(victim.head)
        if head == atomic_load(victim.tail):
            return EMPTY
        item = read(victim, head)
        if compare_and_swap(victim.head, head, head + 1):
            return item
```
After:
```text
steal(victim):
    head = atomic_load(victim.head)
    if head == atomic_load(victim.tail):
        return EMPTY
    item = read(victim, head)
    if compare_and_swap(victim.head, head, head + 1):
        return item
    return RETRY
// caller: visit all victims; sleep only if every answer was EMPTY
```
