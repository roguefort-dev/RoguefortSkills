# Before/after examples for jemalloc cards (87 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## jemalloc-NNN /{p=1;print;next} /^## /{p=0} p' jemalloc.md

## jemalloc-001 — Replace one ordered container with an array of per-class buckets, a non-empty bitmap and cached minima

### Generic form
Before:
```text
function put(free, cls, addr):       // one ordered tree of (size class, address)
    free.insert((cls, addr))
function take(free, cls):            // smallest class that fits, lowest address
    x = free.first_at_least((cls, 0))
    if x is not none: free.remove(x)
    return x
```
After:
```text
function put(s, cls, addr):            // one small heap per class
    heappush(s.bucket[cls], addr)
    s.lowest[cls] = s.bucket[cls][0]       // minimum cached in a flat array
    s.mask |= 1 << cls
function take(s, cls):
    fit = s.mask >> cls << cls             // non-empty classes >= cls
    if fit == 0: return none
    c = ctz(fit);  addr = s.lowest[c]
    heappop(s.bucket[c])
    if s.bucket[c]: s.lowest[c] = s.bucket[c][0]
    else: s.lowest[c] = infinity;  s.mask &= ~(1 << c)
    return (c, addr)
// lowest[] also lets a policy compare classes without touching the heaps
// needs keys that fall into a small fixed number of classes; 8-10x from 16 to 100k blocks
```

## jemalloc-002 — Track free slots with word-wide bit scans; add summary levels only when the bitmap is large

### Generic form
Before:
```text
function take(free):                 // free[i]: flag per slot; lowest free slot
    for i in 0..length(free):
        if free[i]: free[i] = false;  return i
    return none
```
After:
```text
function take(word):                   // 64 slots per word, bit set = free
    for j in 0..length(word):
        if word[j] != 0:
            i = ctz(word[j])
            word[j] &= word[j] - 1         // clear the lowest set bit
            return 64 * j + i
    return none
// bits past the last slot must be 0
// 12x with 64 mostly used slots, 50-60x with 1000 or 60k
// with thousands of slots, also keep the first word that may be non-zero (lower it on free):
// a further 1.6-4x at 1000 slots, 12-200x at 60k
```

## jemalloc-003 — Drain many free slots per bitmap word, searching and propagating once per word

### Generic form
Before:
```text
function take_many(word, k):
    out = []
    while length(out) < k:
        i = take(word)                     // finds the word again for every slot
        if i is none: break
        out.append(i)
    return out
function take(word):
    for j in 0..length(word):
        if word[j] != 0:
            i = ctz(word[j]);  word[j] &= word[j] - 1;  return 64 * j + i
    return none
```
After:
```text
function take_many(word, k):
    out = []
    for j in 0..length(word):
        if length(out) == k: break
        w = word[j]
        while w != 0 and length(out) < k:
            out.append(64 * j + ctz(w))
            w &= w - 1                     // clear the lowest set bit
        word[j] = w                        // one store per word
        // counters and summary bits: update here, once per word
    return out
// 50 slots of 1000: 2.5-6x; 3000 of 60k: 18-280x, or 1.1-1.7x if take() keeps a start word
// no gain for a few slots of a single word
```

## jemalloc-004 — Use a pairing heap when you only need insert, delete and find-min

### Generic form
Before:
```text
function insert(tree, key):          // balanced tree, keeps the whole order
    tree.insert(key)                       // descend, link, rebalance
function pop_min(tree):
    return tree.pop_min()
```
After:
```text
function link(a, b):                   // two roots; the smaller key stays root
    if a is none or b is none: return a or b
    if b.key < a.key: a, b = b, a
    b.next = a.child;  a.child = b
    return a
function insert(h, x):                 // x.child = x.next = none; O(1)
    h.root = link(h.root, x)
function pop_min(h):                   // h not empty
    m = h.root;  c = m.child;  h.root = none;  pairs = []
    while c is not none:                   // pass 1: link children two by two
        a, b = c, c.next;  c = b.next if b else none;  a.next = none
        pairs.append(link(a, b))
    for x in reversed(pairs): x.next = none;  h.root = link(h.root, x)    // pass 2
    return m    // 5-10x over a tree for re-keying 64+ timers; for pop + insert an array heap was 1.5-3x faster
```

## jemalloc-005 — Map addresses to metadata with a shallow, fixed-depth radix tree shaped to the real key width

### Generic form
Before:
```text
function owner_of(tree, address):
    n = tree.root                            // ordered by page number
    page = address >> 12
    while n != null:                         // a cache miss per level
        if page == n.page: return n.owner
        n = if page < n.page then n.left else n.right
    return null
```
After:
```text
function owner_of(root, address):            // two fixed levels for 32 significant page bits
    leaf = root[(address >> 28) & 0xffff]
    if leaf == null: return null
    return leaf[(address >> 12) & 0xffff]
// 33x for random lookups among 50,000 pages, against a balanced tree
// each leaf in use costs 65,536 slots: scattered addresses waste memory
```

## jemalloc-006 — Put a tiny per-thread lookup cache in front of a large index: direct-mapped L1 plus a small LRU victim cache

### Generic form
Before:
```text
function sum_all(index, keys):               // index: a large ordered tree
    s = 0
    for k in keys: s += index.get(k)
    return s
```
After:
```text
function sum_all(index, keys):
    last_key = array(256, -1)                // one per thread; -1 is never a key
    last_value = array(256, 0)
    s = 0
    for k in keys:
        i = hash(k) & 255
        if last_key[i] != k:
            last_key[i] = k
            last_value[i] = index.get(k)
        s += last_value[i]
    return s
// 2.7-2.8x with 90% of the lookups going to 64 keys, tree of 131,072 keys
// a tie (0.98x) for keys picked at random; clear the entry when a mapping changes
```

## jemalloc-007 — Find mergeable neighbours by direct address lookup instead of an address-ordered tree

### Generic form
Before:
```text
function neighbours(tree, first, n):         // free regions, ordered by their first unit
    before = tree.last_below(first)          // a search from the root
    if before != null and before[0] + before[1] != first: before = null
    after = tree.first_from(first)           // and another one
    if after != null and after[0] != first + n: after = null
    return before, after
```
After:
```text
function register(at_unit, f, count):        // when a region becomes free
    at_unit[f] = [f, count]
    at_unit[f + count - 1] = [f, count]      // its first and its last unit
function neighbours(at_unit, first, n):
    before = if first > 0 then at_unit[first - 1] else null
    after = at_unit[first + n]               // one spare slot at the end
    return before, after
// 27-30x among 64 regions, 92-95x among 20,000, against an ordered tree
// clear both slots when a region is taken; the map needs a slot per unit
```

## jemalloc-008 — Update a derived summary or ordering only when the change can affect it

### Generic form
Before:
```text
function change(s, i, v):            // s.top is the maximum of s.value
    s.value[i] = v
    s.top = max(s.value)             // rescans after every change
```
After:
```text
function change(s, i, v):
    old = s.value[i]
    s.value[i] = v
    if v >= s.top: s.top = v
    else if old == s.top:            // the maximum may be gone: only now rescan
        m = s.value[0]
        for x in s.value:
            m = max(m, x)
            if m == old: return      // another entry has the same value
        s.top = m
// 6.8-7.5x with 16 values, 143-156x with 512, random changes
// loses its gain when most changes hit the maximum itself
```

## jemalloc-010 — Derive several independent hashes from one wide hash call

### Generic form
Before:
```text
function f(key, buckets):            // two choices for a cuckoo or Bloom probe
    (a, unused) = hash128(key, 1)
    (b, unused) = hash128(key, 2)          // reads the whole key again
    return (a mod buckets, b mod buckets)
```
After:
```text
function f(key, buckets):
    (a, b) = hash128(key, 1)               // both 64-bit halves from one pass
    return (a mod buckets, b mod buckets)
// the halves must be independently mixed: do not derive b from a alone
// 1.5-1.8x for 8-40 byte keys, 2x for 1000 bytes
```

## jemalloc-011 — Use a cheap LCG for non-cryptographic randomness: take high bits, reject to stay unbiased

### Generic form
Before:
```text
r = heavy_generator.next()                 # large state, or a crypto source
value = r mod range                        # division, slightly biased
```
After:
```text
k = ceil(log2(range))
do:
    state = state * MULTIPLIER + INCREMENT  # 64-bit wraparound
    value = state >> (64 - k)               # top bits only
while value >= range
return value
```

## jemalloc-013 — Let callers supply what they know, and encode rare cases so a cheap test can rule them out without a lookup

