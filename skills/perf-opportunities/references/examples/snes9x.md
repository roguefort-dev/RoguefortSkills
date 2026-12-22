# Before/after examples for snes9x cards (40 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## snes9x-NNN /{p=1;print;next} /^## /{p=0} p' snes9x.md

## snes9x-003 — Collapse a resumable per-step state machine into multi-step chunks

### Generic form
Before:
```text
function tick(m):                            // one step per call
    if m.step == 0: m.addr = m.addr + 1
    else if m.step == 1: m.data = read(m.addr)
    else if m.step == 2: m.sum += m.data
    else: m.count += 1
    m.step = (m.step + 1) & 3
    m.time += 1
```
After:
```text
function tick4(m):                           // called with m.step == 0 and time for all four steps
    m.addr = m.addr + 1
    m.data = read(m.addr)
    m.sum += m.data
    m.count += 1
    m.time += 4
// 4.5-5.0x for four steps in one call
// only where nothing outside looks at the state between the steps
```

## snes9x-006 — Use non-short-circuit boolean operators on cheap conditions

### Generic form
Before:
```text
if is_exact and (significand % 2 != 0):   // two jumps
    significand -= 1
```
After:
```text
if is_exact & ((significand & 1) == 1):   // one jump
    significand -= 1
```

## snes9x-007 — Rebuild derived data at the writer, not with a check in the reader

### Generic form
Before:
```text
on write(v):
    input = v; dirty = true
for each item in hot loop:
    if dirty: rebuild(table, input); dirty = false   // test per item
    use(table[item])
```
After:
```text
on write(v):
    input = v
    rebuild(table, input)
for each item in hot loop:
    use(table[item])               // no flag test
// use a dirty flag instead when several writes happen between reads
```

## snes9x-009 — Clear large tables row by row, on first use

### Generic form
Before:
```text
at start of each pass:
    zero(table)                               // all rows
write(row, col, v): table[row][col] = v
```
After:
```text
at start of each pass:
    zero(row_touched)                         // one flag per row
write(row, col, v):
    if not row_touched[row]:
        row_touched[row] = true;  zero(table[row])
    table[row][col] = v
// when most cells get written, the plain full clear is as fast or faster
```

## snes9x-023 — Skip a processing pass that a later stage already performs

### Generic form
Before:
```text
filter = build_filter(pattern)
search(filter, then verify with engine)
```
After:
```text
engine = compile(pattern)
if engine.has_fast_scan and not has_known_slow_feature(pattern):
    search(engine)
else if pattern is only a set of plain strings:
    search(engine)               # already a pure string search
else:
    search(build_filter(pattern), then verify with engine)
```

## snes9x-032 — Fold a clamp into a small lookup table

### Generic form
Before:
```text
for i in 0..n:
    t = src[i] + bias
    if t < 0: t = 0
    else if t > ceiling: t = ceiling
    out[i] = t
```
After:
```text
# rebuilt only when bias or ceiling changes
for s in MIN_INPUT..=MAX_INPUT:
    table[s - MIN_INPUT] = clamp(s + bias, 0, ceiling)
for i in 0..n:
    out[i] = table[src[i] - MIN_INPUT]
```

## snes9x-038 — A rolled loop can beat a manual unroll

### Generic form
Before:
```text
for i in 0..n step 4:
    sum += a[i] * b[i] + a[i + 1] * b[i + 1]
         + a[i + 2] * b[i + 2] + a[i + 3] * b[i + 3]
```
After:
```text
m = n - n % 8          # n is already a multiple of 8
for i in 0..m:         # no tail loop is needed
    sum += a[i] * b[i]
```

## snes9x-043 — Return early on writes that change nothing

### Generic form
Before:
```text
set_colour_details(ctx, new):
  ctx.params = new
  rebuild_all_tables(ctx)
```
After:
```text
set_colour_details(ctx, new):
  if equal(ctx.params, new): return
  ctx.params = new
  rebuild_all_tables(ctx)
```

## snes9x-047 — Render the final pass directly to the output surface

### Generic form
Before:
```text
temp = render(scene)
copy(temp -> pyramid.level0)
buildLevels(pyramid)
```
After:
```text
render(scene, target = pyramid.level0)
buildLevels(pyramid)
```

