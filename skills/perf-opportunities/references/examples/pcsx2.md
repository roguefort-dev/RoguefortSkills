# Before/after examples for pcsx2 cards (40 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## pcsx2-NNN /{p=1;print;next} /^## /{p=0} p' pcsx2.md

## pcsx2-002 — Gate values with an AND mask instead of multiplying by 0 or 1

### Generic form
Before:
```text
// gate[v] is 0 or 1
for each output sample:
    dry = 0;  wet = 0
    for v in voices:
        dry += s[v] * dry_gate[v]
        wet += s[v] * wet_gate[v]
```
After:
```text
// when a switch changes: mask[v] = on ? all ones (-1) : 0
for each output sample:
    dry = 0;  wet = 0
    for v in voices:
        dry += s[v] and dry_mask[v]
        wet += s[v] and wet_mask[v]
// gains where the vector set has no 32-bit multiply (plain x86-64); equal to the multiply with AVX2 or newer
```

## pcsx2-014 — Store entries by value in a sorted array and binary-search it

### Generic form
Before:
```text
sorted = array of pointers to records
binary search:
    if sorted[mid]->key < key: ...     // pointer chase per comparison
```
After:
```text
sorted = array of records, stored by value in key order
binary search:
    if sorted[mid].key < key: ...      // no pointer chase
```

## pcsx2-016 — Search caches in recency order and age entries in generations

### Generic form
Before:
```text
function find(cache, key):           // fixed order
    for i in 0..len(cache):
        if cache[i].key == key: return cache[i]
    return none
```
After:
```text
function find(cache, key):           // cache is an array of pointers
    for i in 0..len(cache):
        if cache[i].key == key:
            e = cache[i]
            for j in 0..i: cache[i - j] = cache[i - j - 1]         // one block move
            cache[0] = e             // most recent first
            return e
    return none
// 4-4.8x when 90% of lookups go to 5 of 200 entries
// loses with uniform lookups: 0.63-0.73x, because every hit also moves entries
```

## pcsx2-017 — Validate a cached artifact against only the input bytes it used

### Generic form
Before:
```text
function get(e, input):                      // 4,096 bytes, of which the build reads 112
    if e.copy != input:
        e.result = build(input)
        e.copy = copy(input)
    return e.result
```
After:
```text
function get(e, input):                      // e.used = ranges that build read, e.bytes = their contents
    if e.used is none or not same_ranges(e, input):
        (e.result, e.used) = build_and_record(input)
        e.bytes = gather(input, e.used)
    return e.result
function same_ranges(e, input):
    p = 0
    for (start, count) in e.used:
        if e.bytes[p .. p + count] != input[start .. start + count]: return false
        p += count
    return true
// 53x when each change falls outside the used ranges, a tie when it falls inside
// a build that reads different ranges for other input is safe: the bytes that steer it are in the list too
```

## pcsx2-030 — Specialize the dominant format pair in a generic copy loop

### Generic form
Before:
```text
for i in 0..n:
    out[i] = read_element(view, i)     // resolves type, stride,
                                       // offset every time
```
After:
```text
base = data(view) + view.offset
if view.type == FLOAT32 and view.stride == 4:
    copy_bytes(out, base, n * 4)
else:
    for i in 0..n:
        out[i] = convert(base + i * view.stride, view.type)
// FLOAT32 here means the same byte order as the host
```

## pcsx2-031 — Precompute offset tables for swizzled or tiled addressing

### Generic form
Before:
```text
for y in rows:
    for x in columns:
        out[y][x] = mem[spread_bits(x0 + x) or (spread_bits(y0 + y) << 1)]
```
After:
```text
// once per layout
for x in 0..MAX: COL[x] = spread_bits(x)
for y in 0..MAX: ROW[y] = spread_bits(y) << 1
for y in rows:
    base = ROW[y0 + y]
    for x in columns: out[y][x] = mem[base + COL[x0 + x]]
// works when the address splits into a row part plus a column part
```