### Generic form
Before:
```text
release(p):
  d = lookup_descriptor(p)       # table load, descriptor load
  if d.is_small: release_small(p)
  else:          release_large(p)
```
After:
```text
release_sized(p, size):          # size as given at allocation
  if size <= SMALL_MAX:
    release_small(p)             # address arithmetic only
  else:
    release_large(p)
```

## jemalloc-015 — Skip checks and preparation the source already guarantees or the next step will overwrite

### Generic form
Before:
```text
function duplicate(src):
    dst = allocate(len(src))
    fill(dst, 0)                             // overwritten by the next line
    copy(dst, 0, src)
    return dst
```
After:
```text
function duplicate(src):
    dst = allocate(len(src))
    copy(dst, 0, src)                        // writes every byte that will be read
    return dst
// 1.3x for 256 bytes to 16 KB, 1.4x for 4 MB in a warm buffer
// a 4 MB copy into fresh, never touched pages was slower without the fill (0.6x) on one Windows machine
```

### liquid-dsp f394199bd 2026-10-04 · `src/matrix/src/matrix.math.proto.c` · `matrix_mul_transpose`
Signal: a loop that zeroes an output buffer immediately before a loop nest that writes every output element by plain assignment.
Source: https://github.com/jgaeddert/liquid-dsp/commit/f394199bd (MIT)
Before:
```c
    // clear _xxT
    for (i=0; i<_m*_m; i++)
        _xxT[i] = 0.0f;

    T sum = 0;
    for (r=0; r<_m; r++) {
        for (c=0; c<_m; c++) {
            sum = 0.0f;
            for (i=0; i<_n; i++)
                sum += /* x(r,i) * x(c,i) */;
            _xxT[r*_m + c] = sum;
        }
    }
```
After:
```c
    T sum;
    for (r=0; r<_m; r++) {
        for (c=0; c<_m; c++) {
            sum = 0.0f;
            for (i=0; i<_n; i++)
                sum += /* x(r,i) * x(c,i) */;
            _xxT[r*_m + c] = sum;
        }
    }
```

### liquid-dsp 1c7f09661 2011-02-17 · `src/fec/src/fec_hamming74.c` · `fec_hamming74_decode`
Signal: a memset or zero-fill of an output array immediately before a loop that assigns or packs every element of that array.
Source: https://github.com/jgaeddert/liquid-dsp/commit/1c7f09661 (MIT)
Before:
```c
unsigned int enc_msg_len = fec_block_get_enc_msg_len(_dec_msg_len,4,7);

// clear output array
memset(_msg_dec, 0x00, _dec_msg_len*sizeof(unsigned char));

for (i=0; i<_dec_msg_len; i++) {
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r0);  k += 7;
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r1);  k += 7;
    s0 = hamming74_dec_gentab[r0];
    s1 = hamming74_dec_gentab[r1];
    _msg_dec[i] = (s0 << 4) | s1;
}
```
After:
```c
unsigned int enc_msg_len = fec_block_get_enc_msg_len(_dec_msg_len,4,7);

for (i=0; i<_dec_msg_len; i++) {
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r0);  k += 7;
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r1);  k += 7;
    s0 = hamming74_dec_gentab[r0];
    s1 = hamming74_dec_gentab[r1];
    _msg_dec[i] = (s0 << 4) | s1;
}
```

## jemalloc-017 — Create expensive state on first real need, but promote callers stuck on the slow path

### Generic form
Before:
```text
function allocate(t, size):              // a thread gets its cache at the first allocation
    if t.cache == none:
        t.cache = new_cache()            // 20 KB, also for threads that allocate once
    return take(t.cache, size)
```
After:
```text
function allocate(t, size):
    if t.cache != none:
        return take(t.cache, size)
    t.slow_calls += 1
    if t.slow_calls <= FEW:
        return allocate_shared(size)     // under a lock, but without anything to set up
    t.cache = new_cache()                // this thread goes on allocating
    return take(t.cache, size)
// counted, 900 of 1,000 threads allocate one to three times: 100 instead of 1,000 caches of 20 KB,
// for 2,559 allocations under the lock
// memory freed by a thread without a cache takes the slow way too, so count those calls as well
```

## jemalloc-018 — Remove items from an index lazily when they tend to come back

### Generic form
Before:
```text
function leave(s, id): s.list.remove(id)     // sorted array: search and shift
function join(s, id): s.list.insert_sorted(id)           // no change when already there
function consume(s, visit):
    for id in s.list: visit(id)
```
After:
```text
function leave(s, id):
    if s.in_list[id]: s.dead[id] = true
function join(s, id):
    s.dead[id] = false
    if not s.in_list[id]:
        s.list.insert_sorted(id)
        s.in_list[id] = true
function consume(s, visit):                  // sweeps while it walks
    kept = 0
    for i in 0..len(s.list):
        id = s.list[i]
        if s.dead[id]:
            s.dead[id] = false
            s.in_list[id] = false
        else:
            visit(id)
            s.list[kept] = id
            kept += 1
    s.list.truncate(kept)
// 1,024 members: 14x with 512 leaves between two walks and 95% of them rejoining, 1.9x with 8 leaves
// 1.4-6x even when none rejoins, but it loses (0.7-0.8x) with a walk after every leave
```

## jemalloc-021 — Move items between private and shared pools in batches, one lock per batch

### Generic form
Before:
```text
release(buffer):
    lock(pool); pool.ring.push(buffer); unlock(pool)
```
After:
```text
release(buffer):
    tls.items[tls.count] = buffer; tls.count += 1
    if tls.count == BATCH:
        lock(pool); pool.ring.pushAll(tls.items); unlock(pool)
        tls.count = 0
onThreadExit(): return the remaining items
```

## jemalloc-022 — Give every layer a batch interface, and verify the batch path is actually wired up

### Generic form
Before:
```text
function refill(cache, arena, n):
    for i in 0..n:
        lock(arena)
        append(cache, take_one(arena))
        arena.live += 1
        unlock(arena)
```
After:
```text
function refill(cache, arena, n):
    lock(arena)
    got = take_many(arena, cache, n)         // appends to cache, may return fewer than n
    arena.live += got
    unlock(arena)
    return got
// 20x for 32 items without contention, more with it
// keep n small enough that others do not wait long; per-item rules such as sampling still apply
```

## jemalloc-023 — Process several items per lock hold and per container visit, keeping invariants in registers

### Generic form
Before:
```text
function take_many(pool, n, out):
    for k in 0..n: append(out, take_one(pool))
function take_one(pool):
    pool.lock.acquire()
    w = 0
    while pool.free[w] == 0: w += 1       // the caller made sure that one is free
    b = ctz(pool.free[w])
    pool.free[w] = u32(pool.free[w] & (pool.free[w] - 1))
    pool.taken += 1
    pool.lock.release()
    return 32 * w + b
```
After:
```text
function take_many(pool, n, out):         // n bounded, so that nobody keeps the lock for long
    pool.lock.acquire()
    w = 0; left = n
    while left > 0:
        bits = pool.free[w]               // in a register while this word lasts
        while bits != 0 and left > 0:
            append(out, 32 * w + ctz(bits)); bits = u32(bits & (bits - 1)); left -= 1
        pool.free[w] = bits
        w += 1
    pool.taken += n                       // shared counter written once
    pool.lock.release()
// one thread: 1.8x for 4 items, 4.8-5.8x for 32; more when the lock is contended
```

## jemalloc-024 — Size batches adaptively from observed demand, and accept a range instead of an exact count

### Generic form
Before:
```text
function refill(cache, shared):
    take(shared, 8, cache.items)          // a fixed number for idle and for busy threads
```
After:
```text
function refill(cache, shared):           // cache.fill starts at 8
    n = max(1, min(cache.fill, len(shared.items)))        // anything from 1 up to fill will do
    take(shared, n, cache.items)
    cache.low = 0
    if cache.fill < 256: cache.fill *= 2  // ran dry again: ask for more
function tick(cache):                     // now and then
    if cache.low > cache.fill: cache.fill = max(1, floor(cache.fill / 2))   // that many were never used
    cache.low = len(cache.items)          // lowered on each pop
// uncontended lock: 1.00-1.03x for bursts of 500, no difference for steady use
// pays only when a refill is expensive (contended lock, page work); fewer refills either way
```

## jemalloc-025 — Do periodic maintenance incrementally: a bounded slice per trigger, rate-limited by time

