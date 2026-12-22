# Before/after examples for onetbb cards (42 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## onetbb-NNN /{p=1;print;next} /^## /{p=0} p' onetbb.md

## onetbb-001 — Do the extra prefix-sum pass only for parts that ran early

### Generic form
Before:
```text
fn scan(blocks):
  for b in 0..blocks: parallel
    total[b] = sum_of(b)              // first pass over all data
  carry = 0
  for b in 0..blocks:
    start[b] = carry
    carry = carry + total[b]
  for b in 0..blocks: parallel
    write_prefix(b, start[b])         // second pass over all data
```
After:
```text
// known[b] means start[b] is final; known[0] is true and start[0] is 0.
fn first_pass(b):
  if known[b]:
    end = write_prefix(b, start[b])   // final values; returns the running total
    done[b] = true
    start[b + 1] = end
    known[b + 1] = true               // release order
  else:
    total[b] = sum_of(b)              // started early
fn finish(blocks):                    // after every first_pass has ended
  for b in 0..blocks:
    if not done[b]:
      start[b + 1] = start[b] + total[b]
  for b in 0..blocks where not done[b]: parallel
    write_prefix(b, start[b])
```

## onetbb-002 — Serve heap pops from freshly pushed items before sorting them in

### Generic form
Before:
```text
fn handle(batch):
  for op in batch:
    if op is push:
      append(data, op.item)
      sift_up(data, length(data) - 1)
    else if data is empty: op.result = none
    else: op.result = pop_top(data)
```
After:
```text
// data[0..mark] is a max-heap, data[mark..] is unordered; mark == length(data) between batches.
fn handle(batch):
  for op in batch where op is push:
    append(data, op.item)
  for op in batch where op is pop:
    if data is empty: op.result = none
    else if mark < length(data) and data[0] < last(data):
      op.result = remove_last(data)        // also right when mark == 0 and length > 1
    else:
      op.result = data[0]
      replace_top_with_last(data)          // sifts down within the heap part
      mark = min(mark, length(data))
  while mark < length(data):
    sift_up(data, mark)
    mark = mark + 1
```

## onetbb-003 — Keep all hash nodes in one list sorted by reversed hash bits

### Generic form
Before:
```text
fn insert(key):
  if size > MAX_LOAD * bucket_count:
    move every node into a table twice as large
  b = hash(key) & (bucket_count - 1)
  push_front(bucket[b], key)
```
After:
```text
// order key: elements have low bit 1, markers 0, so a marker precedes its elements
fn insert(key):
  h = hash(key)
  start = marker(h & (bucket_count - 1))
  insert_sorted(start, reverse_bits(h) | 1, key)    // equal order keys: compare keys too
  size = size + 1
  if size > MAX_LOAD * bucket_count:
    bucket_count = bucket_count * 2                 // nothing is moved

fn marker(b):                                       // bucket[0] exists from the start
  if bucket[b] == none:
    parent = b with its highest set bit cleared
    bucket[b] = insert_sorted(marker(parent), reverse_bits(b), MARKER)
  return bucket[b]
```

## onetbb-004 — Partition an array in parallel by pairing mirrored chunks

### Generic form
Before:
```text
fn partition(items, n, goes_left):
  left = 0
  right = n
  loop:                                  // one thread reads all n items
    while left < right and goes_left(items[left]): left = left + 1
    while left < right and not goes_left(items[right - 1]): right = right - 1
    if left == right: return left
    swap(items[left], items[right - 1])
```
After:
```text
fn partition(items, n, goes_left):
  half = n / 2                           // chunk c covers cut[c]..cut[c + 1] of 0..half
  for c in 0..chunks: parallel
    front = (cut[c], cut[c + 1])
    back = (n - cut[c + 1], n - cut[c])
    if c == chunks - 1: back.start = half          // includes the middle item of an odd n
    swap wrong items of front with wrong items of back until one side has none
    partition the rest of the other side in place
    wrong[c] = the range still on the wrong side   // end of front, or start of back, or empty
  result = wrong[0]
  for c in 1..chunks:                    // or as a parallel tree
    result = merge(result, wrong[c])     // swap opposite kinds, slide the rest inward
  return result.start if result lies in the front else result.end
```