## snes9x-054 — Fuse a follow-up pass into the producing loop

### Generic form
Before:
```text
function draw(src, rows, w):
    out = array(2 * rows * w, 0)
    for y in 0..rows:
        for x in 0..w: out[2 * y * w + x] = convert(src[y * w + x])
    for y in 0..rows:                        // reads the lines back for the darkened copy
        for x in 0..w: out[(2 * y + 1) * w + x] = (out[2 * y * w + x] >> 1) & 0x7f7f7f
    return out
```
After:
```text
function draw(src, rows, w):
    out = array(2 * rows * w, 0)
    for y in 0..rows:
        for x in 0..w:
            c = convert(src[y * w + x])
            out[2 * y * w + x] = c
            out[(2 * y + 1) * w + x] = (c >> 1) & 0x7f7f7f    // while c is still in a register
    return out
// 1.16-1.20x with narrow vectors
// 0.93-1.05x with wide ones: two streams of stores against one read more
```

## snes9x-057 — Parse in a single pass instead of a chain of filter passes

### Generic form
Before:
```text
function parse(lines):
    a = [strip(l) for l in lines]
    b = [l for l in a if l != ""]
    for i in 0..len(b):                      // b.remove_at moves the rest down
        while i < len(b) and b[i][0] == "#": b.remove_at(i)
    return [parse_entry(l) for l in b]
```
After:
```text
function parse(lines):
    out = []
    for line in lines:
        l = strip(line)
        if l == "" or l[0] == "#": continue
        out.append(parse_entry(l))
    return out
// 1.2-1.3x for 50 lines, 8.8-11.6x for 5,000: removing lines from the middle of a list is quadratic
```

## snes9x-064 — Use count-leading-zeros instead of a shift loop to normalise

### Generic form
Before:
```text
function normalise(v):               // v is unsigned 32-bit
    if v == 0: return (0, 0)
    s = 0
    while (v & 0x80000000) == 0:
        v = v << 1
        s += 1
    return (v, s)
```
After:
```text
function normalise(v):               // v is unsigned 32-bit
    if v == 0: return (0, 0)         // a shift by 32 is undefined on many machines
    s = count_leading_zeros_32(v)
    return (u32(v << s), s)
// 6-95x; most where the shift count is unpredictable
```

## snes9x-065 — Make local lookup tables static const

### Generic form
Before:
```text
function reverse_bytes(v)
    const T: u8[16] = [15, 14, ..., 0]            // may be copied to the stack
    return shuffle(v, load(T))
```
After:
```text
function reverse_bytes(v)
    static const T: u8[16] = [15, 14, ..., 0]     // one copy in read-only memory
    return shuffle(v, load(T))
```

## snes9x-070 — Load independent assets in parallel

### Generic form
Before:
```text
for image in document.images:
    pixels = decode(image.bytes)
    upload(pixels)
```
After:
```text
slots = array(document.images.count)
parallel for i in 0..slots.count:
    slots[i] = decode(document.images[i].bytes)
for i in 0..slots.count:
    upload(slots[i])            // on the thread that owns the device
```

## snes9x-085 — Make pipeline barriers as narrow as possible

### Generic form
Before:
```text
submit(commands,
       wait = imageReady at ALL_STAGES)
```
After:
```text
submit(commands,
       wait = imageReady at FRAGMENT_STAGE)
```

## snes9x-093 — Precompute filter weights per output phase in fixed point

### Generic form
Before:
```text
for y in 0..h * S: for x in 0..w * S:
    u = round(256 * kernel((x mod S + 0.5) / S))            // float, per pixel
    v = round(256 * kernel((y mod S + 0.5) / S))
    out[y][x] = blend 4 source pixels with u and v
```
After:
```text
// once: only S different positions exist
for p in 0..S: W[p] = round(256 * kernel((p + 0.5) / S))
for y in 0..h * S: for x in 0..w * S:
    out[y][x] = blend 4 source pixels with W[x mod S] and W[y mod S]      // integers, >> 8
```

## snes9x-104 — Store flag inputs, derive the flags on demand

