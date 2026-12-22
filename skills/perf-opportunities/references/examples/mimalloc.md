# Before/after examples for mimalloc cards (39 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## mimalloc-NNN /{p=1;print;next} /^## /{p=0} p' mimalloc.md

## mimalloc-002 — Look at a few candidates and take the best, instead of first fit or full search

### Generic form
Before:
```text
find(queue):
  for c in queue:
    if c.has_free: return c      # first fit
  return NONE
```
After:
```text
find(queue):
  best = NONE; seen = 0
  for c in queue:
    if not c.has_free: continue
    if best == NONE or (c.used > best.used and not almost_full(c)):
      best = c
    seen += 1
    if seen >= N: break
  return best
# finds something whenever first fit does; which one differs by design
```

## mimalloc-003 — Take exhausted entries out of the scan list

### Generic form
Before:
```text
find(queue):
  for c in queue:             # walks over all full ones every time
    if c.has_free: return c
  return NONE
```
After:
```text
find(queue):
  c = queue.first
  while c != NONE:
    next = c.next
    if c.has_free: return c
    move(c, queue, full_list)     # each entry moves once per fill
    c = next
  return NONE

on_item_freed(c):
  if c in full_list: move(c, full_list, queue)
```

## mimalloc-004 — Search a run of free bits by jumping past the blocker

### Generic form
Before:
```text
find_run(word, n):                    # 1 <= n <= 64
  mask = ones(n)
  for i in 0..=64 - n:
    if ((word >> i) & mask) == mask: return i
  return NONE
```
After:
```text
find_run(word, n):                    # 1 <= n <= 64
  mask = ones(n); i = 0
  while i <= 64 - n:
    rest = word >> i
    if rest == 0: return NONE
    i += count_trailing_zeros(rest)          # next set bit
    if i > 64 - n: return NONE
    blocked = ~(word >> i) & mask            # clear bits in the window
    if blocked == 0: return i
    i += index_of_highest_set_bit(blocked) + 1
  return NONE
```

## mimalloc-007 — Scan the source once and match all keys, and remember failures

### Generic form
Before:
```text
for key in KEYS:
  for entry in environment:
    if name_of(entry) == key:
      option[key] = parse(entry); break
# option stays UNSET when missing -> searched again on each read
```
After:
```text
for entry in environment:
  if not starts_with(entry, PREFIX): continue      # rejects most
  key = lookup(KEYS, name_of(entry))
  if key != NONE and option[key] == UNSET:         # first one wins
    option[key] = parse(entry)
for key in KEYS:
  if option[key] == UNSET: option[key] = DEFAULT   # remembered
```

## mimalloc-009 — Build large structures in small steps as they are used

### Generic form
Before:
```text
create_pool():
  pool = reserve(CAPACITY * ITEM)
  for i in 0..CAPACITY:            # touches the whole region
    push(pool.free, pool.base + i * ITEM)
```
After:
```text
create_pool():
  pool = reserve(CAPACITY * ITEM); pool.ready = 0

extend(pool):                      # called when pool.free is empty
  start = pool.base + pool.ready * ITEM
  stop  = align_down(start + STEP, STEP)     # do not touch the next page
  n = min(max(1, (stop - start) / ITEM), CAPACITY - pool.ready)
  link items ready .. ready+n into pool.free
  pool.ready += n
# extend adds nothing once ready == CAPACITY
```

## mimalloc-011 — Choose a layout where untouched zero memory is already valid

### Generic form
Before:
```text
create_area():
  for k in 0..CLASSES:
    map = area + k * MAP_SIZE
    map.word_count = WORDS          # touches one page per map
    map.words[...] = 0
```
After:
```text
create_area():
  # nothing to do: zeroed memory means word_count == 0, an empty map

find(map):
  for w in 0..map.word_count: ...   # loops zero times when untouched

insert(map, i):
  if map.word_count == 0: map.word_count = WORDS    # idempotent
  set_bit(map.words, i)
```