## pcsx2-042 — Append in bulk and use shifts for power-of-two radixes

### Generic form
Before:
```text
function pad_left(out, text, width):
    while width > len(text):
        append(out, ' ')             // a capacity check for each space
        width -= 1
    append_all(out, text)
```
After:
```text
function pad_left(out, text, width):
    if width > len(text): append_n(out, ' ', width - len(text))      // one check, one fill
    append_all(out, text)
// 6x for 54 spaces
// loses for 2 spaces: 0.6x, where the loop is cheaper than the call
```

## pcsx2-045 — Pack and unpack bitfields with lane-parallel shifts

### Generic form
Before:
```text
for each pixel c:
    out = (c>>3 & 0x1F) | (c>>6 & 0x3E0) | (c>>9 & 0x7C00) | (c>>16 & 0x8000)
```
After:
```text
for each block of 4 pixels in one vector:
    v = (v>>3 & 0x1F) | (v>>6 & 0x3E0) | (v>>9 & 0x7C00) | (v>>16 & 0x8000)   // all lanes at once
    v = sign_extend_low16(v)
narrow two vectors to 16-bit and store 8 pixels
// same shift/mask/or idea widens 5551 back to 8888
```

## pcsx2-052 — Power-of-two ring buffer with masked indices

### Generic form
Before:
```text
consume(n):
    process(buffer[0 .. n])
    move buffer[n ..] to the front
```
After:
```text
size is a power of two;  mask = size - 1
write(byte): buffer[write_pos & mask] = byte;  write_pos += 1
read():      byte = buffer[read_pos & mask];   read_pos += 1
used = write_pos - read_pos                   // nothing is ever moved
```

## pcsx2-054 — Stream large one-shot writes past the cache, then fence once

### Generic form
Before:
```text
for i in 0..n step W:
    store(dst + i, compute(i))         # fetches each line first
```
After:
```text
if n_bytes < STREAM_LIMIT:             # small: keep it cached
    for i in 0..n step W: store(dst + i, compute(i))
else:                                  # dst aligned to the vector
    for i in 0..n step W: stream_store(dst + i, compute(i))
    store_fence()                      # once, before hand-over
```

## pcsx2-057 — Search outward from the most likely position, and cache the answer

### Generic form
Before:
```text
function find_mark(data, from, end): // exactly one position matches
    for i in from..end:
        if is_mark(data, i): return i
    return -1
```
After:
```text
function find_mark(data, from, end, guess):    // guess is in from..end
    k = 0
    while guess - k >= from or guess + k < end:
        if guess - k >= from and is_mark(data, guess - k): return guess - k
        if guess + k < end and is_mark(data, guess + k): return guess + k
        k += 1
    return -1
// 169x when the mark is 777 positions from the guess in a range of 524,288
// loses badly (0.02x) when it lies near the start of the range and far from the guess
// with several matches it returns the nearest, not the first
```

## pcsx2-089 — Precompute derived values at decode time

### Generic form
Before:
```text
for each packet:
    count = ((header & 15) - 1 & 15) + 1                  // same header, many packets
    special = number of 4-bit fields in header equal to 14
    use(count, special)
```
After:
```text
// once, when the header arrives
tag.count   = ((header & 15) - 1 & 15) + 1
tag.special = number of 4-bit fields in header equal to 14
for each packet: use(tag.count, tag.special)
```

## pcsx2-094 — Per-site cache for indirect jump targets

### Generic form
Before:
```text
target = hash_map.find(jump_address)       // each time an indirect jump runs
```
After:
```text
// one entry stored with each indirect jump
if site.address != jump_address:
    site.address = jump_address
    site.target  = hash_map.find(jump_address)
target = site.target
// pays when a site mostly repeats its last target; reset it on invalidation
```

## pcsx2-098 — Sorted flat array with memmove and range erase