### Generic form
Before:
```text
function add(c, x):
    wide = c.a + x                           // 8-bit operands, sum up to 510
    r = wide & 255
    c.flags = 0
    if r == 0: c.flags |= ZERO
    if (r & 128) != 0: c.flags |= NEGATIVE
    if wide > 255: c.flags |= CARRY
    if ((c.a ^ r) & (x ^ r) & 128) != 0: c.flags |= OVERFLOW
    c.a = r
```
After:
```text
function add(c, x):
    wide = c.a + x
    c.last = (c.a, x, wide)                  // enough to rebuild every flag
    c.a = wide & 255
function flags(c):
    (a, x, wide) = c.last
    r = wide & 255
    f = 0
    if r == 0: f |= ZERO
    if (r & 128) != 0: f |= NEGATIVE
    if wide > 255: f |= CARRY
    if ((a ^ r) & (x ^ r) & 128) != 0: f |= OVERFLOW
    return f
// 2-2.2x when 0 to 20% of the additions are followed by a flag read, a tie (1.03-1.05x) at 100%
// needs more state when other operations set only some flags
```

## snes9x-107 — Page table whose entries are either pointers or tags

### Generic form
Before:
```text
function read(bus, a):               // a range test per kind of memory
    if a < 0x2000: return bus.ram[a]
    if a < 0x4000: return read_device(bus, a)
    if a >= 0x8000: return bus.rom[a - 0x8000]
    return 0
```
After:
```text
function read(bus, a):               // one entry per 4 KB page: {bytes, start} or a small tag
    p = bus.page[a >> 12]
    if p > LAST_TAG: return bus.host[p + (a & 0xFFF)]       // p is the page's host address
    if p == DEVICE: return read_device(bus, a)
    return 0                         // UNMAPPED
// 2.5x for random addresses, 1.3-1.5x for sequential ones, with more kinds of memory than shown
// host addresses must all be larger than the tags; remapping only rewrites page entries
```

## snes9x-111 — Classify by bit tests instead of range comparisons

### Generic form
Before:
```text
function is_registers(address):              // 24 bits: bank and offset
    bank = address >> 16
    at = address & 0xffff
    if bank <= 0x3f or (bank >= 0x80 and bank <= 0xbf):
        return at >= 0x2000 and at <= 0x5fff
    return false
```
After:
```text
function is_registers(address):
    t = address + 0x2000                     // 0x2000..0x5fff becomes 0x4000..0x7fff
    return ((address & 0x400000) | (t & 0x8000)) == 0 and (t & 0x4000) != 0
// 16x, or 3.4x with wide vectors, for counting random addresses; 3.2-3.4x with a branch on the result
// only for borders that fall on single bits
```

## snes9x-115 — Exact rational clock conversion with a carried remainder

### Generic form
Before:
```text
on advance(dt):                  # dt in ticks of clock A
  total += dt
  pos = floor(total * NUM / DEN) # wide product, grows for ever
  run_other(pos - last)
  last = pos
```
After:
```text
# acc starts at 0; NUM / DEN = ticks of B per tick of A
on advance(dt):
  acc += dt * NUM                # must fit: DEN - 1 + max_dt * NUM
  steps = floor(acc / DEN)
  acc = acc - steps * DEN        # remainder, always below DEN
  run_other(steps)
# exact, never drifts; still one division per call
# if dt never changes, stepping by floor(dt * NUM / DEN) and
# its remainder with one compare was 2.4 to 4.4x faster
```

## snes9x-121 — Decode-on-demand cache with write invalidation

### Generic form
Before:
```text
function draw(v, tile):                      // 32 bytes of bit planes -> 64 pixels
    return decode_tile(v.memory, tile * 32)
function write(v, addr, x): v.memory[addr] = x
```
After:
```text
function draw(v, tile):
    if not v.valid[tile]:
        v.pixels[tile * 64 .. tile * 64 + 64] = decode_tile(v.memory, tile * 32)
        v.valid[tile] = true
    return v.pixels[tile * 64 .. tile * 64 + 64]
function write(v, addr, x):
    v.memory[addr] = x
    v.valid[addr / 32] = false
// 1,024 draws from 1,024 tiles: 5-13x with no writes between, 4-8x with 64
// 1.3-1.4x with 2,048 writes, which invalidate most tiles; pixels need twice the memory of the source
```

## snes9x-122 — Remember "empty" so whole items can be skipped