## onetbb-006 — Test for already sorted input, and stop at the first proof against it

### Generic form
Before:
```text
fn sort_all(a, n):
  parallel_quicksort(a, 0, n)
```
After:
```text
fn sort_all(a, n):
  probe = min(n, 10)
  for i in 1..probe:
    if a[i] < a[i - 1]:
      parallel_quicksort(a, 0, n)
      return                         // do not fall through into the scan
  unsorted = false                   // atomic flag
  for each block (lo, hi) of probe..n: parallel
    for i in lo..hi:                 // a[lo - 1] exists because lo >= 1
      if (i & 63) == 0 and unsorted: stop this block
      if a[i] < a[i - 1]:
        unsorted = true
        stop this block
  if unsorted:
    parallel_quicksort(a, 0, n)
```

## onetbb-007 — Match returns with requests inside one batch

### Generic form
Before:
```text
fn handle(batch):
  for op in batch:
    if op is put:
      insert(bin, op.block)
    else:
      op.result = remove_newest(bin)     // none when empty
```
After:
```text
// Operations in one batch run at the same time, so any order among them is valid.
fn handle(batch):
  spare = []
  waiting = []
  for op in batch:
    if op is put:
      if waiting is not empty: pop(waiting).result = op.block
      else: push(spare, op.block)
    else if spare is not empty: op.result = pop(spare)
    else: push(waiting, op)
  for op in waiting:
    op.result = remove_newest(bin)       // none when empty
  for block in spare:
    insert(bin, block)
```

## onetbb-008 — Create a second accumulator only if the halves really overlap

### Generic form
Before:
```text
fn reduce_split(node):
  left = identity()
  right = identity()                 // always built
  accumulate(left, node.left_items)
  accumulate(right, node.right_items)
  return combine(left, right)        // always merged
```
After:
```text
// node.pending starts at 2; each half subtracts 1 (release) after its last write.
fn right_half(node):                 // may run on another thread, or after the left half
  if load_acquire(node.pending) == 2:    // left is still running
    construct node.spare = identity()
    node.has_spare = true
    target = node.spare
  else:
    target = node.accumulator        // left is done; keep adding to its result
  accumulate(target, node.right_items)
  finish_half(node)
fn finish_half(node):
  if atomic_subtract(node.pending, 1) == 1 and node.has_spare:     // old value 1: last one
    node.accumulator = combine(node.accumulator, node.spare)
```

## onetbb-009 — Grow a lock-free lookup table by chaining a larger one in front

### Generic form
Before:
```text
fn find_or_add(key):
  lock(table)
  slot = probe(table, key)
  if slot is empty:
    slot = add(table, key)
    if table.used * 2 > table.size: rehash(table)
  unlock(table)
  return slot.value
```
After:
```text
// Each key is looked up only by its own thread, so nobody else adds the same key.
fn find_or_add(key):
  for each table t from root along t.older:
    slot = probe(t, key)              // stops at the first empty slot
    if slot is not empty:
      if t == root: return slot.value
      return insert(root, key, slot.value)
  n = atomic_add(count, 1) + 1        // returns the old value
  r = root
  while r == none or n > r.size / 2:
    bigger = new_table(max(4, smallest power of two >= 2 * n), older = r)
    if not compare_and_swap(root, r, bigger): free(bigger)
    r = root
  return insert(root, key, create_value())     // claims an empty slot by compare-and-swap
```

## onetbb-010 — Keep granted resources until somebody else asks for them

### Generic form
Before:
```text
fn deactivate(client):
  return_to_pool(client.grant)
  client.grant = none
  redistribute()

fn activate(client):
  client.grant = search_and_allocate(client.wanted)
```
After:
```text
// All functions run under the manager's lock.
fn deactivate(client):
  client.active = false
  if somebody_is_waiting():
    reclaim(client)                  // return the grant and redistribute

fn activate(client):
  client.active = true
  if client.grant == none or size(client.grant) < client.minimum:
    client.grant = search_and_allocate(client.wanted)

// search_and_allocate() may reclaim grants of clients that are not active
```

## onetbb-011 — Reclaim holes in place before deciding to grow