### Generic form
Before:
```text
function maintain(bins):                  // now and then, inside some unlucky request
    for b in bins: trim(b)
```
After:
```text
next_bin = 0; last = -infinity
function maintain(bins, now):             // called often
    if now - last < INTERVAL: return
    last = now
    trim(bins[next_bin])                  // one bin per step, round robin
    next_bin = (next_bin + 1) % len(bins)
// longest pause with 64 bins: 52-65x shorter; the total work is the same
// a thread that goes idle stops calling this: it needs another trigger to give memory back
```

## jemalloc-026 — Replace many per-target counters with one randomized trigger

### Generic form
Before:
```text
function on_event(t):                        // every target must fire once in 1,000 events on average
    for i in 0..len(t.left):
        t.left[i] -= 1
        if t.left[i] == 0:
            t.left[i] = 1000
            fire(i)
```
After:
```text
function on_event(t):
    t.left -= 1
    if t.left == 0:
        fire(random_below(t.targets))
        t.left = draw(t)
function draw(t):                            // also for the first value; u is uniform in (0, 1)
    return floor(-ln(u) * 1000 / t.targets) + 1
// 7.8x with 4 targets, 6-9x with 64
// intervals vary at random and the +1 lengthens the mean a little: not for exact schedules
```

## jemalloc-027 — Buffer many small writes into few large ones

### Generic form
Before:
```text
function print_stats(write):                 // write may be a raw system call
    for s in stats:
        write(s.name)
        write(": ")
        write(s.value)
        write("\n")
```
After:
```text
function print_stats(write):
    out = {buf: allocate(65536), used: 0, write: write}      // buf may be none
    for s in stats:
        put(out, s.name)
        put(out, ": ")
        put(out, s.value)
        put(out, "\n")
    flush(out)                               // on error paths too
function put(out, bytes):
    if out.buf == none or len(bytes) > len(out.buf):
        flush(out)
        out.write(bytes)
        return
    if out.used + len(bytes) > len(out.buf):
        flush(out)
    copy_to(out.buf, out.used, bytes)
    out.used += len(bytes)
// 105x for pieces of 30 bytes (209 ns -> 2 ns each); a crash loses what was not flushed
// flush writes buf[0..used] if used > 0 and sets used = 0
```

## jemalloc-028 — Store the value the hot path needs where its first lookup lands

### Generic form
Before:
```text
function size_of(index, objects, kinds, key):
    return kinds[objects[index[key].object].kind].size       // three dependent loads
```
After:
```text
function size_of(index, objects, kinds, key):
    return index[key].size           // copied when the entry was stored
// 1.8-2.3x
// every path that changes the size must also update the copies, so copy only what rarely changes
```

## jemalloc-033 — Eliminate per-object headers: find metadata from the address

### Generic form
Before:
```text
descriptor_of(p):
  key = p / REGION_SIZE
  return hash_table.lookup(key)    # several dependent loads
```
After:
```text
# AREA_SIZE is a power of two, areas are AREA_SIZE aligned,
# and each area starts with one descriptor per region
descriptor_of(p):
  area  = p & ~(AREA_SIZE - 1)
  index = (p & (AREA_SIZE - 1)) / REGION_SIZE    # a shift
  return area + index * DESCRIPTOR_SIZE
```

## jemalloc-034 — Encode a rare property in an object's alignment

### Generic form
Before:
```text
function free_object(p):
    m = page_info[p >> 12]                   // a cache miss for each object in a large heap
    if m.sampled:
        record_free(p)
    give_back(p)
```
After:
```text
function allocate_sampled(size):             // 1 in 10,000 or fewer: the padding does not matter
    return allocate_aligned(size, 4096)
function free_object(p):                     // give_back looks up the page only when it must
    if (p & 4095) == 0:                      // ordinary objects never start on a page boundary
        if page_info[p >> 12].sampled:       // large ones may: ask
            record_free(p)
    give_back(p)
// 2.3-4x for the test in a heap of 1 GB with 64 bytes of metadata per page
// 0.5x when the metadata is a dense array of one byte per page that fits in the cache
```

## jemalloc-035 — Keep invariant metadata in one shared read-only table

### Generic form
Before:
```text
function new_arena():
    a = {bins: []}
    for c in 0..CLASSES:                 // the same numbers in each arena, next to what changes
        append(a.bins, {size: SIZE[c], per_slab: PER_SLAB[c], pages: PAGES[c], free: 0, slabs: 0})
    return a
```
After:
```text
function setup():                        // once; read-only from then on, so all threads can share it
    for c in 0..CLASSES:
        INFO[c] = {size: SIZE[c], per_slab: PER_SLAB[c], pages: PAGES[c]}
function new_arena():
    a = {bins: []}
    for c in 0..CLASSES:
        append(a.bins, {free: 0, slabs: 0})
    return a
function slab_capacity(c):
    return INFO[c].per_slab * INFO[c].size
// counted, 39 classes, numbers of 8 bytes: 624 instead of 1560 bytes for each arena, plus 936
// once
```

## jemalloc-037 — Align shared structures to cache lines and colocate fields written together

### Generic form
Before:
```text
struct ThreadRecord {
    next, state, all_locks*, ... 80 bytes, 2 lines ...
    semaphore                      # same line as the last fields
}
```
After:
```text
struct ThreadRecord {              # aligned to a cache line
    next, skip, flags, priority, state, wait_params, ...   # 64 bytes
    -- line boundary --
    semaphore and waiter-owned counters
}
```

## jemalloc-038 — Randomize start offsets of page-aligned objects (cache colouring)

### Generic form
Before:
```text
first_block_offset(region):
  return HEADER_SIZE                 # same cache sets for every region
```
After:
```text
UNIT = 64                            # cache line
MAX_COLORS = 8
first_block_offset(region):
  slack  = (REGION_SIZE - HEADER_SIZE) % block_size    # unused tail
  colors = 1 + min(slack / UNIT, MAX_COLORS - 1)
  hash   = high_bits(region.index * GOLDEN_RATIO_64)
  return HEADER_SIZE + (hash % colors) * UNIT
# blocks per region stay the same; addresses differ by design
```

## jemalloc-042 — Keep reporting-only and feature-only data out of hot structures

### Generic form
Before:
```text
function make_arena():
    return {free: 0, bins: [], requests: 0, peak: 0, trace: array(16)}   // on each line of the hot path
```
After:
```text
function make_arena(id, side):           // side: arrays beside it, one entry for each arena
    if STATS:                            // a constant of the build
        side[id] = {requests: 0, peak: 0, trace: array(16)}
    return {free: 0, bins: [], id: id}
function on_allocate(a, side, n):
    a.free -= n
    if STATS:
        side[a.id].requests += 1
// calculated, 24 bytes in use on the hot path and 144 bytes of statistics: 1 instead of 3 cache
// lines for each arena
```

## jemalloc-044 — Space size classes geometrically with a fixed number of steps per doubling

### Generic form
Before:
```text
function class_of(size):                     // 16, 32, 48, 64, 80, 96, 112, 128, 160, 192, ...
    for i in 0..len(class_size):
        if class_size[i] >= size: return i
```
After:
```text
function class_of(size):                     // size >= 1; four classes per doubling above 64
    if size <= 64: return (size - 1) >> 4
    x = size - 1
    log = index of the highest set bit of x
    return 4 * (log - 5) + ((x >> (log - 2)) & 3)
// sizes up to 256: 2.2-2.3x over a scan; up to 1 MB: 11x over a scan, 2.3-2.7x over binary search
// rounding wastes at most a fifth of a block above 64 bytes, against half with powers of two
```

## jemalloc-047 — Represent a free-object cache as a dense pointer stack with boundary pointers

### Generic form
Before:
```text
get():  p = free_head;  free_head = p.next    // touches a cold object
put(p): p.next = free_head;  free_head = p
```
After:
```text
stack = fixed array of pointers to free objects
get():
    if top == empty_mark: refill()
    top -= 1;  return stack[top]              // the object itself is not touched
put(p):
    if top == full_mark: flush_oldest()
    stack[top] = p;  top += 1
```

## jemalloc-048 — Bound per-thread caches: a floor for amortization, a cap for footprint, a flush on idle

### Generic form
Before:
```text
function free_small(t, p, class):        // t: the cache of this thread
    append(t.cache[class], p)            // never gives anything back
```
After:
```text
function free_small(t, p, class):        // LIMIT[class]: at least 20, at most 200, 0 for large classes
    c = t.cache[class]
    if LIMIT[class] == 0:
        give_to_arena([p])
        return
    append(c, p)
    if len(c) > LIMIT[class]:
        n = floor(len(c) / 2)
        give_to_arena(c[0..n])           // the oldest ones, with one lock
        remove_first(c, n)
function before_sleep(t):
    for c in t.cache:
        if len(c) > 0:
            give_to_arena(c)
            clear(c)
// counted, load in waves: at most 220 instead of 1902 blocks held, for 22 instead of 4 locks in
// 100 calls
```