### Generic form
Before:
```text
for i in 0..n: out[i] = quantise(in[i])
any = false
for i in 0..n
    if out[i] != 0: any = true
if any: process(out)
```
After:
```text
acc = 0
for i in 0..n
    v = quantise(in[i])
    out[i] = v
    acc |= v
if acc != 0: process(out)
```

## snes9x-123 — Spread bits with a nibble lookup table

### Generic form
Before:
```text
function row(planes):                // 4 bytes, one bit plane each -> 8 pixel bytes
    out = array(8)
    for x in 0..8:
        for k in 0..4:
            out[x] = out[x] | (((planes[k] >> (7 - x)) & 1) << k)
    return out
```
After:
```text
function build():                    // T[k][n]: 4 pixel bytes packed into 32 bits, little-endian
    T = [array(16, 0) for k in 0..4]
    for k in 0..4:
        for n in 0..16:
            for x in 0..4: T[k][n] |= ((n >> (3 - x)) & 1) << (k + 8 * x)
    return T
function row(T, planes):
    left = 0;  right = 0
    for k in 0..4:
        left = left | T[k][planes[k] >> 4]
        right = right | T[k][planes[k] & 15]
    return bytes_le32(left) + bytes_le32(right)
// 1.5x in a baseline x86-64 build (2.7x with 256-entry tables, 8 KB)
// far slower (0.14x) than the plain loop where AVX-512 vectorises it
```

## snes9x-124 — Policy templates for pixel kernels, picked once per batch

### Generic form
Before:
```text
while running
    policy.wait(my_epoch)                  // virtual call
    run_tasks()
    policy.signal_done(my_epoch)           // virtual call
```
After:
```text
while running
    config = my_config
    switch config
        case A: loop_until_change<PolicyA>(config)
        case B: loop_until_change<PolicyB>(config)

function loop_until_change<P>(config)
    do
        P.wait(my_epoch); run_tasks(); P.signal_done(my_epoch)   // inlined
    while running and my_config == config
```

## snes9x-126 — Resolve layer priority with a depth buffer

### Generic form
Before:
```text
function compose(layers, w):                 // pixels: [colour, depth]; colour 0 is transparent
    out = array(w, 0)
    for x in 0..w:
        c = sort_by_depth([l[x] for l in layers])     // nearest first, for every pixel
        for (colour, depth) in c:
            if colour != 0:
                out[x] = colour
                break
    return out
```
After:
```text
function compose(layers, w):                 // layers in any order; depths above 0
    out = array(w, 0)
    z = array(w, 0)
    for l in layers:
        for x in 0..w:
            colour, depth = l[x]
            if colour != 0 and depth > z[x]:
                out[x] = colour
                z[x] = depth
    return out
// 2.0-2.1x for 4 layers whose depth differs per pixel
// 0.2-0.7x where each layer has one depth: sort the layers once and paint them back to front
```

## snes9x-127 — Coalesce adjacent rows with identical parameters

### Generic form
Before:
```text
function draw(rows):                         // rows: parameters per screen line
    out = []
    for y in 0..len(rows): out.extend(draw_block(y, 1, rows[y]))    // full setup per line
    return out
```
After:
```text
function draw(rows):
    out = []
    y = 0
    while y < len(rows):
        n = 1
        while y + n < len(rows) and rows[y + n] == rows[y]: n += 1
        out.extend(draw_block(y, n, rows[y]))
        y += n
    return out
// 5.3-6.0x when 16 lines in a row share their parameters
// 0.63-0.97x when no two neighbours do
```

## snes9x-128 — Represent masks as span lists, then choose a kernel per span

### Generic form
Before:
```text
for layer in layers:
    for x in 0..n:
        allow = layers allowed at x            // window tests per pixel
        if allow has layer and src[layer][x] is opaque: out[x] = src[layer][x]
```
After:
```text
// when a window changes: cut the row at the window edges
edges = sort(0, n, every window edge clipped to 0..n)
spans = []
for each neighbouring pair (l, r) of edges with l < r:
    allow = layers allowed at l                // constant inside the span
    if last span has the same allow: extend it to r
    else: append (l, r, allow)
for layer in layers:
    for (l, r, allow) in spans:
        if allow has layer: draw src[layer][l..r]          // no window test per pixel
```

## snes9x-129 — Swap the lookup table instead of testing a flag per element