## mimalloc-013 — Be frugal with the first resources of each new thread

### Generic form
Before:
```text
new_chunk(thread):
  chunk = reserve(SIZE)
  commit(chunk, SIZE)
  return chunk
```
After:
```text
new_chunk(thread):
  frugal = thread.chunks < DELAY_COUNT
           and thread_count > 2         # not for the first threads
           and not os_has_overcommit    # commit is free there
  chunk = reserve(SIZE)
  if frugal: commit(chunk, FIRST_PART)  # the rest on demand
  else:      commit(chunk, SIZE)
  thread.chunks += 1
  return chunk
# same usable chunk; commit state differs by design
```

## mimalloc-014 — Let the fast list run dry so maintenance piggybacks on the slow path

### Generic form
Before:
```text
alloc():
  calls += 1
  if calls % PERIOD == 0: housekeeping()
  if free == EMPTY: refill()
  slot = pop(free)
  return slot

release(slot): push(free, slot)   # list may never run dry
```
After:
```text
alloc():
  if free == EMPTY:              # the only test on the fast path
    housekeeping()               # bounded interval: capacity of the region
    free = recycled; recycled = EMPTY
    if free == EMPTY: refill()
  slot = pop(free)
  return slot

release(slot): push(recycled, slot)
# housekeeping happens at different moments than before, by design
```

## mimalloc-015 — Take a shared list in one exchange and never walk it to append

### Generic form
Before:
```text
collect():
  while (n = atomic_pop(remote)) != EMPTY:   # one CAS per item
    push(local, n)
  if local != EMPTY:
    tail = last_node(free)                   # linear every time
    append local after tail (or set free = local)
    local = EMPTY
```
After:
```text
collect():
  if load_relaxed(remote) != EMPTY:          # no atomic when nothing is there
    head = atomic_exchange(remote, EMPTY)
    tail = last_node(head)                   # only the nodes just taken
    tail.next = local; local = head
  if free == EMPTY:                          # O(1) swap, else leave it
    free = local; local = EMPTY
# same items end up available; their order differs, and if free
# is not empty the local list waits for the next collect
```

## mimalloc-017 — Let a saturating score decide how much to keep warm

### Generic form
Before:
```text
on_full(queue, c):
  if queue.retained >= BASE_LIMIT:
    give_away(c)
```
After:
```text
on_full(queue, c):
  limit = BASE_LIMIT + (queue.score >> SHIFT)
  if queue.retained >= limit:
    give_away(c)

on_revisit(queue, c):
  if c was refilled by others:
    queue.score = min(queue.score + REWARD, SCORE_MAX)
  else if queue.score > 0:
    queue.score -= 1
# keeps more containers than before when that pays off, by design
```

## mimalloc-018 — Recycle rare heavy objects through a few atomic slots

### Generic form
Before:
```text
acquire(): return os_alloc(SIZE)
release(p): os_free(p, SIZE)
```
After:
```text
acquire():
  for i in 0..SLOTS:
    p = load(slot[i])
    if p != NULL and compare_and_swap(slot[i], p, NULL): return p
  return os_alloc(SIZE)

release(p):
  for i in 0..SLOTS:
    if load(slot[i]) == NULL and compare_and_swap(slot[i], NULL, p): return
  os_free(p, SIZE)
# recycled objects are dirty: initialise or clear what matters
```

## mimalloc-020 — Index small keys directly to the object, not to the bucket

### Generic form
Before:
```text
alloc(words):
  b = bucket(words)
  region = queue[b].first
  if region.free == EMPTY: return slow_alloc(words)
  return pop(region.free)
```
After:
```text
alloc(words):                       # words <= SMALL_MAX
  region = direct[words]
  if region.free == EMPTY: return slow_alloc(words)
  return pop(region.free)

set_first(b, region):               # rare
  queue[b].first = region
  for w in smallest_key(b)..=largest_key(b):
    if w <= SMALL_MAX: direct[w] = region
```

## mimalloc-021 — Fold several rare conditions into the word you already compare

