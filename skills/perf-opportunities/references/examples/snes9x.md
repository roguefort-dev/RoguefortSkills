# Before/after examples for snes9x cards (97 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## snes9x-NNN /{p=1;print;next} /^## /{p=0} p' snes9x.md

## snes9x-002 — Account time per operation from a table, not per sub-step

### Generic form
Before:
```text
function run(op):
    for s in 0..STEPS[op]:                   // a dispatch and a time check per step
        do_step(op, s)
        clock += 1
        if clock >= next_event: handle_events()
```
After:
```text
function run(op):
    do_all_steps(op)                         // the whole operation at once
    clock += STEPS[op]                       // its cost from a table
    if clock >= next_event: handle_events()
// 1.8-2.3x for operations of 2 to 6 small steps
// events now come after the operation, up to STEPS[op] - 1 late, and never see it half done
// use it only where nothing outside can observe that; keep the stepped version as a build option
```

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

## snes9x-011 — Fix a runtime-selectable format at compile time

### Generic form
Before:
```text
UNPACK = {rgb565: unpack_565, rgb555: unpack_555}
function unpack_565(p):
    return ((p >> 11) << 19) | (((p >> 5) & 63) << 10) | ((p & 31) << 3)
function unpack_555(p):
    return (((p >> 10) & 31) << 19) | (((p >> 5) & 31) << 11) | ((p & 31) << 3)
function convert(out, src, format):
    for i in 0..length(src):
        out[i] = UNPACK[format](src[i])
```
After:
```text
FORMAT = "rgb565"                        // fixed for this build
function convert(out, src):
    for i in 0..length(src):
        p = src[i]
        if FORMAT == "rgb565":           // decided by the compiler
            out[i] = ((p >> 11) << 19) | (((p >> 5) & 63) << 10) | ((p & 31) << 3)
        else:
            out[i] = (((p >> 10) & 31) << 19) | (((p >> 5) & 31) << 11) | ((p & 31) << 3)
// timed: 2.2 to 3.3x faster with 8 pixels, 7.5 to 25x from 256 on, because the loop can use lanes
// a format in a variable that is tested in the loop was equal (0.91 to 1.13x): the compiler splits the loop
```

### Opus 05e56c4d 2008-04-10 · `libcelt/bands.c` · `compute_band_energies`
Signal: Hot loops whose stride and outer iteration count come from a runtime struct field that, in common deployments, always holds the same small value.
Source: https://github.com/xiph/opus/commit/05e56c4d (BSD-3-Clause)
Before:
```c
int i, c, B, C;
B = m->nbMdctBlocks;
C = m->nbChannels;
for (c=0;c<C;c++)
   for (i=0;i<m->nbEBands;i++)
      for (j=B*eBands[i];j<B*eBands[i+1];j++)
         maxval = MAX32(maxval, ABS32(X[j*C+c]));
```
After:
```c
#ifdef DISABLE_STEREO
#define CHANNELS(mode) (1)
#else
#define CHANNELS(mode) ((mode)->nbChannels)
#endif
int i, c;
const int C = CHANNELS(m);
for (c=0;c<C;c++)
   for (i=0;i<m->nbEBands;i++)
      for (j=eBands[i];j<eBands[i+1];j++)
         maxval = MAX32(maxval, ABS32(X[j*C+c]));
```

## snes9x-013 — Match rates exactly to skip the resampling stage

### Generic form
Before:
```text
function describe():
    return {rate: 32040.5}               // the player only takes whole rates, so it resamples
function play(player, samples):
    ratio = describe().rate / player.rate
    return resample(samples, ratio)      // interpolates every sample
```
After:
```text
RATE = 32040                             // the one constant that every part uses
function describe():
    return {rate: RATE}
function play(player, samples):
    if player.rate == RATE:
        return samples                   // differs on purpose: 16 ppm slower, nothing interpolated
    return resample(samples, RATE / player.rate)
// timed: 6 to 46x faster than interpolating each sample
// only where the receiver really accepts this rate; compare whole numbers, not almost equal ones
```

## snes9x-014 — Shape per-sample DSP code so the compiler can vectorize it

### Generic form
Before:
```text
function sample(a, b, c, d, t, tension, bias):       // in double precision; called for each channel
    m0 = ((b - a) * (1 + bias) + (c - b) * (1 - bias)) * (1 - tension) / 2
    m1 = ((c - b) * (1 + bias) + (d - c) * (1 - bias)) * (1 - tension) / 2
    t2 = t * t; t3 = t2 * t
    return (2 * t3 - 3 * t2 + 1) * b + (t3 - 2 * t2 + t) * m0 + (t3 - t2) * m1 + (3 * t2 - 2 * t3) * c
```
After:
```text
// tension and bias are always 0 here; single precision is enough for 16-bit output
function sample_pair(x, i, t, out):                  // x interleaved: both channels of frames i..i + 4
    t2 = t * t; t3 = t2 * t
    k0 = 2 * t3 - 3 * t2 + 1; k1 = (t3 - 2 * t2 + t) / 2; k2 = (t3 - t2) / 2; k3 = 3 * t2 - 2 * t3
    for ch in 0..2:                                  // two equal bodies: packed into one register
        a = x[2 * i + ch]; b = x[2 * i + 2 + ch]; c = x[2 * i + 4 + ch]; d = x[2 * i + 6 + ch]
        out[ch] = k0 * b + k1 * (c - a) + k2 * (d - b) + k3 * c
// 1.55-1.6x, clamping and position update included
// differs by rounding of the lower precision: listen, or compare with a reference
```

## snes9x-015 — Check output quality before replacing floating point with fixed point

### Generic form
Before:
```text
function choose(points):
    return hermite_16_bit                // whole numbers are faster here, so take them
```
After:
```text
function quality(f, points):             // in decibels; points: real signals, loud and quiet
    signal = 0
    noise = 0
    for p in points:
        exact = hermite_double(p)
        signal += exact * exact
        noise += (f(p) - exact) * (f(p) - exact)
    return 10 * log10(signal / noise)
function choose(points):
    for f in [hermite_16_bit, hermite_32_bit]:   // the fastest first
        if quality(f, points) >= 60:     // what the output needs
            return f
    return hermite_double
// computed for a sine at 1/30 of the full level: 51 decibels with 16 bits, 69 with 32; at full level 81 and 98, so test quiet signals too
```

