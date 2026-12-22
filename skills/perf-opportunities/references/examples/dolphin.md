# Before/after examples for dolphin cards (22 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## dolphin-NNN /{p=1;print;next} /^## /{p=0} p' dolphin.md

## dolphin-014 — Run the work on the calling thread instead of handing it off

### Generic form
Before:
```text
th = start job on another thread
wait for th                          // caller does nothing meanwhile
```
After:
```text
run job on the calling thread
```

## dolphin-028 — Precompute each input byte's vector contribution

### Generic form
Before:
```text
for each pixel (y, u, v):
    r = clamp((298*(y-16) + 409*(v-128) + 128) >> 8, 0, 255)
    g = clamp((298*(y-16) - 100*(u-128) - 208*(v-128) + 128) >> 8, 0, 255)
    b = clamp((298*(y-16) + 516*(u-128) + 128) >> 8, 0, 255)
```
After:
```text
once: for k in 0..256:
    TY[k] = 4 lanes (298*(k-16)+128, same, same, 255<<8)
    TU[k] = 4 lanes (0, -100*(k-128), 516*(k-128), 0)
    TV[k] = 4 lanes (409*(k-128), -208*(k-128), 0, 0)
for each pixel pair (y0, u, y1, v):
    uv = TU[u] + TV[v]
    p0 = (TY[y0] + uv) >> 8;  p1 = (TY[y1] + uv) >> 8
    store saturating_pack_to_bytes(p0, p1)   // clamp is free
```

## dolphin-031 — Compute small conversions with shifts instead of tables

### Generic form
Before:
```text
// LUT5[v] = (v << 3) or (v >> 2);  LUT6[v] = (v << 2) or (v >> 4)
for i in pixels:
    c = in[i]
    out[i] = pack(LUT5[c and 31], LUT6[(c >> 5) and 63], LUT5[c >> 11])
```
After:
```text
for i in pixels:
    c = in[i]
    r = c and 31;  g = (c >> 5) and 63;  b = c >> 11
    out[i] = pack((r << 3) or (r >> 2), (g << 2) or (g >> 4), (b << 3) or (b >> 2))
// same values as these tables (not as round(v * 255 / 31)), and the loop can now be vectorised
```

## dolphin-048 — Replace a general math call with its special case

### Generic form
Before:
```text
y = pow(x, 2)
```
After:
```text
y = x * x
```

## dolphin-061 — Drain a staging buffer by offset instead of shifting it

### Generic form
Before:
```text
while buffer.size >= RECORD:
    consume(buffer[0 .. RECORD])
    move buffer[RECORD ..] to the front       // O(n) per record
```
After:
```text
read = 0
while buffer.size - read >= RECORD:
    consume(buffer[read .. read + RECORD])
    read += RECORD
move buffer[read ..] to the front             // once per batch
```

## dolphin-078 — Use a fixed-capacity stack array instead of a growable vector on hot paths

### Generic form
Before:
```text
on each call:
    items = new growable array                // heap allocation and free
    fill(items);  use(items)
```
After:
```text
on each call:
    items = local array of MAX elements, uninitialised;  count = 0
    assert(needed <= MAX)
    fill(items, count);  use(items, count)
```

## dolphin-089 — Template-unroll small variable-count loops behind a function table

### Generic form
Before:
```text
load(dst, src, count):                       // count is 0..16
    for i in 0..count: dst[i] = byte_swap(src[i])
```
After:
```text
load<N>(dst, src):                           // straight-line code for each N
    for i in 0..N: dst[i] = byte_swap(src[i])
TABLE = [ load<0>, load<1>, ... load<16> ]
TABLE[count](dst, src)
```

## dolphin-097 — Widen packed data with unpack instructions, not per-element broadcasts

### Generic form
Before:
```text
for i in 0..n:
    v = src[i]
    dst[i] = v | v<<8 | v<<16 | v<<24
```
After:
```text
for i in 0..n step 16:
    v  = load 16 bytes from src[i]
    lo = interleave_low_bytes(v, v);  hi = interleave_high_bytes(v, v)
    store interleave_low_16bit(lo, lo)  to dst[i]
    store interleave_high_16bit(lo, lo) to dst[i+4]
    store interleave_low_16bit(hi, hi)  to dst[i+8]
    store interleave_high_16bit(hi, hi) to dst[i+12]
scalar loop for the tail
```