### Generic form
Before:
```text
release(p):
  c = container_of(p)
  if c.owner == my_id:
    if not c.is_full:
      if not c.has_interior_pointers:
        push_local(c, p); return
  slow_release(c, p)
```
After:
```text
# owner_and_flags = owner_id | full | interior << 1   (ids have low bits 0)
release(p):
  c = container_of(p)
  if c.owner_and_flags == my_id:   # owner matches and all flags are 0
    push_local(c, p); return
  slow_release(c, p)               # sorts out which case it was
```

## mimalloc-023 — Enlarge the table so the common range check becomes one shift

### Generic form
Before:
```text
lookup(key):
  if key > load(max_key): return NONE     # memory load per call
  return table[key]
```
After:
```text
COVER_BITS = 43       # table always covers keys below 2^43
lookup(key):
  if (key >> COVER_BITS) != 0:            # rare
    if key > load(max_key): return NONE
  return table[key]
# entries above the old max_key exist and hold NONE
```

## mimalloc-024 — Read adjacent hot fields together, modify copies, write them back together

### Generic form
Before:
```text
release(c, item):
  item.next = c.list
  c.list = item
  c.count -= 1              # reloaded after the stores above
  if c.count == 0:          # and maybe read once more
    became_empty(c)
```
After:
```text
release(c, item):
  count = c.count           # one load, before any store
  item.next = c.list
  count -= 1
  c.count = count
  c.list = item
  if count == 0:            # tests the register
    became_empty(c)
```

## mimalloc-025 — Randomise between a few sequential streams instead of fully

### Generic form
Before:
```text
build_list(n):
  order = full_random_permutation(n)
  for i in 0..n-1:
    link(order[i], order[i+1])     # n unpredictable jumps
```
After:
```text
build_list(n):                      # STREAMS a power of two, n >= STREAMS
  for s in 0..STREAMS:
    next[s] = s * (n / STREAMS); left[s] = n / STREAMS
  left[STREAMS-1] += n % STREAMS    # rest goes to the last stream
  for i in 0..n:
    s = random_bits(log2(STREAMS))  # several draws per random word
    while left[s] == 0: s = (s + 1) % STREAMS
    append_to_list(next[s]); next[s] += 1; left[s] -= 1
# still a permutation of all items, but a less random one
```

## mimalloc-026 — Align hot function entries and keep branches inside fetch blocks

### Generic form
Before:
```text
# default flags; position depends on link order
compile -O3 alloc.c
```
After:
```text
# align only the hot entry points
align(64) function alloc_fast ...
# x86-64 builds tuned for the affected generation:
compile -O3 -mbranches-within-32B-boundaries alloc.c     # clang
compile -O3 -Wa,-mbranches-within-32B-boundaries alloc.c # gcc
compile /O2 /QIntel-jcc-erratum alloc.c                  # msvc
```

## mimalloc-027 — Cover variable sizes with overlapping writes instead of a loop

### Generic form
Before:
```text
clear(p, n):                      # n a multiple of 8
  for i in 0 .. n/8:
    store8(p + 8*i, 0)
```
After:
```text
clear(p, n):                      # n a multiple of 8
  if n == 0: return
  if n < 16: store8(p, 0); return          # n == 8
  if n <= 32:
    store16(p, 0); store16(p + n - 16, 0)
  else if n <= 64:
    store32(p, 0); store32(p + n - 32, 0)
  else:
    for i in 0 .. n/32 (rounded down): store32(p + 32*i, 0)
    store32(p + n - 32, 0)                 # overlapping tail
```

## mimalloc-028 — Store a reciprocal next to a divisor that is fixed at run time

### Generic form
Before:
```text
index_of(c, offset):
  return offset / c.item_size

remainder(c, offset):
  return offset % c.item_size
```
After:
```text
set_item_size(c, d):                    # 2 <= d < 2^32
  c.item_size = d
  c.recip = floor((2^64 - 1) / d) + 1

index_of(c, offset):                    # offset < 2^32
  return (offset * c.recip) >> 64       # 128-bit product, high half

remainder(c, offset):
  if is_power_of_two(c.item_size): return offset & (c.item_size - 1)
  return offset - index_of(c, offset) * c.item_size
```