### Generic form
Before:
```text
function draw(pixels, palette, blank):
    out = []
    for p in pixels:
        out.append(if blank then 0 else palette[p])
    return out
```
After:
```text
BLACK = array(256, 0)
function draw(pixels, palette, blank):
    table = if blank then BLACK else palette
    out = []
    for p in pixels: out.append(table[p])
    return out
// 1.2-1.4x with the normal palette, 0.86x while blank: the test was cheaper than a load of zero
// with a call per pixel 1.2x, but 0.83x in a build for the newest instructions: measure your own
```

## snes9x-137 — Start in the cheap representation, upgrade retroactively

### Generic form
Before:
```text
function render(source, palette, height):    // always 32-bit output
    for y in 0..height:
        for x in 0..256: out32[y][x] = palette[source[y][x]] + effect(y)
```
After:
```text
function render(source, palette, height):
    rich = false
    for y in 0..height:
        if effect(y) != 0 and not rich:
            for each pixel p before line y: out32[p] = palette[out8[p]]    // upgrade what exists
            rich = true
        if rich:
            for x in 0..256: out32[y][x] = palette[source[y][x]] + effect(y)
        else: out8[y] = copy(source[y])
    return out32 if rich else (out8, palette)
// 52x when no line needs the rich format, and still 1.1x when line 0 or line 50 of 200 needs it
// the consumer must accept both formats; a consumer that converts out8 itself gives the gain back
```

## snes9x-144 — Split bit permutations into per-byte lookup tables

### Generic form
Before:
```text
function permute(x, target):         // bit i of a 32-bit word moves to bit target[i]
    r = 0
    for i in 0..32:
        r = r | (((x >> i) & 1) << target[i])
    return r
```
After:
```text
function build(target):              // once per permutation: 4 tables of 256 words, 4 KB
    T = [array(256, 0) for b in 0..4]
    for b in 0..4:
        for v in 0..256:
            for i in 0..8: T[b][v] |= ((v >> i) & 1) << target[8 * b + i]
    return T
function permute(T, x):
    return (T[0][x & 255] | T[1][(x >> 8) & 255]
          | T[2][(x >> 16) & 255] | T[3][x >> 24])
// 2.7x with AVX-512, 9x in a baseline build; still 1.5-2x for 16 words with the tables evicted
```

## snes9x-148 — Fixed-point trig from quantized angle tables

### Generic form
Before:
```text
function step(angle):                // angle: 0..=255 for a full turn
    return round(sin(angle * PI / 128) * 16384)
```
After:
```text
function build():                    // 256 signed 16-bit values, 512 bytes
    return [round(sin(a * PI / 128) * 16384) for a in 0..256]
function step(T, angle):
    return T[angle & 255]            // angles wrap for free
// 14-54x
// only for angles that are already whole steps; cosine is T[(angle + 64) & 255]
```

### liquid-dsp 53bfc4c11 2009-09-21 · `src/nco/src/nco.c` · `nco_compute_sincos`
Signal: an oscillator that calls sin and cos on its phase accumulator for every output sample where table precision would be acceptable.
Source: https://github.com/jgaeddert/liquid-dsp/commit/53bfc4c11 (MIT)
Before:
```c
struct nco_s {
    float theta;
    float d_theta;
};

void nco_sincos(nco _nco, float* _s, float* _c)
{
    *_s = sinf(_nco->theta);
    *_c = cosf(_nco->theta);
}
```
After:
```c
struct nco_s {
    float theta;
    float d_theta;
    float sintab[256];
    unsigned int index;
    float sine, cosine;
};

/* in nco_create */
for (i=0; i<256; i++)
    p->sintab[i] = sinf(2.0f*M_PI*(float)(i)/256.0f);

void nco_compute_sincos(nco _nco)
{
    // 40.743665 ~ 256 / (2*pi); +512 keeps it positive, +0.5 rounds
    _nco->index = ((unsigned int)((_nco->theta)*40.743665f + 512.0f + 0.5f))&0xff;
    _nco->sine   = _nco->sintab[_nco->index];
    _nco->cosine = _nco->sintab[(_nco->index+64)&0xff];
}

void nco_sincos(nco _nco, float* _s, float* _c)
{
    nco_compute_sincos(_nco);
    *_s = _nco->sine;
    *_c = _nco->cosine;
}
```