### Generic form
Before:
```text
fn make_room(needed):
  if tail + needed > capacity:
    capacity = max(capacity * 2, tail + needed)
    items = reallocate(items, capacity)     // holes are copied too
```
After:
```text
fn make_room(needed):                 // exclusive access required
  if tail + needed <= capacity:
    return
  live = count of i in head..tail where items[i] != none
  source = items
  if live + needed > capacity - SLACK:
    capacity = max(capacity * 2, live + needed)
    items = allocate(capacity)
  write = 0
  for i in head..tail:                // write <= i, so in-place copying is safe
    if source[i] != none:
      items[write] = source[i]
      write = write + 1
  head = 0
  tail = write                        // then release source if it was replaced
```

## onetbb-012 — Split hash buckets on first access after the table has grown

### Generic form
Before:
```text
fn grow():
  new_buckets = allocate(2 * count)
  for each bucket in buckets:            // stop the world
    for each node in bucket:
      insert(new_buckets[node.hash & (2 * count - 1)], node)
  buckets = new_buckets
  count = 2 * count
```
After:
```text
fn grow():
  add count buckets, each marked UNSPLIT
  count = 2 * count

fn bucket_for(hash):
  b = hash & (count - 1)
  if bucket[b] is UNSPLIT:               // so b > 0; the first buckets start as split
    top = 1 << highest_set_bit(b)
    parent = bucket_for(b ^ top)         // the parent may itself be unsplit
    bucket[b] = empty list
    for each node in parent:
      if (node.hash & (2 * top - 1)) == b:
        move node from parent to bucket[b]
  return bucket[b]
```

## onetbb-013 — Fetch more after the second miss in a row

### Generic form
Before:
```text
fn get(cache):
  if cache is not empty:
    return pop(cache)
  return fetch_from_shared(1)[0]        // a locked trip per unit
```
After:
```text
fn get(cache):                          // cache.missed_before starts as false
  if cache is not empty:
    cache.missed_before = false
    return pop(cache)
  count = EXTRA if cache.missed_before else 1      // EXTRA is 2 or more
  cache.missed_before = true
  units = fetch_from_shared(count)      // returns 1..=count units
  push units[1..] into cache
  return units[0]
```

## onetbb-014 — Let each cache bin learn how long it should keep freed blocks

### Generic form
Before:
```text
fn put(bin, block):
  append(bin.blocks, (block, now()))
  drop blocks older than FIXED_AGE       // too short for some sizes, wasteful for others
```
After:
```text
// bin.keep = 0 means "do not cache"; bin.last_drop = NEVER at first; every get sets last_get
fn put(bin, block):
  if bin.keep == 0:
    bin.last_drop = now()
    release_to_system(block)
  else:
    append(bin.blocks, (block, now()))
fn get(bin):
  if bin.blocks is not empty: return remove_newest(bin.blocks)
  if bin.last_drop != NEVER:
    bin.keep = 2 * (now() - bin.last_drop)      // we dropped it too early
  return none                                   // caller maps new memory
fn clean(bin):                                  // called now and then
  drop blocks older than bin.keep, and set bin.last_drop = now() if any
  if now() - bin.last_get > 16 * bin.keep: bin.keep = 0
```

## onetbb-016 — Prove that a pointer is yours with a back-reference table

### Generic form
Before:
```text
fn owns(pointer):
  read_lock(ranges)
  found = search_tree(ranges, pointer)
  read_unlock(ranges)
  return found
```
After:
```text
// table[i] is the address of the header with index i, or none.
// The memory at the header position must be readable even for foreign pointers.
fn owns(pointer):
  header = address(pointer) & ~(BLOCK_SIZE - 1)
  i = header.table_index                 // may be garbage
  return i < table_size and table[i] == header
```

## onetbb-021 — Pick a random other index in one draw, and peek before locking

### Generic form
Before:
```text
fn choose_victim(self):
  loop:
    k = random() % SLOT_COUNT
    if k != self:
      break
  return try_steal(slot[k])     // locks even when the slot is empty
```
After:
```text
// used = highest occupied slot index ever + 1; self < used.
fn choose_victim(self, used):
  if used < 2:
    return none
  k = random() % (used - 1)
  if k >= self:
    k = k + 1                   // uniform over all indices except self
  if slot[k].looks_empty():     // plain load, may be stale
    return none
  return try_steal(slot[k])
```