## jemalloc-049 — Adapt cache refill and retention targets to observed demand

### Generic form
Before:
```text
function refill(cache, arena):
    lock(arena.mutex)
    for i in 0..32:                          // for busy and for idle size classes
        append(cache.items, take(arena))
    unlock(arena.mutex)
```
After:
```text
function allocate(cache, arena):             // cache.batch starts at 8, low at 0, misses at 0
    if len(cache.items) == 0:
        cache.misses += 1
        lock(arena.mutex)
        for i in 0..cache.batch:
            append(cache.items, take(arena))
        unlock(arena.mutex)
    x = pop(cache.items)
    cache.low = min(cache.low, len(cache.items))         // stayed unused since the last tick
    return x
function on_tick(cache, arena):              // every few thousand operations
    if cache.misses > 1:
        cache.batch = min(cache.batch * 2, 256)
    else if cache.low > cache.batch:
        cache.batch = max(floor(cache.batch / 2), 2)
    n = cache.low - floor(cache.low / 4)     // give back 3/4 of what nobody touched
    if n > 0:
        lock(arena.mutex)
        for i in 0..n:
            give(arena, pop_front(cache.items))          // the coldest ones
        unlock(arena.mutex)
    cache.misses = 0
    cache.low = len(cache.items)
// simulated: 500 objects per round: batches grow to 16 and 65 locks do for 50,000 requests
// then 2 per round: the cache shrinks from 500 objects to 2
```

## jemalloc-050 — When trimming a cache, evict the items farthest from the current working set

### Generic form
Before:
```text
function trim(c, keep):
    while len(c) > keep:
        give_back(pop(c))                // spread over many slabs, none of them gets empty
```
After:
```text
function trim(c, keep, slab):            // slab: the one that new objects come from now
    n = 0
    for p in c:
        if n < keep and slab_of(p) == slab:
            swap_entries(c, n, index_of(c, p))   // near the memory in use: stays
            n += 1
    while len(c) > max(keep, n):
        give_back(pop(c))
// counted, 40% of the entries from the slab in use: 3% instead of 36% of those given back were
// from it
```

## jemalloc-054 — Serve special requests from the ordinary class path when a class already satisfies them

### Generic form
Before:
```text
alloc_aligned(size, align):              # align a power of two
  raw = alloc(size + align - 1)
  p = align_up(raw, align)
  mark_as_interior(p)                    # slows down its free
  return p
```
After:
```text
alloc_aligned(size, align):              # align a power of two
  if size < align <= NATURAL_MAX: size = align
  if class_size(size) % align == 0 and class_is_naturally_aligned(size):
    return alloc(size)                   # aligned by construction
  raw = alloc(size + align - 1)
  p = align_up(raw, align)
  if p != raw: mark_as_interior(p)       # only if really shifted
  return p
```

## jemalloc-057 — Use a table where it is dense, a formula beyond it, and the formula for compile-time constants

### Generic form
Before:
```text
function class_of(size):                     // 1 <= size <= the largest class
    return first_at_least(CLASS_SIZES, size) // binary search in 8, 16, 32, 48, 64, 80, 96, 112, 128, 160, ...
```
After:
```text
function class_formula(size):                // four classes per doubling above 64
    if size <= 8: return 0
    if size <= 64: return floor((size + 15) / 16)
    x = 31 - clz(size - 1)                   // clz: leading zeros of 32 bits
    return 5 + (x - 6) * 4 + ((size - 1) >> (x - 2)) - 4
// table[i] = class_formula(max(1, 8 * i)) for i in 0..=512
function class_of(size):
    if size <= 4096: return table[(size + 7) >> 3]
    return class_formula(size)
// sizes up to 1,024: 7.6x, the formula alone 4.2-4.8x; sizes up to 1 MB: 4.3x, the formula alone 4.1-4.7x
// for a constant size use the formula: the compiler folds it. Test both against each other on every boundary
```

## jemalloc-062 — Make the fast path a leaf that tail-calls a same-signature slow path

### Generic form
Before:
```text
alloc(size, throws):
  slot = pop(pool.free)
  if slot == NULL:
    slot = refill(size)              # call, then more work
    if slot == NULL and throws:
      slot = call_handler(size)
  return slot
```
After:
```text
inline alloc(size, throws):
  slot = pop(pool.free)
  if slot == NULL:
    return alloc_slow(size, throws)  # tail call, no frame here
  return slot

noinline alloc_slow(size, throws):
  slot = refill(size)
  if slot == NULL and throws:
    return call_handler(size)
  return slot
```

## jemalloc-063 — Force-inline every layer of the hot call chain

### Generic form
Before:
```text
fn generate(value, handler):         // called through handler pointers
    ...
    handler.on_digit(d)
fn pack(a, rest...):                 // recursion blocks inlining
    return tag_of(a) | (pack(rest...) << 4)
```
After:
```text
always_inline fn generate(value, handler):
    ...
    handler.on_digit(d)              // body merged into the caller
always_inline fn pack(args...):
    result = 0; shift = 0
    for a in args:                   // expanded at compile time
        result |= tag_of(a) << shift; shift += 4
    return result
```

## jemalloc-065 — Merge adjacent tests into one comparison

### Generic form
Before:
```text
if ref == 0 and mvx == 0 and mvy == 0: ...
if x < -t or x > t: q = x * scale ...   # two branches per coefficient
y = x < 0 ? 0 : (x > 255 ? 255 : x)
```
After:
```text
if (ref | mvx | mvy) == 0: ...
if as_unsigned(x + t) > 2 * t: q = x * scale ...
if (x & ~255) != 0:                    # rarely true
    x = (x < 0) ? 0 : 255
y = x
```

## jemalloc-071 — Do not load what the fast path does not need

### Generic form
Before:
```text
function visit(items, details):
    s = 0
    for x in items:
        d = details[x.at]                    // far away: a cache miss, often for nothing
        if x.kind == 0: s += d.size
        else: s += 1
    return s
```
After:
```text
function visit(items, details):
    s = 0
    for x in items:
        if x.kind == 0: s += details[x.at].size       // loaded only where it is used
        else: s += 1
    return s
// 4.1-6.6x when 2% of the items need the far field
// 1.05x when all of them do
```

## jemalloc-072 — Keep register pressure low on the hot path and invariants in registers in loops

### Generic form
Before:
```text
function release_all(bin, items, bitmap):    // bitmap may alias bin as far as the compiler knows
    for x in items:
        i = floor((x - bin.base) / bin.size)     // reloaded after every store
        bitmap[i] = 1
        bin.free_count += 1                      // load, add, store per item
        bin.release_count += 1
```
After:
```text
function release_all(bin, items, bitmap):
    base = bin.base; size = bin.size         // held in registers
    n = 0
    for x in items:
        bitmap[floor((x - base) / size)] = 1
        n += 1
    bin.free_count += n                      // written once
    bin.release_count += n
// 1.6-1.75x for 4 items, 4.3-8x for 64, 4.7-9.7x for 1,000
// under a lock only: other threads must not need the counters before the end of the loop
```

## jemalloc-073 — Report hit or miss through a flag, not a sentinel value

### Generic form
Before:
```text
function pop(cache):                         // slots hold null when empty
    item = cache.slots[cache.count]          // often a cache miss
    if item == null: return refill(cache)    // the branch waits for that load
    cache.count -= 1
    return item
```
After:
```text
function pop(cache):
    if cache.count == 0: return refill(cache)    // known from a register: resolved at once
    item = cache.slots[cache.count]
    cache.count -= 1
    return item
// slots cold: 1.16-1.35x with 50% unpredictable misses, 1.06-1.18x when it always hits
// needs a hit flag that is available before the load (a counter, a tag compare)
```

## jemalloc-074 — Keep all hot per-thread state one offset from a single thread pointer

### Generic form
Before:
```text
// four separate thread-local variables: tls_count, tls_bytes, tls_cache, tls_seed
function on_alloc(n):
    tls_set(tls_count, tls_get(tls_count) + 1)       // each access finds its address again
    tls_set(tls_bytes, tls_get(tls_bytes) + n)
    tls_set(tls_seed, step(tls_get(tls_seed)))
    return pop_cache(tls_get(tls_cache), n)
```
After:
```text
// one thread-local struct {count, bytes, seed, cache}; the cache is embedded, not a pointer
function on_alloc(n):
    t = tls_get(tls_state)                   // one address, then fixed offsets
    t.count += 1
    t.bytes += n
    t.seed = step(t.seed)
    return pop_cache(t.cache, n)
// 3.6-4x for four fields on Windows (8.7 ns -> 2.4 ns)
// compilers that keep the thread pointer in a register gain less
```