### Generic form
Before:
```text
function erase_range(list, a, b):    // sorted array; removes positions a..b
    for i in a..b: remove_at(list, a)          // shifts the whole tail each time
```
After:
```text
function erase_range(list, a, b):
    n = len(list)
    copy(list, a, list, b, n - b)    // one move; source and destination overlap
    truncate(list, n - (b - a))
// 7-10x for 10 of 100 items, about 540x for 2,000 of 20,000
```

## pcsx2-099 — Precompute ownership instead of dividing per query

### Generic form
Before:
```text
for each query s:
    mine = ((s >> SH) mod threads) == id
```
After:
```text
when threads or id change:
    for k in 0..K: owner[k] = ((k mod threads) == id)
for each query s:
    mine = owner[s >> SH]          // one byte load, no divide
```

## pcsx2-101 — One reciprocal instead of many divides

### Generic form
Before:
```text
for i in 0..n:
    x[i] = a[i] / d[i]
    y[i] = b[i] / d[i]
    z[i] = c[i] / d[i]
```
After:
```text
for i in 0..n:
    r = 1 / d[i]                 // one divide per item
    x[i] = a[i] * r
    y[i] = b[i] * r
    z[i] = c[i] * r
// floating point, d[i] != 0; may differ from the
// divides in the last bits; r overflows if d[i] is tiny
```

## pcsx2-110 — Direct-indexed arrays for small key spaces

### Generic form
Before:
```text
function get(cache, key, make):      // cache: hash map; key has only 5 bits
    v = cache.get(key)
    if v is none:
        v = make(key)
        cache[key] = v
    return v
```
After:
```text
function get(cache, key, make):      // cache = array(32, none): one slot per possible key
    v = cache[key]
    if v is none:
        v = make(key)
        cache[key] = v
    return v
// 16-57x per lookup over a library hash map (4096 slots, 32-bit values)
// memory grows with 2^bits, used or not
```

## pcsx2-125 — One large read instead of a read and seek per record

### Generic form
Before:
```text
p = 0
while read_at(p, header) returns a full header:
    use(header);  p += HEADER + header.length        // a call per record
```
After:
```text
base = 0;  off = 0
loop:
    n = read_at(base, chunk of 1 MB)
    while off + HEADER <= n:
        use(header at chunk[off])
        off += HEADER + its length                   // may pass the chunk end
    if n < 1 MB: stop
    base += off;  off = 0                            // next unread record
// pays for small records; for bodies of many KB read only the headers
```

## pcsx2-130 — Reserve address space up front, commit pages on first touch

### Generic form
Before:
```text
nodes = allocate(MAX)        // MAX > 0
for i in 0..MAX - 1: nodes[i].next = i + 1
nodes[MAX - 1].next = NONE
head = 0                     // touches every page
alloc(): if head == NONE: return NONE
  i = head; head = nodes[i].next; return i
free(i): nodes[i].next = head; head = i
```
After:
```text
nodes = reserve(MAX); head = NONE; highWater = 0
alloc():
  if head != NONE:
    i = head; head = nodes[i].next; return i
  if highWater == MAX: return NONE
  highWater += 1
  return highWater - 1
free(i): nodes[i].next = head; head = i
```

## pcsx2-145 — Reset and reuse codec state instead of rebuilding it

### Generic form
Before:
```text
for each file in files:
  p = createPipeline()          # threads, buffers, contexts
  run(p, file)
  destroy(p)
```
After:
```text
p = NONE
for each file in files:
  if p == NONE: p = createPipeline()    # first time only
  reset(p)
  run(p, file)
if p != NONE: destroy(p)
```

## pcsx2-147 — Build a reverse index instead of walking chains on each lookup

### Generic form
Before:
```text
function f(head, next, blocks):      // which (file, position) holds each block?
    return [owner(head, next, b) for b in blocks]
function owner(head, next, block):
    for file in 0..length(head):
        c = head[file];  pos = 0
        while c is not none:               // walks every chain until it is found
            if c == block: return (file, pos)
            c = next[c];  pos += 1
    return none
```
After:
```text
function f(head, next, blocks):
    owner = array(length(next), none)      // once, at load time
    for file in 0..length(head):
        c = head[file];  pos = 0
        while c is not none:
            owner[c] = (file, pos);  c = next[c];  pos += 1
    return [owner[b] for b in blocks]
// update owner[] when a chain changes
// 20000 blocks: 4x at 16 lookups including the build, 1000x at 4096
// for a single lookup the build cost more than the walk (0.4x)
```

