# Before/after examples for mgba cards (135 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## mgba-NNN /{p=1;print;next} /^## /{p=0} p' mgba.md

## mgba-001 — Dispatch through a small table keyed on the opcode bits that matter

### Generic form
Before:
```text
function execute(cpu, op):
    if (op >> 13) == 0: shift_or_add(cpu, op)        // decodes further inside
    else if (op >> 13) == 1: immediate(cpu, op)
    else if (op >> 12) == 4: load(cpu, op)
    else: other(cpu, op)
```
After:
```text
function build_table():                      // once
    table = array(256, null)
    for k in 0..256: table[k] = handler_for(k << 8)      // already specialised for these bits
    return table
function execute(table, cpu, op):
    table[op >> 8](cpu, op)                  // 16-bit instructions: the top 8 bits decide
// 1.27-1.39x for random instructions, against 1.09-1.19x for a table over all 65,536 values
// 0.77-0.91x for a short loop of 7 instructions, whose branches the CPU has learned
```

## mgba-002 — Hard-code the dominant case and check it first

### Generic form
Before:
```text
function draw_line(gpu, out):
    for x in 0..240:
        out[x] = gpu.fetch_pixel(gpu, x)     // indirect call; the mode decides the function
```
After:
```text
function draw_line(gpu, out):
    if gpu.mode == 3:                        // nearly every line: a loop of its own
        row = gpu.row
        for x in 0..240:
            out[x] = expand_colour(row[x])
        return
    for x in 0..240:
        out[x] = gpu.fetch_pixel(gpu, x)
// 2.3-2.5x per pixel in the usual mode
// check which mode dominates with real programs; the special loop must stay in step with the general one
```

## mgba-003 — Cache a direct pointer to the current partition

### Generic form
Before:
```text
function load(m, addr):
    region = select_region(m, addr >> 24)    // a switch over 8 regions
    return region.data[addr & (region.size - 1)]           // sizes are powers of two
```
After:
```text
function load(m, addr):
    if (addr >> 24) != m.active_id:          // starts as an id that no address has
        m.active_id = addr >> 24
        region = select_region(m, m.active_id)
        m.active_data = region.data
        m.active_mask = region.size - 1
    return m.active_data[addr & m.active_mask]
// 3-4.5x when 90 to 99.9% of the accesses stay in the region of the last one
// about a tie (1.0-1.1x) at random; remapping a region must reset active_id
```

## mgba-004 — Inline the step and unswitch the hot loop

### Generic form
Before:
```text
function run(v, mode):
    acc = 0
    for x in v:
        acc = step(mode, acc, x)          // a call that tests the mode again
        if ends_mode(x): mode = 1 - mode
    return acc
```
After:
```text
function run(v, mode):
    acc = 0; i = 0
    while i < len(v):
        end = len(v)
        if mode == 0:
            while i < end:                // a loop per mode, its step written out
                acc = (acc + v[i]) & 0xffffff
                if ends_mode(v[i]): mode = 1; end = i + 1      // the bound ends this loop
                i += 1
        else:
            while i < end:
                acc = acc ^ v[i]
                if ends_mode(v[i]): mode = 0; end = i + 1
                i += 1
    return acc
// mode changes about every 1,000 steps: 3.5-4.2x over the call per step
// writing the step into one loop gives most of it (3.1-3.7x); the split adds 1.13x
```

## mgba-005 — Schedule by next deadline instead of ticking everything

### Generic form
Before:
```text
for each tick:
    work()
    for e in events:                     // every timer, every tick
        if e.time == now: fire(e);  e.time += e.period
```
After:
```text
next = min(e.time for e in events)
for each tick:
    work()
    if now == next:
        for e in events:
            if e.time == now: fire(e);  e.time += e.period
        next = min(e.time for e in events)
// also recompute next when an event is added or moved
```

## mgba-007 — Keep a lookahead register instead of re-fetching

### Generic form
Before:
```text
while running:
    op = bus.read32(pc)                      // indirect call through the memory map
    next = bus.read32(pc + 4)                // the same word is read again in the next step
    pc += 4
    execute(op, next)
```
After:
```text
op = bus.read32(pc)
while running:
    next = bus.read32(pc + 4)
    pc += 4
    execute(op, next)
    if jumped: op = bus.read32(pc)           // a jump makes the kept word useless
    else: op = next
// 1.6-1.8x; one read per step instead of two
// reads must have no side effects; a write to the kept address does not reach it: wanted here
// (the hardware prefetches too), but refetch where the new value has to be seen
```

## mgba-009 — Normalize switch keys into a dense range

### Generic form
Before:
```text
function f(addr):                    // sparse register addresses, 4 apart
    if addr == 0x100: return "a"
    if addr == 0x104: return "b"
    if addr == 0x108: return "c"
    if addr == 0x10C: return "d"
    return "other"
```
After:
```text
function f(addr):                    // unsigned 32-bit
    k = rotate_right_32(u32(addr - 0x100), 2)      // 0, 1, 2, ...; unaligned addresses become huge
    switch k:                        // one range check and one table jump
        case 0: return "a"
        case 1: return "b"
        case 2: return "c"
        case 3: return "d"
    return "other"
// many compilers do this themselves: no gain in a baseline x86-64 build
// 4-19x with 10 cases where dense keys let the loop vectorise
```

## mgba-010 — Batch operations that share a dispatch decision

### Generic form
Before:
```text
for x in batch:
    kind = classify(current)              // the same answer for the whole batch
    if kind == 0: acc += x
    else if kind == 1: acc = acc ^ x
    else: acc -= x
```
After:
```text
function apply(batch, kind, acc):         // kind = classify(current), asked once
    if kind == 0:
        for x in batch: acc += x          // each loop is simple enough to use vector registers
    else if kind == 1:
        for x in batch: acc = acc ^ x
    else:
        for x in batch: acc -= x
    return acc
// batches of 256: 7.9x, 28x in a native build; batches of 4: 1.5-1.8x
```

## mgba-011 — Count bits with SWAR arithmetic and check what intrinsics compile to

### Generic form
Before:
```text
function f(x):                       // set bits in a 32-bit word
    n = 0
    while x != 0:
        n += x & 1
        x = x >> 1
    return n
```
After:
```text
function f(x):
    x = x - ((x >> 1) & 0x55555555)                        // sums of 2 bits
    x = (x & 0x33333333) + ((x >> 2) & 0x33333333)         // of 4
    x = (x + (x >> 4)) & 0x0f0f0f0f                        // of 8
    return ((x * 0x01010101) & 0xffffffff) >> 24           // top byte = sum of the four
// no branches, so random data costs nothing extra; 6.5-9x one word at a time, 18-22x vectorised
// the compiler's builtin was exactly as fast, with and without a popcount instruction
// use this only where the builtin becomes a library call
```

## mgba-013 — Put the sort key in a value's top bits so ordering is one compare

### Generic form
Before:
```text
// layer[k][x] = {priority, colour}; lower priority numbers are in front
for x in 0..w:
    best = {255, 0}
    for k in 0..layers:
        if layer[k][x].priority < best.priority: best = layer[k][x]
    out[x] = best.colour
```
After:
```text
// layer[k][x] = (priority << 16) | colour, one 32-bit word; no two layers share a priority
for x in 0..w:
    best = 0xFFFFFFFF
    for k in 0..layers: best = min(best, layer[k][x])
    out[x] = best & 0xFFFF
// 1.4-1.8x for 4 layers and 1,024 pixels
// with equal priorities the colour would decide: put the layer number below the priority
```

## mgba-014 — Work at the data's natural block size and skip empty blocks

### Generic form
Before:
```text
function draw(line, packed, palette):        // eight 4-bit pixels per word, 0 is transparent
    for i in 0..8 * len(packed):
        v = (packed[i >> 3] >> (4 * (i & 7))) & 15
        if v != 0: line[i] = palette[v]
    return line
```
After:
```text
function draw(line, packed, palette):
    for k in 0..len(packed):
        w = packed[k]                        // one load for eight pixels
        if w == 0: continue                  // all eight are transparent
        for i in 0..8:                       // written out by hand, or unrolled
            v = w & 15
            if v != 0: line[8 * k + i] = palette[v]
            w = w >> 4
    return line
// 3.7-4.1x when 80% of the words are empty
// 2.8-2.9x when none are
```

## mgba-016 — Transform at write time, not read time

### Generic form
Before:
```text
write_palette(i, c): palette[i] = c
draw():
    for p in pixels: out[p] = to_host(brighten(palette[index[p]], level))
```
After:
```text
write_palette(i, c):
    palette[i] = c
    ready[i] = to_host(brighten(c, level))
write_level(l):
    level = l
    for i in palette: ready[i] = to_host(brighten(palette[i], l))
draw():
    for p in pixels: out[p] = ready[index[p]]
// loses when entries are written more often than they are read
```

## mgba-017 — Pre-offset base pointers and hoist invariants into locals

### Generic form
Before:
```text
function draw_line(s, y, out):
    x = 0
    while x < s.end:
        i = s.vram[s.screen_base + y * 256 + x] & 15
        out[x] = s.palette[s.palette_row * 16 + i]
        x += 1
```
After:
```text
function draw_line(s, y, out):
    end = s.end                              // stores to out can no longer force a reload
    row = s.palette_row * 16
    base = s.screen_base + y * 256
    vram = s.vram
    palette = s.palette
    x = 0
    while x < end:
        out[x] = palette[row + (vram[base + x] & 15)]
        x += 1
// 1.0x in unchecked code, where an optimising compiler hoists all of this by itself
// 1.7x with bounds checks, when the row is taken as a slice of 16 so that no index needs a check
```

## mgba-018 — Rebuild lazily on read with a dirty flag, then cull early

### Generic form
Before:
```text
function draw_line(sprites, y):              // 128 packed sprites
    for s in sprites:
        d = decode(s)
        if d.enabled and y >= d.top and y < d.bottom: draw(d)
```
After:
```text
function write(m, i, v):
    m.sprites[i] = v
    m.stale = true
function draw_line(m, y):
    if m.stale:
        m.list = []
        for s in m.sprites:
            d = decode(s)
            if d.enabled: m.list.append(d)
        m.stale = false
    for d in m.list:
        if y >= d.top and y < d.bottom: draw(d)
// 1.7-2.4x when all writes come before the 160 lines of a frame, whether 1 or 128 of them
// loses (0.26-0.43x) when a write falls between every two lines
```

## mgba-019 — Step linear functions by their delta (strength reduction)

### Generic form
Before:
```text
for i in 0..n:
    out[i] = (base + step*i) >> 16
```
After:
```text
acc = base
for i in 0..n:
    out[i] = acc >> 16
    acc += step
```

## mgba-020 — Composite in a small hot scratch buffer, then copy out once

### Generic form
Before:
```text
fill(frame, 0)
for k in 0..layers:
    for y in 0..h: blend(frame.row(y), k)    // reads and writes the whole frame per layer
```
After:
```text
for y in 0..h:
    fill(line, 0)                            // one row that stays in cache
    for k in 0..layers: blend(line, k)
    copy(line, frame.row(y))
// 4 layers: 1.2-1.7x for 3840 x 2160
// 0.6-0.9x for 256 x 192, which fits in the cache anyway, so that the copy is extra work
```

## mgba-021 — SWAR: one multiply blends several packed fields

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
sa = (a & 0xF81F) | ((a & 0x07E0) << 16)   // move green up, leaving guard bits
sb = (b & 0xF81F) | ((b & 0x07E0) << 16)
m  = ((sa*wa + sb*wb) >> 4) & 0x07E0F81F    // one multiply-add blends all channels
out = low16(m | (m >> 16))
```

## mgba-022 — Own your bit layout: mask instead of extract, and shrink bulk records

### Generic form
Before:
```text
function is_flipped(map):                    // bit 10 of a 16-bit word
    flip = (map >> 10) & 1
    return flip == 1
```
After:
```text
function is_flipped(map):
    return (map & 0x400) != 0