## onetbb-022 — Draw a geometric random level with one random number and a bit scan

### Generic form
Before:
```text
fn random_level():
  level = 0
  while level < MAX_LEVEL - 1 and (random() & 1) == 1:
    level = level + 1
  return level
```
After:
```text
// draw is uniform in 0..2^MAX_LEVEL - 1 (the last value is left out, so draw + 1 fits)
// P(level = k) is about 2^-(k+1)
fn random_level():
  draw = random_below((1 << MAX_LEVEL) - 1)
  return MAX_LEVEL - 1 - highest_set_bit(draw + 1)
```

## onetbb-025 — Keep wait queues in one global table, hashed by address

### Generic form
Before:
```text
struct Mutex:
  locked
  queue_lock
  queue_head
  queue_tail                    // carried by every mutex, almost never used
```
After:
```text
struct Mutex:
  locked                        // one byte or word

queues[TABLE_SIZE]              // global; more entries than threads

fn queue_of(address):
  return queues[((address >> 5) ^ address) % TABLE_SIZE]

fn sleep_on(address, reason, ready):
  wait_in(queue_of(address), tag = (address, reason), ready)

fn wake(address, reason):
  notify_matching(queue_of(address), tag == (address, reason))
```

## onetbb-026 — Grow an array by adding segments that double in size

### Generic form
Before:
```text
fn append(item):
  if size == capacity:
    capacity = max(1, capacity * 2)
    data = reallocate(data, capacity)     // copies everything, invalidates references
  data[size] = item
  size = size + 1

fn get(i):
  return data[i]
```
After:
```text
// segment 0 holds indices 0 and 1; segment k > 0 holds 2^k .. 2^(k+1)
fn append(item):                          // one thread; concurrent use needs an atomic size
  k = highest_set_bit(size | 1)
  first = (1 << k) & ~1                   // 0, 2, 4, 8, ...
  if size == first:
    count = 2 if k == 0 else (1 << k)
    table[k] = allocate(count) - first    // biased base; use integer address arithmetic
  table[k][size] = item
  size = size + 1

fn get(i):
  return table[highest_set_bit(i | 1)][i]
```

## onetbb-031 — Use separate high and low marks so a cache does not oscillate

### Generic form
Before:
```text
fn put(cache, block):
  push(cache, block)
  if length(cache) > LIMIT:
    give_back(pop_oldest(cache))     // at the limit: one shared access per put
```
After:
```text
// LOW < HIGH; for example 8 and 32
fn put(cache, block):
  push(cache, block)
  if length(cache) >= HIGH:
    batch = remove_oldest(cache, length(cache) - LOW)
    give_back_all(batch)             // one shared access for HIGH - LOW blocks
```

## onetbb-032 — Cache costly objects in a small ring, reuse the newest, destroy the oldest outside the lock

### Generic form
Before:
```text
fn release(object):
  destroy(object)              // unmaps a stack

fn acquire():
  return create()              // maps a stack and faults its pages in
```
After:
```text
// ring has SIZE entries, all none at first; head starts at 0
fn release(object):
  with lock(m):
    evicted = ring[head]       // none, or the oldest entry when the ring is full
    ring[head] = object
    head = (head + 1) % SIZE
  if evicted != none: destroy(evicted)
fn acquire():
  with lock(m):
    newest = (head + SIZE - 1) % SIZE
    object = ring[newest]
    if object != none:
      ring[newest] = none
      head = newest
  return object if object != none else create()
```

## onetbb-034 — Fold the lock and the empty state into the pointer they protect

### Generic form
Before:
```text
fn visit(victim):
  lock(victim.mutex)            // writes the victim's line even if it is empty
  buffer = victim.buffer
  if buffer == none:
    unlock(victim.mutex)
    return none
  result = take_from(buffer)
  unlock(victim.mutex)
  return result
```
After:
```text
// victim.word holds EMPTY, LOCKED, or the buffer address.
fn visit(victim):
  loop:
    buffer = victim.word        // plain load
    if buffer == EMPTY:
      return none               // no write at all
    if buffer != LOCKED and compare_and_swap(victim.word, buffer, LOCKED):
      break                     // acquire order
    back_off()
  result = take_from(buffer)
  victim.word = buffer          // release order; unlocks
  return result
```