## jemalloc-078 — Use hardware bit instructions and keep bit-loop dependency chains short

### Generic form
Before:
```text
function f(x):                       // positions of set bits; x is unsigned 64-bit
    out = []
    for i in 0..64:
        if ((x >> i) & 1) != 0: out.append(i)
    return out
```
After:
```text
function f(x):
    out = []
    while x != 0:
        out.append(count_trailing_zeros(x))    // x is not 0 here
        x = x & (x - 1)              // clears the lowest set bit without waiting for the count
    return out
// 1.4-3x with half the bits set, 9-50x when sparse
// x = x xor (1 << i) makes each step wait for the count: usually 1.2-1.8x slower than x & (x - 1)
```

## jemalloc-081 — Make multi-key comparators branchless

### Generic form
Before:
```text
function less(a, b):                 // a pair of unsigned 32-bit keys
    if a[0] < b[0]: return true
    if a[0] > b[0]: return false
    return a[1] < b[1]
```
After:
```text
function less(a, b):
    pa = (a[0] << 32) | a[1]         // unsigned 64-bit, first key in the high half
    pb = (b[0] << 32) | b[1]
    return pa < pb                   // one compare, no branch
// 1.35x in a branch-free merge, 0.9-1.3x in a branchy one
// for signed keys, flip the sign bit before packing
```

## jemalloc-087 — Use fixed-point arithmetic where floating point is unsafe or unwanted

### Generic form
Before:
```text
function part(values, out, f):               // f: fraction as a floating-point number
    for i in 0..len(values):
        out[i] = floor(to_float(values[i]) * f)
```
After:
```text
// q = floor(f * 65536): 16.16 fixed point, computed once; values below 2^32
function part(values, out, q):
    for i in 0..len(values):
        out[i] = floor(values[i] * q / 65536)    // 64-bit product, then a shift by 16
// 1.2-1.6x, and no floating-point state is touched
// differs when f is no multiple of 1/65536: the result can be lower by up to values[i] / 65536 + 1
```

## jemalloc-089 — Pick a shard once per thread, by load, and cache the choice

### Generic form
Before:
```text
fill(out, n):
    lock(global);  global.engine.fill(out, n);  unlock(global)
```
After:
```text
fill(out, n):
    if my_shard == NONE: my_shard = atomic_add(next_id, 1) mod SHARDS
    s = pool[my_shard]               # aligned to a cache line
    lock(s);  s.engine.fill(out, n);  unlock(s)
```

## jemalloc-090 — Split coarse locks by data domain and lock only where shared state is touched

### Generic form
Before:
```text
function handle(c, op):
    lock(c.all)                          // one lock, taken before the kind of the call is known
    if op.kind == "stat":
        c.stats[op.key] += 1
    else if op.kind == "free":
        append(c.free, op.key)
    else:
        set(c.map, op.key, op.value)
    unlock(c.all)
```
After:
```text
function handle(c, op):                  // each lock in a cache line of its own, next to its data
    if op.kind == "stat":
        lock(c.stats_lock)
        c.stats[op.key] += 1
        unlock(c.stats_lock)
    else if op.kind == "free":
        lock(c.free_lock)
        append(c.free, op.key)
        unlock(c.free_lock)
    else:
        lock(c.map_lock)
        set(c.map, op.key, op.value)
        unlock(c.map_lock)
// whoever needs two takes them in this order: stats, free, map
// timed: 1.25 to 2.5x faster with 3 or 8 threads that write, equal with 1 thread, 0.8 to 1.1x when 9 of 10
// only read one of them (let readers share there: 1.15 to 2.5x); side by side in one line 0.86 to 1.7x
```

## jemalloc-092 — Mark items as in-flight, drop the lock, process, then reinsert

### Generic form
Before:
```text
function flush_all(cache):
    lock(cache.mutex)
    for b in cache.blocks:
        if b.dirty:
            write_out(b)                     // slow, and everybody waits for the lock
            b.dirty = false
    unlock(cache.mutex)
```
After:
```text
function flush_all(cache):
    lock(cache.mutex)
    for b in copy(cache.blocks):             // a block removed meanwhile: not dirty, still readable
        if b.dirty and not b.busy:
            b.busy = true                    // nobody may free, move or change it now
            b.dirty = false
            unlock(cache.mutex)
            write_out(b)
            lock(cache.mutex)
            b.busy = false                   // on every path, also after an error
            broadcast(cache.idle)            // for those who wait until b is free
    unlock(cache.mutex)
// the lock is free during each write; the total work grows by two lock operations per dirty block
// whoever wants to free or move a busy block has to wait on cache.idle
```

## jemalloc-096 — Put a small sharded cache in front of a contended central structure

### Generic form
Before:
```text
function take():
    lock(mutex)
    x = pool.pop()                           // null when empty
    unlock(mutex)
    return x
function give(x):
    lock(mutex)
    pool.push(x)
    unlock(mutex)
```
After:
```text
// mine: a small stack per thread
function take():
    if len(mine) == 0:
        lock(mutex)
        for i in 0..min(16, len(pool)): mine.append(pool.pop())
        unlock(mutex)
    if len(mine) == 0: return null
    return mine.pop()
function give(x):
    if len(mine) == 32:
        lock(mutex)
        for i in 0..16: pool.push(mine.pop())            // half goes back: no ping-pong at the limit
        unlock(mutex)
    mine.append(x)
// 40x with 4 threads, 17-18x with 12, 4-5x with one
// up to 32 items per thread are out of reach for the others: take() can fail while items are free
// give everything back when a thread ends or goes idle
```

## jemalloc-100 — Protect many small objects without a lock per object: lock bits, hashed lock pools, state in the index

### Generic form
Before:
```text
lock(global)
objects[i].count += 1
unlock(global)
```
After:
```text
// 256 locks, each on its own cache line, for any number of objects
lock(pool[hash(address of objects[i]) & 255])
objects[i].count += 1
unlock(pool[hash(address of objects[i]) & 255])
// 100,000 objects: 1.0x on 1 thread, 34x on 4, 32x on 12
// two objects can share a lock: never hold one while taking another without ordering by pool index
```

## jemalloc-102 — Never let observers block behind workers

### Generic form
Before:
```text
function read_stats(pool):
    lock(pool.mutex)                         // a long merge holds it: the monitor hangs
    s = copy(pool.stats)
    unlock(pool.mutex)
    return s
```
After:
```text
last = {used: 0, fresh: false}               // of the single monitor thread
function read_stats(pool):
    if try_lock(pool.mutex):
        last = copy(pool.stats)
        unlock(pool.mutex)
        last.fresh = true
    else:
        last.fresh = false                   // old numbers, marked as old
    return last
// the monitor never waits; no gain in speed otherwise
// show the mark: old numbers without it mislead
```

## jemalloc-103 — Move maintenance to background threads that sleep until work is due

### Generic form
Before:
```text
function maintenance(a):
    while not a.stop:
        sleep(100)                       // ten times a second, for ever
        purge_old(a)
```
After:
```text
function maintenance(a):                 // a.dirty: pages that are not returned yet
    lock(a.mutex)
    while not a.stop:
        if a.dirty == 0:
            a.asleep = true
            wait(a.wake, a.mutex)        // no timer at all
            a.asleep = false
        else:
            t = max(MIN_SLEEP, time_until_due(a, ENOUGH))    // when enough pages will be old
            wait_for_time(a.wake, a.mutex, t)
            purge_old(a)
    unlock(a.mutex)
function pages_freed(a, n):              // a.mutex is held
    a.dirty += n
    if a.asleep:
        signal(a.wake)                   // sets stop: also under the lock and with a signal
// simulated, 1,500 random schedules: everything is purged, no wake-up lost; an idle program wakes
// 0 instead of 10 times a second
```

## jemalloc-105 — Pay cache-miss latency before entering the critical section