// 1.0x for the test: compilers already turn the shift into a mask
// 1.0x (baseline) to 3.9x (native vectors) for 4,096 bulk records whose 12 small fields took 1 byte each, not 4
```

## mgba-025 — Map files copy-on-write instead of reading and copying them

### Generic form
Before:
```text
function load_image(path):
    file = read_file(path)
    work = copy(file)                    // the program patches a few places, the original stays
    return {original: file, work: work}
```
After:
```text
function load_image(path):
    f = open(path)
    return {original: map_file(f, read_only),
            work: map_file(f, private_copy)}    // the system copies a page at the first write to it
// timed, 1% of the pages of a cached file are used: 10-42x faster to get than a full copy; memory
// grows only by the pages that are written
// if most pages are read or written anyway, reading into memory is 1.2-2.7x faster
```

## mgba-026 — Store intermediates at the consumer's precision

### Generic form
Before:
```text
function render(src, line):                  // line: 32 bits per pixel
    for x in 0..len(src):
        line[x] = to_rgb888(src[x])
function show(line, out):                    // the screen has 16 bits per pixel
    for x in 0..len(line):
        out[x] = rgb888_to_565(line[x])
```
After:
```text
function render(src, line):                  // line: 16 bits per pixel, as the screen wants it
    for x in 0..len(src):
        line[x] = to_rgb565(src[x])
function show(line, out):
    copy_words(out, line)
// 1.1-1.2x for 262,144 pixels in vectorised loops, with a buffer 4 times smaller; more when memory is slow
// not when blending in between needs the extra bits: rounding would add up
```

## mgba-027 — Gate periodic updates on liveness and use infinite-deadline sentinels

### Generic form
Before:
```text
function tick(now):
    for u in units:
        if u.enabled and now >= u.due: u.due += u.period; run(u)
```
After:
```text
const NEVER = the largest time
// disabling a unit: u.due = NEVER; enabling: u.due = now + u.period; after both: next = smallest due
function tick(now):
    if now < next: return                    // one comparison for all units
    for u in units:
        if now >= u.due: u.due += u.period; run(u)
    next = smallest u.due over units         // NEVER when all are off
// 2,000 ticks, 8 units: 11x with one enabled, 7.4-7.9x with all, periods of 100 to 370
// never add to NEVER: it would wrap around to a time that has passed
```

## mgba-029 — Decouple simulation from presentation and drop frames

### Generic form
Before:
```text
function run(machine, screen, frames):
    for i in 0..frames:
        poll_input(machine)
        picture = machine.run_frame(true)
        screen.show(picture)
```
After:
```text
function run(machine, screen, frames):   // screen.due(): time for a new picture?
    for i in 0..frames:
        shown = screen.due()             // decided before the frame, no lock needed
        if shown:
            poll_input(machine)
        picture = machine.run_frame(shown)       // the machine's state is the same without drawing
        if shown:
            screen.show(picture)
// counted at four times the normal speed: a quarter of the pictures is drawn
// drawing must not change the state that the program can read; input is seen once per picture
```

## mgba-030 — Filter at the source so disabled logging and checks cost nothing

### Generic form
Before:
```text
function log(level, text):
    if level <= max_level: write(text)
log(DEBUG, format("reg {:x} <- {}", r, v))   // formats, then throws the text away
```
After:
```text
if DEBUG <= max_level:                       // tested where the call stands
    log(DEBUG, format("reg {:x} <- {}", r, v))
// a disabled line costs under 1 ns instead of 44 ns and an allocation
// a macro or a lazy argument keeps the test out of sight; arguments with side effects now run only sometimes
```

## mgba-034 — Prove a busy-wait is side-effect-free, then sleep to the next event

### Generic form
Before:
```text
function run(m, end):
    while m.time < end:
        step(m)                          // also the millionth look at a flag that is still 0
        fire_events(m)
```
After:
```text
function run(m, end):
    while m.time < end:
        from = m.pc
        step(m)
        fire_events(m)
        if m.pc < from and is_idle_loop(m, m.pc, from):
            r = m.idle[m.pc]
            rest = min(m.next_event, end) - m.time
            if r.events == m.events and rest > 0:    // the last whole round saw no event either
                m.time += floor(rest / r.cost) * r.cost    // whole rounds: it ends where it would
                fire_events(m)           // counts them in m.events
            r.events = m.events
function is_idle_loop(m, first, last):
    r = m.idle[first]
    if r == none or r.last != last:
        r = {last: last, events: none, cost: 0, ok: last - first < MAX_LENGTH}
        for i in first..=last:           // no store, no branch but the last, no count in a register,
            r.ok = r.ok and is_harmless(m.code[i])    // no read of something that changes with time
            r.cost += m.code[i].cost
        m.idle[first] = r                // forget it when the code changes
    return r.ok
// counted, a program that waits half of the time: 228,474 instead of 423,006 instructions, with the
// same state at the end
// the last instruction is a branch back whose test reads the flag; a loop that counts its rounds,
// or reads a clock, must not be skipped
```

## mgba-037 — Coalesce writes with a coarse dirty bitmap

### Generic form
Before:
```text
on write(i, v):
    src[i] = v
on sync():
    copy dst[0..n] = src[0..n]
```
After:
```text
on write(i, v):
    src[i] = v
    dirty_bits |= 1 << (i / BLOCK)
on sync():
    while dirty_bits != 0:
        b = lowest_set_bit(dirty_bits); clear it
        copy dst[block b] = src[block b]
// slower than one full copy when nearly every block is dirty
```

## mgba-038 — Wake consumers per batch, not per item

### Generic form
Before:
```text
for i in 0..n:
    publish(item[i])
    signal(consumer)
```
After:
```text
for i in 0..n:
    publish(item[i])
    if i mod 16 == 15 or i == n-1:   // always signal after the last one
        signal(consumer)
// the consumer drains everything published on each wake-up
```

## mgba-039 — Handlers should catch up on everything that is due

### Generic form
Before:
```text
function on_timer(t, queue, now):            // now can be many periods after t.due
    t.fired += 1
    t.due += t.period
    schedule(queue, t.due, t)                // already late: comes back through the queue at once
```
After:
```text
function on_timer(t, queue, now):
    loop:
        t.fired += 1
        t.due += t.period                    // period > 0
        if t.due > now:
            break
    schedule(queue, t.due, t)
// 26x when 50 periods are due and 16 other events wait in the queue, one compare more when on time
// if other events may fall between two periods, stop at the first of them: min(now, next event)
```

## mgba-041 — Take the instrumented path only when instrumentation is on, and use arrays, not lists

### Generic form
Before:
```text
function run(cpu, n):
    repeat n times:
        p = cpu.breakpoints                  // linked list, walked before every instruction
        while p != none:
            if p.address == cpu.pc:
                return "break"
            p = p.next
        step(cpu)
    return "done"
```
After:
```text
function run(cpu, n):
    if len(cpu.breakpoints) == 0:            // array of addresses
        repeat n times:
            step(cpu)
        return "done"
    repeat n times:
        for a in cpu.breakpoints:
            if a == cpu.pc:
                return "break"
        step(cpu)
    return "done"
// array instead of list: 1.1-1.2x for a set of 8, 2.5-3.9x for 200
// without breakpoints the test per instruction is gone completely
```

## mgba-044 — Power-of-two range checks as masks; replicate bits by doubling

### Generic form
Before:
```text
function fill(x):                    // repeat a 4-bit value through 64 bits
    v = 0
    for i in 0..16:
        v = v | (x << (4 * i))
    return v
```
After:
```text
function fill(x):                    // x below 16, unsigned 64-bit
    v = x | (x << 4)                 // each step doubles the span
    v = v | (v << 8)
    v = v | (v << 16)
    return v | (v << 32)
// 2.3-3.1x; x * 0x1111111111111111 gave 3.7-3.8x where a 64-bit multiply is fast
```

## mgba-045 — Fewer specialised handlers can beat more: mind the I-cache

### Generic form
Before:
```text
function run(ops, s):
    for op in ops:
        SPECIAL[op.code * 256 + op.operand](s)   // one function for each operand: 500 KB of code
```
After:
```text
function run(ops, s):
    for op in ops:
        GENERAL[op.code](s, op.operand)          // reads the operand while it runs
// timed, about 60 instructions each: 6.8 to 7.8 instead of 9.5 to 10 ns with 1,024 operands in
// use, 6.9 to 7.6 instead of 8.3 to 9.2 with 256, 5.7 to 6 instead of 6.6 to 7 with 8. With 64
// the special ones were up to 10% faster. Measure again if a known operand removes most of the
// work
```

## mgba-046 — Hot interfaces should return native width; transform at the call site

### Generic form
Before:
```text
function load(memory, address, kind):    // five functions behind pointers, one for each kind
    return memory.loaders[kind](address)
```
After:
```text
function load_byte(memory, address):     // three pointers: 8, 16 and 32 bits; the result is a full register
    return memory.load8(address)
function load_signed_byte(memory, address):
    return (memory.load8(address) << 24) >> 24   // where it is used: one instruction
function load_signed_half(memory, address):
    return (memory.load16(address) << 16) >> 16
// counted: 3 instead of 5 functions for each memory area to write and to predict
```

## mgba-047 — Explicit shift/mask flags instead of compiler bitfields

### Generic form
Before:
```text
struct Options:
    type: byte; align: byte; sign: byte
    alternate: bool; localized: bool; fill: 4 bytes
opts = Options{0, 0, 0, false, false, " "}     // several stores
```
After:
```text
struct Options:
    bits: u32                        // type 0..3, align 3..6, sign 6..8, ...
    fill: 4 bytes
fn align(o):        return (o.bits >> 3) & 7
fn set_align(o, a): o.bits = (o.bits & ~(7 << 3)) | (a << 3)
opts = Options{DEFAULT_BITS, " "}              // two stores
```

## mgba-048 — Cheapest decisive test first; clamp rare limits after the loop

### Generic form
Before:
```text
function match_length(a, b, limit):       // the inputs differ at the latest at their sentinels
    i = 0
    while i < limit and a[i] == b[i]: i += 1
    return i
```
After:
```text
function match_length(a, b, limit):
    i = 0
    while a[i] == b[i]: i += 1            // must stop by itself inside both buffers
    return min(i, limit)                  // the rare limit, applied once
// 0.84-1.02x: a limit that is never reached is predicted and costs nothing on a modern CPU
// loses outright when matches run far beyond the limit; for simple cores only
```

## mgba-052 — De-interleaving SIMD loads for pixel-format narrowing

### Generic form
Before:
```text
for i in 0..n:                               // 8-8-8-8 to 5-5-5
    c = px[i]
    out[i] = ((c >> 3) & 31) | ((c >> 6) & 0x3e0) | ((c >> 9) & 0x7c00)
```
After:
```text
i = 0
while i + 8 <= n:
    (r, g, b) = load_channels(px, i, 8)      // splits 8 pixels into three registers of 8 values
    v = bit_or(shift_right(r, 3), shift_left(shift_right(g, 3), 5))
    store(out, i, bit_or(v, shift_left(shift_right(b, 3), 10)))
    i += 8
while i < n:
    c = px[i]
    out[i] = ((c >> 3) & 31) | ((c >> 6) & 0x3e0) | ((c >> 9) & 0x7c00)
    i += 1
// 4.6-5.5x over a loop that stays scalar; without a splitting load it needs two shuffles per register
// a compiler that vectorises the plain loop matches it with 128-bit vectors and is 2.4x faster with wide ones
```

## mgba-053 — Offload layout transforms, copies and fills to hardware engines; fence lazily

### Generic form
Before:
```text
function frame(engine, big, screen):
    reorder(big, screen)                 // the processor copies every pixel
    prepare_next()
    show(screen)
```
After:
```text
function frame(engine, big, screen):     // engine: DMA, blitter or GPU
    flush_cache(big)                     // the engine reads memory, not the cache of the processor
    engine.start_reorder(big, screen)
    prepare_next()                       // at the same time; must not touch big or screen
    engine.wait()                        // as late as possible, only before the result is used
    show(screen)
// simulated with 3 ms for either way to copy and 4 ms of other work: 4 instead of 7 ms for each frame
```

## mgba-055 — Stream into a looping output buffer instead of one-shot submissions

### Generic form
Before:
```text
function play(sound, chunk):             // for every chunk
    b = sound.prepare(chunk)
    sound.start_once(b)                  // a call to the system; silence until it arrives