## mimalloc-029 — Test divisibility with a single multiply and compare

### Generic form
Before:
```text
is_item_start(c, offset):
  return offset % c.item_size == 0
```
After:
```text
# c.recip = floor((2^64 - 1) / item_size) + 1,  2 <= item_size < 2^32
is_item_start(c, offset):               # offset < 2^32
  return (offset * c.recip) mod 2^64 < c.recip     # low 64 bits
```

## mimalloc-031 — Compute a log-linear bucket from the highest set bit

### Generic form
Before:
```text
bucket(words):
  for b in 1..BUCKETS:
    if words <= upper_bound[b]:
      return b
```
After:
```text
# upper bounds: 1..8 exact, then 10 12 14 16, 20 24 28 32, 40 ...
bucket(words):                        # 1 <= words <= upper_bound[last]
  if words <= 8: return words
  w = words - 1
  top = index_of_highest_set_bit(w)   # >= 3
  return top * 4 + ((w >> (top - 2)) & 3) - 3
```

## mimalloc-032 — Remove the lowest run of ones with one addition

### Generic form
Before:
```text
drop_lowest_run(b):
  i = count_trailing_zeros(b)        # b != 0
  while i < 64 and bit i of b is set:
    b = b & ~(1 << i)
    i += 1
  return b
```
After:
```text
drop_lowest_run(b):
  low = b & -b                       # lowest set bit
  return b & (b + low)               # carry clears the run
# example: 1101 1100 + 0100 = 1110 0000 -> and = 1100 0000
```

## mimalloc-033 — Fuse a counter update with its zero test

### Generic form
Before:
```text
c.used = c.used - 1
other_work(c)
if c.used == 0:      # load and compare again
  became_empty(c)
```
After:
```text
if --c.used == 0:    # flags of the decrement are the test
  became_empty(c)
# move other_work before the decrement; it must not read c.used
```

## mimalloc-038 — Give compile-time constants an inline entry that folds the dispatch

### Generic form
Before:
```text
object = alloc(sizeof(T))      # callee tests: small? large?
...
release(object)                # callee looks up the size
```
After:
```text
inline alloc_const(size):      # size is a compile-time constant
  if size <= SMALL_MAX: return alloc_small(size)
  else:                 return alloc(size)

inline release_const(p, size):
  if size <= SMALL_MAX: release_small(p)
  else:                 release(p)

object = alloc_const(sizeof(T))        # only alloc_small remains
release_const(object, sizeof(T))
```

## mimalloc-039 — Find an all-ones byte with word arithmetic or a vector compare

### Generic form
Before:
```text
find_full_byte(word):
  for k in 0..8:
    if ((word >> (8*k)) & 0xFF) == 0xFF: return k
  return NONE
```
After:
```text
LO = 0x0101010101010101
HI = 0x8080808080808080
find_full_byte(word):
  hit = (~word - LO) & (word & HI)     # zero-byte test on ~word
  if hit == 0: return NONE
  return count_trailing_zeros(hit) / 8
# bits above the lowest hit may be false; only the lowest one is used
```

## mimalloc-040 — Split one global free list into many small per-region lists

### Generic form
Before:
```text
# one list per size class
alloc(class):
  slot = free_list[class]
  free_list[class] = slot.next     # may point anywhere in memory
  return slot

release(slot):
  slot.next = free_list[slot.class]
  free_list[slot.class] = slot
```
After:
```text
# one list per 64 KiB region
alloc(class):
  region = current_region[class]   # region known to have a free slot
  slot = region.free
  region.free = slot.next          # stays inside the same region
  return slot

release(slot):
  region = region_of(slot)
  slot.next = region.free
  region.free = slot
# same set of live slots; the addresses handed out differ by design
```

