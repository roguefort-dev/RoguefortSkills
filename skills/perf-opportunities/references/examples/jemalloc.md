# Before/after examples for jemalloc cards (17 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## jemalloc-NNN /{p=1;print;next} /^## /{p=0} p' jemalloc.md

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