```
After:
```text
function start(sound, chunk_size):
    sound.ring = sound.map_memory(32 * chunk_size)       // silence at first
    sound.at = 4                         // chunks ahead of the player
    sound.start_loop(sound.ring)         // once; the hardware starts again at the end by itself
function play(sound, chunk):
    from = sound.at * length(chunk)
    sound.ring[from..from + length(chunk)] = chunk
    sound.flush_cache(from, length(chunk))       // only if the hardware reads memory directly
    sound.at = (sound.at + 1) % 32
// counted for 1,000 chunks: 1 instead of 2,000 calls to the system
// compare the place of the player from time to time: two clocks drift apart
```

## mgba-056 — Adaptive vsync: wait for the display only when ahead

### Generic form
Before:
```text
function show(frame, clock):                 // PERIOD: time between two refreshes
    wait_for_refresh()                       // also when the frame has just missed one
    present(frame)
```
After:
```text
function show(frame, clock):                 // clock.due: when this frame should be shown
    now = read_clock()
    if now <= clock.due:
        wait_for_refresh()
        clock.due += PERIOD
    else:
        clock.due = now + PERIOD             // late: show it now, and do not try to catch up
    present(frame)
// simulated, frames of 17 ms on a 16 ms display: 50% of full speed -> 94%; no change when in time
// a late frame can show a tear line
```

## mgba-059 — Bounded buffer pool with a free list; overwrite the oldest when full

### Generic form
Before:
```text
queue = []
function produce(frame):
    if len(queue) == 2:
        pop_front(queue)                     // frees the oldest frame
    append(queue, copy(frame))               // allocates 150 KB per frame
function consume():
    if len(queue) == 0:
        return none
    return pop_front(queue)
```
After:
```text
queue = []
unused = [array(FRAME), array(FRAME), array(FRAME)]  // two queued, one shown
function produce(frame):
    if len(queue) == 2:
        append(unused, pop_front(queue))     // late frames are overwritten, never waited for
    b = pop(unused)
    copy_into(b, frame)
    append(queue, b)
function consume(shown):                     // shown: the buffer returned last time, or none
    if len(queue) == 0:
        return shown                         // nothing new: keep showing the old one
    if shown != none:
        append(unused, shown)
    return pop_front(queue)
// 1.5x (native build 2.6x) for frames of 150 KB; differs: with nothing new, the old frame is returned
```

## mgba-060 — Push updates instead of polling on a timer

### Generic form
Before:
```text
function start(view, model):
    every(50, redraw, view)              // ms; also when nothing has changed
```
After:
```text
function start(view, model):             // view.wanted: false at first
    model.listeners = [view]
    request_redraw(view)                 // the state at the start
function on_change(model):
    for v in model.listeners:
        request_redraw(v)
function request_redraw(v):
    if not v.wanted:                     // many changes before the next picture: one redraw
        v.wanted = true
        post(draw, v)
function draw(v):
    v.wanted = false                     // before the drawing, so a change during it is not lost
    redraw(v)
// simulated, a minute with a change every 2 s: 28 instead of 1200 redraws, shown at once instead of
// up to 48 ms later
```

## mgba-062 — Pre-render static drawables and cache them by input

### Generic form
Before:
```text
function draw_label(screen, l):
    pic = render_text(l.text, l.font, l.color)
    blit(screen, pic, l.x, l.y)
```
After:
```text
function draw_label(screen, l):
    key = l.text + "|" + l.font + "|" + l.color          // all that the picture depends on
    if l.key != key:
        l.picture = render_text(l.text, l.font, l.color)
        l.key = key
    blit(screen, l.picture, l.x, l.y)    // a move alone needs no new picture
// counted, a text that changes once a second at 60 frames: 10 instead of 600 renderings
```

## mgba-063 — Defer updates to invisible views

### Generic form
Before:
```text
function on_change(view, change):
    apply(view, change)
    lay_out(view)                        // also when it is behind another tab
```
After:
```text
function on_change(view, change):
    if not view.visible:
        view.waiting[change.key] = change    // the last one for each key is enough
        return
    apply(view, change)
    lay_out(view)
function on_show(view):
    view.visible = true
    for change in take_values(view.waiting):
        apply(view, change)
    lay_out(view)                        // once
// counted, a view that is visible a tenth of the time: 380 instead of 3,000 changes applied, 304
// instead of 3,000 layouts
// if every change counts, as in a log, keep them all up to a limit
```

## mgba-070 — Cache "this will never succeed" and stop retrying

### Generic form
Before:
```text
function on_tick(p):
    if not try_connect(p):
        schedule(p, on_tick, now() + PERIOD)    // for ever, although the device has no such port
```
After:
```text
function on_tick(p):
    if p.never:
        return
    r = try_connect(p)
    if r == IMPOSSIBLE:                  // not the same as "not yet"
        p.never = true
        return
    if r != CONNECTED:
        schedule(p, on_tick, now() + PERIOD)
function on_new_device(p):               // whatever could change the answer has to ask again
    p.never = false
    on_tick(p)
// counted: 52 instead of 551 attempts, and the device that comes later is still found
// only for answers that cannot change by themselves; when a tick is still scheduled, on_new_device
// must not start a second chain
```

## mgba-071 — Raise performance states only during heavy work

### Generic form
Before:
```text
function on_start(system):
    system.set_speed("high")             // also in menus and while paused
```
After:
```text
function set_state(app, system, state):  // "menu", "playing" or "paused"
    speed = "low"
    if state == "playing":
        speed = "high"
    if speed != app.speed:               // a change can take a while
        system.set_speed(speed)
        app.speed = speed
// simulated for 10 minutes of play and 50 of menus: high speed for 10 instead of 60 minutes
```

## mgba-074 — Unroll to the natural group size; handle the ragged edges separately

### Generic form
Before:
```text
function row(map, tiles, x, n):      // 8 pixels of 4 bits per 32-bit tile row
    out = []
    for i in 0..n:
        t = tiles[map[(x + i) >> 3]]
        out.append((t >> (4 * ((x + i) & 7))) & 15)
    return out
```
After:
```text
function row(map, tiles, x, n):
    out = [];  end = x + n
    while x < end and (x & 7) != 0:            // ragged start
        out.append((tiles[map[x >> 3]] >> (4 * (x & 7))) & 15);  x += 1
    while x + 8 <= end:
        t = tiles[map[x >> 3]]                 // both lookups once per tile
        for k in 0..8: out.append((t >> (4 * k)) & 15)         // written out, constant shifts
        x += 8
    while x < end:                             // ragged end
        out.append((tiles[map[x >> 3]] >> (4 * (x & 7))) & 15);  x += 1
    return out
// 2.4x in a baseline x86-64 build, 6x with AVX-512
```

## mgba-075 — Cache a range-keyed dispatch decision behind a swappable fast path

### Generic form
Before:
```text
function fetch(cpu, a):
    region = find_region(a)                  // full decode of the address map
    return region.data[a - region.first]
```
After:
```text
function fetch(cpu, a):                      // cpu.region = {first: 0, last: 0, data: none} at reset
    r = cpu.region
    if a < r.first or a >= r.last:           // leaves the cached range
        r = find_region(a)
        cpu.region = r
    return r.data[a - r.first]
// 1.9x with one jump per 12 fetches
// reset cpu.region when the memory map changes
```

## mgba-076 — Batch known no-op steps; fall back to fine stepping only near a deadline

### Generic form
Before:
```text
function run_idle(m, deadline):
    while m.idle > 0 and m.time < deadline:
        m.time += 1                       // a dispatch for each idle step
        m.idle -= 1
```
After:
```text
function run_idle(m, deadline):
    n = max(0, min(m.idle, deadline - m.time))     // everything up to the deadline at once
    m.time += n
    m.idle -= n
// 64 idle steps on average: 26x; 4 steps: 2.3-2.5x
// only for steps with no side effect that others could see
```

## mgba-077 — One absolute-time priority queue instead of polling every component

### Generic form
Before:
```text
function next_event(parts):
    best = parts[0]
    for p in parts:                          // asks every component before every event
        if p.next_time() < best.next_time(): best = p
    return best
```
After:
```text
// queue: a heap (or, for a few entries, a sorted linked list) ordered by absolute time
function schedule(part, time):
    part.time = time
    queue.insert(part)
function next_event(): return queue.pop()    // the main loop compares its clock with queue.peek().time only
// 6.4-7.0x for 200 components, 0.74-0.98x for 8: scan a small flat array of times instead
// a component whose time changes must be moved in the queue at once, or the old time fires
```

## mgba-078 — Store deadlines as absolute timestamps, not countdowns

### Generic form
Before:
```text
each step:
    m = min(remaining[0..n])
    for i in 0..n: remaining[i] -= m      // touches every event
    fire event with remaining == 0
```
After:
```text
each step:
    i = event with the smallest deadline
    now = deadline[i]                      // advancing time is one store
    fire(i); deadline[i] = now + period(i)
```

## mgba-079 — Bound event frequency by the observation rate, not the simulated rate

### Generic form
Before:
```text
function on_overflow():                      // an event every `period` units
    count += 1
    schedule(on_overflow, now + period)
function read_counter(): return count
```
After:
```text
// start: the time when the counter was started or its period last changed
function read_counter(): return base + (now - start) / period
function set_period(p):
    base = read_counter()
    start = now - ((now - start) mod period) // keeps the elapsed part; if that is over p, it counts at once
    period = p
// reads every 4,096 units: 25x for a period of 1,024, 350x for 64, 5,300x for 4
// an overflow that raises an interrupt still needs an event: schedule only that one
```

## mgba-080 — Classify state as "can't affect output" and short-circuit it

### Generic form
Before:
```text
function mix(channels, out):                 // out = 256 samples, cleared before
    for c in channels:
        for i in 0..256:
            c.phase += c.step                // wrapping 32-bit
            if (c.phase & 0x8000) != 0: out[i] += c.volume
            else: out[i] -= c.volume
```
After:
```text
function mix(channels, out):
    for c in channels:
        if c.volume == 0:
            c.phase += c.step * 256          // the part that must go on, in closed form
            continue
        for i in 0..256:
            c.phase += c.step
            if (c.phase & 0x8000) != 0: out[i] += c.volume
            else: out[i] -= c.volume
// 8 channels: 3.6-8.5x when all are silent, 2-3x when 6 are, a tie when none is
// test per block, not per sample: a list of audible channels walked for each sample ran at 0.1-0.4x
```

## mgba-082 — Compare before storing so unchanged writes don't invalidate anything

### Generic form
Before:
```text
on write(v):
    input = v
    rebuild(table, input)          // O(n) on every write
on read(i):
    return table[i]
```
After:
```text
on write(v):
    if v == input: return          // one compare, no invalidation
    input = v
    rebuild(table, input)          // or set a dirty flag
on read(i):
    return table[i]
```

## mgba-083 — Set a dirty flag on write and rebuild derived data on read

### Generic form
Before:
```text
on write(v):
    input = v
    rebuild(table, input)          // O(n) on every write
on read(i):
    return table[i]
```
After:
```text
on write(v):
    input = v; dirty = true
on read(i):
    if dirty:
        rebuild(table, input); dirty = false
    return table[i]
// N writes between reads cost one rebuild
```

## mgba-084 — Invalidate many cache entries at once with version counters

### Generic form
Before:
```text
function invalidate(c):
    for i in 0..len(c.valid): c.valid[i] = false      // every entry, used or not
function get(c, i):
    if not c.valid[i]:
        c.data[i] = build(i)
        c.valid[i] = true
    return c.data[i]
```
After:
```text
function invalidate(c): c.version += 1
function get(c, i):                          // versions start at 0, c.version at 1
    if c.built_from[i] != c.version:
        c.data[i] = build(i)
        c.built_from[i] = c.version
    return c.data[i]
// 2.4-2.7x when 8 of 4,096 entries are used between two changes
// 0.93-0.94x when all of them are used
```

## mgba-085 — Solve for the valid interval analytically instead of testing every point

### Generic form
Before:
```text
for k in 0..n:
    x = x0 + k*a            # a > 0
    if x < 0 or x >= width: continue
    use(k, x)