## snes9x-016 — Pace a producer by nudging its rate, not by blocking

### Generic form
Before:
```text
function make_audio(ring, src):
    while ring_free(ring) < len(src):
        sleep_ms(1)                          // the whole program follows the sound card's jitter
    push_all(ring, src)
```
After:
```text
function make_audio(ring, src):              // the resampler keeps its position between calls
    middle = floor(len(ring.data) / 2)
    off = (middle - ring_used(ring)) / middle            // -1 full ... +1 empty
    ratio = 1 + (off * 0.005)                // at most 0.5%: nobody hears it
    out = resample(src, ratio)               // about ratio * len(src) samples
    push_all(ring, view(out, 0, min(len(out), ring_free(ring))))     // full: drop the rest
// simulated with a drain rate off by 0.3%: the buffer settles, no sleep, no gap in 20,000 blocks
// corrects at most 0.5% of difference; a larger one still runs into a limit
```

## snes9x-021 — Remember applied state so per-frame code can skip redundant updates

### Generic form
Before:
```text
function each_frame(a):
    if a.want_smooth != a.smooth:
        set_filter(a, a.want_smooth)     // a.smooth never changes: every frame, for ever
```
After:
```text
function each_frame(a):
    if a.want_smooth != a.smooth:
        if set_filter(a, a.want_smooth):
            a.smooth = a.want_smooth     // only if it worked
function on_device_reset(a):
    a.smooth = none                      // whatever was applied is gone
// counted: 2 instead of 3,590 calls in a minute
// the remembered state is wrong as soon as something else changes the real one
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

## snes9x-024 — Downsample early, when the extra resolution isn't needed

### Generic form
Before:
```text
function filter_line(src):                   // full width, halved by a later stage
    full = []
    prev = 0
    for x in src:
        append(full, (prev + x) >> 1)        // carries state from pixel to pixel
        prev = x
    out = []
    for i in 0..floor(len(src) / 2):
        append(out, full[2 * i + 1])
    return out
```
After:
```text
function filter_line(src):
    out = []
    for i in 0..floor(len(src) / 2):
        append(out, (src[2 * i] + src[2 * i + 1]) >> 1)      // pairs are independent
    return out
// 3.2x for 100,000 samples, and every later stage has half the data
// only when nobody shows the full width
```

## snes9x-025 — Offload scaling and colour conversion to a hardware or library path

### Generic form
Before:
```text
function show(display, image, w, h, s):  // colours of 16 bits; the window is s times as large
    out = zeros(w * s * h * s)
    for y in 0..h * s:
        for x in 0..w * s:
            out[y * w * s + x] = to_yuv(image[floor(y / s) * w + floor(x / s)])
    display.show(out, w * s, h * s)
```
After:
```text
function show(display, image, w, h, s):
    out = zeros(w * h)
    for i in 0..w * h:
        out[i] = TABLE[image[i]]
    display.show_scaled(out, w, h, w * s, h * s)         // an overlay, the GPU or a graphics library
TABLE = zeros(65536)                     // every colour, once at the start; three parts in one word
for c in 0..65536:
    TABLE[c] = to_yuv(c)
// computed at s = 3: a ninth of the pixels to convert and to send
// measured for the table: 5.9-13x over arithmetic for single colours. Against arithmetic in vectors 2.2-4.0x with
// 128 bits, but 0.57-0.88x with 256 bits: there compute; one table for each part is slower, 0.82-2.0x and 0.20-0.53x
```

## snes9x-026 — Precompute a function over the full input range of a quantized difference

### Generic form
Before:
```text
fn classify(center, values, cost) {       // values and center: 0 to 255
    let out = []
    for v in values {
        out.push(cost(v - center))        // the costly function runs for each value
    }
    return out
}
```
After:
```text
fn classify(center, values, cost) {       // cost depends on nothing but the difference
    let table = []                        // build it once and keep it for all calls
    for d in -255..=255 { table.push(cost(d)) }
    let out = []
    let base = 255 - center               // moves the smallest difference to place 0
    for v in values {
        out.push(table[base + v])
    }
    return out                            // only for a small table: a large one misses the cache
}
```

## snes9x-027 — Store snapshots as XOR deltas in a power-of-two ring buffer

### Generic form
Before:
```text
function push(now): history[count mod 64] = copy(now); count += 1        // 64 KB each
```
After:
```text
function put(i, d):                          // log: a ring of cap pairs, cap a power of two
    log[head & (cap - 1)] = (i, d); head += 1
    if head - tail > cap: tail += 1          // the oldest pair is gone
function push(last, now):                    // afterwards last equals now
    put(MARK, 0)
    for i in 0..len(now):
        d = last[i] ^ now[i]
        if d != 0: put(i, d); last[i] = now[i]
function undo(last):                         // last becomes the snapshot before
    n = head
    while n > tail and log[(n - 1) & (cap - 1)].i != MARK: n -= 1
    if n == tail: return false               // no complete step left
    for k in n..head: (i, d) = log[k & (cap - 1)]; last[i] = last[i] ^ d
    head = n - 1
    return true
// 16,384 words, 50 changed: 400 bytes per step instead of 65,536
// the time goes up: 0.2-0.4x of a plain copy, 0.4-0.5x when every word changes
```

## snes9x-029 — Force a GPU sync after present, touching as little data as possible

### Generic form
Before:
```text
function frame(gpu, input):
    s = input.read()
    gpu.draw(s)
    gpu.present()                        // returns at once; the driver may let several frames wait
```
After:
```text
function frame(gpu, input):
    s = input.read()
    gpu.draw(s)
    gpu.present()
    gpu.wait_until_idle()                // no frame waits while the next input is read
// simulated at 60 Hz with a driver that lets 2 frames wait: an input is seen after 17 instead of 50 ms
// processor and GPU no longer work at the same time; if locking is the only way to wait, lock one pixel, read-only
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