## onetbb-037 — Detect "all empty" with a token that any producer can break

### Generic form
Before:
```text
fn producer_added_item():
  lock(state_lock)
  has_work = true
  unlock(state_lock)

fn try_mark_empty():
  lock(state_lock)              // blocks every producer during the scan
  if all_queues_empty():
    has_work = false
  unlock(state_lock)
```
After:
```text
// state is EMPTY, SET, or a token no other running scan uses (for example a stack address).
fn producer_added_item():       // call after the item is visible, with a full fence between
  s = state
  while s != SET:
    if compare_and_swap(state, s, SET): return
    s = state
fn try_mark_empty(token):
  if not compare_and_swap(state, SET, token):
    return false                // already empty, or another scan is running
  if all_queues_empty():
    return compare_and_swap(state, token, EMPTY)    // fails if a producer came
  compare_and_swap(state, token, SET)               // put the flag back if still ours
  return false
```

## onetbb-038 — Append to a many-producer list with a single exchange

### Generic form
Before:
```text
fn push(node):
  node.next = none
  lock(list)
  last.next = node
  last = node
  unlock(list)
```
After:
```text
// stub is a permanent dummy node; last starts as stub, stub.next as none.
fn push(node):                        // any thread
  node.next = none
  previous = exchange(last, node)
  previous.next = node                // release order
fn pop():                             // one consumer only
  node = stub.next
  if node == none: return none        // empty, or a push is half done
  second = node.next
  stub.next = second
  if second == none and not compare_and_swap(last, node, stub):
    wait until node.next != none      // a producer has swapped and is about to link
    stub.next = node.next
  return node
```

## onetbb-039 — Count outstanding work per thread, and touch the root only at zero crossings

### Generic form
Before:
```text
fn task_created():
  atomic_add(root, 1)
fn task_finished():
  if atomic_subtract(root, 1) == 1:      // returns the old value
    wake_waiter()
```
After:
```text
// The caller must itself hold a reference that keeps root above zero: a running task
// of the group, or the owner that has not started waiting yet.
fn task_created(task):
  leaf = my_leaf_counter()               // one per creating thread and root
  if atomic_add(leaf, 1) == 0:           // returns the old value
    atomic_add(root, 1)
  task.leaf = leaf
fn task_finished(task):                  // any thread; uses the creator's leaf
  if atomic_subtract(task.leaf, 1) == 1:
    if atomic_subtract(root, 1) == 1:
      wake_waiter()
```

## onetbb-042 — Attach sleeping to any lock-free condition with an event count

### Generic form
Before:
```text
fn wait_for(ready):
  lock(m)
  while not ready():
    condition_wait(cv, m)
  unlock(m)

fn signal(make_ready):
  lock(m)                    // every signal takes the lock
  make_ready()
  unlock(m)
  condition_broadcast(cv)
```
After:
```text
// me.token is a binary semaphore. add, remove and take_all are atomic under one short lock.
fn wait_for(ready):
  while not ready():
    add(waiters, me)
    full_fence()                 // registration before the second check
    if ready() and remove(waiters, me):
      return                     // still listed, so no token is on its way
    acquire(me.token)            // sleep, or absorb a token already sent

fn signal(make_ready):
  make_ready()
  full_fence()                   // condition before the look at the list
  if waiters is not empty:
    for w in take_all(waiters):
      release(w.token)
```

## onetbb-044 — Merge concurrent adjustments and let one thread apply the sum

### Generic form
Before:
```text
fn adjust(delta):
  lock(m)
  total = total + delta
  apply(delta)                   // for example wake or retire threads
  unlock(m)
```
After:
```text
// pending = BIAS when at rest. UNIT = 1 << 16, BIAS = 1 << 15.
// The sum of the deltas in one burst must stay within -BIAS .. BIAS - 1,
// and fewer than 2^15 calls may be pending in a 32-bit word.
fn adjust(delta):
  before = atomic_add(pending, UNIT + delta)       // returns the old value
  if before != BIAS:
    return                       // the collector will include our delta
  lock(m)                        // while we wait here, others add to pending
  sum = (exchange(pending, BIAS) & (UNIT - 1)) - BIAS
  total = total + sum
  apply(sum)
  unlock(m)
```