### Generic form
Before:
```text
function update(table, i, v):
    lock(table.mutex)
    table.rows[i] += v                       // a cache miss while the others wait
    unlock(table.mutex)
```
After:
```text
function update(table, i, v):
    prefetch_for_write(table.rows, i)        // the address must be known without the lock
    lock(table.mutex)
    table.rows[i] += v
    unlock(table.mutex)
// rows in 256 MB: 1.2x with one thread, 1.8-2x with 2 to 4 and some work before the lock
// no gain (0.95-1.02x) with 8 threads that fight for the lock, or when the rows are in the cache
```

## jemalloc-109 — Change global behaviour by flipping other threads' existing fast-path state

### Generic form
Before:
```text
function allocate(thread, size):             // the hot path
    if load(config.hook) != none:            // one more shared load and test in every call
        load(config.hook)(size)
    if len(thread.free) > 0:
        return pop(thread.free)
    return slow_allocate(thread, size)
```
After:
```text
function set_hook(threads, hook):
    store_release(config.hook, hook)
    for t in threads:
        store_release(t.reserve, HUGE)       // starts at 0; now every call goes the slow way
function allocate(thread, size):
    if len(thread.free) > load(thread.reserve):
        return pop(thread.free)              // the same single test as without hooks
    return allocate_checked(thread, size)
function allocate_checked(thread, size):
    h = load_acquire(config.hook)
    if h != none:
        h(size)                              // reserve stays HUGE as long as there is a hook
    else:
        store_ordered(thread.reserve, 0)     // the hook has gone: back to the fast way
        if load_ordered(config.hook) != none:            // set just now: do not undo it
            store_release(thread.reserve, HUGE)
    if len(thread.free) > 0:
        return pop(thread.free)
    return slow_allocate(thread, size)
// no gain measured for one predictable test (0.6-1.0x): use it when the check is dearer or repeated
// differs: a call that runs during set_hook may still miss the hook
```

## jemalloc-110 — Replace a mutex around a shared boundary with optimistic CAS and rollback

### Generic form
Before:
```text
function reserve(space, n):
    lock(space.mutex)
    start = none
    if n <= space.limit - space.used:
        if commit_memory(space.used, n):
            start = space.used
            space.used += n
    unlock(space.mutex)
    return start
```
After:
```text
function reserve(space, n):                  // space.used is atomic
    loop:
        old = load_relaxed(space.used)
        if n > space.limit - old:
            return none
        if compare_exchange(space.used, old, old + n):
            break                            // old .. old + n belongs to this thread
    if commit_memory(old, n):
        return old
    compare_exchange(space.used, old + n, old)       // give it back if it is still the last piece
    return none                              // otherwise the range stays unused
// 1.3-1.9x with 8 threads (270-300 ns -> 155 ns) and 1.6-1.7x with one, without the commit
// still one contended word: give each thread a chunk to divide if that is not enough
```

## jemalloc-112 — Hand off work through a lock-free MPSC queue with one CAS per batch

### Generic form
Before:
```text
push: lock(m); list.append(node); unlock(m)
pop:  lock(m); node = list.pop(); unlock(m)
```
After:
```text
push(node):                          // any thread
    node.next = load(top)
    while not cas_release(top, node.next, node):
        node.next = load(top)
drain():                             // the single consumer
    n = exchange_acquire(top, null)
    reverse the chain n              // restores arrival order
    process every node
```

## jemalloc-115 — Use the lightest native lock primitive on each OS

### Generic form
Before:
```text
function make_lock():
    return kernel_mutex()                // an object of the system: a system call for each use
```
After:
```text
function make_lock():                    // chosen when the program is built, checked once at the start
    if can_wait_on_a_word():
        return word_lock()               // 4 bytes, a call into the system only when it is taken
    if has_slim_lock():
        return slim_lock()
    return kernel_mutex()
// timed on Windows with 1 thread, each lock around an update of ~1 ns: slim lock 1.1 to 1.7x the time of a word
// lock, critical section 1.5 to 2.1x, kernel object about 100x
// slim locks may not be taken twice by one thread and promise no order
```

## jemalloc-120 — Size the reusable-memory reserve by demand and let it decay over time

### Generic form
Before:
```text
on_range_free(r):
  mark_free(r)
  os_release(r)                   # system call each time
```
After:
```text
on_range_free(r):
  mark_free(r)
  set_bits(pending, r)
  if deadline == 0: deadline = now() + DELAY

heartbeat():
  if deadline == 0 or now() < deadline: return
  if not try_enter(purge_guard): return     # one thread is enough
  deadline = 0
  for run in take_runs(pending):            # adjacent ranges merged
    if try_claim(run): os_release(run); unclaim(run)
  leave(purge_guard)
# memory goes back later than before, by design
```

## jemalloc-121 — Reuse resident (dirty) memory before clean or fresh memory, with a hysteresis buffer

### Generic form
Before:
```text
function release_block(p, b):
    drop_pages(b)                        // a system call now, and page faults at the next use
    append(p.free, b)
function take_block(p):
    if len(p.free) > 0:
        return pop(p.free)
    return map_block()
```
After:
```text
function release_block(p, b):            // p.warm: pages still there; p.cold: given back
    append(p.warm, b)
    if len(p.warm) > KEEP:
        old = pop_front(p.warm)          // the one that was unused for longest
        drop_pages(old)
        append(p.cold, old)
function take_block(p):
    if len(p.warm) > 0:
        return pop(p.warm)               // not zeroed: it still holds the old bytes
    if len(p.cold) > 0:
        return pop(p.cold)
    return map_block()
// simulated: 8.5x fewer purges, 4.6x fewer blocks with page faults (225 ns per page)
// up to KEEP blocks stay in memory for nothing
```

## jemalloc-122 — Return memory in stages: cheapest reversible hint first, hard release later

### Generic form
Before:
```text
function each_second(a, now):
    for r in copy_of(a.dirty):           // unused pages that still have their memory
        if now - r.since >= DELAY:
            remove(a.dirty, r)
            release_now(r)               // the next use of it faults for every page
```
After:
```text
function each_second(a, now):
    for r in copy_of(a.dirty):
        if now - r.since >= DELAY:
            remove(a.dirty, r)
            mark_as_reclaimable(r)       // cheap; only taken away when memory gets short
            r.since = now
            append(a.lazy, r)
    for r in copy_of(a.lazy):
        if now - r.since >= DELAY2:
            remove(a.lazy, r)
            release_now(r)
// allocation takes from dirty first, then from lazy
// simulated, areas come back after 1 to 30 s, delays of 10 s each: 2.0x fewer areas that fault again
// memory marked like this still counts for the process until it is really taken
```

## jemalloc-123 — Make each release syscall cover as much memory as possible

### Generic form
Before:
```text
for each pos in progress:                 # advances 1 MB at a time
  release(done, pos)
  done = pos
```
After:
```text
for each pos in progress:
  edge = pos - pos mod STEP               # STEP = 4 MB
  if edge > done:
    release(done, edge)
    done = edge
# by design, up to STEP bytes stay mapped a little longer
```

## jemalloc-124 — Keep address space mapped and recycle it instead of unmapping

### Generic form
Before:
```text
function get_region(m, n):
    return map_new(m, n)                 // new pages, filled with zeros one by one at the first use
function give_back(m, r):
    unmap(m, r)
```
After:
```text
function get_region(m, n):               // n: a multiple of the page size
    for k in 0..length(m.kept):
        r = m.kept[k]
        if length(r.data) == n:
            m.kept[k] = m.kept[length(m.kept) - 1]
            remove_last(m.kept)
            clear_contents(r)            // the contents may be old or zero: clear what must be zero
            return r
    return map_new(m, n)
function give_back(m, r):
    contents_not_needed(m, r)            // the system may take the pages, the addresses stay ours
    append(m.kept, r)
// timed on Windows against new pages, cleared before use: 1.1 to 2.5x faster with 256 KB; when 1/8 is used 1.7x
// with 4 MB and 1.14 to 1.18x with 64 MB, when all is used 0.74 to 0.87x and 0.52 to 0.64x
// one buffer that is simply kept was 1.5 to 28x faster than either: give pages up only when idle
```

## jemalloc-125 — Track which memory is already zero and never zero or check it twice

### Generic form
Before:
```text
alloc_zeroed(size):
  p = alloc(size)
  fill(p, 0, size)
  return p
```
After:
```text
alloc_zeroed(size):
  (p, region) = alloc_with_region(size)
  if region.is_zero:             # never used since it came from the OS
    p.link = 0                   # only the list link was written
  else:
    fill(p, 0, size)
  return p

on_free(p): region_of(p).is_zero = false
```

## jemalloc-126 — Pick the zeroing mechanism by size: memset small, let the kernel zero large