## snes9x-033 — Saturating arithmetic on packed fields within one integer (SWAR)

### Generic form
Before:
```text
function add_clamped(x, y):                  // three 5-bit channels
    r = min((x & 31) + (y & 31), 31)
    g = min(((x >> 5) & 31) + ((y >> 5) & 31), 31)
    b = min(((x >> 10) & 31) + ((y >> 10) & 31), 31)
    return r | (g << 5) | (b << 10)
```
After:
```text
function add_clamped(x, y):
    s = ((x & 0x7c1f) + (y & 0x7c1f)) | (((x & 0x3e0) + (y & 0x3e0)) << 16)   // green apart: free bit above each
    carry = s & 0x04008020                   // one bit above each channel
    s = (s | (carry - (carry >> 5))) & 0x03e07c1f      // a carry becomes 31 in its channel
    return (s | (s >> 16)) & 0x7fff
// against a clamp without branches (minimum instruction): 0.49-0.54x in arrays, 0.51-0.92x one by one
// for CPUs without a cheap minimum, or in place of compare-and-branch clamps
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

## snes9x-039 — Split heavy template instantiations across translation units

### Generic form
Before:
```text
compile("passes.cc")                   // instantiates all targets
// one job that runs for many seconds
```
After:
```text
for target in targets:                 // independent parallel jobs
  generate("passes.target.cc", "#define TARGET target",
           "#include passes.cc")
  compile("passes.target.cc", precompiled_header = "common.h")
```

## snes9x-040 — Enable link-time / whole-program optimization

### Generic form
Before:
```text
// config
release:
  compile: -O3
  link:    (default)
debug:
  compile: -O0 -g
```
After:
```text
// config
release:
  compile: -O3 -flto
  link:    -flto       // same compiler version for all objects
debug:
  compile: -O0 -g      // unchanged, for fast builds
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

## snes9x-045 — Have the producer write straight into the consumer's ring buffer

### Generic form
Before:
```text
function mix(ring, n):                       // ring.size: power of two, n <= free space
    generate(staging, 0, n)
    for i in 0..n:
        ring.data[(ring.tail + i) & (ring.size - 1)] = staging[i]
    ring.tail += n
```
After:
```text
function mix(ring, n):
    at = ring.tail & (ring.size - 1)
    first = min(n, ring.size - at)
    generate(ring.data, at, first)           // up to the end of the ring
    if n > first:
        generate(ring.data, 0, n - first)    // the rest from its start
    ring.tail += n
// 1.03x for 2,048 samples: a staging buffer in the first cache level costs almost nothing
// the gain is the buffer that disappears, with its rules for partial copies
// do not push one sample at a time with a wrap test: 0.3-0.4x, the loop no longer vectorises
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

## snes9x-049 — Stream uploads through write-only, invalidated pixel buffers

### Generic form
Before:
```text
function show(gpu, frame):               // drawn in main memory
    render(frame)
    gpu.write_from_memory(gpu.texture, frame)    // the driver copies it at once: the memory may change afterwards
```
After:
```text
function show(gpu, w, h):
    p = gpu.map(gpu.upload, "write only, old contents not needed")       // new memory if the GPU still reads the old
    render_into(p, w, h)                 // write every byte, never read: this memory is slow to read
    gpu.unmap(gpu.upload)
    gpu.write_from_buffer(gpu.texture, gpu.upload)       // the GPU fetches it later
// simulated with a GPU that is one frame behind: no wait and no copy by the processor; one copy for each frame before
// without the note about old contents, 99 of 100 frames wait for the GPU
```

## snes9x-051 — Wrap an existing buffer instead of copying into a library object

### Generic form
Before:
```text
function show(window, frame):            // frame: {pixels, w, h, stride} of the emulator
    image = new_image(frame.w, frame.h)
    for y in 0..frame.h:
        for x in 0..frame.w:
            image.pixels[y * frame.w + x] = expand(frame.pixels[y * frame.stride + x])
    draw(window, image)
```
After:
```text
function show(window, frame):            // the toolkit knows this format and the distance of the lines
    image = image_over(frame.pixels, frame.w, frame.h, frame.stride)    // no copy
    draw(window, image)                  // must be finished before the frame changes or goes away
// timed: 5 to 19x faster than converting, 2x faster than copying into a kept image
// if the window may draw later by itself, copy into a kept image instead
```

## snes9x-052 — Poll a GPU fence instead of blocking on glFinish

### Generic form
Before:
```text
function on_idle(gpu):                   // called by the loop that also handles the user interface
    draw(gpu)
    gpu.swap()
    gpu.finish()                         // the interface stands still until the GPU is idle
    return 0
```
After:
```text
function on_idle(gpu):                   // gpu.fence: none at the start; returns milliseconds until the next call
    if gpu.fence != none:
        if not gpu.is_reached(gpu.fence, 0):     // asks without waiting
            return 1                     // back to the loop; a short sleep, no spinning
        gpu.delete(gpu.fence)
        gpu.fence = none
    draw(gpu)
    gpu.swap()
    gpu.fence = gpu.make_fence()
    gpu.flush()                          // or the fence may never be reached
    return 0
// simulated with 10 ms of GPU work: the interface never stands still instead of 10 ms for each frame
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

## snes9x-058 — Fast state restore: load in place and invalidate only caches

### Generic form
Before:
```text
function load_state(m, file):
    s = parse_checked(file)              // into copies
    reset(m)                             // clears all memory
    copy_state(m, s)
```
After:
```text
function load_state(m, file, trusted):   // trusted: our own snapshot from a moment ago, same version
    if not trusted:
        s = parse_checked(file)
        reset(m)
        copy_state(m, s)
        return
    read_into(m.memory, file)            // straight to its place
    read_into(m.registers, file)
    m.tile_cache_valid = false           // all that was derived from the memory
    m.palette_valid = false
// counted: 3x fewer bytes moved
```

## snes9x-059 — Give hot, narrow access paths their own accessor