```
After:
```text
# integers, a > 0; ceilDiv is applied to non-negative values only
first = 0 if x0 >= 0 else ceilDiv(-x0, a)
last  = 0 if x0 >= width else min(n, ceilDiv(width - x0, a))
for k in first..last:       # empty when first >= last
    use(k, x0 + k*a)        # no range test left
```

## mgba-086 — Don't draw what an opaque layer will cover

### Generic form
Before:
```text
function draw_line(back, front, width):      // front is opaque and covers x < front.width
    for x in 0..width: out[x] = shade(back[x])
    for x in 0..front.width: out[x] = front.pixel[x]
```
After:
```text
function draw_line(back, front, width):      // front.width <= width
    for x in front.width..width: out[x] = shade(back[x])
    for x in 0..front.width: out[x] = front.pixel[x]
// 1.6x when half of the line is covered, 2.3-2.5x at 90%, a tie at 0%
// the saving is the cost of shade: small here because the compiler vectorises it
```

## mgba-089 — Bypass generic dispatch when the target is known

### Generic form
Before:
```text
function copy_to_palette(src, count):
    for i in 0..count:
        store32(0x05000000 + 4 * i, src[i])  // decodes the address each time
function store32(addr, value):
    region = addr >>> 24
    if region == 2:
        ram[(addr & 0x3ffff) >> 2] = value
    else if region == 5:
        palette[(addr & 0x3ff) >> 2] = value
    else if region == 6:
        video[(addr & 0x1ffff) >> 2] = value
```
After:
```text
function copy_to_palette(src, count):        // the target is known: write to it directly
    for i in 0..count:
        palette[i & 255] = src[i]
// 3-3.4x per word (1.2 ns -> 0.4 ns)
// keep every side effect of the general path, such as marking the palette as changed
```

## mgba-090 — Write overflow checks in a form the compiler maps to the carry flag

### Generic form
Before:
```text
sum = a + b                              // unsigned, wraps
carry = (a >> 31) + (b >> 31) > (sum >> 31)
```
After:
```text
carry = MAX_U32 - a < b                  // compiles to the carry flag
// for add with carry-in, handle the extra 1 separately
```

## mgba-095 — Use futex-style locks: atomics on the fast path, kernel only on contention

### Generic form
Before:
```text
library_mutex.lock()          // call, attribute checks, 40-byte object
update()
library_mutex.unlock()
```
After:
```text
// word: 0 = free, 1 = locked, 2 = locked with waiters
if not compare_exchange(word, 0, 1):     // inlined fast path
    while exchange(word, 2) != 0:        // slow path, out of line
        os_wait_while_equal(word, 2)
update()
if exchange(word, 0) == 2: os_wake_one(word)
```

## mgba-098 — Choose cheaper algorithm variants per platform at compile time

### Generic form
Before:
```text
v = exact_visibility(roughness, n_dot_v, n_dot_l)
table = read(lookup_128, uv)
normal = accurate_normal_from_depth(p)
```
After:
```text
if QUALITY == LOW:                 // compile-time constant
    v = fast_visibility(roughness, n_dot_v, n_dot_l)
    table = read(lookup_64, uv)
    normal = simple_normal_from_depth(p)
else:
    v = exact_visibility(roughness, n_dot_v, n_dot_l)
    table = read(lookup_128, uv)
    normal = accurate_normal_from_depth(p)
// approximation: the two tiers differ slightly by design
```

## mgba-099 — Flush and upload only the bytes you wrote; bind state only when it changes

### Generic form
Before:
```text
function upload(gpu, screen, buffer):
    gpu.copy(buffer, 0, length(buffer))
```
After:
```text
function mark(screen, y):                // for each row that is drawn
    screen.first = min(screen.first, y)
    screen.last = max(screen.last, y + 1)
function upload(gpu, screen, buffer):    // starts as first = rows, last = 0: nothing is dirty
    if screen.first < screen.last:
        gpu.copy(buffer, screen.first * screen.width, screen.last * screen.width)
    screen.first, screen.last = screen.rows, 0
// counted in bytes: only the rows from the first to the last changed one; no gain when rows at both ends
// change, then keep one flag for each part
```

## mgba-101 — Give buffers advance-without-copy operations for zero-copy use

### Generic form
Before:
```text
function read_records(ring, wanted, handle):         // {bytes, head, tail}; every record has SIZE bytes
    t = array(SIZE)
    while ring.tail - ring.head >= SIZE:
        at = ring.head % len(ring.bytes)     // len(bytes) is a multiple of SIZE: no record wraps
        copy(t, 0, ring.bytes[at..at + SIZE])
        ring.head += SIZE
        if wanted(t[0]):
            handle(t)
```
After:
```text
function read_records(ring, wanted, handle):
    while ring.tail - ring.head >= SIZE:
        at = ring.head % len(ring.bytes)
        if wanted(ring.bytes[at]):
            handle(ring.bytes[at..at + SIZE])        // a view into the ring
        ring.head += SIZE                    // skipping costs nothing; frees the space after use
// 1.6-2.2x for records of 4 KB of which 1 in 8 is wanted, the write included
```

## mgba-102 — Diff in machine words and tune the block size to your change density

### Generic form
Before:
```text
function f(old, new):                // which 32-byte blocks changed?
    out = []
    for i in range(0, length(old), 32):
        for j in i..i+32:
            if old[j] != new[j]: out.append(i);  break     // byte by byte
    return out
```
After:
```text
function f(old, new):                  // length a multiple of 32; compare the rest byte by byte
    out = []
    for i in range(0, length(old), 32):
        d = 0
        for j in range(i, i+32, 8):
            d |= word64(old, j) xor word64(new, j)         // no early exit: vectorises
        if d != 0: out.append(i)
    return out
// 7x when little changed, 4-7x when 1% of the bytes did
// smaller blocks fit sparse changes better, larger ones need less bookkeeping: measure both
```

## mgba-104 — Coalesce UI mutations into the paint pass; remove items in bulk or from the end

### Generic form
Before:
```text
function drop_oldest(lines, k):
    repeat k times:
        remove_at(lines, 0)                  // each call shifts the whole rest
```
After:
```text
function drop_oldest(lines, k):
    n = len(lines) - k                       // k <= len(lines)
    for i in 0..n:
        lines[i] = lines[i + k]              // one shift for all of them
    truncate(lines, n)
// 15x for 50 of 100 entries of 32 bytes, 50x for 1,000 of 2,000
// same cost for k = 1; a ring buffer avoids the shift altogether
```

## mgba-106 — Reset state without reallocating resources that are still valid

### Generic form
Before:
```text
function reset(core):
    free_all(core.buffers)
    core.buffers = []
    for n in SIZES:
        append(core.buffers, array(n))       // zeroed memory from the allocator
```
After:
```text
function reset(core):
    if len(core.buffers) == 0:               // first use
        for n in SIZES:
            append(core.buffers, array(n))
        return
    for b in core.buffers:
        fill(b, 0)
// 1.3-1.4x for 8 buffers of 16 KB; pointers to the buffers stay valid as well
// keep only what has the same size and settings after the reset
```

### liquid-dsp fa4b0e033 2011-10-06 · `src/filter/src/resamp2.c` · `RESAMP2(_recreate)`
Signal: a reconfigure/reset function that unconditionally destroys the whole object and allocates a new one, even when the new parameters do not change any buffer sizes.
Source: https://github.com/jgaeddert/liquid-dsp/commit/fa4b0e033 (MIT)
Before:
```c
resamp2 resamp2_recreate(resamp2 _q, unsigned int _m, float _fc, float _As)
{
    // destroy resampler and re-create
    resamp2_destroy(_q);
    return resamp2_create(_m, _fc, _As);
}
```
After:
```c
resamp2 resamp2_recreate(resamp2 _q, unsigned int _m, float _fc, float _As)
{
    if (_m != _q->m) {
        // size changed: destroy and re-create from scratch
        resamp2_destroy(_q);
        _q = resamp2_create(_m, _fc, _As);
    } else {
        // re-design filter prototype into existing buffers
        float beta = kaiser_beta_As(_q->As);
        for (i=0; i<_q->h_len; i++) {
            t = (float)i - (float)(_q->h_len-1)/2.0f;
            _q->h[i] = sincf(t/2.0f) * kaiser(i,_q->h_len,beta,0) * cosf(2.0f*M_PI*t*_q->fc);
        }
        unsigned int j=0;
        for (i=1; i<_q->h_len; i+=2)
            _q->h1[j++] = _q->h[_q->h_len - i - 1];
        _q->dp = dotprod_recreate(_q->dp, _q->h1, 2*_q->m);
    }
    return _q;
}
```

## mgba-108 — Cache a value at the coarse boundary it actually changes on

### Generic form
Before:
```text
function draw_line(map_row, tiles, y, scroll):             // 256 pixels, tiles are 8 wide
    for x in 0..256:
        px = (x + scroll) & 255
        row = tiles[map_row[px >> 3]].row[y & 7]           // two loads for every pixel
        out[x] = (row >> ((px & 7) * 8)) & 255
```
After:
```text
function draw_line(map_row, tiles, y, scroll):
    column = none
    for x in 0..256:
        px = (x + scroll) & 255
        if (px >> 3) != column:
            column = px >> 3
            row = tiles[map_row[column]].row[y & 7]
        out[x] = (row >> ((px & 7) * 8)) & 255
// 1.4-1.5x with the tables in cache; more when the fetch needs a bank lookup or a decode
// loses its point when the value changes at almost every step: the test then comes on top
```

## mgba-111 — Overwrite the whole word instead of updating packed fields

### Generic form
Before:
```text
// fields: a = bits 0..5, b = bits 5..11, c = bits 11..16 (end excluded)
word[i] = (word[i] & ~0x1F) | a           // load, mask, or, store
word[i] = (word[i] & ~(0x3F << 5)) | (b << 5)
word[i] = (word[i] & ~(0x1F << 11)) | (c << 11)
word[i] = word[i] & 0xFFFF                // unused upper bits = 0
```
After:
```text
// a < 32, b < 64, c < 32; every bit of the word is set here
// not valid if any old bit has to survive
word[i] = a | (b << 5) | (c << 11)        // one store, no load
```

## mgba-112 — Prove a term redundant and delete it

### Generic form
Before:
```text
function overflow_of_add(a, b):          // did the sum of two signed numbers leave 32 bits?
    s = u32(a + b)
    return ((~(a ^ b) & (a ^ s) & (b ^ s)) >>> 31) != 0
```
After:
```text
function overflow_of_add(a, b):          // equal signs of a and b, and another sign of the sum:
    s = u32(a + b)                       // then b and s differ as well, so one term is enough
    return ((~(a ^ b) & (a ^ s)) >>> 31) != 0
// timed: 1.1 to 1.2x faster; reading the processor's overflow flag 1.15 to 1.7x
// all 65,536 pairs of 8-bit numbers were compared
```

## mgba-113 — Prefer loops the compiler can vectorize over hand-written SIMD assembly

### Generic form
Before:
```text
function narrow(px, out, n):
    narrow_assembly(px, out, n)              // hand-written for one instruction set, never inlined
```
After:
```text
function narrow(px, out, n):                 // px and out are declared not to overlap
    for i in 0..n:                           // one exit, no calls, no volatile access
        c = px[i]
        out[i] = ((c >> 3) & 31) | ((c >> 6) & 0x3e0) | ((c >> 9) & 0x7c00)
// against 128-bit hand code: 0.89x with the same width, 2.4x when the build allows wider vectors
// 4.9-11x over the same loop when something keeps it scalar: check the machine code after each change
```

## mgba-116 — Allocate once at init, clear on reset, and combine allocations with the same lifetime

### Generic form
Before:
```text
function reset(machine):
    unmap(machine.ram)                       // or free
    machine.ram = map_zeroed(RAM_SIZE)       // every page faults in again on first use
```
After:
```text
function reset(machine):                     // ram was allocated once, when the machine was created
    fill(machine.ram, 0)                     // pointers to it stay valid