## mimalloc-043 — Reserve chunks for one request size to limit fragmentation

### Generic form
Before:
```text
find(size):
  for c in chunks:
    i = find_run(c, size)
    if i != NONE: return (c, i)
  return NONE
```
After:
```text
find(size):
  for wanted in [class_of(size), UNTAGGED, ANY]:
    for c in chunks with (tag[c] == wanted or wanted == ANY):
      i = find_run(c, size)
      if i != NONE:
        if tag[c] == UNTAGGED: tag[c] = class_of(size)
        return (c, i)
  return NONE
# succeeds whenever the plain search does; the place differs by design
```

## mimalloc-046 — Keep the block on resize if the waste is acceptable

### Generic form
Before:
```text
resize(p, new_size):
  q = alloc(new_size)
  copy(q, p, min(old_size, new_size))
  free(p)
  return q
```
After:
```text
resize(p, new_size):
  cap = usable_size(p)
  if new_size <= cap and new_size >= cap - cap / 8:
    return p                            # at most 12.5% waste
  if new_size <= cap and new_size > HUGE and new_size >= cap / 2:
    release_whole_pages(p + new_size, cap - new_size)
    return p
  q = alloc(new_size)
  copy(q, p, min(cap, new_size))
  free(p)
  return q
# same contents; the address may differ from the plain version
```

## mimalloc-047 — Give foreign threads their own return list so the owner needs no atomics

### Generic form
Before:
```text
release(slot):
  lock(pool)
  slot.next = pool.free
  pool.free = slot
  unlock(pool)
```
After:
```text
release(slot):
  region = region_of(slot)
  if region.owner == my_thread_id:
    slot.next = region.local_free        # plain memory
    region.local_free = slot
  else:
    old = load(region.remote_free)
    do: slot.next = old
    while not compare_and_swap(region.remote_free, old, slot)  # reloads old
# the owner merges remote_free when its own list runs out
```

## mimalloc-048 — Keep an ownership bit inside the list head so push and claim are one atomic

### Generic form
Before:
```text
return_item(c, item):
  atomic_push(c.list, item)
  if try_lock(c.owner):          # second atomic, and a race window
    collect(c)
    unlock(c.owner)
```
After:
```text
return_item(c, item):
  old = load(c.head)                  # pointer | owned bit
  do:
    item.next = pointer_part(old)
    new = item | OWNED
  while not compare_and_swap(c.head, old, new)
  if not (old & OWNED):               # we made the transition
    collect(c)
    release_ownership(c)              # CAS back; retry collect if items came
```

## mimalloc-049 — Scatter adjacent descriptors with an odd multiplier to stop false sharing

### Generic form
Before:
```text
descriptor_of(slot):               # COUNT is a power of two
  return descriptors[slot % COUNT]
```
After:
```text
# K odd and COUNT a power of two: K is invertible, so no collisions
K = 5
descriptor_of(slot):
  return descriptors[(slot * K) % COUNT]
# which entry belongs to a slot differs by design;
# every slot still has its own entry
```

## mimalloc-051 — Publish shared items as bits in a bitmap instead of a linked list

### Generic form
Before:
```text
publish(item): atomic_push(shared_list, item)

take():
  return atomic_pop(shared_list)        # one contended head
```
After:
```text
publish(item): atomic_or(bits[item.index / 64], 1 << (item.index % 64))

take(start):
  for k in 0..WORDS:
    w = (start + k) % WORDS
    v = load_relaxed(bits[w])
    while v != 0:
      i = lowest_set_bit(v)
      if atomic_and(bits[w], ~(1 << i)) had bit i set: return w*64 + i
      v = v & (v - 1)                   # somebody else took it
  return NONE
# order of handing out differs from the list by design
```

## mimalloc-052 — Start each thread at a different place in a shared search