### Generic form
Before:
```text
function push(cpu, value):
    write(cpu, 0x100 + cpu.sp, value)
    cpu.sp = (cpu.sp - 1) & 255
function write(cpu, addr, value):
    if page_kind[addr >> 8] != RAM:          // devices, mirrors, cartridge
        write_special(cpu, addr, value)
        return
    cpu.ram[addr] = value
```
After:
```text
function push(cpu, value):
    cpu.ram[0x100 + cpu.sp] = value          // 0x100..0x200 is always plain memory
    cpu.sp = (cpu.sp - 1) & 255
// 2x for a push of two bytes (1.8 ns -> 0.9 ns)
// only where the address range is certain; watchpoints must hook this path as well
```

## snes9x-060 — Swap an overlay into memory on toggle instead of checking it on every read

### Generic form
Before:
```text
function read(addr):
    if addr >= 0xFFC0 and overlay_on: return overlay[addr & 63]
    return ram[addr]
```
After:
```text
function set_overlay(on):
    if on == overlay_on: return
    if on: copy(ram[0xFFC0..0x10000], hidden); copy(overlay, ram[0xFFC0..0x10000])
    else:  copy(hidden, ram[0xFFC0..0x10000])
    overlay_on = on
function read(addr): return ram[addr]
function write(addr, v):
    if addr >= 0xFFC0 and overlay_on: hidden[addr & 63] = v
    else: ram[addr] = v
// reads: 1.2-1.5x with one in eight in the window
// saving the state has to undo the swap; the original project reverted it over such a case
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

## snes9x-066 — Load and store whole words instead of assembling bytes

### Generic form
Before:
```text
function read16(p): return p[0] | (p[1] << 8)
```
After:
```text
function read16(p):
    if machine is little-endian: return load16_unaligned(p)
    return p[0] | (p[1] << 8)
// 1.6-2.2x here, where each byte also had its own bounds test
// many compilers merge the two plain loads by themselves: look at the output first
```

## snes9x-067 — Read only the section of a file that you need

### Generic form
Before:
```text
function read_block(file, wanted):           // file: {tag, size} headers, each followed by its data
    blocks = {}
    p = 0
    while p < len(file):
        size = file[p + 1]
        blocks[file[p]] = file[p + 2..p + 2 + size]        // copies every block
        p += 2 + size
    if has(blocks, wanted):
        return blocks[wanted]
    return none
```
After:
```text
function read_block(file, wanted):
    p = 0
    while p < len(file):
        size = file[p + 1]
        if file[p] == wanted:
            return file[p + 2..p + 2 + size]
        p += 2 + size                        // step over the data
    return none
// 4x for the last 57 KB of a 320 KB file in memory; more if blocks are unpacked or read from disk
// check size against the end of the file; tags are unique
```

## snes9x-068 — Grow buffers to the actual size, not a worst-case guess

### Generic form
Before:
```text
function read_all(stream):
    buf = zeroed_buffer(8 << 20)             // a guess; larger input is refused
    n = 0
    while not stream.at_end():
        n += stream.read_into(buf, n, len(buf) - n)
    return buf[0..n]
```
After:
```text
function read_all(stream):
    out = []                                 // grows by doubling
    chunk = array(4096)                      // on the stack
    while not stream.at_end():
        n = stream.read_into(chunk, 0, 4096)
        extend(out, chunk[0..n])
    return out
// 57x for 5 KB, 4x for 400 KB; the big buffer is 2x faster when 8 MB really arrive
// if the size is known, allocate exactly that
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

## snes9x-072 — Run the hot loop on a dedicated thread and send commands to it

### Generic form
Before:
```text
function start(app):
    app.ui.on_idle(run_frame)            // a menu, a resize or a slow handler stops the machine
function on_button(app, button):
    app.core.press(button)
```
After:
```text
function start(app):
    app.worker = start_thread(core_loop, app)
function on_button(app, button):         // in the thread of the user interface
    app.queue.push(core => core.press(button))   // a queue that many threads may fill
function core_loop(app):
    while app.running:
        for job in app.queue.take_all(): // between frames: only this thread touches the core
            job(app.core)
        run_frame(app.core)
// simulated with a menu that is open for 1 second: 60 instead of 0 frames in that time; the core needs no lock
// work that needs an answer must wait for the end of a frame
```

## snes9x-074 — Single-producer/single-consumer ring buffer with separate indices

### Generic form
Before:
```text
// ring[N], count shared by both threads
push(x):  while count.load(acquire) == N: wait
          ring[tail] = x; tail = (tail + 1) mod N; count.fetch_add(1, release)
pop():    while count.load(acquire) == 0: wait
          x = ring[head]; head = (head + 1) mod N; count.fetch_sub(1, release); return x
```
After:
```text
// N is a power of two; indices only grow and wrap with the word size
push(x):                                     // one producer thread
    t = tail.load(relaxed)
    if t - head.load(acquire) == N: return false             // full
    ring[t & (N - 1)] = x
    tail.store(t + 1, release)               // publishes the slot
pop():                                       // one consumer thread
    h = head.load(relaxed)
    if tail.load(acquire) == h: return none  // empty
    x = ring[h & (N - 1)]
    head.store(h + 1, release)               // hands the slot back
// two threads: 3.5-10x against the shared count, 12-17x against a mutex
// exactly one producer and one consumer
```

## snes9x-077 — Pace with an accumulating deadline, not "now + period"

### Generic form
Before:
```text
function pace(clock):                        // PERIOD: 16,639 us
    work_until = clock.last + PERIOD
    while clock_us() < work_until:
        sleep_us(500)
    clock.last = clock_us()                  // every wait is a little late, and it adds up
```
After:
```text
function pace(clock):                        // clock.due starts at the first time + PERIOD
    now = clock_us()
    if now - clock.due > 5 * PERIOD:
        clock.due = now                      // after a long stop: do not race to catch up
    while now < clock.due:
        sleep_us(min(500, clock.due - now))
        now = clock_us()
    clock.due += PERIOD                      // from the plan, not from the clock
// simulated, sleeps up to 0.2 ms late: 3,606 frames in 60 s where 3,605 are due, not 3,542
// a source that has a clock of its own, such as a sound card, needs its own pace
```