// 1.5x for 32 KB, 2x for 288 KB, 4.6x for 8 MB when all pages are used afterwards
// for a big region that stays mostly untouched, fresh zero pages are cheaper
```

## mgba-117 — Skip copy-on-write when you already own the buffer

### Generic form
Before:
```text
function patch(image, at, value):
    image.data = copy(image.data)        // the original belongs to the file
    image.data[at] = value
```
After:
```text
function patch(image, at, value):        // image.own: false at first
    if not image.own:
        image.data = copy(image.data)
        image.own = true                 // must become false whenever the data is shared again
    image.data[at] = value
function share(image):
    image.own = false
    return {data: image.data, own: false}
// counted, 100 changes: 1 instead of 100 copies of the whole data
```

## mgba-121 — Record changes in a shadow copy plus dirty bits, then flush in batches

### Generic form
Before:
```text
for d in draws:
  setCull(d.cull); setDepthTest(d.depthTest)
  bindBuffer(d.buffer)
  draw(d)
```
After:
```text
current = unknown      // reset per command buffer
for d in draws:
  if current.cull != d.cull: setCull(d.cull)
  if current.depthTest != d.depthTest:
    setDepthTest(d.depthTest)
  if current.buffer != d.buffer: bindBuffer(d.buffer)
  current = state(d)
  draw(d)
```

## mgba-122 — Store per-line parameters as arrays the shader indexes

### Generic form
Before:
```text
function draw_background(rows):          // rows: scroll position for each line, may change in between
    start = 0
    for y in 1..=len(rows):
        if y == len(rows) or rows[y] != rows[start]:
            set_uniform(SCROLL, rows[start])
            draw_lines(start, y)
            start = y
```
After:
```text
function draw_background(rows):          // the shader reads scroll[y] for the line of its pixel
    if len(rows) > 0:
        upload_array(SCROLL, rows)       // once for each frame, or only if it has changed
        draw_lines(0, len(rows))
// counted, 160 lines: 1 draw call instead of 1 to 160; with a wave effect 83 -> 1
// no array left for it: put the value into spare bits of a table by line that the shader reads anyway
```

## mgba-123 — Upload only dirty blocks, merge adjacent ones, and ignore what nobody reads

### Generic form
Before:
```text
function present(ram):
    upload(ram, 0, len(ram))                 // 1 MB per frame, for a few changed bytes
```
After:
```text
function on_write(ram, addr, value):
    ram[addr] = value
    dirty[addr >> 12] = true                 // blocks of 4 KB; all true at the start
function present(ram):
    b = 0
    while b < len(dirty):
        if not dirty[b]:
            b += 1
            continue
        first = b
        while b < len(dirty) and dirty[b]:   // adjacent blocks go in one transfer
            dirty[b] = false
            b += 1
        upload(ram, first << 12, min(b << 12, len(ram)))
// 45-78x with 4 of 256 blocks changed; about even when most blocks change every frame
```

## mgba-124 — Fuse passes whose output is consumed immediately

### Generic form
Before:
```text
function post_process(src, n):           // 2 passes, each writes and reads a whole image
    tmp = filled(n, 0)
    for i in 0..n:
        tmp[i] = to_linear(src[i])
    out = filled(n, 0)
    for i in 0..n:
        out[i] = grade(tmp[i])
    return out
```
After:
```text
function post_process(src, n):
    out = filled(n, 0)
    for i in 0..n:
        out[i] = grade(to_linear(src[i]))                // the value stays in a register
    return out
// counted: one image written and one read less
// only when the second pass reads just its own pixel: a blur reads neighbours and needs the image
```

## mgba-125 — Store data at the rate it varies, in its natural type, and skip clears of overwritten buffers

### Generic form
Before:
```text
function draw(lines, w, pixels, out):    // lines: settings that hold for a whole line
    flags = zeros(length(pixels) * 4)    // cleared, then written completely
    for i in 0..length(pixels):
        l = lines[floor(i / w)]
        flags[i * 4..i * 4 + 3] = [l.shift / 255, l.on / 255, l.add / 255]    // as fractions
    for i in 0..length(pixels):
        s = round(flags[i * 4] * 255)
        out[i] = (pixels[i] >> s) + round(flags[i * 4 + 1] * 255) * round(flags[i * 4 + 2] * 255)
```
After:
```text
function draw(lines, w, pixels, out):
    for y in 0..length(lines):
        l = lines[y]                     // one record of 4 bytes for each line
        for i in y * w..min((y + 1) * w, length(pixels)):
            out[i] = (pixels[i] >> l.shift) + l.on * l.add
// timed on the processor: 56 to 79x faster; whole numbers for each pixel without clearing 1.7 to 2.1x
// counted at 1920 x 1080: 4 KB instead of 32 MB of flags
// clearing may be left out only for a buffer that is then written completely
```

## mgba-128 — Size buffers to the actual data and copy only the live region

### Generic form
Before:
```text
# valid data is buf[pos .. filled]; capacity may be huge
move buf[pos .. capacity] to buf[0]
filled = filled - pos
pos = 0
```
After:
```text
# valid data is buf[pos .. filled]; capacity may be huge
if pos < filled:
    move buf[pos .. filled] to buf[0]
filled = filled - pos
pos = 0
```

## mgba-130 — Group draws by state and flush caches once per frame

### Generic form
Before:
```text
function draw_all(gpu, quads):
    for q in quads:
        gpu.flush_cache()
        gpu.bind(q.texture)
        gpu.draw([q.at])
```
After:
```text
function draw_all(gpu, quads):           // quads in the order in which they must appear
    gpu.flush_cache()                    // once, all of them are written before the first draw
    batch = []
    for i in 0..length(quads):
        append(batch, quads[i].at)
        if i + 1 == length(quads) or quads[i + 1].texture != quads[i].texture:
            gpu.bind(quads[i].texture)
            gpu.draw(batch)
            batch = []
// counted: one draw for each run of quads with the same texture, one cache flush for a frame
```

## mgba-132 — Reduce high-rate events to a statistic at the consumer's rate

### Generic form
Before:
```text
function on_sample(us):                      // thousands per second
    send(window, us)                         // one message each; the window shows an average
function on_message(us):
    shown.sum += us
    shown.count += 1
```
After:
```text
acc = {sum: 0, count: 0}                     // owned by the producer
function on_sample(us):
    acc.sum += us
    acc.count += 1
function on_tick():                          // as often as the display changes
    if acc.count > 0:
        send(window, {sum: acc.sum, count: acc.count})
        acc.sum = 0
        acc.count = 0
function on_message(m):
    shown.sum += m.sum
    shown.count += m.count
// 5-7x for 1,000 samples per message; keep minimum and maximum too if the peaks matter
```

## mgba-134 — Delay expensive transfers until the data is consumed

### Generic form
Before:
```text
function on_frame(frame):
    upload(frame)                            // also for frames that the next one replaces
```
After:
```text
pending = none
function on_frame(frame):
    pending = frame                          // the older one was never shown: drop it
function draw():
    if pending != none:
        upload(pending)
        pending = none
    draw_texture()
// 4x with four frames made per frame shown, nothing at one to one
// the producer must not reuse a buffer while it is pending
```

## mgba-138 — Truth-table bitmask instead of a switch

### Generic form
Before:
```text
switch cond:
    case EQ: ok = Z
    case NE: ok = not Z
    ... 16 cases over N, Z, C, V
```
After:
```text
once: for c in 0..16, f in 0..16: if eval(c, f): T[c] |= 1 << f
ok = (T[cond] >> flags) & 1      // flags = NZCV as 4-bit index
```

## mgba-140 — Make calls before computing values you need afterwards

### Generic form
Before:
```text
cap = decode_capacity(header)     # live across the call
h = hash(key)                     # may be a real call
pos = start(h, cap)
```
After:
```text
h = hash(key)                     # longest chain starts first
cap = decode_capacity(header)     # nothing to save
pos = start(h, cap)
```

## mgba-141 — Keep internal state in the host's native byte order

### Generic form
Before:
```text
// registers kept as big-endian bytes, as in the file format
function add(i, v): store_big32(reg[i], load_big32(reg[i]) + v)
```
After:
```text
// converted once when the state is loaded, and back when it is saved
function add(i, v): reg[i] = reg[i] + v
// 1.7-1.9x for single registers; whole arrays 6x in a baseline build
// 1.0x for arrays in a build for a CPU with a fast byte shuffle, which hides the swaps
```

## mgba-142 — Use bit intrinsics instead of bit loops

### Generic form
Before:
```text
n = 0
while n < 32 and top bit of (x << n) is 0: n += 1     // count leading zeros
```
After:
```text
n = count_leading_zeros(x)               // one instruction; 32 when x is 0
// likewise population_count, count_trailing_zeros and byte_swap
// compilers already recognise the x &= x - 1 counting loop, but not this one
```

### Opus a16cef62 2013-05-19 · `silk/macros.h` · `silk_CLZ16`
Signal: a function that counts leading zero bits with nested if-tests on nibble and bit masks.
Source: https://github.com/xiph/opus/commit/a16cef62 (BSD-3-Clause)
Before:
```c
static inline opus_int32 silk_CLZ16(opus_int16 in16)
{
    opus_int32 out32 = 0;
    if( in16 == 0 ) return 16;
    if( in16 & 0xFF00 ) {
        if( in16 & 0xF000 ) { in16 >>= 12; }
        else { out32 += 4; in16 >>= 8; }
    } else {
        if( in16 & 0xFFF0 ) { out32 += 8; in16 >>= 4; }
        else { out32 += 12; }
    }
    if( in16 & 0xC ) {
        if( in16 & 0x8 ) return out32 + 0;
        else return out32 + 1;
    } else {
        if( in16 & 0xE ) return out32 + 2;
        else return out32 + 3;
    }
}
```
After:
```c
#include "ecintrin.h"   /* EC_ILOG uses __builtin_clz where available */
static inline opus_int32 silk_CLZ16(opus_int16 in16)
{
    return 32 - EC_ILOG(in16<<16|0x8000);
}
static inline opus_int32 silk_CLZ32(opus_int32 in32)
{
    return in32 ? 32 - EC_ILOG(in32) : 0;
}
```

## mgba-143 — Prefer compiler intrinsics to inline assembly

### Generic form
Before:
```text
macro ZERO16(p):
    inline_asm("xor reg,reg ; store reg -> [p]")     # emitted verbatim each use
for i in 0..n: ZERO16(block[i])                      # xor repeated every iteration
```
After:
```text
macro ZERO16(p):
    store 16 bytes(p, zero_vector())                 # intrinsic
for i in 0..n: ZERO16(block[i])                      # compiler zeroes the register once
```

### Opus 1dc14e90 2025-08-17 · `celt/mips/kiss_fft_mipsr1.h` · `C_MUL_fun`
Signal: a sequence of separate volatile inline-assembly statements that communicate through an implicit hard-coded register rather than through C variables.
Source: https://github.com/xiph/opus/commit/1dc14e90 (BSD-3-Clause)
Before:
```c
static inline kiss_fft_cpx C_MUL_fun(kiss_fft_cpx a, kiss_twiddle_cpx b) {
    kiss_fft_cpx m;
    asm volatile("MULT $ac1, %0, %1" : : "r" ((int)a.r), "r" ((int)b.r));
    asm volatile("msub $ac1, %0, %1" : : "r" ((int)a.i), "r" ((int)b.i));
    asm volatile("EXTR.W %0,$ac1, %1" : "=r" (m.r): "i" (15));
    asm volatile("MULT $ac1, %0, %1" : : "r" ((int)a.r), "r" ((int)b.i));
    asm volatile("madd $ac1, %0, %1" : : "r" ((int)a.i), "r" ((int)b.r));
    asm volatile("EXTR.W %0,$ac1, %1" : "=r" (m.i): "i" (15));
    return m;
}
```
After:
```c
static inline kiss_fft_cpx C_MUL_fun(kiss_fft_cpx a, kiss_twiddle_cpx b) {
    kiss_fft_cpx m;
    long long acc1 = __builtin_mips_mult((int)a.r, (int)b.r);
    long long acc2 = __builtin_mips_mult((int)a.r, (int)b.i);
    acc1 = __builtin_mips_msub(acc1, (int)a.i, (int)b.i);
    acc2 = __builtin_mips_madd(acc2, (int)a.i, (int)b.r);
    m.r = __builtin_mips_extr_w(acc1, 15);
    m.i = __builtin_mips_extr_w(acc2, 15);
    return m;
}
```

## mgba-145 — Recompute only what the trigger touched, and exit early when nothing changed

### Generic form
Before:
```text
function update(c, now):                     // four channels
    for i in 0..4:
        steps = (now - c.last[i]) / c.period[i]
        c.count[i] += steps
        c.last[i] += steps * c.period[i]