## pcsx2-174 — End chains with a sentinel instead of storing their length

### Generic form
Before:
```text
function find(bucket, key):          // {entries, n}
    for i in 0..bucket.n:            // loads and checks a length
        if bucket.entries[i].key == key: return bucket.entries[i].code
    return none
```
After:
```text
function find(bucket, key):          // one pointer; the list ends with an entry whose code is none
    i = 0
    loop:
        if bucket[i].key == key: return bucket[i].code
        if bucket[i].code == none: return none
        i += 1
// all lookups hit: 1.7x with 2 entries per bucket, 1.3x with 8
// the sentinel's key may equal a real key: its code is none, so the answer is still right
```

## pcsx2-176 — Use scalar compares for short early-exit searches

### Generic form
Before:
```text
function find(keys, key):            // hits are nearly always in the first one or two entries
    i = 0
    while i + 4 <= length(keys):     // load, compare, move mask to a register, test
        hit = equal_mask(keys[i .. i + 4], key)
        if hit != 0: return i + count_trailing_zeros(hit)
        i += 4
    while i < length(keys):
        if keys[i] == key: return i
        i += 1
    return none
```
After:
```text
function find(keys, key):
    for i in 0..length(keys):
        if keys[i] == key: return i  // compare and branch fuse into one operation
    return none
// 1.3-1.65x over 16 lanes per step when the predictor learns where the hit is
// if it moves unpredictably between the first two, 0.8-1.1x
```

## pcsx2-186 — Share one constant table across threads, allocated low in memory

### Generic form
Before:
```text
function worker_init(ctx):
    ctx.code_tables = build_code_tables(CONSTANT_SPEC)   # per thread copy
```
After:
```text
static CODE_TABLES = build once (compile time or one-time init)
function worker_init(ctx):
    ctx.code_tables = reference to CODE_TABLES
# stream-dependent tables: build in a refcounted object, share the reference
```

## pcsx2-193 — Use a byte shuffle as a 16-entry lookup table

### Generic form
Before:
```text
for each lane
    m = multiplier[index[lane]]        // gather: one load per lane
    r[lane] = high_half(x[lane] * m)
```
After:
```text
T = load(multiplier[0..16])            // once, before the loop
for each vector
    m = shuffle(T, index)              // 16 lookups, no memory access
    r = high_half(x * m)
```

## pcsx2-199 — Compute addresses incrementally, not through cached offset tables

### Generic form
Before:
```text
t = cached_tables[(base, format)]              // hash lookup for every rectangle
for y in rows:
    b = t.row[y0 + y]
    for x in columns: out[y][x] = mem[b + t.col[x0 + x]]
```
After:
```text
MASK = bits of the address that hold x         // constant for a known format
b = spread_bits(y0) << 1
for y in rows:
    a = spread_bits(x0)
    for x in columns:
        out[y][x] = mem[b or a]
        a = (a - MASK) and MASK                // next x, carry skips the y bits
    b = (b - (MASK << 1)) and (MASK << 1)
// gains on small rectangles; on large ones the lookup is spread out and both are equal
```

## pcsx2-200 — Skip the zero taps in polyphase filters

### Generic form
Before:
```text
# up[] holds a sample every L positions, zeros between
for t in 0..taps:
    acc += up[pos - t] * h[t]
```
After:
```text
j = pos / L                              # integer division
for t in (pos mod L)..taps step L:       # taps that meet a real sample
    acc += x[j] * h[t]
    j -= 1
```

## pcsx2-201 — Use a FIFO ring, not a scan for enabled slots