## snes9x-079 — Don't throttle when the user asked for maximum speed

### Generic form
Before:
```text
function pace(clock, mode):
    if mode.frame_rate != "automatic":
        return
    clock.wait_until(clock.next)
    clock.next += clock.period
```
After:
```text
function pace(clock, mode):
    if mode.frame_rate != "automatic" or mode.fast_forward or mode.single_step:
        clock.next = clock.now()         // or the first paced frame afterwards tries to catch up
        return
    clock.wait_until(clock.next)
    clock.next += clock.period
// simulated for frames that take 2 of 16 ms: fast forward runs 8 times as fast instead of not at all faster
```

## snes9x-081 — Bound frames in flight separately from swapchain size

### Generic form
Before:
```text
function make_frames(gpu, images):
    out = []
    for i in 0..images:                  // the driver may hand out 3 to 8 images
        append(out, gpu.new_frame_data())
    return out
function begin_frame(gpu, frames, n):
    f = frames[n % length(frames)]
    gpu.wait_for(f.fence)
    return f
```
After:
```text
function make_frames(gpu, images):
    out = []
    for i in 0..IN_FLIGHT:               // command buffers, fences and descriptors for each of them
        append(out, gpu.new_frame_data())
    return out
function begin_frame(gpu, frames, n):
    f = frames[n % IN_FLIGHT]
    gpu.wait_for(f.fence)                // the program is never more than two frames ahead
    return f
IN_FLIGHT = 2
// counted for 5 images: 2 instead of 5 sets of data, input is at most 2 instead of 5 frames old
// what belongs to an image, such as its view, is still chosen by the image's own number
```

## snes9x-083 — Choose the presentation mode for the latency goal

### Generic form
Before:
```text
function choose_mode(d, sync):
    if sync:
        return "queue"
    return "at once"                     // not every display has it
```
After:
```text
function choose_mode(d, sync):
    if sync and not d.queue_stops_when_hidden:
        return "queue"                   // each picture is shown once, in step with the display
    if not sync and has(d.modes, "at once"):
        return "at once"                 // the newest picture, with a visible cut
    if has(d.modes, "newest"):
        return "newest"                  // replaces the waiting picture and never blocks
    return "queue"                       // the only one that is always there
// simulated with 240 pictures a second at 60 Hz and room for 2: the picture shown is 2 instead of 33 ms old on average with "newest" instead of "queue"
// "newest" draws pictures that nobody sees: limit their number to save power
```

## snes9x-084 — Wait for actual presentation to keep CPU and display in lockstep

### Generic form
Before:
```text
function frame(d, input):
    d.wait_until_drawn(d.number)         // the picture may still wait for its turn on the display
    d.number += 1
    d.draw(input.read())
    d.present(d.number)
```
After:
```text
function frame(d, input):                // d.number: 0 before the first picture
    if d.can_wait_for_present and d.number > 0:
        d.wait_until_shown(d.number, 100)        // milliseconds at most: a hidden window shows nothing
    else:
        d.wait_until_drawn(d.number)
    d.number += 1
    d.draw(input.read())                 // as late as possible
    d.present(d.number)
// simulated at 60 Hz with one waiting picture: an input is seen after 17 instead of 33 ms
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

## snes9x-088 — Declare the real row alignment of uploaded pixel data

### Generic form
Before:
```text
function upload(gpu, t, words, w, h):    // 16-bit pixels, rows without gaps
    if w % 2 == 1:                       // the driver assumes that each row starts at a multiple of 4 bytes
        words = pad_rows(words, w, h)    // a copy with one more pixel in each row
    gpu.write(t, words, w, h)
```
After:
```text
function upload(gpu, t, words, w, h):
    bytes = w * 2                        // from one row to the next
    gpu.set_row_alignment(min(bytes & -bytes, 8))        // the largest power of two that divides it, 1 to 8
    gpu.write(t, words, w, h)
    gpu.set_row_alignment(4)             // what other code expects
// counted for 255 x 240 pixels: no copy instead of 122 KB
// if nobody pads and nobody says so, the picture is skewed and the driver reads past the end
```

## snes9x-089 — Copy into a persistent output image instead of wrapping foreign memory

### Generic form
Before:
```text
function show(window, frame):
    window.image = image_over(frame.pixels, frame.w, frame.h, frame.stride)
    request_drawing(window)              // draws later, when the frame may have changed or be freed
```
After:
```text
function show(window, frame):
    i = window.image
    if i == none or i.w != frame.w or i.h != frame.h:    // made once for each size
        window.image = new_image(frame.w, frame.h)
        i = window.image
    for y in 0..frame.h:
        from = y * frame.stride
        i.pixels[y * frame.w..(y + 1) * frame.w] = frame.pixels[from..from + frame.w]
    request_drawing(window)
// timed: 1.2 to 3.9x faster than copying into a new image for each frame, 2.5 to 8x than converting
// but 2x slower than drawing the frame itself: use that where drawing ends before the next frame
```

## snes9x-090 — Use a vectorised library for pixel-format conversion

### Generic form
Before:
```text
function to_planes(p, w, h, y, u, v):    // 5, 6 and 5 bits for red, green and blue
    for j in 0..h:
        for i in 0..w:
            r, g, b = split_pixel(p[j * w + i])
            y[j * w + i] = ((66 * r + 129 * g + 25 * b + 128) >> 8) + 16
            if j % 2 == 0 and i % 2 == 0:
                at = (j >> 1) * (w >> 1) + (i >> 1)
                u[at] = ((112 * b - 38 * r - 74 * g + 128) >> 8) + 128
                v[at] = ((112 * r - 94 * g - 18 * b + 128) >> 8) + 128