```
After:
```text
function update(c, now):
    for i in 0..4:
        if now - c.last[i] < c.period[i]: continue         // nothing happened yet
        steps = (now - c.last[i]) / c.period[i]
        c.count[i] += steps
        c.last[i] += steps * c.period[i]
// 3.2x when 95% of the calls find nothing to do, 1.1x at 50%
// loses (0.58x) when every call has something to do: one more branch per channel
```

## mgba-146 — Accumulate raw counts in the loop and scale once at the end

### Generic form
Before:
```text
for i in 0..n:
    lfsr = step(lfsr)
    sum += (lfsr and 1) ? volume : 0
    count += 1
```
After:
```text
high = 0
for i in 0..n:
    lfsr = step(lfsr)
    high += lfsr and 1
sum += high * volume                           // volume is constant inside the batch
count += n
// a compiler often finds the same form by itself; measured gain only for short batches
```

## mgba-147 — Reschedule only if the scan found something

### Generic form
Before:
```text
function on_hook(event):
    for t in timers:
        if t.armed_by == event: t.start(now)
    next_deadline = min over timers of t.deadline            // recomputed on every hook
```
After:
```text
function on_hook(event):
    found = false
    for t in timers:
        if t.armed_by == event:
            t.start(now)
            found = true
    if found: next_deadline = min over timers of t.deadline
// 1.8-1.9x when no hook finds anything
// every other place that changes a deadline must recompute next_deadline itself
```

## mgba-148 — Put yield points at output deadlines

### Generic form
Before:
```text
function run(m):
    while m.blocked:                     // waiting for an event; can last many frames
        advance_to_next_event(m)
    execute(m)
```
After:
```text
function run(m):
    while m.blocked and not m.leave:     // m.leave: set by the handler for the end of a frame
        advance_to_next_event(m)
    m.leave = false
    if not m.blocked:
        execute(m)                       // else the caller shows the frame, reads the input and calls again
// simulated for a halt of 100 frames: control comes back after 1 frame instead of after 100
```

## mgba-149 — Use SWAR permutes to merge mirrored code paths

### Generic form
Before:
```text
function draw_row(row, flipped, out):        // eight 4-bit pixels
    if flipped:
        for i in 0..8: plot(out, i, (row >>> (28 - 4 * i)) & 15)
    else:
        for i in 0..8: plot(out, i, (row >>> (4 * i)) & 15)
```
After:
```text
function draw_row(row, flipped, out):
    if flipped:
        row = swap_bytes(row)
        row = ((row >>> 4) & 0x0f0f0f0f) | ((row & 0x0f0f0f0f) << 4)    // swap nibbles
    for i in 0..8: plot(out, i, (row >>> (4 * i)) & 15)
// 1.01-1.08x: the gain is one drawing loop instead of two in the code and its cache
// worth it when the drawing loop is large, unrolled or generated
```

## mgba-151 — Track which buckets are occupied and skip empty ones

### Generic form
Before:
```text
function draw_rows(sprites, height):
    for y in 0..height:
        for l in 0..LAYERS:              // most layers of most rows are empty
            for s in sprites:
                if s.layer == l and s.y <= y and y < s.y + s.h:
                    draw_part(s, y)
```
After:
```text
function draw_rows(sprites, height):
    rows = filled(height, 0)             // a bit for each layer that has something here
    for s in sprites:
        for y in max(s.y, 0)..min(s.y + s.h, height):
            rows[y] = rows[y] | (1 << s.layer)
    for y in 0..height:
        m = rows[y]
        while m != 0:
            l = count_trailing_zeros(m)
            m = m & (m - 1)
            for s in sprites:
                if s.layer == l and s.y <= y and y < s.y + s.h:
                    draw_part(s, y)
// counted, 128 sprites of 8-32 rows, 4 layers: 1.5x fewer passes, more if whole rows are empty
```

## mgba-153 — Clear in bulk, then set the exceptions

### Generic form
Before:
```text
while k < 64:
    run = runs[i]
    for j in 0..run:                  // scattered single stores
        block[order[k + j]] = 0
    k += run
    if k < 64: block[order[k]] = values[i]
    k += 1; i += 1
```
After:
```text
fill(block, 0)                        // wide stores, several blocks at once
while k < 64:
    k += runs[i]
    if k < 64: block[order[k]] = values[i]
    k += 1; i += 1
```

## mgba-154 — Let the consumer derive data it can compute itself

### Generic form
Before:
```text
function visible_rows(list, filter):
    out = []
    for e in list:
        if matches(e, filter):
            append(out, {name: e.name, size: describe_size(e.size), index: len(out)})
    return out[0..min(len(out), 50)]     // built all, sent 50, with fields the reader can work out
```
After:
```text
function visible_rows(list, filter, limit):
    out = []
    if limit == 0:
        return out
    for e in list:
        if matches(e, filter):
            append(out, {name: e.name, size: e.size})    // index and text: the reader makes them
            if len(out) == limit:
                break
    return out
// counted, 5,000 entries, 50 shown: 148 instead of 5,000 entries tested
```

## mgba-156 — Upload packed integers as integer textures

### Generic form
Before:
```text
function fields(texture, i):             // four bytes of a record, sent as colours from 0.0 to 1.0
    t = texture.as_float(i)
    low = floor(t[0] * 255 + 0.5) + floor(t[1] * 255 + 0.5) * 256        // back to whole numbers
    return {tile: low % 1024, flip: floor(low / 1024) % 4, palette: floor(low / 4096)}
```
After:
```text
function fields(texture, i):             // a texture of whole numbers, 16 bits each
    low = texture.as_integer(i)
    return {tile: low & 1023, flip: (low >> 10) & 3, palette: low >> 12}
// computed for all 65,536 values: the same fields with 3 instead of 12 operations
// floats of 16 bits, common on phones, cannot even hold the result; whole numbers cannot be filtered
```

## mgba-157 — Divide by multiplying with a reciprocal, then shift

### Generic form
Before:
```text
for each query x:
    r = x mod d                   // hardware divide
```
After:
```text
m = floor(2^32 / d) + 1           // once, when d changes
for each query x:                 // exact while x*d < 2^32
    q = (x * m) >> 32
    r = x - q * d
```

## mgba-159 — Don't pass large arrays by value in shaders; short-circuit on priority

### Generic form
Before:
```text
function pixel(x, y, windows, colours):  // windows: 160 entries, one for each line; copied when passed by value
    inside_a = in_window(windows, 0, x, y)
    inside_b = in_window(windows, 1, x, y)
    if inside_a:                         // window a is above window b
        return colours[0]
    if inside_b:
        return colours[1]
    return colours[2]
function in_window(windows, k, x, y):
    return x >= windows[y][k].left and x < windows[y][k].right
```
After:
```text
function pixel(x, y, windows, colours):
    if in_range(windows[y][0], x):       // the highest one first: often the answer
        return colours[0]
    if in_range(windows[y][1], x):
        return colours[1]
    return colours[2]
function in_range(w, x):                 // only the two numbers that count
    return x >= w.left and x < w.right
// counted: at most 4 instead of 640 numbers passed for each pixel; good compilers remove the copies by themselves
```

## mgba-160 — Cull on the CPU before paying per-draw overhead

### Generic form
Before:
```text
function draw_sprites(sprites, target):
    cycles = 0
    for s in sprites:
        cycles += s.w
        state = setup(s)                     // matrices, bindings
        draw(target, s, state)               // clips every pixel away for a hidden sprite
    return cycles
```
After:
```text
function draw_sprites(sprites, target):
    cycles = 0
    for s in sprites:
        cycles += s.w                        // side effects stay in front of the test
        if s.x < WIDTH and s.x + s.w > 0:
            state = setup(s)
            draw(target, s, state)
    return cycles
// 1.7-2x with 10% visible and a setup of 16 square roots; more if a draw has a driver call
// 1.0x when everything is visible
```

## mgba-162 — Present at the sink's rate and drop the rest

### Generic form
Before:
```text
function on_frame(p, f):
    draw(p, f)                           // 600 frames per second for a display with 60
```
After:
```text
function on_frame(p, f, now):            // p.next: when the display can take another one; 0 at first
    p.newest = f
    if now < p.next:
        return                           // the simulation goes on
    draw(p, f)
    p.newest = none
    p.next = max(p.next + p.period, now - p.period)      // keeps the beat, but no debt after a pause
function on_pause(p):
    if p.newest != none:
        draw(p, p.newest)                // what is visible when it stops must be the last state
        p.newest = none
// simulated, 600 frames per second for a display with 60: 603 instead of 6000 pictures drawn in
// 10 s, and the last one is always shown
```

## mgba-164 — Make synchronous barriers opt-in

### Generic form
Before:
```text
function draw(renderer, pieces):
    for p in pieces:
        renderer.post(p)
        renderer.wait_until_done()
```
After:
```text
function draw(renderer, pieces):
    for p in pieces:
        renderer.post(p)
    if renderer.must_wait:               // only callers that read the picture right away ask for it
        renderer.wait_until_done()
function read_pixels(renderer):
    renderer.wait_until_done()           // everything posted so far
    return renderer.pixels
// timed with 16 pieces of about 0.6 us: 2.1 to 2.4x faster
```

## mgba-165 — Coalesce retries onto one persistent timer

### Generic form
Before:
```text
function retry_later(ui):
    timers.add(100, ui.update)               // 50 requests: 50 timers and 50 updates
```
After:
```text
function retry_later(ui):                    // ui.armed starts as false
    if ui.armed:
        return
    ui.armed = true
    timers.add(100, ui.on_timer)             // in real code one timer object, started again
function on_timer(ui):
    ui.armed = false                         // before update, which may ask again
    ui.update()
// 50 requests: one timer and one update instead of 50 of each
// differs: the time counts from the first request, later ones do not move it
```

## mgba-168 — Grow hash tables geometrically; move keys during rehash

### Generic form
Before:
```text
function insert(t, key):                     // t.buckets: always 256
    b = hash(key) & 255
    for k in t.buckets[b]:
        if k == key: return
    t.buckets[b].append(key)                 // chains grow without limit
    t.count += 1
```
After:
```text
function insert(t, key):
    if t.count >= len(t.buckets):            // one entry per bucket on average: grow four times
        old = t.buckets
        t.buckets = new_buckets(4 * len(old))
        for chain in old:
            for k in chain: t.buckets[hash(k) & (len(t.buckets) - 1)].append(k)      // moved, not copied
    b = hash(key) & (len(t.buckets) - 1)
    for k in t.buckets[b]:
        if k == key: return
    t.buckets[b].append(key)
    t.count += 1
// 12-16x for 20,000 new keys
// 0.77-0.81x for 200 keys, which a fixed table of 256 holds without growing
```

## mgba-172 — Instanced drawing for many small items

### Generic form
Before:
```text
for d in sortedDraws:
  bind(objectData[d.object])
  draw(d.mesh, 1)
```
After:
```text
indices = []
for run in groupEqualNeighbours(sortedDraws):
  if run.length == 1:
    emit(bind(objectData[run[0].object]))
    emit(draw(run[0].mesh, 1))
  else:
    emit(drawInstanced(run[0].mesh, run.length,
                       first = indices.length))
    append objects of run to indices
upload([objectData[i] for i in indices])
```

## mgba-175 — Don't do speculative work up front; redo it on failure

### Generic form
Before:
```text
function draw_line(s, y):
    prepare_wide_form(s, y)              // for the rare case that a sprite needs it
    for sprite in sprites_on(s, y):
        draw(s, sprite, y)