### Generic form
Before:
```text
function zeroed(pool, n):
    p = take(pool, n)                    // memory that was used before
    fill_zero(p, n)                      // touches every page, also those never used
    return p
```
After:
```text
function zeroed(pool, n):
    if n < BIG:                          // measure it; here about 1 MB
        p = take(pool, n)
        fill_zero(p, n)
        return p
    return map_fresh(n)                  // the kernel zeroes each page at its first use
// 16 MB: 190 us -> 4 us if hardly touched; but if every page is used, fresh pages cost 5x MORE
// up to 256 KB clearing is faster than the system call alone
```

## jemalloc-127 — Purge oldest and emptiest first, from a cheap list, and finish the block that crosses the line

### Generic form
Before:
```text
function purge(a, target):               // give memory back until at most target pages are unused
    sort_by(a.free, "size")              // all of them, at every call
    while a.pages > target:
        r = pop(a.free)
        k = min(r.size, a.pages - target)
        release(r, k)                    // may cut a block in two
        a.pages -= k
        if k < r.size:
            append(a.free, {size: r.size - k, since: r.since})
```
After:
```text
function purge(a, target):               // a.free: in the order in which they became free
    while a.pages > target:
        r = pop_first(a.free)            // unused for longest, so least likely to be wanted soon
        release(r, r.size)               // all of it, even if that is more than asked for
        a.pages -= r.size
// counted, 500 free blocks: no sorting; blocks released within 100 steps of becoming free: 3,353, now 0
// (the newest free block is the first to be used again)
```

## jemalloc-130 — Do not let partial release break huge pages

### Generic form
Before:
```text
area = map(NULL, size)                 # any 4 KiB aligned address
...
os_release(range)                      # 64 KiB pieces split huge pages
```
After:
```text
area = map(hint aligned to 4 MiB, size)    # eligible for huge pages
...
unit = huge_pages_enabled ? 2 MiB : 64 KiB
for whole units inside range that are completely free:
  os_release(unit)
# smaller free pieces stay committed and are reused, by design
```

## jemalloc-133 — Grow backing reservations geometrically, but cap the step

### Generic form
Before:
```text
grow(request):
  size = max(request, CHUNK)
  add_chunk(provider_reserve(size))
```
After:
```text
grow(request):
  doublings = min(chunk_count / 8, 16)
  size = CHUNK * 2^doublings
  size = min(size, CHUNK_MAX)
  size = max(size, request)
  chunk = provider_reserve(size)
  if chunk == NONE and size > request:
    chunk = provider_reserve(request)     # do not fail because of the growth
  add_chunk(chunk)
```

## jemalloc-134 — Grow large blocks in place by claiming the adjacent address range

### Generic form
Before:
```text
function resize(block, new_size):
    fresh = allocate(new_size)
    copy(fresh, block, block.size)
    release(block)
    return fresh
```
After:
```text
# free_list is sorted by address
function resize(block, new_size):
    next = first free chunk above block in free_list
    if next exists and block.address + block.size == next.address
            and block.size + next.size >= new_size:
        remove_or_shrink(next, taken = new_size - block.size)
        block.size = new_size
        return block                          # nothing copied
    fresh = allocate(new_size)
    copy(fresh, block, block.size)
    release(block)
    return fresh
```

## jemalloc-135 — Trigger maintenance when an owner goes away, but only if nobody else will

### Generic form
Before:
```text
function on_thread_exit(t):
    give_back_cache(t)                   // free pages of the arena wait for the next call by a thread that uses it
```
After:
```text
function on_thread_exit(t):
    a = t.arena
    give_back_cache(t)
    a.threads -= 1
    if a.has_background_cleaner:
        return                           // does it anyway
    if a.threads == 0:
        a.release_all_free_pages()       // nobody will come by again
    else:
        a.release_old_pages()            // what its next call would have done
// simulated for a pool of 8 threads that ends: 0 instead of 80 MB of unused memory kept
```

## jemalloc-136 — Back large sparse structures with demand-zero virtual memory

### Generic form
Before:
```text
table = alloc(COUNT * ENTRY)
fill(table, 0)                           # touches every page
for (i, v) in few_entries:
    table[i] = v
```
After:
```text
table = map_anonymous(COUNT * ENTRY)     # reads as zero, no memory yet
for (i, v) in few_entries:
    table[i] = v                         # only these pages become resident
```

## jemalloc-137 — Randomize periodic deadlines so instances do not act in lockstep

### Generic form
Before:
```text
function next_deadline(now):
    return (floor(now / PERIOD) + 1) * PERIOD    // all of them wake at the same moment
```
After:
```text
function next_deadline(now):             // once in each period, at a random moment
    slot = floor(now / PERIOD) + 1
    return (slot * PERIOD) + random_below(PERIOD)
// simulated, 50 users of one period: at most 4 at the same moment instead of 50
// the gap between two runs varies from 0 to 2 periods
```

## jemalloc-138 — Amortize mprotect-style protections by caching protected regions

### Generic form
Before:
```text
function new_stack(size):
    m = map_memory(size + PAGE)
    protect(m, 0, PAGE)                  // the guard page
    return m
function free_stack(m):
    unmap(m)
```
After:
```text
function new_stack(c, size):             // c.free starts empty, all of one size
    if len(c.free) > 0:
        return pop(c.free)               // its guard page is still in place
    m = map_memory(size + PAGE)
    protect(m, 0, PAGE)
    return m
function free_stack(c, m):
    if len(c.free) < c.limit:
        append(c.free, m)
    else:
        unmap(m)
// counted: 8.6x fewer system calls
// the next user sees the old content: clear it if it may be secret
```

## jemalloc-139 — Reuse the oldest, lowest-address block that fits

### Generic form
Before:
```text
function choose(free, n):                // free: the free blocks {at, size}, the last one freed last
    for i in 0..len(free) backwards:
        if free[i].size >= n:
            return free[i]               // whatever fits: long-lived data ends up everywhere
    return none
```
After:
```text
function choose(free, n):                // a tree that is ordered by address does it without the loop
    best = none
    for b in free:
        if b.size >= n and (best == none or b.at < best.at):
            best = b                     // the lowest address: the upper end empties and can go back
    return best
// simulated, blocks of mixed lifetimes, three mixes of sizes: 8, 13, 14% fewer pages in use; the
// tightest fit (best fit) needs another 2 to 3% less, but its heap ends as high
```

## jemalloc-141 — Choose the fit policy per pool by how soon its memory will be reused

### Generic form
Before:
```text
function allocate(pool, n):              // one rule for every pool: lowest address that fits
    best = none
    for r in pool.free:
        if r.size >= n and (best == none or r.at < best.at):
            best = r
    if best != none:
        take_out(pool.free, best)
    return best
```
After:
```text
function allocate(pool, n):
    if pool.reused_soon:                 // last freed first: warm in the cache, found at once
        for k in length(pool.free) - 1..=0 step -1:
            r = pool.free[k]
            if r.size >= n:
                take_out(pool.free, r)
                return r
        return none
    best = none                          // long-lived memory: keeps the high end free
    for r in pool.free:
        if r.size >= n and (best == none or r.at < best.at):
            best = r
    if best != none:
        take_out(pool.free, best)
    return best
// timed: any fit 1.7 to 2.8x faster with 100 living blocks, 9.6 to 15.5x with 1,000 to 3,000; it needed 1.4 to
// 2.4x the bytes asked for, the lowest address 1.2 to 1.5x
```

## jemalloc-142 — Refuse to split a much larger free block for a small request

### Generic form
Before:
```text
function allocate(heap, n):                  // heap.free_blocks: {at, size}
    best = -1
    for i in 0..len(heap.free_blocks):
        if heap.free_blocks[i].size >= n:
            if best < 0 or heap.free_blocks[i].size < heap.free_blocks[best].size:
                best = i
    if best < 0:
        return grow(heap, n)
    return cut(heap, best, n)                // 16 bytes may be cut out of the last 1 MB block
```
After:
```text
function allocate(heap, n):
    best = -1
    for i in 0..len(heap.free_blocks):
        if heap.free_blocks[i].size >= n:
            if best < 0 or heap.free_blocks[i].size < heap.free_blocks[best].size:
                best = i
    if best >= 0 and heap.free_blocks[best].size <= n * 64:
        return cut(heap, best, n)
    return grow(heap, n)                     // the big one stays whole for a big request
// simulated, one 1 MB block and three small ones per round, 200 rounds: 1 MB of heap instead of 2
// too low a factor grows the heap although memory is free
```

## jemalloc-144 — Coalesce on the right schedule: late for cached memory, early for large blocks