### Generic form
Before:
```text
function retire(slots, now):         // looks for the oldest enabled slot, again and again
    out = []
    loop:
        best = -1
        for i in 0..len(slots):
            if slots[i].enabled and (best == -1 or slots[i].done_at < slots[best].done_at): best = i
        if best == -1 or slots[best].done_at > now: return out
        slots[best].enabled = false
        out.append(slots[best].id)
```
After:
```text
function retire(q, now):             // q.ring in issue order; positions head..tail are waiting
    out = []
    while q.head != q.tail:
        e = q.ring[q.head & (len(q.ring) - 1)]
        if e.done_at > now: return out         // everything behind it finishes later
        out.append(e.id)
        q.head += 1
    return out
// 5x with 4 slots, 10-12x with 8, 70-88x with 64
// only when entries finish in the order they were issued
```

## pcsx2-202 — Search a dense array of key-and-pointer pairs

### Generic form
Before:
```text
node = head
while node:
    if node.key == key: return node    // dependent miss per large node
    node = node.next
```
After:
```text
index = dense array of {key, pointer to node}
for e in index:
    if e.key == key: return e.pointer  // only the match is dereferenced
```

## pcsx2-207 — Semaphores with a userspace fast path

### Generic form
Before:
```text
post():
    count += 1 (atomic)
    kernel_wake(count, 1)
```
After:
```text
post():
    if atomic_add(count, 1) returned 0: kernel_wake(count, 1)
wait():
    loop:
        x = load(count)
        while x != 0: if cas_weak(count, x, x - 1): return
        kernel_wait(count, expected = 0)     # returns at once if changed
```

## pcsx2-226 — Persist compiled shader binaries keyed by source hash

### Generic form
Before:
```text
program = compile(source)
```
After:
```text
key = hash(source, constants, device, driverVersion)
blob = store.get(key)
program = load(blob) if blob is valid else none
if program is none:
  program = compile(source)
  store.put(key, binary(program))
```

## pcsx2-229 — Flush batched work only when state that matters has changed

### Generic form
Before:
```text
function write_state(g, reg, v):             // registers 0..=3 affect the pending batch
    flush(g)
    g.state[reg] = v
```
After:
```text
function write_state(g, reg, v):
    if reg < 4 and g.state[reg] != v and len(g.batch) > 0: flush(g)
    g.state[reg] = v
// 4 items between writes: 6-7x when no write touches registers 0..=3, 5.1-5.5x when 10% do
// 1.2x when all do, because a quarter of them store the old value
// a new register that the flush reads must be added to the test, or items are drawn with later state
```

## pcsx2-230 — Clip the input range to the visible output

### Generic form
Before:
```text
function draw(source, clip_start, clip_end, out):
    for i in 0..len(source): tmp[i] = convert(source[i])
    for x in clip_start..clip_end: out[x] = tmp[x]
```
After:
```text
function draw(source, clip_start, clip_end, out):          // with scaling, map the clip back first
    for i in clip_start..clip_end: tmp[i] = convert(source[i])
    for x in clip_start..clip_end: out[x] = tmp[x]
// 1,024 pixels: 10-12x when 5% is visible, 1.8-2x at 50%, no loss at 100%
// filters read neighbours: widen the range by their reach and clamp it to the source
```

## pcsx2-235 — Collapse per-field or per-row work into one block operation

### Generic form
Before:
```text
function copy_rows(dst, dst_stride, src, src_stride, width, rows):
    for y in 0..rows: copy(dst, y * dst_stride, src, y * src_stride, width)
```
After:
```text
function copy_rows(dst, dst_stride, src, src_stride, width, rows):
    if dst_stride == width and src_stride == width:      // no gaps: one contiguous span
        copy(dst, 0, src, 0, width * rows)
        return
    for y in 0..rows: copy(dst, y * dst_stride, src, y * src_stride, width)
// 8x with 16-byte rows, 2x with 256-byte rows, a tie from about 1 KB per row
// loses for spans of 2 MB and more on the Windows C library: 0.45-0.6x of 4 KB row copies
```