## dolphin-100 — Hash with the hardware CRC instruction

### Generic form
Before:
```text
h = seed
for each 64-bit word x in data:
    k = x * M; k = k xor (k >> 47); k = k * M
    h = (h xor k) * M
return h
```
After:
```text
h = 0
for each 64-bit word x in data:
    h = crc32_instruction(h, x)   // one hardware op mixes 8 bytes
return h
// keep the software hash as fallback when the CPU lacks CRC32
```

## dolphin-163 — Copy globals into locals inside inner loops

### Generic form
Before:
```text
for i in 0..n:
    out[this.count] = src[i] * this.scale    // both fields reloaded: out may alias them
    this.count += 1
```
After:
```text
scale = this.scale
p = out + this.count
for i in 0..n: p[i] = src[i] * scale         // can vectorise
this.count += n
// only valid when out never overlaps the object
```

## dolphin-166 — Break a serial dependency chain with independent accumulators

### Generic form
Before:
```text
acc = 0
for i in 0..n:
    acc = step(acc, data[i])      // latency-bound serial chain
```
After:
```text
a0 = a1 = a2 = a3 = 0
for i in 0..n step 4:
    a0 = step(a0, data[i]);   a1 = step(a1, data[i+1])
    a2 = step(a2, data[i+2]); a3 = step(a3, data[i+3])
acc = combine(a0, a1, a2, a3)
for each leftover element: acc = step(acc, element)
```

### Opus 88c8b307 2023-10-20 · `dnn/vec_neon.h` · `cgemv8x4`
Signal: A SIMD dot-product loop where every iteration accumulates into the same one or two vector registers.
Source: https://github.com/xiph/opus/commit/88c8b307 (BSD-3-Clause)
Before:
```c
int32x4_t acc0, acc1;
acc0 = vdupq_n_s32(0);
acc1 = vdupq_n_s32(0);
for (j=0;j<cols;j+=4)
{
   int8x16_t vw0, vw1, vx;
   vx = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j]);
   vw0 = vld1q_s8(w);
   vw1 = vld1q_s8(&w[16]);
   acc0 = vdotprod(acc0, vw0, vx);
   acc1 = vdotprod(acc1, vw1, vx);
   w += 32;
}
```
After:
```c
int32x4_t acc0, acc1, acc2, acc3;   /* all zero */
j=0;
for (;j<cols-4;j+=8)
{
   int8x16_t vw0, vw1, vw2, vw3, vx0, vx1;
   vx0 = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j]);
   vw0 = vld1q_s8(w);
   vw1 = vld1q_s8(&w[16]);
   acc0 = vdotprod(acc0, vw0, vx0);
   acc1 = vdotprod(acc1, vw1, vx0);
   vx1 = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j+4]);
   vw2 = vld1q_s8(&w[32]);
   vw3 = vld1q_s8(&w[48]);
   acc2 = vdotprod(acc2, vw2, vx1);
   acc3 = vdotprod(acc3, vw3, vx1);
   w += 64;
}
acc0 = vaddq_s32(acc0, acc2);
acc1 = vaddq_s32(acc1, acc3);
for (;j<cols;j+=4) { /* original single-step loop */ }
```

## dolphin-190 — Retire hand-tuned routines once the platform library is better

### Opus 9c50c6bc 2008-03-28 · `libcelt/fixed_c5x.h`
Signal: Architecture-specific macro overrides that map simple arithmetic such as abs, min or max onto vendor intrinsics without a measurement showing a gain.
Source: https://github.com/xiph/opus/commit/9c50c6bc (BSD-3-Clause)
Before:
```c
#include "dsplib.h"
#undef ABS16
#define ABS16(x) _abss(x)
#undef ABS32
#define ABS32(x) _labss(x)
#undef MAX16
#define MAX16(a,b) _max(a,b)
```
After:
```c
#include "dsplib.h"
#undef MAX16
#define MAX16(a,b) _max(a,b)
```

## dolphin-203 — Hardware CRC32 as a fast hash, with independent lanes