## onetbb-045 — Order updates per client with tickets instead of a global sequence

### Generic form
Before:
```text
fn update(client, change):
  lock(m)
  plan = decide(client, change)
  ticket = registry.next_ticket
  registry.next_ticket = ticket + 1
  unlock(m)
  wait until registry.now_serving == ticket     // behind every other client
  apply(client, plan)
  registry.now_serving = ticket + 1
```
After:
```text
// Requires that apply() for different clients may run at the same time.
fn update(client, change):
  lock(m)
  plan = decide(client, change)
  ticket = client.next_ticket
  client.next_ticket = ticket + 1
  unlock(m)
  wait until client.now_serving == ticket       // only behind the same client
  apply(client, plan)
  client.now_serving = ticket + 1               // release order
```

## onetbb-049 — After a failed lookup, restart only if growth moved this key

### Generic form
Before:
```text
fn find(key, hash):
  read_lock(resize_lock)            // every reader writes this line
  b = hash & mask
  result = search(bucket[b], key)
  read_unlock(resize_lock)
  return result
```
After:
```text
// Buckets split lazily: entries leave bucket b only when a child bucket is first used.
// search() and the split of a bucket take that bucket's own lock.
fn find(key, hash):
  m = mask
  loop:
    result = search(bucket_for(hash, m), key)
    if result != none: return result
    now = mask
    if (hash & now) == (hash & m):
      return none                   // same bucket, so the miss is real
    bit = m + 1
    while (hash & bit) == 0: bit = bit << 1       // first new bit the hash has set
    if not is_split(hash & (2 * bit - 1)):
      return none                   // entries had not moved away
    m = now
```

## onetbb-052 — Notify the owner only when a remote-free list stops being empty

### Generic form
Before:
```text
fn remote_free(block, object):
  lock(block.owner.mailbox)            // once per object
  append(block.owner.mailbox, object)
  unlock(block.owner.mailbox)
```
After:
```text
fn remote_free(block, object):         // block.public starts as none
  loop:
    first = block.public
    object.next = first
    if compare_and_swap(block.public, first, object): break      // release order
  if first == none:
    push(block.owner.mailbox, block)   // exactly one push per drain

fn owner_collect():                    // owner only
  for each block in take_all(mailbox):
    objects = exchange(block.public, none)      // after leaving the mailbox
    add objects to block.private
```

## onetbb-053 — Skip locked bins first, and ask the slow source only if few were locked

### Generic form
Before:
```text
fn find_block(first_bin, size):
  for b in first_bin..BINS:
    lock(bin[b])                       // waits even if the next bin has a block
    block = take_fitting(bin[b], size)
    unlock(bin[b])
    if block != none: return block
  return ask_system(size)
```
After:
```text
fn find_block(first_bin, size):
  loop:
    skipped = 0
    for b in first_bin..BINS:
      if bin[b] is empty: continue     // plain read
      if not try_lock(bin[b]):
        skipped = skipped + 1
        continue
      block = take_fitting(bin[b], size)
      unlock(bin[b])
      if block != none: return block
    if skipped <= TOLERATED:           // for example 2; then growing is justified
      return ask_system(size)
```

## onetbb-054 — Use the size word at a block boundary as the lock for merging neighbours

### Generic form
Before:
```text
fn release(block):
  lock(heap)
  merge_with_free_neighbours(block)
  insert(bins, block)
  unlock(heap)
```
After:
```text
// boundary word: USED = 0, LOCKED = 1, otherwise the size of a free block (always > 1)
fn try_lock_free(word):               // returns the size, USED or LOCKED
  loop:
    value = word
    if value <= LOCKED: return value
    if compare_and_swap(word, value, LOCKED): return value

fn release(block):
  size = try_lock_free(right_neighbour(block).left_word)
  if size == LOCKED:
    push(merge_later, block)          // block still looks used to its neighbours
    return
  if size != USED:
    absorb the right neighbour, which is now ours
  insert(bins, block)                 // the left side works the same way
```

## onetbb-055 — Copy inherited state without a lock and validate it with an epoch