## pcsx2-254 — Clamp floats with integer min/max on their bit patterns

### Generic form
Before:
```text
# requires lo < 0 < hi
for i in 0..n:
    v = src[i]
    if v < lo: v = lo
    if v > hi: v = hi
    out[i] = v
```
After:
```text
# requires lo < 0 < hi
LO = float_bits(lo); HI = float_bits(hi)
for i in 0..n:
    b = float_bits(src[i])
    b = signed_min(b, HI)            # caps positives, negatives pass
    b = unsigned_min(b, LO)          # caps negatives, positives pass
    out[i] = bits_to_float(b)
```

## pcsx2-262 — Overlap constant tables and index them with unaligned loads

### Generic form
Before:
```text
idx = [0, 1, ..., 15] + broadcast(n)
idx = idx or (idx > 15)                       // out of range gives zero
r = shuffle(v, idx)                           // shift v down by n bytes
```
After:
```text
// T = 16 times 255, then 0..15, then 16 times 255
r_down = shuffle(v, load(T + 16 + n))         // 0 <= n <= 16
r_up   = shuffle(v, load(T + 16 - n))
// M = 16 times 0xFF, then 16 times 0
mask_first_n = load(M + 16 - n)
```

## pcsx2-265 — Fill linear runs of a swizzled layout with a plain vector fill

### Generic form
Before:
```text
for y in 0..h:
    for x in 0..w: mem[address(x, y)] = c
```
After:
```text
// 8x8 tiles, each 64 contiguous pixels, pitch tiles per row; the rectangle starts at a tile corner
for ty in 0..h / 8:
    fill mem[ty * pitch * 64 .. + (w / 8) * 64] with c      // order inside a tile is irrelevant
for y in 0..h:                                              // ragged right and bottom edges
    first = y < (h / 8) * 8 ? (w / 8) * 8 : 0
    for x in first..w: mem[address(x, y)] = c
```

## pcsx2-266 — Compute an expensive predicate once per unit of work

### Generic form
Before:
```text
function handle(item):
    if is_plain(item): step_a(item)          // the test reads 16 words each time
    if is_plain(item): step_b(item)
    if is_plain(item): step_c(item)
```
After:
```text
function handle(item):
    plain = none
    function once():
        if plain is none: plain = is_plain(item)
        return plain
    if once(): step_a(item)
    if once(): step_b(item)
    if once(): step_c(item)
// 2.6-2.7x when the answer is asked for three times, a tie when once
// reset it for each item, and whenever a step changes what the test reads
```

## pcsx2-278 — Lay out filter coefficients for SIMD multiply-add

### Generic form
Before:
```text
for each output sample:
    i = pos >> 8;  f = pos and 255
    out = (T[255-f] * s[i]   >> 15) + (T[511-f] * s[i+1] >> 15)      // four scattered loads
        + (T[256+f] * s[i+2] >> 15) + (T[f]     * s[i+3] >> 15)
    pos += step
```
After:
```text
// once: the four taps of a phase side by side, 16-bit
for f in 0..256: R[f] = [T[255-f], T[511-f], T[256+f], T[f]]
for each output sample:
    i = pos >> 8
    p = 4 lanes of s[i .. i+4] * R[pos and 255] >> 15                // two 8-byte loads
    out = sum of the lanes of p
    pos += step
// no table value may be -32768, so each product fits 16 bits after the shift
```

## pcsx2-290 — Use a single-producer ring with indices on separate cache lines

### Generic form
Before:
```text
ring = { head, tail, buf }           // both indices on one cache line
index = position mod CAP
```
After:
```text
ring = { head, padding, tail, padding, buf }   // CAP is a power of two
producer: wait while tail - load_acquire(head) == CAP
          buf[tail & (CAP-1)] = v;  store_release(tail, tail + 1)
consumer: wait while load_acquire(tail) == head
          v = buf[head & (CAP-1)];  store_release(head, head + 1)
```