### Generic form
Before:
```text
claim():
  for i in 0..used_count:            # everybody begins at 0
    if try_claim(slot[i]): return i
  return NONE
```
After:
```text
claim():
  n = used_count
  if n == 0: return NONE
  start = my_thread_number % n
  for k in 0..n:
    i = start + k
    if i >= n: i -= n
    if try_claim(slot[i]): return i
  return NONE
# finds an entry exactly when the plain scan does; which one differs
```

## mimalloc-053 — Clear bits first and repair on failure instead of looping on CAS

### Generic form
Before:
```text
try_claim(word, mask):
  old = load(word)
  loop:
    if (old & mask) != mask: return false
    if compare_and_swap(word, old, old & ~mask): return true
    # old was reloaded; retry although our bits may be untouched
```
After:
```text
try_claim(word, mask):
  old = atomic_and(word, ~mask)          # returns the previous value
  if (old & mask) == mask: return true
  wrongly_cleared = old & mask
  if wrongly_cleared != 0:
    atomic_or(word, wrongly_cleared)     # put them back
  return false
```

## mimalloc-056 — Let one thread do the expensive growth and the others look again

### Generic form
Before:
```text
acquire():
  x = try_take()
  if x != NONE: return x
  add_chunk(expensive_reserve())      # every waiting thread does this
  return try_take()
```
After:
```text
acquire():
  x = try_take()
  if x != NONE: return x
  seen = load(chunk_count)
  lock(grow_lock)
  if load(chunk_count) == seen:       # nobody was faster
    add_chunk(expensive_reserve())
  unlock(grow_lock)
  return try_take()
```

## mimalloc-060 — Reclaim shared work only when it fits the thread that found it

### Generic form
Before:
```text
on_free_into_orphan(c):
  adopt(my_heap, c)
```
After:
```text
on_free_into_orphan(c):
  if c.item_size <= MAX_ADOPT_SIZE
     and not almost_full(c)
     and c.origin == my_heap
     and my_heap.queue[c.class].count < MAX_ADOPT:
    adopt(my_heap, c)
  else:
    leave_shared(c)        # others can still find it
# who owns the container afterwards differs by design
```

## mimalloc-064 — Ask for an aligned address first, repair only if refused

### Generic form
Before:
```text
map_aligned(size, align):
  p = map(NULL, size + align)
  a = align_up(p, align)
  unmap(p, a - p)
  unmap(a + size, (p + size + align) - (a + size))
  return a
```
After:
```text
map_aligned(size, align):
  hint = atomic_add(next_hint, align_up(size, align))   # old value
  p = map(hint, size)
  if p is aligned to align: return p
  unmap(p, size)
  return map_and_trim(size, align)                      # as before
# different address, same guarantee
```

## mimalloc-065 — Prefer memory of the local NUMA node, and make the single-node case free

### Generic form
Before:
```text
take():
  node = query_current_node()         # slow, each time
  for a in areas: 
    if fits(a): return take_from(a)
  return NONE
```
After:
```text
current_node():
  if node_count <= 1: return 0
  return thread_cached_node            # queried once per thread

take():
  node = current_node()
  for a in areas:
    if a.node == node and fits(a): return take_from(a)
  for a in areas:
    if a.node != node and fits(a): return take_from(a)
  return NONE
# finds an area whenever the plain loop does; the choice differs
```

## mimalloc-066 — Pack two counters in one word and update both with one addition

### Generic form
Before:
```text
on_alloc(c):
  c.used += 1
  stats.allocs[c.class] += 1
  stats.bytes[c.class]  += c.item_size

on_free(c):
  c.used -= 1
  stats.frees[c.class] += 1
```
After:
```text
on_alloc(c): c.word += 0x10001     # low 16: used, high 16: allocs
on_free(c):  c.word -= 1           # only "used"; it is > 0 here

flush(c):                          # slow path, before allocs overflows
  used   = c.word & 0xFFFF
  allocs = c.word >> 16
  stats.allocs[c.class] += allocs
  stats.bytes[c.class]  += allocs * c.item_size
  stats.frees[c.class]  += allocs + c.last_used - used
  c.last_used = used
  c.word = used
```