### Generic form
Before:
```text
fn create_child(child, parent):
  lock(broadcast_lock)               // every creation, on every thread
  child.cancelled = parent.cancelled
  add(my_list, child)
  unlock(broadcast_lock)
```
After:
```text
fn create_child(child, parent):
  seen = parent.list.epoch           // epoch of the list that holds the parent; acquire
  child.cancelled = parent.cancelled
  add(my_list, child)                // atomic towards the walker
  full_fence()
  if seen != global_epoch:           // a broadcast ran or is still running
    with lock(broadcast_lock):
      child.cancelled = parent.cancelled
fn cancel_tree(root):
  with lock(broadcast_lock):
    root.cancelled = true
    global_epoch = global_epoch + 1
    for each list in all_lists:      // locks the list while walking it
      mark every member that has root as an ancestor
      list.epoch = global_epoch      // release order, after the walk
```

## onetbb-057 — Offer a task in two queues and settle ownership with one swap

### Generic form
Before:
```text
fn submit(task, preferred):
  push(mailbox[preferred], task)      // stuck there if that worker is busy

fn worker(me):
  task = pop(mailbox[me])
  if task == none:
    task = pop(queue[me])
```
After:
```text
// state bits: IN_QUEUE = 1, IN_MAIL = 2. A proxy starts with both bits and sits in both places.
fn submit(me, task, preferred):
  proxy = new Proxy(task, state = IN_QUEUE | IN_MAIL)
  push(mailbox[preferred], proxy)
  push(queue[me], proxy)

fn claim(proxy, here):                // here = the bit of the place it was found in
  task = proxy.task                   // read before the swap
  other = (IN_QUEUE | IN_MAIL) ^ here
  if compare_and_swap(proxy.state, IN_QUEUE | IN_MAIL, other):
    return task                       // the other finder will free the proxy
  free(proxy)                         // already claimed, and nobody else refers to it
  return none
```

## onetbb-058 — Remember which worker ran each chunk and send it there again

### Generic form
Before:
```text
fn run_loop(chunks):
  for c in 0..chunks:
    push_shared(chunk_task(c))      // any idle worker takes it
  wait_all()
```
After:
```text
// last_worker lives as long as the data and starts filled with ANY.
fn run_loop(chunks, last_worker):
  for c in 0..chunks:
    if last_worker[c] == ANY:
      push_shared(chunk_task(c))
    else:
      push_preferred(last_worker[c], chunk_task(c))   // others may still steal it
  wait_all()

fn chunk_task_body(c):
  process(c)
  last_worker[c] = current_worker()
```

## onetbb-060 — Split a range in proportion to the workers on each side

### Generic form
Before:
```text
fn run(lo, hi, workers):
  if workers <= 1:
    process(lo, hi)
    return
  mid = lo + (hi - lo) / 2
  spawn run(mid, hi, workers / 2)          // integer division; 5 becomes 2 and 3,
  run(lo, mid, workers - workers / 2)      // but both sides get half the range
```
After:
```text
fn run(lo, hi, workers):
  if workers <= 1:
    process(lo, hi)
    return
  right = workers / 2                      // integer division
  left = workers - right
  cut = lo + (hi - lo) * left / workers    // multiply in a type wide enough
  spawn run(cut, hi, right)
  run(lo, cut, left)
```

## onetbb-061 — Let idle workers linger briefly before they go to sleep

### Generic form
Before:
```text
fn worker_out_of_work(group):
  leave(group)
  sleep_until_requested()          // the next section pays the wake-up
```
After:
```text
// LINGER is about the gap you want to bridge.
fn worker_out_of_work(group):
  if group.linger_allowed:
    deadline = now() + LINGER
    while now() < deadline:
      if has_work(group):
        return STAY
      if other_group_needs_threads():
        break
      yield()
  leave(group)
  sleep_until_requested()
```

## onetbb-063 — Let threads that wait for a one-time initialisation join its work