```
After:
```text
function to_planes(p, w, h, y, u, v):
    if HAS_LIBRARY:                      // found when the program is built
        library_convert(p, w, h, y, u, v)    // works on 8 or more pixels at once
        return
    for j in 0..h:
        for i in 0..w:
            r, g, b = split_pixel(p[j * w + i])
            y[j * w + i] = ((66 * r + 129 * g + 25 * b + 128) >> 8) + 16
            if j % 2 == 0 and i % 2 == 0:
                at = (j >> 1) * (w >> 1) + (i >> 1)
                u[at] = ((112 * b - 38 * r - 74 * g + 128) >> 8) + 128
                v[at] = ((112 * r - 94 * g - 18 * b + 128) >> 8) + 128
// timed with 8 pixels at a time in place of the library: 8x faster, same bytes for all 65,536 colours
// check that the library uses the same rounding and takes the same pixel for the colour planes
```

## snes9x-092 — Replace a huge unrolled switch with compact rules, then force inlining

### Generic form
Before:
```text
function scale_pixel(p, k):              // k: which of the 8 neighbours differ, one bit each
    return CASES[k](p)                   // 256 cases, thousands of lines from a generator
```
After:
```text
RULES = [[0x0A, 0x00, mix_both], [0x0A, 0x08, mix_left], [0x0A, 0x02, mix_up]]
function scale_pixel(p, k):              // force this to be inlined, as well as the small mix functions
    for r in RULES:                      // written out by the compiler: a few tests
        if (k & r[0]) == r[1]:
            return r[2](p)               // the first rule that fits
    return keep(p)
// counted: 3 rules and 4 small functions instead of 256 cases, with the same result for each k
// not measured: a few tests for each pixel replace one jump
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

## snes9x-094 — Loop over source blocks and reuse separable partial results

### Generic form
Before:
```text
function enlarge(src, w, h, out):            // 4 times; src has one more row and column for the edges
    for y in 0..4 * h:
        for x in 0..4 * w:
            [a, b, c, d] = decode_2x2(src, x >> 2, y >> 2)       // the same four for 16 pixels
            top = a * (4 - (x & 3)) + b * (x & 3)
            low = c * (4 - (x & 3)) + d * (x & 3)
            out[y * 4 * w + x] = top * (4 - (y & 3)) + low * (y & 3)
```
After:
```text
function enlarge(src, w, h, out):
    for sy in 0..h:
        for sx in 0..w:
            [a, b, c, d] = decode_2x2(src, sx, sy)
            for fx in 0..4:
                top = a * (4 - fx) + b * fx  // once per column of the block
                low = c * (4 - fx) + d * fx
                for fy in 0..4:
                    out[((4 * sy) + fy) * 4 * w + (4 * sx) + fx] = top * (4 - fy) + low * fy
// 2.7-3.3x for 64 x 56 pixels of three channels; for whole factors only
// the writes jump between 4 rows at a time: very wide outputs may miss the cache more often
```

## snes9x-095 — Drop to a low-frequency timer while idle

### Generic form
Before:
```text
function main_loop(m):
    while not m.quit:
        handle_events(m)
        if not m.paused:                 // paused: this loop still keeps one core busy
            run_frame(m)
```
After:
```text
function main_loop(m):
    while not m.quit:
        if m.paused:
            wait_for_event(m, 100)       // sleeps; returns after 100 ms or when there is an event
        handle_events(m)
        if not m.paused:
            run_frame(m)
// simulated, 10 seconds paused: 99 rounds instead of 999,999
```

## snes9x-097 — Poll input at a higher rate than you consume it

### Generic form
Before:
```text
POLL = 4                                 // milliseconds
function on_timer(pads, state):          // called every POLL milliseconds
    state.buttons = pads.read()
```
After:
```text
POLL = 1                                 // a pad is read in microseconds
function on_timer(pads, state):
    state.buttons = pads.read()
// computed: a press waits at most 1 instead of 4 ms for the timer, 0.5 instead of 2 on average
// reading exactly when a frame needs the state is better still, if the loop allows it
```

## snes9x-099 — Swap the whole dispatch table when a mode bit changes

### Generic form
Before:
```text
function run(op, args):
    if hooks_enabled:           // tested on every operation
        call_hook(op)
    return handlers[op](args)
```
After:
```text
function run(op, args):
    return active[op](args)     // no test

function set_hooks(on):
    for op in 0..OP_COUNT:
        active[op] = on ? hook_wrappers[op] : handlers[op]
// hook_wrappers[op] calls call_hook(op), then handlers[op]
```

## snes9x-101 — Pair every fast handler with a general fallback

### Generic form
Before:
```text
function read_word(m, a):
    if m.watch != none and overlaps(m.watch, a, 4):
        report(m, a)
    if a % 4 != 0:
        return read_bytes(m, a, 4)
    return m.words[a / 4]
function step(m, op):
    HANDLERS[op.code](m, op)             // each handler has these tests inside
```
After:
```text
function fast_read_word(m, a):           // no watch, and the program is known to be aligned
    return m.words[a / 4]
function run(m, ops):
    table = FAST_HANDLERS                // made from the same source as the general ones
    if m.watch != none or m.may_be_unaligned:
        table = HANDLERS
    for op in ops:                       // leave when m.watch is set, and choose again
        table[op.code](m, op)
// timed, memory reads: a table chosen once for a run 1.1 to 1.6x faster, chosen again for each
// access between 0.85 and 1.3x
// two versions of each handler must not drift apart: generate both from one text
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

## snes9x-109 — Separate read and write translation tables

### Generic form
Before:
```text
function write(addr, v):
    p = addr >> 12
    if read_only[p]: return
    if page[p] != NONE: page[p][addr & 4095] = v
```
After:
```text
// write_page[p] is NONE for read-only and for unmapped pages; read_page[p] still points at the data
function write(addr, v):
    p = write_page[addr >> 12]
    if p != NONE: p[addr & 4095] = v
// 1.3-1.55x for random pages, 1.5x for one RAM page
// both tables have to change together when a page is mapped anew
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

## snes9x-112 — Merge two narrow accesses when no boundary is crossed