### liquid-dsp c22e6d0c6 2014-04-19 · `src/modem/src/freqmod.c` · `FREQMOD(_modulate)`
Signal: a per-sample loop that integrates a floating-point phase and calls a complex exponential or sin/cos pair on it.
Source: https://github.com/jgaeddert/liquid-dsp/commit/c22e6d0c6 (MIT)
Before:
```c
struct freqmod_s {
    float kf;
    float theta_prime;      // phase integral
};

void freqmod_modulate(freqmod _q, float _m, float complex * _s)
{
    _q->theta_prime += 2 * M_PI * _q->kf * _m;
    *_s = cexpf(_Complex_I*_q->theta_prime);
}
```
After:
```c
struct freqmod_s {
    float          kf;
    float          ref;                 // kf*2^16
    uint16_t       sincos_table_phase;  // 16-bit phase
    float complex *sincos_table;        // 1024 entries
};

// create:
q->ref = q->kf * (1<<16);
for (i=0; i<1024; i++)
    q->sincos_table[i] = cexpf(_Complex_I*2*M_PI*(float)i / 1024.0f);

void freqmod_modulate(freqmod _q, float _m, float complex * _s)
{
    _q->sincos_table_phase =
        (_q->sincos_table_phase + (1<<16) + (int)roundf(_q->ref*_m)) & 0xffff;
    unsigned int index = ((_q->sincos_table_phase + 0x0020) >> 6) & 0x03ff;
    *_s = _q->sincos_table[index];
}
```

## snes9x-149 — Advance timers by N ticks in one call

### Generic form
Before:
```text
repeat n times:                                // n idle ticks
    for t in timers:
        t.stage1 += 1
        if t.stage1 == t.period:
            t.stage1 = 0
            advance_stage2(t)
```
After:
```text
for t in timers:                               // one call for all n ticks
    t.stage1 += n
    while t.stage1 >= t.period:                // a loop, in case n spans several periods
        t.stage1 -= t.period
        advance_stage2(t)
// period must be at least 1;  little or nothing to gain when n is usually 1
```

## snes9x-151 — Branch-free clamp to a signed 16-bit range

### Generic form
Before:
```text
if v > 32767: v = 32767
elif v < -32768: v = -32768
out = v as int16
```
After:
```text
if (v as int16) as int32 != v:           // one compare in the common case
    v = (v >> 31) xor 0x7FFF               // 0x7FFF or 0x8000 from the sign
out = v as int16
```

## snes9x-152 — Derive many periodic counters from one global counter

### Generic form
Before:
```text
for each tick:
    for r in 0..32:                            // one counter per rate, used or not
        counter[r] = counter[r] == 0 ? period[r] - 1 : counter[r] - 1
    for v in voices: if counter[v.rate] == 0: step_envelope(v)
```
After:
```text
// COMMON is a multiple of every period
for each tick:
    global = global == 0 ? COMMON - 1 : global - 1
    for v in voices:
        if (global + offset[v.rate]) mod period[v.rate] == 0: step_envelope(v)
// one word of state, and all users of a rate stay in phase
// a remainder per voice costs more than 32 vectorised decrements from about 4 voices on
```

## snes9x-157 — Skip unchanged input with a shadow copy

### Generic form
Before:
```text
function convert(frame, out):                // two pixels per word, each doubled in width
    for i in 0..len(frame): out[i] = expand(frame[i])
```
After:
```text
function convert(frame, shadow, out):        // shadow = the last frame, out keeps its contents
    for i in 0..len(frame):
        if shadow[i] != frame[i]:
            shadow[i] = frame[i]
            out[i] = expand(frame[i])
// static frames 2.4x (1.5x with AVX-512); 10% of the words changed at random 1.25x or a tie
// loses when all words change (0.65-0.75x); the first frame must fill out, whatever shadow holds
// a costlier expand moves the break-even up
```

## snes9x-158 — Pad the edges so the inner loop has no boundary checks