### Generic form
Before:
```text
fn call_once(flag, work):
  if load_acquire(flag.done): return
  lock(flag.mutex)                  // waiting threads do nothing
  if not flag.done:
    work()
    store_release(flag.done, true)
  unlock(flag.mutex)
```
After:
```text
// state: NEW, DONE, or the address of a runner plus a count of visitors in its low bits
fn call_once(state, work):
  runner = new Runner(work)         // aligned so that the low bits are free
  while (s = load_acquire(state)) != DONE:
    if s == NEW and compare_and_swap(state, NEW, address(runner)):
      runner.run()
      wait until compare_and_swap(state, address(runner), DONE)   // no visitor entering
      wait until runner.helpers == 0
    else if s is a runner with a free visitor count and compare_and_swap(state, s, s + 1):
      other = runner_of(s)
      atomic_add(other.helpers, 1)
      atomic_subtract(state, 1)     // entered; from now on helpers keeps the runner alive
      other.help_until_done()
      atomic_subtract(other.helpers, 1)
```

## onetbb-064 — Park items that arrive out of order instead of blocking a thread

### Generic form
Before:
```text
fn ordered_stage(item):
  wait until next_number == item.number     // a worker is blocked here
  process(item)
  next_number = item.number + 1
```
After:
```text
// ring has a power-of-two size of at least the maximum number of items in flight.
fn ordered_stage(item):               // numbers start at 0 = next_number, without gaps
  lock(stage)
  if item.number != next_number:
    ring[item.number & (RING_SIZE - 1)] = item
    unlock(stage)
    return                            // the worker is free again
  unlock(stage)                       // only the holder of next_number gets past here
  while item != none:
    process(item)
    lock(stage)
    next_number = next_number + 1
    item = take(ring[next_number & (RING_SIZE - 1)])    // clears the entry
    unlock(stage)
```

## onetbb-065 — Take several items at a time from a source only one task can read

### Generic form
Before:
```text
fn reader(source):
  if source.has_next():
    item = source.next()
    spawn process_task(item)         // one allocation and one queue push per item
    spawn reader(source)
```
After:
```text
fn reader(source):
  block = new Block                  // holds up to 4 items inline
  while block.count < 4 and source.has_next():
    block.items[block.count] = source.next()
    block.count = block.count + 1
  if block.count == 0:
    free(block)
    return
  spawn reader(source)               // the next block can be read meanwhile
  for i in 0..block.count:
    spawn_inside(block, process_task(block.items[i]))   // uses storage in the block
```

## onetbb-067 — Run a critical section as a hardware transaction, with bounded retries

### Generic form
Before:
```text
fn with_lock(m, body):
  lock(m)                        // serialises even sections that never conflict
  body()
  unlock(m)
```
After:
```text
// body must be safe to roll back: no I/O, no system calls.
fn with_lock(m, body):
  tries = 0
  while transactions_supported and tries < MAX_TRIES:
    wait until not is_locked(m)
    status = begin_transaction()       // after an abort, execution resumes here
    if status == STARTED:
      if is_locked(m): abort_transaction()     // also subscribes to the lock word
      body()
      end_transaction()
      return
    tries = tries + 1 if may_retry(status) else MAX_TRIES
  lock(m)
  body()
  unlock(m)
```

## onetbb-068 — Resize large blocks in place or by moving page tables, not bytes

### Generic form
Before:
```text
fn resize(block, new_size):
  fresh = allocate(new_size)
  copy(fresh, block, min(block.size, new_size))
  release(block)
  return fresh
```
After:
```text
fn resize(block, new_size):                   // new_size > 0
  too_empty = block is huge and new_size <= block.capacity / 2
  if new_size <= block.capacity and not too_empty:
    block.size = new_size
    return block
  if block is mapped on its own:              // whole pages, not shared with others
    moved = system_remap(block, new_size)     // may return another address
    if moved != none: return moved
  fresh = allocate(new_size)
  copy(fresh, block, min(block.size, new_size))
  release(block)
  return fresh
```

## onetbb-070 — Tell the system where pages belong before touching them

### Generic form
Before:
```text
fn allocate_interleaved(bytes, nodes):
  range = map_pages(bytes)
  for p in 0..pages_in(range):
    touch(page(range, p))                         // placed on the local node
  move_pages(range, p -> nodes[p % length(nodes)])  // copies most of them
  return range
```
After:
```text
fn allocate_interleaved(bytes, nodes):
  range = map_pages(bytes)
  if nodes are all different:
    set_interleave_policy(range, nodes)           // one call, before any touch
  else:                                           // a pattern the policy cannot express
    touch every page, then move_pages as before
  return range
```