### Generic form
Before:
```text
function read16(addr): return read8(addr) | (read8(addr + 1) << 8)       // two page lookups
```
After:
```text
function read16(addr):
    if (addr & 4095) != 4095:                // both bytes on one page
        p = page[(addr >> 12) & 15]
        return load16_little_endian(p + (addr & 4095))
    return read8(addr) | (read8(addr + 1) << 8)
// 1.0-1.1x with plain page tables, where the second lookup comes almost free
// expect more when read8() is a real call or has handlers to test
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

## snes9x-116 — Interleave co-processors in bounded bursts

### Generic form
Before:
```text
function run_both(a, b, until):
    while a.time < until:
        run_one(a)
        while b.time < a.time:
            run_one(b)                      // from one processor to the other after each instruction
```
After:
```text
function run_both(a, b, until):          // when a touches something shared: sync(b, a.time) first
    while a.time < until:
        stop = min(a.time + BURST, until)
        while a.time < stop:
            run_one(a)
        sync(b, a.time)
function sync(b, t):
    while b.time < t:
        run_one(b)
// counted, BURST of 64 cycles, 1 access to shared memory in 100 instructions: 16x fewer switches,
// and the same result
```

## snes9x-118 — Compile one source file twice with renamed symbols

### Generic form
Before:
```text
function step(cpu, n):                   // cpu: a pointer to the state of the first or the second processor
    for i in 0..n:
        op = cpu.code[cpu.pc & 255]
        cpu.pc += 1
        cpu.sum = (cpu.sum * 3 + op) & 0xFFFF
```
After:
```text
// the file "engine"; the state has a fixed address, no pointer is needed
CPU = new_state()
function step(n):
    for i in 0..n:
        op = CPU.code[CPU.pc & 255]
        CPU.pc += 1
        CPU.sum = (CPU.sum * 3 + op) & 0xFFFF
// the file for the first processor:   include "engine"
// the file for the second processor:  rename CPU to SECOND_CPU and step to second_step, then include "engine"
// measured with a small interpreter on x86-64: 1.0 to 1.1x if 4 instructions run in turn, 0.98 to 1.7x if 100 or 2,000 do: often no gain
// the code is there twice; a third processor, or a number known only at run time, needs the pointer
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

## snes9x-131 — Whole-value lookup tables for awkward per-channel ops

### Generic form
Before:
```text
function dim(pixels, level):             // level 0 to 15; 5, 6 and 5 bits for red, green and blue
    for i in 0..length(pixels):
        p = pixels[i]
        r = floor((p >> 11) * level / 15)
        g = floor(((p >> 5) & 63) * level / 15)
        b = floor((p & 31) * level / 15)
        pixels[i] = (r << 11) | (g << 5) | b
```
After:
```text
DIMMED = zeros(65536)
MADE_FOR = -1
function dim(pixels, level):
    if level != MADE_FOR:                // the level changes rarely, the pixels always
        for p in 0..65536:
            r = floor((p >> 11) * level / 15)
            g = floor(((p >> 5) & 63) * level / 15)
            DIMMED[p] = (r << 11) | (g << 5) | floor((p & 31) * level / 15)
        MADE_FOR = level
    for i in 0..length(pixels):
        pixels[i] = DIMMED[pixels[i]]
// timed, table ready: 2.3x faster in a build for any processor, but 0.6x with wide lanes; a level that
// changes every 65,536 pixels loses (0.7x)
// for simple sums of two pixels the arithmetic was 8 to 14x faster than tables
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

## snes9x-138 — Skip passes whose output cannot be seen

### Generic form
Before:
```text
function draw_frame(f):
    for l in f.layers:                   // from back to front
        draw_layer(f, l)
    blend_effects(f)
```
After:
```text
function draw_frame(f):
    if f.will_be_dropped:
        return
    first = 0
    for i in 0..len(f.layers):
        if f.layers[i].covers_all and f.layers[i].alpha == 1:
            first = i                    // everything behind it is hidden
    for i in first..len(f.layers):
        if f.layers[i].alpha > 0:
            draw_layer(f, f.layers[i])
    if f.effect_strength > 0:
        blend_effects(f)
// counted, random frames, 30% of them dropped: 61% fewer passes, the same pictures
```

## snes9x-139 — Specialize bulk transfers by destination

### Generic form
Before:
```text
function transfer(m, from, to, n):
    for i in 0..n:
        x = read(m, from + i)            // where does it lie? asked for each byte
        if to >= 65536:
            write(m, to, x)              // a device: always the same address
        else:
            write(m, to + i, x)
```
After:
```text
function transfer(m, from, to, n):
    if to < 65536 and to + n <= 65536 and from + n <= length(m.rom):
        put(m.ram, to, slice(m.rom, from, from + n))
        return
    if to >= 65536 and from + n <= length(m.rom):
        for i in from..from + n:
            m.port(m.rom[i])             // each byte has an effect, in order
        return
    for i in 0..n:                       // everything else, slowly
        x = read(m, from + i)
        if to >= 65536:
            write(m, to, x)
        else:
            write(m, to + i, x)
// timed with 64 to 2,000 bytes, a quarter of them to a device: 10 to 11x faster
```

## snes9x-140 — Resumable unrolled loops via switch-into-loop

### Generic form
Before:
```text
function run(m, xs):                      // a cycle of four steps; m.step survives between calls
    for x in xs:
        do_step(m, m.step, x)             // dispatch on the step number
        m.step = (m.step + 1) % 4
```
After:
```text
function run(m, xs):
    i = 0; n = len(xs)
    while m.step != 0 and i < n:          // in C: a switch that jumps into the unrolled loop
        do_step(m, m.step, xs[i]); m.step = (m.step + 1) & 3; i += 1
    while i + 4 <= n:
        do_step(m, 0, xs[i]); do_step(m, 1, xs[i + 1])      // step known: written out in place
        do_step(m, 2, xs[i + 2]); do_step(m, 3, xs[i + 3])
        i += 4
    while i < n:
        do_step(m, m.step, xs[i]); m.step += 1; i += 1
// runs of 64 steps: 2.5-4.4x; runs of 3 steps: 1.15-1.38x
```

## snes9x-141 — Cache resolved pointers across repeated small transfers

### Generic form
Before:
```text
function sum(addr, n):
    for i in 0..n: s = s * 31 + read8(addr + i)      // finds the page again for each byte