### Generic form
Before:
```text
for x in 0..w:
  sum = 0
  for k in -R..=R:
    sum += weight[k + R] * row[clamp(x + k, 0, w - 1)]
  out[x] = sum
```
After:
```text
# row[-R .. w + R) must be owned and writable; w >= 1
for i in 1..=R:
  save_left[i]  = row[-i];         row[-i] = row[0]
  save_right[i] = row[w - 1 + i];  row[w - 1 + i] = row[w - 1]
for x in 0..w:
  sum = 0
  for k in -R..=R:
    sum += weight[k + R] * row[x + k]
  out[x] = sum
for i in 1..=R:
  row[-i] = save_left[i];  row[w - 1 + i] = save_right[i]
# out must not overlap row; no other thread may read the margin
# for very short rows (w = 4, R = 3) the clamped loop was faster
```

## snes9x-159 — Blend packed colour channels with masked multiplies

### Generic form
Before:
```text
r = ((a>>11 & 31)*wa + (b>>11 & 31)*wb) >> 4
g = ((a>>5 & 63)*wa + (b>>5 & 63)*wb) >> 4
bl = ((a & 31)*wa + (b & 31)*wb) >> 4
out = r<<11 | g<<5 | bl
```
After:
```text
rb = (((a & 0xF81F)*wa + (b & 0xF81F)*wb) >> 4) & 0xF81F   // red+blue in one multiply
g  = (((a & 0x07E0)*wa + (b & 0x07E0)*wb) >> 4) & 0x07E0
out = rb | g
// valid while weights sum to <= 2^shift so blue cannot carry into red
```

## snes9x-160 — Pack derived values into one word and compare lanes

### Generic form
Before:
```text
function differ(p, q):               // two 16-bit colours
    (y1, u1, v1) = to_yuv(p);  (y2, u2, v2) = to_yuv(q)
    return abs(y1 - y2) > 48 or abs(u1 - u2) > 7 or abs(v1 - v2) > 6
```
After:
```text
function build():                    // once: 65536 words, 256 KB; each part is 0..=255
    return [(y << 16) | (u << 8) | v for (y, u, v) in [to_yuv(p) for p in 0..65536]]
function differ(T, p, q):
    if p == q: return false          // the common case, no lookup
    a = T[p];  b = T[q]
    return (abs((a & 0xFF0000) - (b & 0xFF0000)) > (48 << 16)
         or abs((a & 0x00FF00) - (b & 0x00FF00)) > (7 << 8)
         or abs((a & 0x0000FF) - (b & 0x0000FF)) > 6)
// 3.1-3.6x in a baseline x86-64 build when 80% of pairs are equal
// slower (0.4-0.6x) where AVX-512 vectorises the arithmetic; 0.66x on 65536 random pairs
```

## snes9x-162 — Precompute linear-filter responses per input value

### Generic form
Before:
```text
function filter(pixels, kernel):
    out = array(len(pixels) + len(kernel), 0)
    for i in 0..len(pixels):
        for k in 0..len(kernel):
            out[i + k] += expand(pixels[i]) * kernel[k]
    return out
```
After:
```text
function responses(kernel):                  // once: every input value times every tap
    return [[expand(c) * t for t in kernel] for c in COLOURS]
function filter(pixels, table, taps):
    out = array(len(pixels) + taps, 0)
    for i in 0..len(pixels):
        row = table[pixels[i]]
        for k in 0..taps: out[i + k] += row[k]        // only additions
    return out
// 9.5x for 14 taps, 64 input colours and three channels packed into one 64-bit sum
// packing needs spare bits between the channels, so that no sum runs into its neighbour
```

## snes9x-163 — Fixed scale factor → constant weights, separable passes

### Generic form
Before:
```text
for y in 0..h * 4: for x in 0..w * 4:
    top    = mix(src[j][i],   src[j][i+1],   W[x mod 4])    // j = y / 4, i = x / 4
    bottom = mix(src[j+1][i], src[j+1][i+1], W[x mod 4])
    out[y][x] = mix(top, bottom, W[y mod 4])
```
After:
```text
for j in 0..h: for i in 0..w:                               // one 4x4 output block
    for k in 0..4:                                          // horizontal blends, once per column
        top[k]    = mix(src[j][i],   src[j][i+1],   W[k])
        bottom[k] = mix(src[j+1][i], src[j+1][i+1], W[k])
    for d in 0..4: for k in 0..4:
        out[4*j + d][4*i + k] = mix(top[k], bottom[k], W[d])
// clamp i+1 to w-1 and j+1 to h-1 at the edges
```