### Generic form
Before:
```text
function free_block(h, b):
    b = merge_neighbours(h, b)           // touches the headers of both neighbours
    insert_free(h, b)
```
After:
```text
function free_block(h, b):
    if b.size >= LARGE:                  // rare, and worth much as a whole
        insert_free(h, merge_neighbours(h, b))
        return
    append(h.cached[b.size], b)          // likely wanted again with the same size
    h.cached_bytes += b.size
    if h.cached_bytes > LIMIT:
        flush_cached(h)
function flush_cached(h):                // also when a request finds no block
    for size, list in h.cached:
        while len(list) > 0:
            insert_free(h, merge_neighbours(h, pop(list)))
    h.cached_bytes = 0
// counted, 90% of the requests ask for a size that was freed shortly before: 8x fewer merges
```

## jemalloc-145 — Isolate rare huge allocations in their own pool

### Generic form
Before:
```text
function allocate(h, n):
    return allocate_from(h.pool, n)      // holes of huge blocks fill up with small ones
```
After:
```text
function allocate(h, n):                 // the block remembers its pool, for the way back
    if n >= HUGE:
        return allocate_from(h.huge_pool, n)
    return allocate_from(h.pool, n)
// simulated, 2% of the blocks huge: 4% less address space
```

## jemalloc-146 — Concentrate allocations in already-busy containers so the rest can empty

### Generic form
Before:
```text
function allocate(heap):                     // slabs of 64 equal slots
    s = heap.last_used                       // any slab with room
    if s == none or s.used == 64:
        s = any_with_room(heap)              // a new slab if there is none
    heap.last_used = s
    return take_slot(s)
```
After:
```text
function allocate(heap):                     // heap.slabs in the order of their age
    for s in heap.slabs:                     // real code: a heap of the slabs with room
        if s.used < 64:
            return take_slot(s)              // always the oldest: the young ones run empty
    return take_slot(add_slab(heap))
function release(heap, s, slot):
    give_slot(s, slot)
    if s.used == 0:
        drop_slab(heap, s)                   // a whole slab goes back to the system
// simulated, a quarter of the slots in use: 25 slabs instead of 39, which is the minimum
// the search for the oldest slab costs more than taking the last one
```

## jemalloc-147 — Map a rounded-up block and keep the remainder for neighbouring requests

### Generic form
Before:
```text
function allocate_pages(h, n):
    return map_pages(n)                  // a call to the system for each odd size
```
After:
```text
function allocate_pages(h, n):           // h.rest: {at, size}, size 0 at first
    if h.rest.size < n:
        if n >= CHUNK:
            return map_pages(n)          // the rest stays for others
        if h.rest.size > 0:
            append(h.free, {at: h.rest.at, size: h.rest.size})
        h.rest = {at: map_pages(CHUNK), size: CHUNK}
    at = h.rest.at
    h.rest = {at: at + n, size: h.rest.size - n}
    return at
// counted, requests of 1 to 16 pages, CHUNK 64: 6.6x fewer calls, 7% of the memory in tails
// h.free holds tails for smaller requests; memory goes back only when a whole chunk is empty
```

## jemalloc-148 — Search for an exact aligned fit before over-allocating for alignment

### Generic form
Before:
```text
function find_aligned(free, n, align):
    for b in free:
        if b.size >= n + align - 1:      // enough at any address
            return round_up(b.at, align)
    return none
```
After:
```text
function find_aligned(free, n, align):
    for b in free:
        at = round_up(b.at, align)
        if at + n <= b.at + b.size:      // this block may lie well already
            return at
    return none
// counted, few small free blocks, sizes aligned to themselves: 58% instead of 46% of the requests
// served without new memory
// what is left before at and after at + n goes back to the free blocks, as before
```

## jemalloc-149 — Trim an over-sized block before committing it

### Generic form
Before:
```text
function take(h, b, n):
    commit(b.at, b.size)                 // pages that nobody asked for
    if b.size > n:
        insert_free(h, {at: b.at + n, size: b.size - n, committed: true})
    return b.at
```
After:
```text
function take(h, b, n):
    if b.size > n:
        insert_free(h, {at: b.at + n, size: b.size - n, committed: b.committed})
    if not b.committed:
        commit(b.at, n)
    return b.at
// counted, 20 requests from a block of 1,000 pages: 212 instead of 1,000 pages committed
```

## jemalloc-150 — Keep memory that cannot be returned in its own pool and reuse it first

### Generic form
Before:
```text
function choose(free, n):
    for b in free:
        if b.size >= n:
            return b                     // locked huge pages lie idle while normal ones are in use
    return none
```
After:
```text
function choose(free, n):                // b.pinned: the system cannot take it back; set when mapped
    other = none
    for b in free:
        if b.size >= n:
            if b.pinned:
                return b                 // it costs the same whether it is used or not
            if other == none:
                other = b
    return other
function release_idle(free):
    for b in free:
        if not b.pinned:
            give_back(b)
// simulated, a quarter of the blocks pinned, 60 to 90 of 200 in use: 83 instead of 121 blocks
// resident
```

## jemalloc-152 — Pay instrumentation costs only for sampled events

### Generic form
Before:
```text
for each event:
    start = read_clock()                 // paid by every event
    handle(event)
    elapsed = read_clock() - start
    if sampled(event): record(elapsed)
```
After:
```text
for each event:
    if sampled(event):
        start = read_clock()
        handle(event)
        record(read_clock() - start)
    else:
        handle(event)
```

## jemalloc-157 — Use the cheapest synchronization that keeps counters correct

### Generic form
Before:
```text
function count_alloc(s):                 // called with s.mutex held
    fetch_add(s.allocs, 1)               // a locked instruction, although no other writer can be here
function read_total(shards):
    n = 0
    for s in shards:
        lock(s.mutex)                    // the reader stops the work that it wants to observe
        n += load(s.allocs)
        unlock(s.mutex)
    return n
```
After:
```text
function count_alloc(s):                 // called with s.mutex held, like every other write to it
    v = load(s.allocs)
    store(s.allocs, v + 1)               // plain moves for the processor, but never half a value
function count_free(s):                  // called without the lock: here it has to be one step
    fetch_add(s.frees, 1)
function read_total(shards):
    n = 0
    for s in shards:
        n += load(s.allocs)              // no lock: a value that was right a moment ago
    return n
// simulated with random schedules: no count lost; count_free with a load and a store instead: 43% lost
// so a writer that is added later must hold the lock as well, or use fetch_add
```

## jemalloc-158 — Place counters where the work already touches memory, and keep report-only data out of hot structs

### Generic form
Before:
```text
function on_alloc(pool, size):
    lock(pool)
    s = pool.stats                       // a block of its own, seldom in the cache
    s.count += 1
    s.bytes += size
    unlock(pool)
```
After:
```text
function on_alloc(pool, size):           // pool: lock, count and bytes in one cache line
    lock(pool)                           // brings the line in anyway
    pool.count += 1
    pool.bytes += size
    unlock(pool)
// timed with 20,000 pools: 1.5 to 1.6x faster
// names and limits that only the report needs go the other way, out of this line
```

## jemalloc-160 — Resolve a hierarchical name prefix once, then query many leaves

### Generic form
Before:
```text
function read_all(tree, arena, leaves):
    out = []
    for leaf in leaves:
        append(out, find(tree, ["stats", "arenas", arena, leaf]))    // four steps by name
    return out
```
After:
```text
function read_all(tree, arena, leaves):
    out = []
    node = find(tree, ["stats", "arenas", arena])    // once for the common part
    if node == none:
        for leaf in leaves:
            append(out, none)
        return out
    for leaf in leaves:
        append(out, find(node, [leaf]))
    return out
// timed as counters below a known prefix: 5.4 to 7.9x faster than the whole name with 1 thread,
// 17 to 56x with 8; counters that the owner keeps itself are 5.4 to 9.5x faster still with 1 thread
// look the prefix up again when the tree is rebuilt
```

## jemalloc-161 — Give frequent pollers a cheap direct path to live counters

### Generic form
Before:
```text
function poll(stats, name):              // called for every request by a cache that watches its size
    lock(stats)
    v = get(stats.all, name).value
    unlock(stats)
    return v
```
After:
```text
function open_counter(stats, name):      // once
    lock(stats)
    c = get(stats.all, name)             // stays at its place as long as its owner lives
    unlock(stats)
    return c
function poll(c):
    return c.value                       // one load
// timed: 41 to 56x faster than by name under a lock that nobody else wants
// the value may lag behind a little; the address is a part of the interface from now on
```