```
After:
```text
function sum(addr, n):
    while n > 0:
        k = min(n, 4096 - (addr & 4095))     // up to the end of this page
        p = page[(addr >> 12) & 15] + (addr & 4095)
        for i in 0..k: s = s * 31 + p[i]
        addr += k; n -= k
// 1.3-1.9x for 64 bytes, 1.1-1.7x for 20,000, 1.1x for 4
// drop the pointer when the mapping can change during the walk
```

## snes9x-142 — Decompress a whole block up front, then stream from the buffer

### Generic form
Before:
```text
function next_byte():                        // called by the consumer for every byte
    if run_left == 0: (run_value, run_left) = decode_next_run()
    run_left -= 1
    return run_value
```
After:
```text
buffer = allocate(range_length)
decode_all(source, buffer)                   // one tight loop for the whole range
pos = 0
// the consumer reads buffer[pos], pos += 1, with pos < range_length
// 3.7-3.8x for 64 KB read in full
// wasteful when only a small part is read, and the buffer holds the whole range
```

## snes9x-143 — Chunked on-demand decoding into a power-of-two ring

### Generic form
Before:
```text
function next_byte():
    return decode_one_byte()                 // decoder state is loaded and stored per byte
```
After:
```text
SIZE = 64                                    // power of two
ring[SIZE]
rd = 0; wr = 0                               // only grow; the mask picks the slot
function next_byte():
    if rd == wr:
        for k in 0..SIZE: ring[(wr + k) & (SIZE - 1)] = decode_one_byte()     // inlined
        wr += SIZE
    v = ring[rd & (SIZE - 1)]
    rd += 1
    return v
// 1.6x
// decodes up to 63 bytes too many, so the decoder must give padding at the end of the stream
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

## snes9x-145 — Fold prefix state into the dispatch index

### Generic form
Before:
```text
function step(op):
    if op == PREFIX: prefixed = true; return
    if prefixed: extended[op]()           // a branch on the prefix for each instruction
    else: normal[op]()
    prefixed = false
```
After:
```text
// table = normal followed by extended, 256 entries each; prefix is 0 or 256
function step(op):
    if op == PREFIX: prefix = 256; return
    table[prefix | op]()
    prefix = 0
// 1.09-1.10x with a prefix before every fourth instruction, in random order
// two prefix bits: four tables in a row, still one indexed call
```

## snes9x-146 — Patch the dispatch table when configuration changes

### Generic form
Before:
```text
function plot(cpu, x):
    if cpu.high_depth:                       // decoded for each plotted pixel
        return PLOT[2](cpu, x)
    return PLOT[min(cpu.mode, 2)](cpu, x)
function step(cpu, table, op, x):
    return table[op](cpu, x)                 // table[PLOT_OP] = plot
function write_mode(cpu, table, mode, high_depth):
    cpu.mode = mode
    cpu.high_depth = high_depth
```
After:
```text
function step(cpu, table, op, x):
    return table[op](cpu, x)
function write_mode(cpu, table, mode, high_depth):   // also called once at reset
    cpu.mode = mode
    cpu.high_depth = high_depth
    k = min(mode, 2)
    if high_depth:
        k = 2
    table[PLOT_OP] = PLOT[k]                 // the dispatch goes straight to the right routine
// 0.95-1.2x with one saved predictable jump; pays when the decode is long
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

## snes9x-161 — Exploit symmetry: one kernel, permuted inputs

### Generic form
Before:
```text
function draw_corners(n, out):           // n: the 9 pixels around, row by row; out: 2 x 2 pixels
    out[0] = n[4]
    if n[3] == n[1] and n[3] != n[7] and n[1] != n[5]:
        out[0] = n[3]
    out[1] = n[4]
    if n[1] == n[5] and n[1] != n[3] and n[5] != n[7]:
        out[1] = n[5]
    out[2] = n[4]
    if n[7] == n[3] and n[7] != n[5] and n[3] != n[1]:
        out[2] = n[7]
    out[3] = n[4]
    if n[5] == n[7] and n[5] != n[1] and n[7] != n[3]:
        out[3] = n[7]
```
After:
```text
function draw_corners(n, out):
    out[0] = corner(n[4], n[3], n[1], n[7], n[5])
    out[1] = corner(n[4], n[5], n[1], n[7], n[3])        // left and right exchanged
    out[2] = corner(n[4], n[3], n[7], n[1], n[5])        // above and below exchanged
    out[3] = corner(n[4], n[5], n[7], n[1], n[3])
function corner(mid, side, above, below, other):
    if side == above and side != below and above != other:
        return side
    return mid
// counted: 1 rule to test and to vectorize instead of 4 (here 4x less code for it); with hundreds of
// lines for each corner the smaller code also stays in the instruction cache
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

## snes9x-164 — Data-parallel post-processing by horizontal bands

### Generic form
Before:
```text
filter(src, dst, 0, height)                  // each output row reads rows y - 1, y, y + 1 of src
```
After:
```text
// persistent pool of T threads
rows = ceil_div(height, T)
parallel for t in 0..T:
    y0 = min(t * rows, height)
    y1 = min(y0 + rows, height)
    filter(src, dst, y0, y1)                 // clamps neighbours to the image, not to the band
wait for all
// 320x200, cheap filter: 2.5-2.7x on 4 threads, 3.4-4.9x on 12; 1080p, heavy filter: 4-4.8x and 7-8x
// starting new threads per frame loses: 0.01-0.17x at 320x200, 0.3-0.75x at 1080p with the cheap filter
// src and dst must be different buffers
```

## snes9x-165 — Optional hand-written assembly backends behind build flags

### Generic form
Before:
```text
build:
    compile kernel from intrinsics with the user's compiler
    # speed depends on that compiler; an old one stops the build
```
After:
```text
build:
    if target has checked-in assembly and the assembler accepts it:
        assemble kernel
    else:
        print a warning
        compile the equivalent portable source
test:
    run both versions against the same reference results
```