```
After:
```text
function draw_line(s, y):
    s.wide_ready = false
    drawn = []
    for sprite in sprites_on(s, y):
        if sprite.needs_wide and not s.wide_ready:
            prepare_wide_form(s, y)
            s.wide_ready = true
            clear_line(s, y)
            for d in drawn:              // what was drawn in the simple form, once more
                draw(s, d, y)
        draw(s, sprite, y)
        append(drawn, sprite)
// counted, one sprite in 200 needs the wide form: 11 instead of 500 preparations for 19 more
// sprites drawn (of 2,284)
// the simple form must give the same picture; not if the rare case is common in some programs
```

## mgba-176 — Cache per-job derived values; invalidate only on explicit events

### Generic form
Before:
```text
function sample(x, y):
    total = 0; max_amp = 0; amp = 1
    for o in 0..octaves:
        total += amp * noise(x, y, o)
        max_amp += |amp|
        amp *= gain
    return total / max_amp
```
After:
```text
function set_fractal(g, n):           # any change of either
    gain = g; octaves = n
    inv_max = 1 / sum(|g|^o for o in 0..octaves)
function sample(x, y):
    total = 0; amp = 1
    for o in 0..octaves:
        total += amp * noise(x, y, o)
        amp *= gain
    return total * inv_max
```

## mgba-177 — Test the cheapest, most-often-false condition first

### Generic form
Before:
```text
function count(items, state):
    n = 0
    for x in items:
        depth = slow_property(x)             // computed for every item
        if depth > 10 and x.enabled: n += 1
    return n
```
After:
```text
function count(items, state):
    n = 0
    for x in items:
        if x.enabled and slow_property(x) > 10: n += 1    // cheap and mostly false: first
    return n
// 3.3-4.4x when the cheap test passes for 5% of the items
// 1.4x when it passes for 95%
```

## mgba-179 — Validate the exact expression you will use, so the compiler can share it

### Generic form
Before:
```text
function read(m, a):
    if ((a & 536870911) >> 2) < length(m):    // one form for the test
        return m[(a >> 2) & 134217727]   // another for the access: both are computed, then tested again
    return 0
```
After:
```text
function read(m, a):
    i = (a & 536870911) >> 2             // one number for both
    if i < length(m):
        return m[i]
    return 0
// timed: 1.03 to 1.2x faster in a loop of reads
```

## mgba-181 — Encode rarely-changing state as a bitmask; answer hot queries with mask & table[phase]

### Generic form
Before:
```text
function is_blocked(s, phase):               // asked for every access
    if s.off: return false
    if phase >= s.first and phase < s.last: return true
    return s.busy and (phase & 3) == s.line
```
After:
```text
function decode(s):                          // on every write to the state
    m = 0
    for p in 0..8:
        hit = not s.off and ((p >= s.first and p < s.last) or (s.busy and (p & 3) == s.line))
        if hit: m = m | (1 << p)
    return m
function is_blocked(mask, phase): return ((mask >> phase) & 1) != 0
// 6.6x for random phases, 2.15x where the compiler could already vectorise the tests
// pays only while the state changes far less often than it is asked for
```

## mgba-182 — Compute config-derived flags at the coarsest granularity at which they can change

### Generic form
Before:
```text
function draw_line(window, layer, tiles, out):
    for t in tiles:
        flags = decode_window(window, layer)         // same answer for the complete segment
        draw_tile(t, flags, out)
```
After:
```text
function draw_line(window, layer, tiles, out):       // window is constant during one call
    flags = decode_window(window, layer)
    for t in tiles:
        draw_tile(t, flags, out)
// 2.2-2.5x for 8-pixel tiles
// no gain if the compiler inlines the decode and hoists it by itself
```

## mgba-183 — Advance bit-serial recurrences k bits at a time with a 2^k table

### Generic form
Before:
```text
for b in data:
    crc = crc xor b
    repeat 8 times:
        if crc & 1: crc = (crc >> 1) xor POLY
        else:       crc = crc >> 1
```
After:
```text
# table[s] = the state after stepping s eight times, built once
for b in data:
    crc = table[(crc xor b) & 255] xor (crc >> 8)
```

## mgba-185 — Update idle entities lazily, with only an overflow-prevention catch-up

### Generic form
Before:
```text
function update_all(channels, now):
    for c in channels:
        advance(c, now)                      // moves the phase by now - c.last
```
After:
```text
function update_all(channels, now):
    for c in channels:
        if c.playing or now - c.last > LIMIT:        // LIMIT: far below the wrap of the clock
            advance(c, now)
function start(c, now):
    advance(c, now)                          // catch up before the state is used again
    c.playing = true
// 2.1x with 4 of 32 channels playing
// call advance before any read of an idle channel
```

## mgba-186 — Producer writes native-rate data into a ring; consumer resamples on pull with a precomputed kernel

### Generic form
Before:
```text
function on_sample(s, x):                // on the thread that makes the sound, for every sample
    s.position += s.out_rate / s.in_rate
    add_filtered(s.out, s.position, x - s.last)    // spreads 16 weighted values into the output
    s.last = x
```
After:
```text
function on_sample(s, x):                // s.ring: a power of two; s.written, s.at: never reset
    if s.written - floor(s.at) >= length(s.ring) - 16:
        return                           // the listener is too slow: drop the sample
    s.ring[s.written & (length(s.ring) - 1)] = x
    s.written += 1
function read_sound(s, n):               // on the listener's thread, only for what is played
    out = []
    while length(out) < n and floor(s.at) + 8 < s.written:
        i = floor(s.at)
        phase = floor((s.at - i) * 256)
        y = 0
        for k in 0..16:                  // samples before the first one are 0
            y += s.ring[(i + k - 7) & (length(s.ring) - 1)] * KERNEL[phase * 16 + k]
        append(out, y)
        s.at += s.in_rate / s.out_rate
    return out
// timed: 0.4 instead of 20 ns on the producer's thread, 1.2 to 2.65x less work in total
// KERNEL must be a table: computing sines for each sample made it 8 to 16x slower than before
```

## mgba-187 — Hand over a whole block when your layout already matches the sink

### Generic form
Before:
```text
function write(ring, data):                  // len(ring.data) is a power of two
    for x in data:
        ring.data[ring.head & (len(ring.data) - 1)] = x
        ring.head += 1
```
After:
```text
function write(ring, data):                  // the caller checks len(data) <= free space
    cap = len(ring.data)
    p = ring.head & (cap - 1)
    first = min(len(data), cap - p)
    copy(data[0..first], ring.data[p..p + first])
    copy(data[first..len(data)], ring.data[0..len(data) - first])
    ring.head += len(data)
// 64 bytes: 2.1-3x over an inlined loop, 10-12x over a call per byte; 3,000 bytes: 22-31x and more
// 4 bytes: 0.35-0.5x of the inlined loop, so keep single pushes for tiny writes
```

## mgba-188 — Guard optional observers once, at the top

### Generic form
Before:
```text
function end_frame(audio, observer):
    n = mix(audio)
    rate = compute_rate(audio)               // needed by the observer only
    packed = pack(audio, n)                  // needed by the observer only
    if observer != none:
        observer.rate(rate)
    if observer != none:
        observer.data(packed)
    return n
```
After:
```text
function end_frame(audio, observer):
    n = mix(audio)
    if observer != none:                     // one test in front of all observer work
        observer.rate(compute_rate(audio))
        observer.data(pack(audio, n))
    return n
// 2.2-2.8x per frame without an observer; no change with one
```

## mgba-189 — Give queues skip and early-exit operations that only move indices

### Generic form
Before:
```text
function skip(ring, n):
    trash = new array of n bytes
    read(ring, trash, n)                     // copies what nobody looks at
    free(trash)
```
After:
```text
function skip(ring, n):                      // the caller checks n <= filled bytes
    ring.tail += n
// constant time: 26x for 4 bytes, 40-46x for 64, 900x and more for 3,000
// between threads, store the new tail with release order, as read() does
```

## mgba-190 — Make alignment fast-path checks exactly as strict as the access size

### Generic form
Before:
```text
function read16(buffer, p):
    if (p & 3) == 0:                         // stricter than a 16-bit access needs
        return load16(buffer, p)
    return buffer[p] | (buffer[(p + 1) % len(buffer)] << 8)
```
After:
```text
function read16(buffer, p):                  // len(buffer) is even
    if (p & 1) == 0:                         // half of the aligned reads used to miss this path
        return load16(buffer, p)
    return buffer[p] | (buffer[(p + 1) % len(buffer)] << 8)
// 1.7-2.2x for a stream of aligned 16-bit reads
```

## mgba-194 — Use positional I/O instead of seek, write, seek back

### Generic form
Before:
```text
function write_at(f, at, data):          // also a race: all users of f share one position
    old = seek(f, 0, FROM_HERE)
    seek(f, at, FROM_START)
    write(f, data)
    seek(f, old, FROM_START)
```
After:
```text
function write_at(f, at, data):          // one call; safe from several threads
    done = 0
    while done < len(data):              // a short write is allowed: go on where it stopped
        done += write_file_at(f, at + done, view(data, done, len(data)))
// 1.6x for 16 bytes and for 4 KB
// on Windows the call still moves the shared position: do not mix it with plain reads and writes
```

## mgba-197 — Put a tiny bloom-style bitset in front of a membership scan

### Generic form
Before:
```text
function has(set, x):
    for y in set:
        if y == x: return true
    return false
```
After:
```text
function build(set):                   // again after every change to the set
    word = array(4)
    for y in set:
        for j in 0..4: word[j] |= 1 << ((y >> (5*j)) & 63)     // a different slice of the key each
    return word
function has(word, set, x):
    for j in 0..4:
        if ((word[j] >> ((x >> (5*j)) & 63)) & 1) == 0: return false     // certainly absent
    for y in set:                          // maybe present: exact check
        if y == x: return true
    return false
// 8x with 32 keys and 1% hits, 1.2-1.8x with 4 keys; no gain if half of the queries hit
// the four words fill up: with 1000 keys use a larger filter or a hash set
```

## mgba-198 — Hoist invariant masks and unroll small fixed trip counts

### Generic form
Before:
```text
function convert(regs, words, width):        // width can only be 1, 2, 4 or 8
    s = 0
    for g in 0..len(words) / 8:
        for k in 0..width:
            s += (words[8 * g + k] >> regs.shift) & regs.mask      // both read again each time
    return s
```
After:
```text
function convert(regs, words, width):
    shift, mask, s = regs.shift, regs.mask, 0
    if width == 1:                           // one copy per width, its inner loop written out
        for g in 0..len(words) / 8: s += (words[8 * g] >> shift) & mask
        return s
    if width == 2:
        for g in 0..len(words) / 8:
            s += ((words[8 * g] >> shift) & mask) + ((words[8 * g + 1] >> shift) & mask)
        return s
    for g in 0..len(words) / 8:              // widths 4 and 8 get copies of their own as well
        for k in 0..width: s += (words[8 * g + k] >> shift) & mask
    return s
// 1.4-2.35x with narrow vectors; 3.8-14x where wide ones could only be used for a fixed width
```

## mgba-199 — Recompute the aggregate mode whenever a subscriber leaves

### Generic form
Before:
```text
function add_watcher(m, w):
    append(m.watchers, w)
    if w.needs_steps:
        m.slow = true
function remove_watcher(m, w):
    remove(m.watchers, w)                // m.slow stays on until the program ends
```
After:
```text
function add_watcher(m, w):
    append(m.watchers, w)
    update_mode(m)
function remove_watcher(m, w):
    remove(m.watchers, w)
    update_mode(m)
function update_mode(m):
    slow = false
    for w in m.watchers:
        slow = slow or w.needs_steps
    if slow != m.slow:
        m.slow = slow
        m.leave_run_loop = true          // the loop that is running was chosen for the old mode
// counted: 51 instead of 98% of the time in the slow mode
// m.leave_run_loop is read at the next event, so the change takes effect there
```

## mgba-200 — Cancel a drain loop by swapping the queue head aside

### Generic form
Before:
```text
function drain(q):
    while q.head != null and not q.cancelled:         // flag tested for every event
        e = q.head; q.head = e.next
        run(e)