### Generic form
Before:
```text
h = 0
for each 64-bit word x in data:
    h = crc32_instruction(h, x)   // each step waits on the previous one
```
After:
```text
h0 = h1 = h2 = h3 = 0
for i in 0..n step 4:
    h0 = crc32_instruction(h0, data[i])
    h1 = crc32_instruction(h1, data[i+1])
    h2 = crc32_instruction(h2, data[i+2])
    h3 = crc32_instruction(h3, data[i+3])
r = h0 + h1 + h2 + h3
for each leftover word x: r = crc32_instruction(r, x)
return r
```

## dolphin-204 — Fill memory with wide stores of a repeating pattern

### Generic form
Before:
```text
for i in 0..n:
    dst[i] = pattern[i % period]
```
After:
```text
# block holds a whole number of vectors and of periods
block = pattern repeated to lcm(period, VECTOR_BYTES)
i = 0
while i + size(block) <= n:
    store_vectors(dst + i, block)
    i += size(block)
copy(dst + i, block, n - i)      # tail
```

## dolphin-210 — Answer "which interval contains x" with an ordered map

### Generic form
Before:
```text
for each interval v:
    if v.start <= x < v.end: return v
```
After:
```text
m = ordered_map keyed by interval end
v = first entry of m with end > x      // O(log n)
return v if v.start <= x else none
```

## dolphin-221 — Stay in integer arithmetic when the range allows it

### Generic form
Before:
```text
for each pixel:
    for c in channels:
        d = to_float(a[c]) - to_float(b[c])
        total += d * d
```
After:
```text
for each pixel:
    s = 0                                // integer
    for c in channels:
        d = a[c] - b[c]
        s += d * d
    total += to_float(s)                 // one conversion per pixel
```

## dolphin-250 — Make the callable or flag a template parameter instead of a runtime value

### Generic form
Before:
```text
draw(dst, src, n, op: stored callable):
    for i in 0..n: dst[i] = op(src[i])       // indirect call per element
```
After:
```text
draw<Op>(dst, src, n, op: Op):               // the callable's own type is the parameter
    for i in 0..n: dst[i] = op(src[i])       // direct and inlinable
```

## dolphin-284 — Direct-mapped table over a sparse key space, backed by lazily committed memory

### Generic form
Before:
```text
map = new HashMap
lookup(key): return map.get(key) or NONE
```
After:
```text
# 0 <= key < KEY_SPACE; untouched pages read as 0 = NONE
table = reserveZeroedLazily(KEY_SPACE * ENTRY_SIZE)
insert(key, value): table[key] = value    # commits one page
lookup(key): return table[key]            # one load
```

## dolphin-297 — Use a spinlock for tiny, almost never contended critical sections

### Generic form
Before:
```text
mutex_lock(m)
a few instructions
mutex_unlock(m)
```
After:
```text
while exchange_acquire(flag, true): cpu_pause()
a few instructions
store_release(flag, false)
// only for rare contention: with many contending threads the mutex wins
```

## dolphin-298 — Replace a mutex-guarded queue with a single-producer/single-consumer ring

### Generic form
Before:
```text
push: lock(m); queue.push(v); unlock(m)
pop:  lock(m); v = queue.pop(); unlock(m)
```
After:
```text
// one producer, one consumer; head and tail only grow
push(v):
    while tail - load_acquire(head) == CAP: wait
    buf[tail mod CAP] = v
    store_release(tail, tail + 1)
pop():
    while load_acquire(tail) == head: wait
    v = buf[head mod CAP]
    store_release(head, head + 1)
```

## dolphin-324 — Drain a shared queue into a private buffer in batches

### Generic form
Before:
```text
loop:
    lock(m); v = shared.pop(); unlock(m)      // one lock per item
    process(v)
```
After:
```text
loop:
    if private is empty:
        lock(m); swap(private, shared); unlock(m)
    for v in private: process(v)
    private.clear()
```

## dolphin-325 — Binary-heap event queue on a plain vector, with a countdown "slice" until the next event

### Generic form
Before:
```text
each step:
    for every component: if component.due(now): run it
```
After:
```text
h = binary min-heap of (deadline, event)
loop:
    run until h.top.deadline           // hot loop tests one number
    (t, e) = h.top; fire(e)
    h.top = (t + period(e), e); sift_down(h)
```