function cancel(q): q.cancelled = true
```
After:
```text
function drain(q):
    while q.head != null:
        e = q.head; q.head = e.next
        run(e)                            // may call cancel
function cancel(q):
    q.aside = q.head; q.head = null       // the loop sees an empty queue and ends
function restore(q):                      // before the next use, one rare branch
    if q.aside != null: q.head = q.aside; q.aside = null
// 0.96x: a flag that is nearly always false costs nothing here
// events added after cancel, before restore, must go to the list set aside
```

## mgba-201 — Apply all deltas first, then materialize once

### Generic form
Before:
```text
state = base
for d in deltas:
    apply(d, state)
    view = build_view(state)                 // the whole state, each time
return view
```
After:
```text
state = base
for d in deltas: apply(d, state)
return build_view(state)
// 64 KB state, 100 bytes per delta: 7.4-8.5x for 10 deltas, 17x for 50, 1.0x for one
// correct only when no delta reads the view
```

## mgba-203 — Publish on change instead of making synchronous cross-thread queries

### Generic form
Before:
```text
function on_draw(ui):                        // 60 times per second, on the UI thread
    v = ask(ui.worker, "speed")              // both threads stop for a round trip
    draw_text(v)
```
After:
```text
function publish_speed(w, v):                // owner; w.last starts at none
    if v != w.last:
        w.last = v
        store_release(w.shared.speed, v)     // one word; use a lock or a message for more
function on_draw(ui):
    draw_text(load_acquire(ui.worker.shared.speed))
// 100x or more per read, even against a worker that spins (40 ns); a sleeping one costs more
// the value may be old by one update; w.last saves the write when nothing changed
```

## mgba-205 — Poll values fast, rediscover topology slowly, cache immutable properties

### Generic form
Before:
```text
function poll(m):                        // 60 times a second
    m.devices = []
    for id in list_devices():
        append(m.devices, open_device(id))
    for d in m.devices:
        d.name = read_name(d)
        d.state = read_state(d)
```
After:
```text
function poll(m):
    if now() >= m.next_scan:
        m.next_scan = now() + SCAN_PERIOD    // some seconds, or when the system reports a change
        ids = list_devices()
        close_missing(m.devices, ids)
        for id in ids:
            if m.devices[id] == none:
                d = open_device(id)
                d.name = read_name(d)    // cannot change while it is open
                m.devices[id] = d
    for d in values_of(m.devices):
        d.state = read_state(d)          // fails if it was just pulled out: until the next scan
// counted with 10 steps for a list and 5 for an open: 8,481 instead of 101,600 steps in a minute
// a new device is noticed up to SCAN_PERIOD later, unless the system reports it
```

## mgba-207 — Let buffers with disjoint lifetimes share one allocation

### Generic form
Before:
```text
filter_row(width)
    tmp = alloc(filter_bytes(width)); run_filter(tmp); free(tmp)
measure_row(width)
    tmp = alloc(measure_bytes(width)); run_measure(tmp); free(tmp)
```
After:
```text
init(width)                                   // once per thread
    scratch = aligned_alloc(64, max(filter_bytes(width), measure_bytes(width)))
filter_row(width):  run_filter(scratch)
measure_row(width): run_measure(scratch)
```

## mgba-208 — Intern constant keys and build short-lived records on the stack

### Generic form
Before:
```text
function make_event(address, value, width):
    e = map()
    put(e, new_string("address"), box(address))      // a heap string and a heap value per field
    put(e, new_string("value"), box(value))
    put(e, new_string("width"), box(width))
    return e
```
After:
```text
KEYS = ["address", "value", "width"]         // static, made once
function make_event(address, value, width):
    return {keys: KEYS, values: [address, value, width]}     // the record lives on the stack
// 30x for a record of 4 fields; the receiver must copy what it keeps after the call
```

## mgba-209 — Send large buffers to the page allocator and small ones to malloc

### Generic form
Before:
```text
fn new_block(bytes) {
    return map_pages(bytes)           // one kernel area for each block
}
```
After:
```text
fn new_block(bytes) {
    if bytes < 2097152 {
        return heap_alloc(bytes)
    }
    return map_pages(bytes)
}
fn free_block(b) {
    if b.size < 2097152 {
        heap_free(b)
    } else {
        unmap_pages(b)
    }
}
```

## mgba-211 — Move the pipeline sync point so stages overlap

### Generic form
Before:
```text
function frame(video, cpu, n):
    cpu.make(n)
    video.draw(n)
    video.wait(n)                        // at the end of each frame: the two never run together
```
After:
```text
function frame(video, cpu, n):           // the picture is one frame late
    cpu.make(n)
    if n > 0:
        video.wait(n - 1)                // before the new one is handed over
    video.draw(n)
function finish(video, n):               // before the pictures are read or saved
    if n > 0:
        video.wait(n - 1)
// timed as handing over with one place against waiting for the answer: 5.1 to 7x faster with items of 2 us,
// 2.6 to 3.3x with uneven ones, 1.8 to 1.9x with 20 us; against doing both in one thread 0.8 to 1.9x
```

## mgba-215 — Drop the backlog on a rate change and keep watermarks within capacity

### Generic form
Before:
```text
function on_speed_change(p, speed):
    p.speed = speed                      // the queue holds a second of sound from the fast phase
```
After:
```text
function on_speed_change(p, speed):
    p.speed = speed
    lock(p.mutex)
    p.used = 0                           // the backlog belongs to the past
    p.read = p.write
    p.high = min(p.wanted, p.capacity - BLOCK)   // the producer waits above this mark
    unlock(p.mutex)
    signal(p.has_room)                   // a producer may be waiting for room
// simulated, 1,500 random schedules: a waiting producer always goes on; the sound follows a
// change of speed at once instead of after the 1 s in the queue
```

## mgba-216 — Add an index together with every new lookup key

### Generic form
Before:
```text
function find_by_md5(db, md5):           // db.rows; only db.by_crc has an index
    for i in 0..length(db.rows):
        if db.rows[i].md5 == md5:
            return db.rows[i]
    return none
```
After:
```text
function add_row(db, row):
    append(db.rows, row)
    if not has(db.by_md5, row.md5):      // the first one wins, as in the scan
        set(db.by_md5, row.md5, row)     // the same change that adds the lookup adds its index
function find_by_md5(db, md5):
    return get(db.by_md5, md5)
// timed: 19x faster with 1,000 rows, 650x with 30,000; building costs about 30 ns for each row
// with 16 rows the scan was 3x faster; every index also costs time when a row is added
```

## mgba-224 — Hide byte order behind macros that compile to the host's native swapping load

### Generic form
Before:
```text
function load_be32(bytes, at):           // the file has the highest byte first
    return u32((bytes[at] << 24) | (bytes[at + 1] << 16) | (bytes[at + 2] << 8) | bytes[at + 3])
```
After:
```text
function load_be32(bytes, at):
    x = load_word(bytes, at)             // one load in the order of the machine
    if LITTLE_ENDIAN:                    // known when the program is built
        x = swap_bytes(x)                // one instruction; load and swap in one with movbe or lwbrx
    return x
// timed on x86-64: 2.0 to 3.1x faster than four bytes, for a file with the lowest byte first 1.6 to 3.2x
```

## mgba-227 — Track dirty output units and snapshot their inputs

### Generic form
Before:
```text
function draw_frame(lines, source, out):
    for y in 0..len(lines):
        draw_line(out[y], source[y], lines[y].registers)
```
After:
```text
function draw_frame(lines, source, out):
    for y in 0..len(lines):
        r = lines[y].registers               // everything the line depends on, by value
        if lines[y].source_dirty or r != lines[y].drawn_with:
            lines[y].drawn_with = r          // starts as a value that never occurs
            lines[y].source_dirty = false
            draw_line(out[y], source[y], r)
// 128 lines of 240 pixels: 6-14x when nothing changes, 3.5-4.3x when 10% of the lines change
// loses (0.86-0.89x) when every line changes; out must survive from frame to frame
```

## mgba-228 — Keep a compacted active subset, rebuilt only on mutation

### Generic form
Before:
```text
function per_frame(slots, frame):            // 64-byte slots, most of them off
    s = 0
    for x in slots:
        if x.on: s += x.a * 3 + x.b + frame
    return s
```
After:
```text
function on_slots_changed(m):
    m.active = []
    for x in m.slots:
        if x.on: m.active.append(x.a * 3 + x.b)            // derived value, stored densely
function per_frame(m, frame):
    s = 0
    for v in m.active: s += v + frame
    return s
// 64 passes per rebuild: 34-37x with 16 of 1,024 slots on, 2-2.4x with 2 of 16
// 4-7.5x even with all of them on, from the dense layout; the gain shrinks with fewer passes per rebuild
```

## mgba-230 — Pack sort key and payload into one word; generate one inner loop per mode

### Generic form
Before:
```text
function blend(line, layer):         // lower priority number wins; an earlier layer keeps ties
    for i in 0..len(line):
        if layer[i].prio < line[i].prio:
            line[i].prio = layer[i].prio
            line[i].colour = layer[i].colour
```
After:
```text
function pack(p): return (p.prio << 24) | p.colour        // colour fits in 24 bits, priority in 8
function blend(line, layer):         // unsigned 32-bit words
    for i in 0..len(line):
        if (layer[i] >> 24) < (line[i] >> 24): line[i] = layer[i]
// 1.45-1.64x
// comparing the whole words instead would let the colour decide ties
```

## mgba-231 — Load packed sub-word data a word at a time and unpack with constant shifts

### Generic form
Before:
```text
function unpack(packed, palette, n): // 2-bit pixels, lowest bits first; n a multiple of 8
    out = []
    for i in 0..n:
        out.append(palette[(packed[i >> 2] >> (2 * (i & 3))) & 3])
    return out
```
After:
```text
function unpack(packed, palette, n):
    out = []
    for i in 0..n div 8:
        w = load_le16(packed, 2 * i)           // 8 pixels in one load
        out.append(palette[w & 3])
        out.append(palette[(w >> 2) & 3])
        out.append(palette[(w >> 4) & 3])
        out.append(palette[(w >> 6) & 3])
        out.append(palette[(w >> 8) & 3])
        out.append(palette[(w >> 10) & 3])
        out.append(palette[(w >> 12) & 3])
        out.append(palette[w >> 14])
    return out
// 2.3-2.7x; other lengths need a tail loop
```

## mgba-232 — Store history as reversible XOR deltas, diffed word-wide

### Generic form
Before:
```text
function make_delta(old, cur):               // equal size, a multiple of 8 bytes
    runs = []
    for i in 0..len(cur):                    // a byte at a time
        d = old[i] ^ cur[i]
        if d != 0: runs.append([i, d])
    return runs
function apply(state, runs):
    for (i, d) in runs: state[i] = state[i] ^ d
    return state
```
After:
```text
function make_delta(old, cur):
    runs = []
    for i in 0..len(cur) step 8:             // equal words cost one comparison
        d = load_word(old, i) ^ load_word(cur, i)
        if d != 0: runs.append([i, d])
    return runs
function apply(state, runs):                 // the same call goes back and forward
    for (i, d) in runs: store_word(state, i, load_word(state, i) ^ d)
    return state
// 2.6-7.5x when 10 of 64 KB of bytes changed; 0.2-2.1x when everything changed
// a plain copy of the 64 KB is 2-3x faster than making the delta: the gain is memory, not time
```

## mgba-235 — Store the full hash with each entry; grow geometrically with a fresh seed

### Generic form
Before:
```text
function find(key):
    h = hash(key)
    for e in buckets[h & MASK]:
        if e.key == key: return e.value      // a pointer, then a long compare, for each entry
    return null
```
After:
```text
function find(key):
    h = hash(key)
    for e in buckets[h & MASK]:
        if e.hash == h and e.key == key: return e.value  // e.hash lies in the bucket itself
    return null
// 7.0-7.4x with 8 entries per bucket and keys of 30 bytes that share a prefix; growing needs no new hashing
// 4 more bytes per entry; no gain for integer keys. With a new seed after growth the hashes are computed again
```
