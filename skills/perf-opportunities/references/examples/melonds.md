# Before/after examples for melonds cards (101 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## melonds-NNN /{p=1;print;next} /^## /{p=0} p' melonds.md

## melonds-003 — Generate one specialised handler per operand variant

### Generic form
Before:
```text
handler_add(state, s):
    y = operand(s.kind, state, s)      // immediate, or register shifted 4 ways
    state.r[s.dst] = state.r[s.a] + y
step.fn = HANDLER[op]
```
After:
```text
// one generated function per (op, kind); the kind is a constant inside it
handler_add_shl(state, s):
    state.r[s.dst] = state.r[s.a] + (state.r[s.b] << s.imm)
handler_add_imm(state, s):
    state.r[s.dst] = state.r[s.a] + s.imm
...
step.fn = HANDLER[op][kind]            // the kind is resolved once, at decode
// many distinct handlers in random order can mispredict more than they save
```

## melonds-004 — Fixed-slot event table with an occupancy bitmask

### Generic form
Before:
```text
each step:
    for every component: if component.due(now): run it
```
After:
```text
deadline[KINDS], active bitmask
schedule(k, t): deadline[k] = t; active |= 1 << k
next(): best = END; m = active
    while m != 0:
        k = lowest_set_bit(m); m = m & (m-1)
        if deadline[k] < best: best = deadline[k]; who = k
// for a few dozen kinds at most
```

## melonds-006 — Keep an active-set bitmask to skip idle units

### Generic form
Before:
```text
function tick(units):                // every step; most units are off
    for u in units:
        if (u.control & 0x84) == 0x80: run(u)
```
After:
```text
function on_control_write(active, i, control):     // rare: keep the mask up to date
    bit = 1 << i
    return (active | bit) if (control & 0x84) == 0x80 else (active & ~bit)
function tick(units, active):
    while active != 0:
        run(units[count_trailing_zeros(active)])
        active = active & (active - 1)
// 12-39x with 1 of 16 active
// with all 16 active: 2.8x with AVX-512, 0.7x in a baseline build
```

## melonds-007 — Update each component only as often as its precision requires

### Generic form
Before:
```text
function run(devices, steps):
    for n in 0..steps:
        for d in devices:
            advance(d, 1)
```
After:
```text
function run(devices, steps):            // steps: a multiple of 64
    for n in 0..steps step 64:
        for k in 0..64:
            for d in devices:
                if d.fine:               // in the real thing two lists, or two calls
                    advance(d, 1)
        for d in devices:                // their effect is seen only at the end of a line
            if not d.fine:
                advance(d, 64)
// timed with 2 fine and 3 coarse devices: 1.9 to 2.4x faster
// a coarse device may act up to 63 steps late; one that others read in between belongs to the fine ones
```

## melonds-009 — Flatten configuration into a page-granular lookup table

### Generic form
Before:
```text
function attributes(addr):
    for r in ranges:
        if addr >= r.start and addr < r.end: return r.value
    return 0
```
After:
```text
// on every change of the ranges, which start and end on 4 KB boundaries:
for p in 0..256: table[p] = find_range_value(p << 12)
function attributes(addr): return table[addr >> 12]       // addr < 256 * 4096
// 1.7-1.9x for 3 ranges, 2.9-3.4x for 12, 10x for 40
// a change costs one pass over the table; ranges that end inside a page need the slow way
```

## melonds-010 — Cache a direct pointer to the current region; refresh it only on region change

### Generic form
Before:
```text
function fetch_all(bus, addrs):
    out = []
    for a in addrs:
        r = find_region(bus, a)      // range tests for every access
        out.append(r.bytes[a - r.start])
    return out
```
After:
```text
function fetch_all(bus, addrs):      // every address belongs to some region
    out = []
    lo = 0; hi = 0; bytes = none     // the current region covers lo..hi
    for a in addrs:
        if a < lo or a >= hi:        // left the region: look it up again
            r = find_region(bus, a)
            lo = r.start; hi = r.start + len(r.bytes); bytes = r.bytes
        out.append(bytes[a - lo])
    return out
// 3.3-5x with a jump every 4 to 64 accesses, testing only at jumps
// drop the cached region when the mapping changes
```

## melonds-011 — Replace mode-flag parameters with dedicated entry points

### Generic form
Before:
```text
function read(m, a, how):                // how: 1 = code, 2 = data
    if how == 1:
        m.time += 2
    if how == 2:
        m.time += 1
        if a == m.watch:
            m.stop = true
    return m.ram[a & 1023]
function fetch(m, pc):
    return read(m, pc, 1)
function load_word(m, a):
    return read(m, a, 2)
```
After:
```text
function read_code(m, a):
    m.time += 2
    return m.ram[a & 1023]
function read_data(m, a):
    m.time += 1
    if a == m.watch:
        m.stop = true
    return m.ram[a & 1023]
function fetch(m, pc):                   // the caller always knew it
    return read_code(m, pc)
function load_word(m, a):
    return read_data(m, a)
// timed, functions that stay calls: 1.07 to 1.26x faster; no gain where the compiler puts them in place
```

## melonds-015 — Compute the expensive interpolation weight once, reuse it for every attribute

### Generic form
Before:
```text
for x in 0..n:
    f1 = (n - x) * wr;  f2 = x * wl
    for k in attributes:
        out[k] = (f1 * left[k] + f2 * right[k]) / (f1 + f2)       // one divide each
```
After:
```text
for x in 0..n:
    f1 = (n - x) * wr;  f2 = x * wl
    t = (f2 << 16) / (f1 + f2)                 // one divide per pixel
    for k in attributes:
        out[k] = left[k] + (((right[k] - left[k]) * t) >> 16)     // 64-bit product
// t is rounded: a 20-bit attribute was off by up to 8 steps
```

## melonds-017 — Split a loop by region so classification happens once per region

### Generic form
Before:
```text
for k in 0..n:                    # 0 <= D <= H
  if k < D: out[k] = x[k] + history[H + k - D]
  else:     out[k] = x[k] + x[k - D]
```
After:
```text
cut = min(D, n)
for k in 0..cut:   out[k] = x[k] + history[H - D + k]
for k in cut..n:   out[k] = x[k] + x[k - D]   # no test, vectorises
```

### Opus bc469b8e 2013-06-15 · `celt/cwrs.c` · `cwrsi`
Signal: a loop that reads a symmetric table as table[min(a,b)][max(a,b)] on every iteration while one index changes monotonically.
Source: https://github.com/xiph/opus/commit/bc469b8e (BSD-3-Clause)
Before:
```c
#define CELT_PVQ_U(_n,_k) (CELT_PVQ_U_ROW[IMIN(_n,_k)][IMAX(_n,_k)])
k0=_k;
for(p=CELT_PVQ_U(_n,_k);p>_i;p=CELT_PVQ_U(_n,_k))_k--;
_i-=p;
```
After:
```c
k0=_k;
p=CELT_PVQ_U(_n,_k);
if(_k>_n){
  const opus_uint32 *row;
  row=CELT_PVQ_U_ROW[_n];
  for(;p>_i&&_k>_n;p=row[_k])_k--;
}
for(;p>_i;p=CELT_PVQ_U_ROW[_k][_n])_k--;
_i-=p;
```

### Opus 533dbe70 2013-06-15 · `celt/cwrs.c` · `cwrsi`
Signal: a linear search loop whose condition includes both a value test and a bound test, where the bound value could be checked once before entering.
Source: https://github.com/xiph/opus/commit/533dbe70 (BSD-3-Clause)
Before:
```c
p=CELT_PVQ_U(_n,_k);
if(_k>_n){
  const opus_uint32 *row;
  row=CELT_PVQ_U_ROW[_n];
  for(;p>_i&&_k>_n;p=row[_k])_k--;
}
for(;p>_i;p=CELT_PVQ_U_ROW[_k][_n])_k--;
```
After:
```c
p=CELT_PVQ_U(_n,_k);
if(_k>_n){
  const opus_uint32 *row;
  opus_uint32        q;
  row=CELT_PVQ_U_ROW[_n];
  q=row[_n];
  if(q>_i){
    p=q;
    _k=_n;
  }
  else for(;p>_i;p=row[_k])_k--;
}
for(;p>_i;p=CELT_PVQ_U_ROW[_k][_n])_k--;
```

## melonds-018 — Clamp loop bounds up front instead of bounds-checking each iteration

### Generic form
Before:
```text
for each state s:
    for each previous state p in 0..N:
        if abs(s - p) > MAX_DELTA: continue     # state index = scale factor - base
        relax(s, p)
for each pixel: for each of 9 neighbours: if inside(n): read via address computation
```
After:
```text
for each state s:
    lo = max(0, s - MAX_DELTA); hi = min(N, s + MAX_DELTA + 1)
    for p in lo..hi: relax(s, p)
for interior pixels: read 9 neighbours from three row pointers
for border pixels: checked path
```

## melonds-020 — Fold an enable flag into a threshold so one compare covers both cases

### Generic form
Before:
```text
function visible(v, enabled, ref):   // called per element; v is unsigned
    if enabled: return v > ref
    return v != 0
```
After:
```text
function set_threshold(enabled, ref):          // when enabled or ref is written
    return ref if enabled else 0
function visible(v, threshold):
    return v > threshold
// 1.5-2.7x per call
// no gain in a loop where the compiler can hoist the test on "enabled"
```

## melonds-022 — Give reduced-requirement variants their own stripped-down path

### Generic form
Before:
```text
function draw_mask(line, p):             // a shadow mask changes only the stencil bit
    for x in p.left..p.right:
        z = p.z + (x - p.left) * p.dz
        colour = shade(p, x)             // colour and texture that nobody uses
        if p.alpha > p.alpha_ref and z >= line.depth[x]:    // hidden pixels only
            line.stencil[x] = 1
```
After:
```text
function draw_mask(line, p):
    if p.alpha <= p.alpha_ref:           // the same for the whole mask
        return
    for x in p.left..p.right:
        z = p.z + (x - p.left) * p.dz
        if z >= line.depth[x]:
            line.stencil[x] = 1
// timed: 2.7 to 3.3x faster
// two functions must now change together when the rule for the depth changes
```

## melonds-023 — Pad buffers with a sentinel border to remove edge cases

### Generic form
Before:
```text
function edges(z, w, h):             // counts cells whose right or lower neighbour differs; outside counts as 0
    n = 0
    for y in 0..h:
        for x in 0..w:
            r = 0; d = 0
            if x + 1 < w: r = z[y * w + x + 1]
            if y + 1 < h: d = z[(y + 1) * w + x]
            if z[y * w + x] != r or z[y * w + x] != d: n += 1
    return n
```
After:
```text
function edges(z, w, h):             // z has one extra column and row of zeros: (w + 1) * (h + 1) cells
    p = w + 1; n = 0
    for y in 0..h:
        for x in 0..w:
            i = y * p + x
            if z[i] != z[i + 1] or z[i] != z[i + p]: n += 1
    return n
// 3.6-13.5x with four neighbours and a border on all sides
// the border must be restored if anything writes into it
```

## melonds-024 — Pipeline a producer thread one row ahead with a counting semaphore

### Generic form
Before:
```text
function show_frame(frame):                  // consumer
    render_all(frame)                        // starts after the last frame has been used
    for y in 0..frame.height:
        use_row(frame.rows[y])
```
After:
```text
function render_thread(frame):               // starts as early as its inputs are fixed
    for y in 0..frame.height:
        frame.rows[y] = render_row(y)
        sem_post(frame.ready)                // starts at 0, one count per finished row
function show_frame(frame):
    for y in 0..frame.height:
        sem_wait(frame.ready)                // waits only if it has caught up
        use_row(frame.rows[y])
// overlaps the two threads: at best the time of the slower one instead of the sum
// no gain if a row needs data from later rows, or if rows take less time than a semaphore
```

## melonds-025 — Hand off a snapshot, not shared live state

### Generic form
Before:
```text
function frame(m, painter):              // the painter thread reads m.registers and holds the lock while it draws
    m.run_until_picture_ends()           // waits for the lock at each write to a register
    painter.start(m.registers)
```
After:
```text
function frame(m, painter):
    m.run_until_picture_ends()
    painter.wait_until_done()            // the last picture; only if the painter is slower than this thread
    painter.start(copy_of(m.registers))  // from here on nobody else changes them
// simulated for 500 pictures during which 20 registers change: 0 instead of 499 waits for the lock
// large areas are better counted by version or copied only where they have changed
```

## melonds-026 — Keep a neighbour-dependent pass streaming by lagging it one row

### Generic form
Before:
```text
for y in 0..h: render_row(y, frame.row(y))
for y in 0..h:                               // a second pass over a cold frame
    below = frame.row(min(y + 1, h - 1))
    for x in 0..w: out.row(y)[x] = (frame.row(y)[x] + below[x]) >> 1
```
After:
```text
if h == 0: return
render_row(0, a)                             // a and b: two row buffers
for y in 0..h:
    if y + 1 < h: render_row(y + 1, b)
    else: copy(a, b)                         // the last row stands in for the row below it
    for x in 0..w: out.row(y)[x] = (a[x] + b[x]) >> 1
    swap(a, b)
// 2.1-3.5x for 256 x 192, 2.8-4.8x for 1920 x 1080 (the big frame is allocated per call)
// 0.8-0.9x for one row
```

## melonds-027 — Partition at production time and pass pointer arrays

### Generic form
Before:
```text
function draw(items):
    for c in 0..CLASSES:
        for it in items:                     // one full pass per class
            if it.class == c: emit(it)
```
After:
```text
function draw(items):
    start = array(CLASSES + 1, 0)
    for it in items: start[it.class + 1] += 1        // or counted while the items are produced
    for c in 0..CLASSES: start[c + 1] += start[c]
    order = array(len(items), 0)
    for i in 0..len(items):
        c = items[i].class
        order[start[c]] = i                  // an index, not a copy of a large record
        start[c] += 1
    for i in order: emit(items[i])
// 1.8-2.0x with 8 classes and 5,000 records of 136 bytes, counting included; the order within a class stays
// with 2 or 3 classes the plain passes are as good
```

## melonds-028 — Pack a multi-field ordering into one integer key

### Generic form
Before:
```text
function f(items):                   // by group, then y, then x; ties keep input order
    order = [i for i in 0..length(items)]
    sort(order, key = cmp(items, compare_fields))
    return order
function compare_fields(a, b):
    if a.group != b.group: return -1 if a.group < b.group else 1
    if a.y != b.y: return -1 if a.y < b.y else 1
    if a.x != b.x: return -1 if a.x < b.x else 1
    return 0
```
After:
```text
function f(items):                     // group < 2^8, y and x < 2^16, fewer than 2^24 items
    keys = []
    for i in 0..length(items):
        it = items[i]
        keys.append(it.group << 56 | it.y << 40 | it.x << 24 | i)
    sort(keys)                             // plain integers; the index breaks ties
    return [k & 0xffffff for k in keys]
// each field must fit its bit range and be unsigned (flip the sign bit otherwise)
// 2x at 100 items, 4x at 100k
// packing inside the comparator instead of once per item was slower at 100 items (0.8x)
```

## melonds-030 — Precompute a per-row mask and test bits in the inner loops

### Generic form
Before:
```text
for layer in layers:
    for x in 0..n:
        if x in window0: allow = win0_layers
        else if x in window1: allow = win1_layers
        else: allow = outside_layers
        if allow has layer and src[layer][x] is opaque: out[x] = src[layer][x]
```
After:
```text
fill mask[0..n] with outside_layers            // once per row, lowest priority first
fill mask[window1, clipped to 0..n] with win1_layers
fill mask[window0, clipped to 0..n] with win0_layers
for layer in layers:
    for x in 0..n:
        if mask[x] has layer and src[layer][x] is opaque: out[x] = src[layer][x]
```

## melonds-031 — Check several coordinates against power-of-two bounds with one OR and mask

### Generic form
Before:
```text
function inside(x, y, n):            // signed 32-bit x and y, size n
    return x >= 0 and y >= 0 and x < n and y < n
```
After:
```text
function inside(x, y, n):            // n must be a power of two
    return ((x | y) & ~(n - 1)) == 0           // negative values have the high bits set
// 1.04-1.38x when most points are inside, 1.05-1.2x with random points
```

## melonds-032 — Replace per-element modulo with a wrapping counter

### Generic form
Before:
```text
for i in 0..n:
    phase = i % N
    use(phase)
```
After:
```text
phase = 0
for i in 0..n:
    use(phase)
    phase += 1
    if phase == N: phase = 0
```

## melonds-033 — Render once into a tagged line buffer, composite in a separate pass

### Generic form
Before:
```text
function line(layers, out):                  // out is cleared; colour 0 is transparent
    for p in 0..LEVELS:
        level = LEVELS - 1 - p               // the least important first
        for l in layers:
            for x in 0..WIDTH:
                c = fetch(l, x)              // each layer is fetched once per level
                if c != 0 and l.priority == level: out[x] = palette[c]
```
After:
```text
function line(layers, out):
    best = array(WIDTH, NONE)                // NONE: greater than every tag
    for l in layers:
        for x in 0..WIDTH:
            c = fetch(l, x)
            tag = (l.priority << 8) | c      // c < 256
            if c != 0 and (tag >> 8) <= (best[x] >> 8): best[x] = tag
    for x in 0..WIDTH:
        if best[x] != NONE: out[x] = palette[best[x] & 255]
// 3.7-4.75x for 4 layers and 4 levels; with <= the later layer wins a tie, as before
// if the caller can skip a layer outside its own level before the pixel loop, little of the gain is left
```

## melonds-034 — Tabulate small periodic waveforms

### Generic form
Before:
```text
for each output sample:
    phase = (pos >> 16) and 7
    out = phase < 7 - duty ? LOW : HIGH
    pos += step
```
After:
```text
// once: every duty and phase
for d in 0..8: for p in 0..8: WAVE[d][p] = p < 7 - d ? LOW : HIGH
row = WAVE[duty and 7]                         // picked when the duty register is written
for each output sample:
    out = row[(pos >> 16) and 7]
    pos += step
```

## melonds-036 — Default builds to an optimised configuration

### Generic form
Before:
```text
function flags(kind):                    // kind: what the user has asked for, or none
    if kind == "release":
        return ["-O3"]
    if kind == "debug":
        return ["-g"]
    return []                            // no optimisation at all, and nobody notices
```
After:
```text
function flags(kind):
    if kind == none:
        kind = "release"                 // only a start value: the user can still choose
    if kind == "release":
        return ["-O3"]
    if kind == "debug":
        return ["-g", "-Og"]             // people try the program with this one too
    fail("unknown kind of build: " + kind)
// counted over the three ways to call it (nothing, "release", "debug"): 3 instead of 1 optimised builds
```

## melonds-042 — Overlay several exit flags on one word and test them together

### Generic form
Before:
```text
function must_stop(cpu):             // tested in the hot loop
    return cpu.halted != 0 or cpu.irq != 0 or cpu.idle != 0 or cpu.reset != 0
```
After:
```text
// store the four byte flags side by side in one aligned 32-bit word
function must_stop(flags):           // flags: the 4 bytes
    return load_le32(flags, 0) != 0  // which one fired is worked out only after leaving
// 3x
```

## melonds-043 — Skip a pass when its input is provably empty

### Generic form
Before:
```text
function overlay(out, lines):
    for l in lines:
        for x in 0..len(out):                // most lines hold nothing at all
            if l.pixels[x] != 0: out[x] = l.pixels[x]
    return out
```
After:
```text
function overlay(out, lines):                // l.drawn: set by whoever writes a pixel
    for l in lines:
        if not l.drawn: continue
        for x in 0..len(out):
            if l.pixels[x] != 0: out[x] = l.pixels[x]
    return out
// 5.4-5.8x when 90% of the lines are empty
// no loss (0.99-1.17x) when none are
```

## melonds-044 — SIMD within a register: process packed channels in one integer

### Generic form
Before:
```text
function brighten(px, f):                    // three 6-bit channels at bits 0, 8, 16; f in 0..=16
    r = px & 63; g = (px >> 8) & 63; b = (px >> 16) & 63
    r += ((63 - r) * f) >> 4
    g += ((63 - g) * f) >> 4
    b += ((63 - b) * f) >> 4
    return r | (g << 8) | (b << 16)
```
After:
```text
function brighten(px, f):
    if f == 0: return px & 0x3f3f3f          // the neutral factor is common: test it once per line
    rb = px & 0x3f003f                       // the gap between the fields takes the product
    g = px & 0x3f00
    rb += (((0x3f003f - rb) * f) >> 4) & 0x3f003f
    g += (((0x3f00 - g) * f) >> 4) & 0x3f00
    return rb | g
// 1.5-1.6x per pixel; the neutral factor 3.8-10x
// each field needs as many free bits above it as the product adds (here 5)
```

## melonds-046 — Cache a direct pointer for the common unambiguous mapping

### Generic form
Before:
```text
function read(banks, mapped, a):             // mapped[page]: bit set of banks visible there
    v = 0
    m = mapped[a >> 14]
    for b in 0..7:
        if ((m >> b) & 1) != 0:
            v = v | banks[b][a & 0x1ffff]    // overlapping banks are combined
    return v
```
After:
```text
direct = {}                                  // page -> bank, only for pages with exactly one
function on_map_change(mapped, page):        // also run once for every page at startup
    direct[page] = -1
    if popcount(mapped[page]) == 1:
        direct[page] = lowest_bit(mapped[page])
function read(banks, mapped, a):
    b = direct[a >> 14]
    if b >= 0:
        return banks[b][a & 0x1ffff]
    v = 0
    m = mapped[a >> 14]
    for k in 0..7:
        if ((m >> k) & 1) != 0:
            v = v | banks[k][a & 0x1ffff]
    return v
// 3.3x per read when each page has one bank out of seven
```

## melonds-047 — Store an index, resolve it at the last moment

### Generic form
Before:
```text
function compose(layers, width, palette):    // 0 = transparent
    for layer in layers:                     // back to front
        for x in 0..width:
            i = layer.index[x]
            if i != 0: out[x] = expand(palette[layer.base + i])
```
After:
```text
function compose(layers, width, palette):
    for layer in layers:
        for x in 0..width:
            i = layer.index[x]
            if i != 0: key[x] = layer.base + i             // key starts as the backdrop entry
    for x in 0..width: out[x] = expand(palette[key[x]])
// expand = second table plus channel scaling, opaque layers: 1.9-2x with 4 layers, 2.7-2.8x with 8
// a tie with one layer; loses (0.76-0.95x, 1 to 4 layers) when resolving is a single table read
```

## melonds-049 — Update derived tables incrementally

### Generic form
Before:
```text
function set(state, table, k, value):        // 16 settings, each covers 256 entries
    state[k] = value
    for i in 0..len(table): table[i] = derive(state[i >> 8], i & 255)
```
After:
```text
function set(state, table, k, value):
    if state[k] == value: return
    state[k] = value
    for i in 0..256: table[(k << 8) + i] = derive(value, i)
// 10-13x when one of the 16 settings changes
// 1.1-1.4x when all of them change
```

## melonds-050 — Swap buffer pointers instead of copying buffers

### Generic form
Before:
```text
render(back)
copy(back, front)                            // a whole frame
show(front)
```
After:
```text
render(buffer[back])
back = 1 - back                              // the finished frame is now the other one
show(buffer[1 - back])
// 1.1-1.9x for 256 x 192 words with a very cheap renderer
// render() must draw every pixel: its buffer holds the frame before the last one
// with two threads, exchange the index under a lock or with an atomic exchange, and use three buffers
```

### Opus 44c63350 2008-03-25 · `libcelt/vq.c` · `alg_quant`
Signal: a per-iteration block that copies an entire array to a second buffer, modifies one element of the copy, then swaps the buffer pointers.
Source: https://github.com/xiph/opus/commit/44c63350 (BSD-3-Clause)
Before:
```c
for (n=0;n<N;n++)
   ny[n] = y[n];
ny[nbest.pos] += s;
for (n=0;n<N;n++)
   iny[n] = iy[n];
iny[nbest.pos] += is;
xy = nbest.xy; yy = nbest.yy; yp = nbest.yp;
tmp_ny = ny;   ny = y;   y = tmp_ny;
tmp_iny = iny; iny = iy; iy = tmp_iny;
```
After:
```c
is = signx[j]*pulsesAtOnce;
s = SHL16(is, yshift);
xy = xy + MULT16_16(s,X[j]);
yy = yy + 2*MULT16_16(s,y[j]) + MULT16_16(s,s);
yp = yp + MULT16_16(s, P[j]);
y[j] += s;
iy[j] += is;
```

### Opus fe419836 2008-02-12 · `libcelt/vq.c` · `alg_quant`
Signal: a loop that copies whole arrays from a "next" buffer to a "current" buffer (or shifts rows of a 2-D array down a ranked list) element by element on every iteration.
Source: https://github.com/xiph/opus/commit/fe419836 (BSD-3-Clause)
Before:
```c
float y[L][N];   int iy[L][N];
float ny[L][N];  int iny[L][N];
/* ... insert new best at position id ... */
for (k=L-1;k>id;k--)
{
   for (n=0;n<N;n++)
      ny[k][n] = ny[k-1][n];
   for (n=0;n<N;n++)
      iny[k][n] = iny[k-1][n];
}
/* ... end of iteration ... */
for (k=0;k<L;k++)
{
   for (n=0;n<N;n++)
      y[k][n] = ny[k][n];
   for (n=0;n<N;n++)
      iy[k][n] = iny[k][n];
}
```
After:
```c
float _y[L][N], _ny[L][N];  int _iy[L][N], _iny[L][N];
float *(ny[L]), *(y[L]);    int *(iny[L]), *(iy[L]);
for (m=0;m<L;m++) { ny[m]=_ny[m]; iny[m]=_iny[m]; y[m]=_y[m]; iy[m]=_iy[m]; }
/* ... insert new best at position id ... */
tmp_ny = ny[L-1]; tmp_iny = iny[L-1];
for (k=L-1;k>id;k--)
{
   ny[k] = ny[k-1];
   iny[k] = iny[k-1];
}
ny[id] = tmp_ny; iny[id] = tmp_iny;
/* ... end of iteration ... */
for (k=0;k<L;k++)
{
   tmp_ny = ny[k];   ny[k] = y[k];   y[k] = tmp_ny;
   tmp_iny = iny[k]; iny[k] = iy[k]; iy[k] = tmp_iny;
}
```

## melonds-051 — Read GPU results back asynchronously through a staging buffer

### Generic form
Before:
```text
for k in outputs
    run_kernel(k)
    read_blocking(device[k], host[k], size[k])       // waits each time
```
After:
```text
// staging is page-locked and large enough for one batch
used = 0; pending = []
for k in outputs
    run_kernel(k)
    start_read(device[k], staging + used, size[k])
    pending.append((host[k], used, size[k]))
    used += size[k]
wait_for_device()
for (dst, off, len) in pending: copy(dst, staging + off, len)
```

## melonds-052 — Keep big data on the GPU; send it a small per-pixel recipe

### Generic form
Before:
```text
function compose(gpu, layers, w, h, s):  // the 3D layer has s x s pixels for each pixel of the others
    big = gpu.read_back(w * s, h * s)    // waits
    out = zeros(w * s * h * s)
    for y in 0..h * s:
        for x in 0..w * s:
            i = floor(y / s) * w + floor(x / s)
            out[y * w * s + x] = blend(layers.recipe[i], layers.below[i], big[y * w * s + x])
    gpu.show(out)                        // sent again
```
After:
```text
function compose(gpu, layers, w, h, s):  // recipe: which layers count here, how to mix them, with which weights
    gpu.write(gpu.small, {recipe: layers.recipe, below: layers.below})   // w x h, whatever s is
    gpu.show_drawn(pixel, w * s, h * s, {small: gpu.small, w: w, s: s})
function pixel(b, big, x, y):            // in the shader; big: the 3D layer, where it was drawn
    i = floor(y / b.s) * b.w + floor(x / b.s)
    return blend(b.small.recipe[i], b.small.below[i], big.at(x, y))
// computed for 256 x 192 at s = 4, 4 bytes each: 0.4 instead of 6.3 MB over the bus for each frame
```

## melonds-053 — Submit GPU work early and don't let presentation block the producer

### Generic form
Before:
```text
function frame(gpu, clock):
    gpu.draw_all()                       // the driver may keep the commands until the next call that needs a result
    simulate_sound_and_logic()
    gpu.swap()                           // waits for the display: the simulation runs at the speed of the screen
```
After:
```text
function on_start(gpu):
    gpu.set_swap_interval(0)             // present without waiting
function frame(gpu, clock):
    gpu.draw_all()
    gpu.flush()                          // hand the commands over now; does not wait
    simulate_sound_and_logic()
    gpu.swap()
    clock.wait_for_next_frame()          // paced by the machine that is simulated
// simulated for a 60 Hz game on a 50 Hz screen: 600 instead of 500 frames in 10 seconds
// the picture can tear
```

## melonds-054 — Do nothing when nothing is happening

### Generic form
Before:
```text
function main_loop(app):
    app.sound.start()
    while app.open:
        if app.playing:
            app.run_frame()
        app.draw()                       // the same picture again and again while nothing runs
```
After:
```text
function set_playing(app, on):           // app.playing: false at the start, the sound device closed or paused
    if on != app.playing:
        app.playing = on
        if on:
            app.sound.start()
        else:
            app.sound.pause()            // no more callbacks
function main_loop(app):
    while app.open:
        if app.playing:
            before = app.clock()
            app.run_frame()
            app.draw()
            if app.clock() - before < 1:
                app.sleep(1)             // without a limit of the frame rate: never spin at full load
        else:
            app.wait_for_event()         // keys, or that the window must be drawn again
// simulated for a pause of 10 seconds with a redraw every 16 ms: 0 instead of 625 redraws
```

## melonds-055 — Store power-of-two scale factors as shift counts

### Generic form
Before:
```text
function hash_steps(xs, scale):      // scale is 1, 2, 4, 8, ... at run time
    p = 1
    for x in xs:
        p = u32((p xor x) * scale)
    return p
```
After:
```text
function hash_steps(xs, shift):      // store shift = log2(scale) instead
    p = 1
    for x in xs:
        p = u32((p xor x) << shift)  // 1 cycle where a multiply takes 3
    return p
// 2x where each step waits for the last, 1.4-1.8x in a baseline x86-64 vector loop
// no gain in a loop vectorised with AVX-512
```

## melonds-057 — Translate hot code into native blocks, keyed by address

### Generic form
Before:
```text
function run(cpu, steps):
    for n in 0..steps:
        word = cpu.code[cpu.pc]          // fetched and decoded every time
        cpu.pc += 1
        execute(cpu, word >> 8, word & 255)
```
After:
```text
function run(cpu, blocks, turns):
    for n in 0..turns:
        b = get(blocks, cpu.pc)
        if b == none:
            b = translate(cpu, cpu.pc)
            set(blocks, cpu.pc, b)
        b(cpu)                           // straight-line machine code, sets cpu.pc at its end
function translate(cpu, pc):
    out = []
    repeat:
        op, x = cpu.code[pc] >> 8, cpu.code[pc] & 255
        pc += 1
        append(out, code_for(op, x))
        if ends_block(op) or pc == length(cpu.code):
            append(out, code_for_exit(pc))    // used when no jump was taken
            return join_code(out)
// timed with real machine code: 2 to 10x faster than an interpreter of decoded instructions, 9 to 84x with
// registers kept; as a list of calls it loses: 0.4 to 0.77x of a plain interpreter in loops, 0.18x run once
```

## melonds-058 — Allocate registers with lookahead over the block

### Generic form
Before:
```text
function pick_victim(slots, block, i):   // no slot is free; skips those of instruction i
    v = none
    for s in slots:
        if s.used != i and (v == none or s.used < v.used):
            v = s                        // used longest ago, whether or not it comes back
    return v
```
After:
```text
function count_uses(block, left):        // left: a 0 for each guest register; once for each block
    for ins in block:
        for r in ins.reads:
            left[r] += 1
        for r in ins.writes:
            left[r] += 1
function pick_victim(slots, left, i):    // left[r] goes down by 1 at every use that is compiled
    v = none
    for s in slots:
        if s.used != i and (v == none or left[s.reg] < left[v.reg]):
            v = s                        // the fewest uses in the rest of the block
    return v
// counted, blocks of 40 instructions, 6 registers for 16 guest registers: loads and stores
// used longest ago 36.6, fewest uses left 29.2, cost score (dolphin-330) 26.5, best possible order 26.2
// costs one pass over the block, no search at each eviction
```

## melonds-061 — Grow blocks across predictable branches (superblocks)

### Generic form
Before:
```text
function build_block(pc):
    ops = []
    while true:
        i = decode(pc)
        append(ops, i)
        if i.is_jump:
            return ops
        pc += 1
```
After:
```text
function build_block(pc):                // MAX: e.g. 32 instructions
    ops = []
    seen = []
    while len(ops) < MAX and not contains(seen, pc):     // a loop ends the block
        append(seen, pc)
        i = decode(pc)
        append(ops, i)
        if i.is_jump and i.target == none:
            return ops                   // computed: not known here
        if i.is_jump and not i.has_condition:
            pc = i.target                // go on there: no jump is needed any more
        else:
            pc += 1                      // a jump with a condition becomes a side exit
    append(ops, {is_jump: true, target: pc, has_condition: false})
    return ops
// counted, random code with a jump in 1 of 6 instructions: 3.1x fewer changes of block
// writes to any of the parts must discard the block; the same code may be compiled several times
```

## melonds-063 — Constant-fold loads from read-mostly data, with invalidation

### Generic form
Before:
```text
function emit_load(c, block, addr):      // addr is known: a constant next to the code
    emit(c, "load", addr)
```
After:
```text
function emit_load(c, block, addr):
    if is_rom(addr) or not c.changes[addr >> 8]:
        emit(c, "constant", read(addr))
        append(block.depends, addr)      // a write there discards the block, like one to its code
    else:
        emit(c, "load", addr)
function on_write(c, addr):              // only for pages that some block depends on
    for b in blocks_that_depend_on(addr):
        discard(b)
        c.changes[addr >> 8] = true      // next time: a real load
// counted, 400 loads of which 5 see their value change: 400 -> 5 loads in the code, each of the
// changed ones compiled again once
```

## melonds-065 — Speculate on the region observed at first execution, with a cheap guard

### Generic form
Before:
```text
v = load_helper(address)                 // every load site handles every region
```
After:
```text
// when the site is translated, note which region its first access hit
site.region = page_class[first_address >> PAGE_BITS]
// code generated for the site
if page_class[address >> PAGE_BITS] == site.region:      // region is a constant here
    v = region_memory[address & region_mask]             // base and mask are constants
else:
    v = load_helper(address)
// helps when a site keeps hitting one region; mixed sites mispredict the guard
```

## melonds-066 — Track code pages at fine granularity for cheap self-modifying-code checks

### Generic form
Before:
```text
function on_store(m, a, v):
    m.mem[a] = v
    for b in m.blocks:                   // every store looks at every compiled block
        if b.start <= a and a < b.end:
            b.valid = false
```
After:
```text
function add_block(m, b):                // PAGE: 256 bytes
    for p in floor(b.start / PAGE)..=floor((b.end - 1) / PAGE):
        append(m.pages[p], b)
function on_store(m, a, v):
    m.mem[a] = v
    list = m.pages[floor(a / PAGE)]
    if len(list) > 0:                    // one load and compare in the generated code
        for b in copy_of(list):
            if b.start <= a and a < b.end:
                discard(m, b)
function discard(m, b):
    b.valid = false
    for p in floor(b.start / PAGE)..=floor((b.end - 1) / PAGE):
        remove(m.pages[p], b)
// counted, 500 blocks, stores mostly to data: 4058x fewer blocks looked at, but 1 test for each store
// without that test: page protection (melonds-089), where data and code do not share a page
```

## melonds-069 — Count budgets down so the sign flag is your exit test

### Generic form
Before:
```text
tries = 0
while (tries >> shift) == 0:          # shift = log2(chunkCount)
    if probe(index): return FOUND
    index = index + step
    tries = tries + 1
return NOT_FOUND
```
After:
```text
remaining = 1 << shift                # chunkCount
do:
    if probe(index): return FOUND
    index = index + step
    remaining = remaining - 1
while remaining != 0
return NOT_FOUND
```

## melonds-070 — Put a small lossy cache in front of an authoritative map

### Generic form
Before:
```text
function find(map, key):                     // a general hash map
    return map.get(key)
```
After:
```text
function find(cache, map, key):              // cache: 128 sets of two [key, value] entries
    s = cache[hash(key) & 127]
    if s[0][0] == key: return s[0][1]
    if s[1][0] == key:
        s[0], s[1] = s[1], s[0]              // keep the latest one first
        return s[0][1]
    v = map.get(key)
    s[1] = s[0]
    s[0] = [key, v]                          // drops the older entry, never grows
    return v
// 2.1x with 90% of the lookups going to 64 keys, map of 131,072 keys with a strong hash
// a tie (0.95-1.05x) for keys picked at random
```

## melonds-075 — Don't maintain state nobody observes; reconstruct it on demand

### Generic form
Before:
```text
function run(cpu, code, n):
    repeat n times:
        cpu.pc = execute(cpu, code[cpu.pc])
        cpu.next = [code[cpu.pc], code[cpu.pc + 1]]        // read only by snapshots
function snapshot(cpu, code):
    return clone(cpu)
```
After:
```text
function run(cpu, code, n):
    repeat n times:
        cpu.pc = execute(cpu, code[cpu.pc])
function snapshot(cpu, code):
    cpu.next = [code[cpu.pc], code[cpu.pc + 1]]            // rebuilt from state that is kept anyway
    return clone(cpu)
// 0.98-1.13x for two loads and stores per step; the gain grows with the cost of the dropped fields
// only valid if nothing changes the source (here: code) between the step and the snapshot
```

## melonds-076 — Specialize hot functions on a small compile-time parameter

### Generic form
Before:
```text
function pass(data, sign):
    for i in 0..n:
        im = sign * (a[i] - b[i])
        out[i] = im * w[i]
```
After:
```text
inline function pass_body(data, const FORWARD):
    for i in 0..n:
        im = (a[i] - b[i]) if FORWARD else (b[i] - a[i])
        out[i] = im * w[i]
function pass_forward(data):  pass_body(data, true)
function pass_backward(data): pass_body(data, false)
```

## melonds-079 — Eliminate dead side-effect computation with a backward liveness pass

### Generic form
Before:
```text
for instruction in block:
    r = compute(instruction)
    state.flags = flags_of(r, inputs)       // most are overwritten unread
```
After:
```text
// once, when the block is translated
live = ALL                                  // flags are visible at the block exit
for i from n-1 down to 0:
    need[i] = writes_flags[i] and live      // bit sets
    live = (live and not writes_flags[i]) or reads_flags[i]
    // reset live to ALL at any instruction that can leave the block
// at run time each instruction uses the variant chosen by need[i]
if need[i] is empty: r = compute(instruction)
else:                r = compute(instruction);  state.flags = flags_of(r, inputs)
```

## melonds-080 — Don't load a value that is about to be fully overwritten

### Generic form
Before:
```text
function target(out, cache, g, i):       // host register for the result of instruction i
    s = cache.free
    append(out, ["load", s, g])
    cache.free += 1
    return s
```
After:
```text
function target(out, cache, g, i):
    s = cache.free
    if i.a == g or i.b == g or i.partial:    // the old value is read, or only a part is written
        append(out, ["load", s, g])
    cache.free += 1
    return s
// timed: 1.02 to 1.07x faster, 1.2 to 1.4x in blocks of 4 instructions
// an instruction that writes only under a condition reads the old value too
```

## melonds-081 — Fuse adjacent operations into one at decode time

### Generic form
Before:
```text
function step(m):                        // a long call is two instructions, each with half the distance
    i = decode(m.mem[m.pc])
    if i.op == CALL_FIRST:
        m.link = m.pc + 2 + i.value * 4096
        m.pc += 1
    else if i.op == CALL_SECOND:
        t = m.link + i.value
        m.link = m.pc + 1
        m.pc = t
    else:
        run_other(m, i)
```
After:
```text
function decode_block(m, pc, n):         // once for each block, not at every run
    out = []
    end = pc + n
    while pc < end:
        i = decode(m.mem[pc])
        if i.op == CALL_FIRST and pc + 1 < end:
            j = decode(m.mem[pc + 1])
            if j.op == CALL_SECOND:
                append(out, {op: CALL, target: pc + 2 + i.value * 4096 + j.value, link: pc + 2})
                pc += 2
                continue
        append(out, i)                   // a half on its own stays as it is
        pc += 1
    return out
// counted: 1 operation instead of 2, and the target is a constant that can be linked directly
// an interrupt can no longer come between the halves; a jump to the second half needs its own block
```

## melonds-082 — Fold statically known costs into one update per block

### Generic form
Before:
```text
for each instruction in block:
    execute(instruction)
    cycles += cost(instruction)          // memory update every time
```
After:
```text
// once, at translation
total = sum of the constant costs in the block
// at run time
for each instruction in block:
    execute(instruction)
    // only costs that depend on run-time data are added here
cycles += total                          // once, at the exit
// an early exit adds the sum up to that point
```

## melonds-084 — Detect busy-wait loops and skip ahead to the next event

### Generic form
Before:
```text
loop:                                    // program waits for a flag
    r0 = load(flag_address)
    r1 = r0 & 1
    if r1 == 0: goto loop                // simulated thousands of times
```
After:
```text
// when translating a backward branch, call the loop idle if:
//   it writes no memory and has no other branch, and
//   it never writes a register that it read earlier in the same pass
// at the branch of an idle loop:
if branch is taken and now < next_event:
    passes = ceil((next_event - now) / loop_cost)
    now += passes * loop_cost            // nothing can change before the event
```

## melonds-087 — Specialize code on the case observed at compile time

### Generic form
Before:
```text
function make_read(site):
    return read_any
function read_any(m, a):
    if a < 4096:
        return m.ram[a]
    if a < 8192:
        return m.rom[a - 4096]
    return m.device(a)
```
After:
```text
function make_read(site):                // site.seen: region of the first access, noted by the interpreter
    if site.seen == "ram":
        return read_ram
    if site.seen == "rom":
        return read_rom
    return read_any
function read_ram(m, a):
    if a < 4096:                         // the guess is always checked
        return m.ram[a]
    return read_any(m, a)
function read_rom(m, a):
    if a >= 4096 and a < 8192:
        return m.rom[a - 4096]
    return read_any(m, a)
function read_any(m, a):
    if a < 4096:
        return m.ram[a]
    if a < 8192:
        return m.rom[a - 4096]
    return m.device(a)
// timed for loops over pixels: 1.0 to 1.5x faster with 4 pixels, 1.1 to 5.7x from 32 on; with many modes at
// random a loop for each mode is better. For memory reads in decoded code no gain: 0.86 to 1.07x
```

## melonds-088 — Let the MMU do address translation, and back-patch on fault

### Generic form
Before:
```text
function read_word(m, address):
    page = m.pages[address >> 12]        // for every access of the running program
    if page == none:
        return read_device(m, address)
    return page[address & 4095]
```
After:
```text
function start(m):
    m.window = reserve(4294967296)       // 4 GB of addresses, no memory
    for r in m.regions:                  // the same memory may appear at several places
        map_into(m.window, r.address, r.memory)
function read_slow(m, address):
    page = m.pages[address >> 12]
    if page == none:
        return read_device(m, address)
    return page[address & 4095]
function read_word(m, site, address):    // site: the place in the generated code
    if m.slow_sites[site]:
        return read_slow(m, address)     // it may read plain memory the next time
    x = load_or_fault(m.window, address)    // one load at window + address; the processor translates
    if x == none:                        // not in the code: the handler of the fault does this
        m.slow_sites[site] = true        // it writes a call over the load, so it happens once
        return read_slow(m, address)
    return x
// timed: 3.6x faster for reads in the cache, 1.5 to 2x over 16 MB of mirrored memory
// a fault takes 1.2 to 1.8 us, as much as some 2,000 fast reads save: without rewriting the code this
// loses where devices are read often
```

## melonds-089 — Use page protection as a write barrier for cached derived data

### Generic form
Before:
```text
function on_store(m, a, v):              // mostly nothing is derived from that page
    m.mem[a] = v
    if m.has_code[a >> 12]:
        discard_blocks_in(m, a >> 12)
        m.has_code[a >> 12] = false
```
After:
```text
function on_compiled(m, page):
    if not m.has_code[page]:
        m.has_code[page] = true
        protect(page, READ_ONLY)         // before the source is read, or a change is missed
function on_store(m, a, v):
    store_or_fault(m, a, v)              // the plain machine instruction: no test
function on_fault(m, a, v):              // from the signal handler; afterwards the store runs again
    if not m.has_code[a >> 12]:
        crash()
    discard_blocks_in(m, a >> 12)
    m.has_code[a >> 12] = false
    protect(a >> 12, READ_WRITE)
    store_or_fault(m, a, v)
// simulated, a test 2 steps, a fault 3,000, a block 500, 1,000,000 stores: none near code 10,600
// steps instead of 2.0 million, but 41.0 million instead of 5.0 million when data in the same page
// as code is written all the time
```

## melonds-091 — Recycle invalidated artifacts by content hash

### Generic form
Before:
```text
function get_code(m, b):
    if b.code == none:                   // discarded by a write into its page
        b.code = compile(m, b.start, b.end)
    return b.code
```
After:
```text
function on_discard(m, b):               // hash: 64 bits or more, or also compare a copy of the source
    m.parked[key_of(b.start, b.hash)] = b.code           // keep it; a limit on the number is needed
    b.code = none
function get_code(m, b):
    if b.code == none:
        b.hash = hash(m.mem[b.start..b.end])
        b.code = m.parked[key_of(b.start, b.hash)]       // none if it was never seen
        if b.code == none:
            b.code = compile(m, b.start, b.end)
        else:
            remove(m.parked, key_of(b.start, b.hash))
    return b.code
// simulated, compile 500 steps, hash 20, 90% of the writes miss the block itself: 7.6x fewer steps
// code that is new each time only pays for the hash; then stop compiling it (duckstation-091)
```

## melonds-092 — Direct-mapped lookup tables instead of hashing for dense keys

### Generic form
Before:
```text
function build(entries): return hash_map(entries)
function find(map, addr):
    return map.get(addr)             // none if absent
```
After:
```text
// all keys lie in one region [BASE, BASE + SIZE), aligned to 2^SHIFT bytes
function build(entries):
    T = array(SIZE >> SHIFT, none)
    for (addr, value) in entries: T[(addr - BASE) >> SHIFT] = value
    return T
function find(T, addr):
    off = addr - BASE
    if off < 0 or off >= SIZE or (off & ((1 << SHIFT) - 1)) != 0: return none
    return T[off >> SHIFT]
// 16-57x over a library hash map, 2-12x over a flat open-addressed table, with 4096 slots
// one test covers both ends if off is an unsigned value that wraps
```

## melonds-093 — Widen the register pool by also using caller-saved registers

### Generic form
Before:
```text
KEPT = ["b", "r12", "r13", "r14"]        // registers that a called function must preserve
function home(value):                    // values sorted by use, most used first
    if value < length(KEPT):
        return KEPT[value]
    return none                          // lives in memory
function emit_call(e, helper, live):
    e.call(helper)
```
After:
```text
KEPT = ["b", "r12", "r13", "r14"]
LOST = ["r9", "r10", "r11"]              // a call may overwrite these
function home(value):
    if value < length(KEPT):
        return KEPT[value]
    if value < length(KEPT) + length(LOST):
        return LOST[value - length(KEPT)]
    return none
function emit_call(e, helper, live):     // live: registers whose value is needed after the call
    for r in LOST:
        if r in live:
            e.save(r)
    e.call(helper)
    for r in LOST:
        if r in live:
            e.restore(r)
// timed with 7 values and one call per 14 operations: 2.0 to 2.3x faster
```

## melonds-094 — Shrink the slow-path fallback set

### Generic form
Before:
```text
function translate(block, native):       // native: operations that can be translated
    pieces, run = [], []
    for i in block:
        if has(native, i.op):
            append(run, i)
        else:                            // leave the block, interpret one, start a new block
            if length(run) > 0:
                append(pieces, {kind: "code", list: run})
            append(pieces, {kind: "interpret", list: [i]})
            run = []
    if length(run) > 0:
        append(pieces, {kind: "code", list: run})
    return pieces
```
After:
```text
function add_most_used(native, counts, make):
    best = none                          // counts: how often each operation was interpreted
    for op in keys(counts):
        if has(make, op) and (best == none or get(counts, op) > get(counts, best)):
            best = op
    if best != none:
        add(native, best)                // write its translation next, then measure again
        remove(counts, best)
    return best
function translate(block, native):       // the same function; the blocks get longer by themselves
    pieces = []
    for i in block:
        kind = "interpret"
        if has(native, i.op):
            kind = "code"
        if kind == "code" and length(pieces) > 0 and pieces[length(pieces) - 1].kind == "code":
            append(pieces[length(pieces) - 1].list, i)
        else:
            append(pieces, {kind: kind, list: [i]})
    return pieces
// timed: with a call in 1 of 12 instructions, translating it too gave 3.5 to 4.1x
```

## melonds-096 — Hoist runtime-invariant choices out of hot loops with templates

### Generic form
Before:
```text
this.write = WRITERS[mode]                   // chosen at setup
for i in 0..n: this.write(dst, i, src[i])    // indirect call per element
```
After:
```text
draw<WRITE>(dst, src, n):                    // compile-time function parameter
    for i in 0..n: WRITE(dst, i, src[i])
if mode == A: draw<write_a>(dst, src, n)     // one branch per batch
else:         draw<write_b>(dst, src, n)
```

## melonds-105 — Recompute derived state only when its inputs actually change

### Generic form
Before:
```text
function write(c, v):
    c.reg = v
    rebuild_table(c, v)                      // uses only bits 8..=11 of v
```
After:
```text
function write(c, v):                        // the table must be built once for the initial reg
    changed = c.reg ^ v
    c.reg = v
    if (changed & 0xF00) != 0: rebuild_table(c, v)
// 256-entry table: 5-16x when those bits never change, 3.7-4.9x when they may change in 10% of the writes
// a tie (1.05x) when almost every write changes them
```

## melonds-106 — Drop batch machinery when the batch size is always one

### Generic form
Before:
```text
function run(calls):
    total = 0
    for x in calls:
        batch = array(8, 0)                  // cleared on every call
        batch[0] = x
        n = 1                                // and it is always one
        for i in 0..n: batch[i] = step(batch[i])
        for i in 0..n: total += batch[i]
    return total
```
After:
```text
function run(calls):
    total = 0
    for x in calls: total += step(x)
    return total
// 2.2-2.75x
// assumes that no caller ever passes more than one item
```

## melonds-107 — Early-out for units that can't produce output

### Generic form
Before:
```text
function mix(voices):
    sum = 0
    for v in voices:
        s = shape(v, advance(v))          // full work for silent voices too
        if v.on: sum += s
    return sum
```
After:
```text
function mix(voices):
    sum = 0
    for v in voices:
        if not v.on: continue             // cannot reach the output: skip before any work
        sum += shape(v, advance(v))
    return sum
// 32 voices, 1 active: 2.3-2.8x; 8 active: 1.5-1.6x; all active: 0.7-1.06x
// the state of a skipped voice stands still: set it when the voice is switched on
```

## melonds-108 — Precompute fixed-point weight tables for interpolation

### Generic form
Before:
```text
for each output sample:
    i = pos >> 8;  f = (pos and 255) / 256
    w = cubic_weights(f)                       // or (1 - cos(pi * f)) / 2
    out = (s[i]*w[0] + s[i+1]*w[1] + s[i+2]*w[2] + s[i+3]*w[3]) >> 14
    pos += step
```
After:
```text
// once: fixed-point weights for every 8-bit fraction
for k in 0..256: W[k] = round(cubic_weights(k / 256) * 2^14)     // 4 integers per row
for each output sample:
    i = pos >> 8
    w = W[pos and 255]
    out = clamp16((s[i]*w[0] + s[i+1]*w[1] + s[i+2]*w[2] + s[i+3]*w[3]) >> 14)
    pos += step
// the source needs 3 readable samples past the last position
```

## melonds-109 — Batch draw calls by sorting on a state key

### Generic form
Before:
```text
function draw_all(list):
    for d in list:
        set_state(d.key)
        draw(d.first, d.count)
```
After:
```text
function draw_all(list, index):          // only when a depth test decides which pixel wins
    sort_by(list, "key")                 // key: all state as one number; the costliest in the top bits
    clear(index)
    i = 0
    while i < len(list):
        k = list[i].key
        start = len(index)
        while i < len(list) and list[i].key == k:
            for v in 0..list[i].count:
                append(index, list[i].first + v)
            i += 1
        set_state(k)
        draw_indexed(index, start, len(index) - start)
// counted, 1,000 draws with 6 keys: 6 draw calls instead of 1,000
// blended ones must keep their order: sort them by depth, or use pcsx2-269
```

## melonds-110 — Replace full pipeline drains with fences and double buffers

### Generic form
Before:
```text
function hand_over(p):                   // the producer gives its picture to another thread
    draw_picture(p.target)
    wait_for_all_gpu_work()              // both processors take turns instead of overlapping
    p.shown = p.target
```
After:
```text
function hand_over(p):                  // p.targets: 2 entries {image, fence: none}; p.back starts as 0
    t = p.targets[p.back]
    draw_picture(t)
    t.fence = add_fence()                // marks this place in the queue
    submit()                             // without it the fence may never be reached
    p.shown = t
    p.back = 1 - p.back
function show(p):                        // on the other thread
    t = p.shown
    gpu_wait(t.fence)                    // the GPU waits, not this thread
    draw_to_window(t)
// simulated, 6 ms of CPU and 8 ms of GPU work for each picture: 8 ms per picture instead of 14
// before drawing into a target again the producer must know that showing it is finished:
// a second fence, or a third target
```

## melonds-111 — Lay out GPU-shared structs to the API's alignment rules

### Generic form
Before:
```text
function upload(gpu, lights):            // position: 3 numbers, colour: 3 numbers
    out = zeros(length(lights) * 8)
    for i in 0..length(lights):          // the shader wants every group of 3 at a multiple of 4 numbers
        out[i * 8..i * 8 + 3] = lights[i].position
        out[i * 8 + 4..i * 8 + 7] = lights[i].colour
    gpu.write(gpu.lights, out)
```
After:
```text
LIGHT = {position: 0, unused1: 3, colour: 4, unused2: 7, size: 8}       // in numbers of 4 bytes
if LIGHT.colour % 4 != 0 or LIGHT.size % 4 != 0:         // checked when the program is built
    fail("the layout does not match the shader")
function set_light(lights, i, position, colour):         // lights: one flat array, laid out as the shader reads it
    lights[i * LIGHT.size..i * LIGHT.size + 3] = position
    at = i * LIGHT.size + LIGHT.colour
    lights[at..at + 3] = colour
function upload(gpu, lights):
    gpu.write(gpu.lights, lights)        // as it is
// counted for 1,000 lights: 6,000 numbers less to copy for each upload; the unused places can hold single numbers
```

## melonds-113 — Pace frames with a high-resolution clock and carried-over error

### Generic form
Before:
```text
function limit(clock, s):                // s.last starts as now in whole milliseconds
    used = clock.ms() - s.last
    if used < 4:                         // 240 frames per second would be 4.167
        clock.sleep(4 - used)
    s.last = clock.ms()
```
After:
```text
function limit(clock, s):                // s.last starts as clock.now(), s.debt as 0; fractions of ms
    t = clock.now()
    s.debt = clamp(s.debt - (t - s.last), -STEP, STEP) + STEP    // the error is at most one frame
    s.last = t
    ms = round(s.debt)
    if ms > 0:
        clock.sleep(ms)
        s.last = clock.now()
        s.debt -= s.last - t             // what the sleep really took
STEP = 1000 / 240
// timed over 100 frames: 4.166 to 4.180 ms per frame, before 4.67 to 4.85 ms (4.167 wanted)
```

## melonds-114 — Let a time slice stretch slightly to absorb a nearby event

### Generic form
Before:
```text
function next_slice(now, event):
    return min(event - now, MAX_SLICE)
```
After:
```text
function next_slice(now, event):         // event: time of the next one; MARGIN: e.g. MAX_SLICE / 8
    d = event - now
    if d <= MAX_SLICE + MARGIN:
        return d                         // reaches the event at once, no tiny slice after a full one
    return MAX_SLICE
// counted, events 1 to 200 apart, MAX_SLICE 64: 1.1x fewer slices
// what relies on a slice of at most MAX_SLICE must allow for the margin
```

## melonds-118 — Acquire costly resources only while they are in use

### Generic form
Before:
```text
function start(app):
    app.microphone = open_device("microphone")    // open until the program ends
function read_sound(app):
    return read_samples(app.microphone)
```
After:
```text
function update_device(app):             // call it when one of the three changes
    want = app.running and not app.paused and app.uses_microphone
    if want and app.microphone == none:
        app.microphone = open_device("microphone")    // none if it is missing or not allowed
    else if not want and app.microphone != none:
        close_device(app.microphone)
        app.microphone = none
function read_sound(app):
    if app.microphone == none:
        return SILENCE
    return read_samples(app.microphone)
// counted: the device is open for 13 instead of 100% of the time
// opening can take long and may ask the user for leave: do it off the main thread, and do not close
// it for a pause of a second
```

## melonds-119 — Make generated code visible to your profiler

### Generic form
Before:
```text
function finish_block(jit, code):
    at = jit.memory.place(code)
    set(jit.blocks, code.source, at)
    return at
```
After:
```text
function finish_block(jit, code):
    at = jit.memory.place(code)
    set(jit.blocks, code.source, at)
    if jit.map_file != none:             // opened only if asked for; Linux perf: /tmp/perf-<process>.map
        jit.map_file.write(hex(at) + " " + hex(length(code.bytes)) + " block_" + hex(code.source) + "\n")
    return at
// counted in a model: all of 1,000 samples in generated code get the name of their block instead of none
// memory that is used again for another block gives wrong names: do not recycle it while you measure
```

## melonds-120 — Store instead of read-modify-write when the result is known

### Generic form
Before:
```text
function mark(seen, ids):            // seen[i] is only ever 0 or 1
    for i in ids: seen[i] = seen[i] | 1        // load, OR, store
```
After:
```text
function mark(seen, ids):
    for i in ids: seen[i] = 1        // store only
// 1.9-2.6x for scattered positions
// little or nothing (1.0-1.3x) for a contiguous run, where both forms vectorise
```

## melonds-121 — Fixed slot arrays of plain function pointers instead of maps of type-erased callables

### Generic form
Before:
```text
handlers = map()                     // ordered map: id -> closure object
function on(id, f): handlers.put(id, f)
function fire(id, x):
    if handlers.has(id): return handlers.get(id)(x)
    return 0
```
After:
```text
handler = array(16, none)            // ids are 0..=15; plain function pointers
context = array(16, none)
function on(id, f, ctx): handler[id] = f; context[id] = ctx
function fire(id, x):
    if handler[id] == none: return 0
    return handler[id](context[id], x)
// 2x with random ids, 1.3-2x with a repeating pattern
// needs a small, known range of ids: check it before indexing
```

## melonds-124 — Pre-scale operands so a division fits a narrower type

### Generic form
Before:
```text
function scale(depths, widths):              // 64-bit operands of 41 and 31 bits
    out = []
    for i in 0..len(depths): out.append(depths[i] / widths[i])       // 64-bit divide
    return out
```
After:
```text
function scale(depths, widths):              // the result may differ in the last places
    out = []
    for i in 0..len(depths):
        a = depths[i] >> 10                  // now both fit in 32 bits
        b = widths[i] >> 10                  // must stay above zero
        out.append(a / b)                    // 32-bit divide
    return out
// 1.12-1.17x on a recent desktop core, whose 64-bit divide is already fast
// expect more on older or 32-bit processors; check the error for the smallest divisors
```

## melonds-125 — Convert a small palette once, then index it per pixel

### Generic form
Before:
```text
for i in pixels:
    c = palette[index[i]]
    out[i] = pack(red(c)*255/31, green(c)*255/31, blue(c)*255/31)
```
After:
```text
for k in 0..K:                                 // K palette entries
    c = palette[k]
    table[k] = pack(red(c)*255/31, green(c)*255/31, blue(c)*255/31)
for i in pixels: out[i] = table[index[i]]
// only when there are clearly more pixels than entries
```

## melonds-126 — Build lookup tables at compile time with constexpr

### Generic form
Before:
```text
function create():
    st.window = array(n)
    for i in 0..n:                    # every instance, every start
        st.window[i] = exp(-0.5 * pow(w * i, 2))
    return st
```
After:
```text
# WINDOW: generated by a build script, declared constant
function create():
    st.window = WINDOW                # a reference, no copy
    return st
```

### Opus b76ee706 2008-03-10 · `libcelt/dump_modes.c` · `dump_modes`
Signal: an initialisation routine that computes a table with costly math from constants known at build time and stores it in heap memory on every startup.
Source: https://github.com/xiph/opus/commit/b76ee706 (BSD-3-Clause)
Before:
```c
/* generated static mode */
fprintf(file, "allocVectors%d_%d,\t/* allocVectors */\n", mode->Fs, mode->mdctSize);
fprintf(file, "0,\t/* bits */\n");

/* celt_mode_create(), always */
mdct_init(&mode->mdct, 2*mode->mdctSize);
compute_alloc_cache(mode);
```
After:
```c
/* generated static mode */
for (j=0;j<mode->nbEBands;j++)
{
   fprintf (file, "const int allocCache_band%d[MAX_PULSES] = {\n", j);
   for (k=0;k<MAX_PULSES;k++)
      fprintf (file, "%2d, ", mode->bits[j][k]);
   fprintf (file, "};\n");
}
/* ... allocCache pointer array ... */
fprintf(file, "allocCache%d_%d_%d,\t/* bits */\n", mode->Fs, mode->mdctSize, mode->nbChannels);

/* celt_mode_create() */
#ifndef STATIC_MODES
   compute_alloc_cache(mode);
#endif
mdct_init(&mode->mdct, 2*mode->mdctSize);
```

### Opus 79a6f4d2 2012-08-29 · `silk/fixed/apply_sine_window_FIX.c`
Signal: a file-scope or function-static table initialised with constants and never modified, but declared without `const`.
Source: https://github.com/xiph/opus/commit/79a6f4d2 (BSD-3-Clause)
Before:
```c
static opus_int16 freq_table_Q16[ 27 ] = {
   12111,    9804,    8235,    7100,    6239, /* ... */
};

static const char *error_strings[8] = {
   "success", "invalid argument", /* ... */
};
```
After:
```c
static const opus_int16 freq_table_Q16[ 27 ] = {
   12111,    9804,    8235,    7100,    6239, /* ... */
};

static const char * const error_strings[8] = {
   "success", "invalid argument", /* ... */
};
```

## melonds-129 — Serialise into a memory buffer, then write once

### Generic form
Before:
```text
for field in fields: write(file, field)
```
After:
```text
buffer = growable bytes
for field in fields: append field to buffer
write(file, buffer)                          // one call
// memory grows with the state; the same buffer serves in-memory snapshots
```

## melonds-130 — Grant peers a run-ahead budget instead of syncing every step

### Generic form
Before:
```text
function run_follower(link, end):            // two machines in lock step
    while link.clock < end:
        ask_leader(link)                     // a round trip for each step
        link.clock += STEP
        run_until(link.clock)
```
After:
```text
function answer(leader, now):                // leader: nothing can come before next_send
    return max(now, leader.next_send)        // a later send must not get an earlier time
function run_follower(link, end):
    limit = link.clock
    while link.clock < end:
        if limit <= link.clock:
            limit = max(ask_leader(link), link.clock + STEP)         // always goes on
        link.clock = min(limit, end)
        run_until(link.clock)                // no messages up to here
// simulated, 0 to 4 events in 1,000 units, steps of 2: 168 round trips instead of 25,000
// no gain when the leader may send at any moment: then the limit is always now
```

## melonds-131 — Check a cheap precondition before an expensive call that will fail

### Generic form
Before:
```text
if not search(o, text, slots):          // full scan
  return false
if wanted_fields > o.field_count:
  return false                          // was certain all along
return convert(slots)
```
After:
```text
if wanted_fields > o.field_count:
  return false                          // same answer, no scan
if not search(o, text, slots):
  return false
return convert(slots)
```

## melonds-134 — Two-level tile binning with bitmasks

### Generic form
Before:
```text
function bin(tris, tiles):               // tiles: W x H small ones of 8 x 8 pixels
    for t in tris:
        for tile in tiles:
            if touches(t, tile):
                append(tile.list, t.number)
```
After:
```text
function bin(tris, blocks):           // blocks: 8 x 8 small tiles each; done for 32 triangles at a time
    for g in 0..ceil(len(tris) / 32):
        for b in blocks:
            m = 0
            for i in g * 32..min(g * 32 + 32, len(tris)):
                if touches(tris[i], b):
                    m = m | (1 << (i - g * 32))
            if m != 0:                   // most blocks see nothing of this group
                for tile in b.tiles:
                    rest = m
                    while rest != 0:
                        k = count_trailing_zeros(rest)
                        rest = rest & (rest - 1)
                        if touches(tris[g * 32 + k], tile):
                            tile.masks[g] = tile.masks[g] | (1 << k)
// counted, 250 triangles up to 24 pixels wide, 256 x 192 pixels: 7.9x fewer tests; the bits keep
// the order
```

## melonds-135 — Bucket GPU work by pipeline state with a counting sort, then dispatch per bucket

### Generic form
Before:
```text
function shade(items):
    for i in items:
        set_variant(i.variant)           // or one program with a branch for each variant in it
        shade_one(i)
```
After:
```text
function shade(items):
    count = filled(VARIANTS, 0)
    for i in items:
        count[i.variant] += 1            // on the GPU: atomic
    start = filled(VARIANTS + 1, 0)
    for v in 0..VARIANTS:
        start[v + 1] = start[v] + count[v]
    next = copy_of(start)
    sorted = filled(len(items), none)
    for i in items:
        sorted[next[i.variant]] = i
        next[i.variant] += 1
    for v in 0..VARIANTS:
        if count[v] > 0:
            set_variant(v)
            for k in start[v]..start[v + 1]:             // one dispatch over exactly this range
                shade_one(sorted[k])
// counted, 5,000 items of 12 variants: 12 changes of the program instead of 4,582
// with atomics on a GPU the order inside a variant is not fixed: only for items that do not overlap
```

## melonds-136 — Let the GPU size its own dispatches (indirect dispatch)

### Generic form
Before:
```text
function run_second_step(gpu):
    gpu.dispatch(find_work, 100, 1, 1)   // writes a list and its length
    n = gpu.read_back(gpu.count)         // waits until the GPU has done everything
    if n > 0:
        gpu.dispatch(do_work, ceil(n / 64), 1, 1)
```
After:
```text
function run_second_step(gpu):
    gpu.dispatch(find_work, 100, 1, 1)
    gpu.dispatch(set_size, 1, 1, 1)
    gpu.barrier(gpu.sizes, "read as sizes of a dispatch")
    gpu.dispatch_from(do_work, gpu.sizes)        // the GPU reads the three numbers itself
function set_size(b):                    // in a shader of one step
    b.sizes[0..3] = [ceil(b.count / 64), 1, 1]   // 0 groups if there is nothing to do
// counted: no wait instead of one; the processor never learns the number
```

## melonds-139 — Cache compiled program binaries keyed by source hash, and compile incrementally

### Generic form
Before:
```text
program = compile(source, device)
```
After:
```text
key = device.name + device.vendor + driver.version + hash(source)
file = read_if_exists(cache_path)
if file exists and file.key == key and load(file.binary) succeeds
    program = loaded binary
else
    program = compile(source, device)
    write(cache_path, key, program.binary)        // failure to write is not an error
```

## melonds-140 — Decode-once texture cache invalidated by dirty-block bitmaps

### Generic form
Before:
```text
function picture(m, key):
    return decode(m, key)                // at every use
```
After:
```text
function on_write(m, address):
    m.dirty[address >> 9] = true         // one bit for 512 bytes
    m.any = true
function start_frame(c, m):              // before the first use, and after the writes
    if not m.any:
        return
    for key, e in copy_of(c.map):
        for b in (key.address >> 9)..=((key.address + key.size - 1) >> 9):
            if m.dirty[b]:
                remove_key(c.map, key)
                break
    clear(m.dirty)
    m.any = false
function picture(c, m, key):             // key: address, size, format and palette
    e = c.map[key]
    if e == none:
        e = decode(m, key)
        c.map[key] = e
    return e
// counted, a part of the memory is written in each frame: decoded at 2, 4 and 54% of the uses for
// 0, 1 and 30%; timed: 12-65x faster if nothing is written, 7-13x at 1%
// if a quarter or more of the memory changes per frame, decoding each time was 2.3-2.8x faster
```

## melonds-141 — Pool GPU resources in size-class free lists

### Generic form
Before:
```text
function get_texture(w, h):
    return create_texture(w, h)
function drop_texture(t):
    destroy_texture(t)
```
After:
```text
function get_texture(p, w, h):           // w and h: powers of two from 8 to 1,024
    list = p.free[highest_bit(w) - 3][highest_bit(h) - 3]
    if len(list) > 0:
        return pop(list)                 // old content: upload all of it
    return create_texture(w, h)
function drop_texture(p, t):
    append(p.free[highest_bit(t.w) - 3][highest_bit(t.h) - 3], t)
// counted, 50 to 80 textures in 64 sizes: 30x fewer created
// it never shrinks: free old ones by age, or all of them when memory runs short
```

## melonds-143 — Bitmask slot allocator over a static region, with a heap fallback

### Generic form
Before:
```text
function take(used):                         // 32 flags, one per slot
    for i in 0..32:
        if not used[i]:
            used[i] = true
            return i
    return NONE
function give(used, i): used[i] = false
```
After:
```text
free = 0xFFFFFFFF                            // bit i set: slot i is free
function take():
    if free == 0: return NONE
    i = count_trailing_zeros(free)
    free = free & (free - 1)                 // clear the lowest set bit
    return i
function give(i): free = free | (1 << i)
// 2.1-2.8x with 16 slots taken, 3.5-4.8x with 31, 0.7-1.0x when slot 0 is free
// guard both functions with one lock, or a compare-and-swap loop, when threads share the slots
```

## melonds-144 — Diff a state snapshot to decide which stages to redo, and batch the unchanged spans

### Generic form
Before:
```text
function render(lines, out):                 // lines[y]: {palette, blend}
    for y in 0..len(lines):
        table = build_table(lines[y].palette)
        compose(table, lines[y].blend, y, y + 1, out)
```
After:
```text
function render(lines, out):
    if len(lines) == 0:
        return
    start = 0
    current = lines[0]
    table = build_table(current.palette)
    for y in 1..len(lines):
        d_palette = lines[y].palette xor current.palette
        d_blend = lines[y].blend xor current.blend
        if (d_palette | d_blend) != 0:
            compose(table, current.blend, start, y, out)   // one call for all unchanged lines
            start = y
            if d_palette != 0:
                table = build_table(lines[y].palette)      // redo only the stage that depends on it
            current = lines[y]
    compose(table, current.blend, start, len(lines), out)
// 1.1-1.4x with 256-entry tables and a change every 32 lines; more if a compose call has a fixed cost
// 1.0x when the state changes on every line
```

## melonds-145 — Upload only the dirty sub-ranges of a GPU texture

### Generic form
Before:
```text
upload(texture, 0, source, size)               // everything, every frame
```
After:
```text
// a write to address a sets bit a / 512 in dirty
b = 0
while b < blocks:
    if the 64-bit word of dirty from bit b on is 0: b = start of the next word;  continue
    b = next set bit
    first = b
    while b < blocks and dirty bit b is set: b += 1
    end = min(b * 512, size)                   // the last block may be short
    upload(texture, first * 512, source + first * 512, end - first * 512)
clear dirty
// when every block is dirty this costs slightly more than one upload
```

## melonds-147 — Resample by recording deltas only when the signal changes

### Generic form
Before:
```text
function resample(input, k):                 // k input samples per output sample (box filter)
    out = []
    for i in 0..floor(len(input) / k):
        s = 0
        for j in i * k..i * k + k:           // reads every sample, also of a steady signal
            s += input[j]
        append(out, s / k)
    return out
```
After:
```text
function resample(changes, n, k):            // changes: {time, delta}; before the first the level is 0
    m = floor(n / k)
    d = array(m + 1)
    for c in changes:
        i = floor(c.time / k)
        if i < m:
            f = c.time % k                   // the step is split between two outputs
            d[i] += c.delta * (k - f)
            d[i + 1] += c.delta * f
    out = []
    level = 0
    for i in 0..m:
        level += d[i]
        append(out, level / k)
    return out
// 2.7-3.4x with a change every 200 samples, 0.06-0.08x with one every 2: only for square-like signals
// a band-limited step kernel in place of the two-way split removes most of the aliasing
```

## melonds-148 — One power-of-two ring buffer instead of back buffer plus copy

### Generic form
Before:
```text
function mix(src):
    for i in 0..len(src): back[i] = src[i] >> 1
    for i in 0..len(src): ring[(head + i) & (cap - 1)] = back[i]     // hand over a full block
    head += len(src)
```
After:
```text
function mix(src):                           // the caller checks for room; cap is a power of two
    for i in 0..len(src): ring[(head + i) & (cap - 1)] = src[i] >> 1
    head += len(src)                         // with a reader on another thread: store with release order
// 1.5-2.7x for blocks of 32 samples, 1.0-1.2x for 735
// samples can be read as soon as they are mixed, not a block later
```

## melonds-149 — Replace interpretation of known programs with native implementations, identified by hash

### Generic form
Before:
```text
function start_program(chip, image):
    chip.run = interpreter(image)        // decodes every instruction of the sound program
```
After:
```text
KNOWN = new_map()                        // checksum of the image: native function
function start_program(chip, image):
    native = get(KNOWN, checksum(image))    // once, when the program is loaded
    if native != none:
        chip.run = native
    else:
        chip.run = interpreter(image)    // everything unknown still works
// timed: 8 to 10x faster while it runs; the checksum of 32 KB costs as much as interpreting about 500
// samples, so never compute it for each run
// the native version must give the same results as the known program, including its limits
```

## melonds-150 — Share memory through the owner's mapping table instead of a mirrored flat copy

### Generic form
Before:
```text
function on_remap(m, bank, source):
    m.bank[bank] = source
    copy_into(m.other_flat, bank * BANK, source, BANK)   // for the second processor, at each switch
```
After:
```text
function on_remap(m, bank, source):
    m.bank[bank] = source                // one table for both
function read_other(m, a):               // the second processor
    b = m.bank[floor(a / BANK)]
    if b == none:
        return OPEN_BUS
    return b[a % BANK]
// counted, 4 reads for each switch of a bank of 256 bytes: nothing copied instead of 66 bytes for
// each read
// if the second one reads far more often than the banks change, the flat copy wins (melonds-172)
```

## melonds-151 — Use a type tag and static_cast instead of dynamic_cast

### Generic form
Before:
```text
holds(box, wanted):
    info = box.operations(GET_TYPE, box)     // indirect call for the type record
    return info.hash == wanted.hash
```
After:
```text
// box.type_hash is written whenever a value is stored
holds(box, wanted):
    return box.type_hash == wanted.hash      // wanted.hash is a constant
```

## melonds-153 — Direct-mapped, tagged lookup table for translated code

### Generic form
Before:
```text
code = hash_map.find(address)          // hash and probe at every block exit
if code is missing: code = translate(address)
```
After:
```text
// one 64-bit entry per possible block start; empty entries hold an impossible tag
e = table[(address >> ALIGN_BITS) & MASK]
if (e >> 32) == address:
    code = low 32 bits of e            // offset into the code buffer
else:
    code = translate(address)
    table[(address >> ALIGN_BITS) & MASK] = (address << 32) | code
```

## melonds-155 — Fine-grained code index plus page protection for invalidation

### Generic form
Before:
```text
function write8(m, a, x):
    m.ram[a] = x
    if has(m.pages_with_code, a >> 12):  // data beside code in the page
        drop_page(m, a >> 12)            // all its blocks are translated again
```
After:
```text
function add_block(m, b):                // chunks of 512 bytes; m.code: one flag for each
    for c in b.from >> 9..=(b.to - 1) >> 9:
        m.code[c] = 1
function write8(m, a, x):
    m.ram[a] = x
    if m.code[a >> 9] != 0:              // with protected pages only a write to such a page comes here
        drop_blocks(m, a >> 9)           // blocks that touch the chunk, then the flag
function drop_blocks(m, c):
    for b in copy_of(m.blocks):
        if (b.from >> 9) <= c and c <= ((b.to - 1) >> 9):
            remove_block(m, b)
    m.code[c] = 0                        // other chunks of a dropped block may keep a flag: harmless
// timed: 1.2 to 1.5x faster when writes hit near or in code and a block runs per 10 writes, 0.95 to 1.34x with
// one per 1,000; 0.8 to 1.0x when nothing is written near code
```

## melonds-165 — Per-page cost tables and a cached region pointer for instruction fetch

### Generic form
Before:
```text
function fetch(cpu, a):
    region = classify(a)                     // several range tests per instruction
    cpu.cycles += region.cost
    return region.data[a & region.mask]
```
After:
```text
function fetch(cpu, a):                      // cpu.page = -1 at reset and after a mapping change
    if (a >> 12) != cpu.page:
        region = classify(a)                 // region and cost are the same within 4 KB
        cpu.page = a >> 12
        cpu.data = region.data
        cpu.mask = region.mask
        cpu.cost = region.cost
    cpu.cycles += cpu.cost
    return cpu.data[a & cpu.mask]
// 1.5-2.5x with one jump per 12 fetches
```

## melonds-166 — Bitmask-guarded event scheduler with a coalescing margin

### Generic form
Before:
```text
for each tick:
    work()
    for e in events: if e.time == now: fire(e)
```
After:
```text
while now < end:
    next = end
    for each set bit i in active_mask: next = min(next, time[i])
    // if the next event is only just past the limit, extend the slice to reach it
    run work() up to next                // no event test inside
    now = next
    for each set bit i in active_mask:
        if time[i] == now: fire(i)
// for a small fixed set of events; loses when events come every few ticks
```

## melonds-168 — Skip regenerating output when every input is unchanged

### Generic form
Before:
```text
function frame(r, polygons, textures_dirty):
    clear(r.target)
    draw_all(r.target, polygons)
    return r.target
```
After:
```text
function frame(r, polygons, textures_dirty):         // r.last = none before the first frame
    if not textures_dirty and r.last != none and same(r.last, polygons):
        return r.target                      // the old picture is still right
    r.last = clone(polygons)
    clear(r.target)
    draw_all(r.target, polygons)
    return r.target
// 700x or more for 500 polygons when nothing changed; the compare costs under 0.5% when it fails
// include every input in the test, also memory the draw reads, and let nothing else write the target
```

## melonds-169 — Incremental fixed-point edge stepping and a linear fast path for perspective interpolation

### Generic form
Before:
```text
function edge(xa, xb, rows, out):
    for y in 0..rows:
        out.append(xa + floor((xb - xa) * y / rows))     // a division per row
```
After:
```text
function edge(xa, xb, rows, out):            // rows > 0
    step = floor(((xb - xa) * 65536) / rows) // 16 fraction bits; use 64 bits for wide ranges
    x = xa * 65536 + 32768
    for y in 0..rows:
        out.append(floor(x / 65536))         // an arithmetic shift by 16
        x += step
// 3.3x for edges of 8 rows, 5.7x (24x with wide vectors) for 300 rows
// not the same rounding: up to 1 away from the division. More fraction bits for longer edges
```

## melonds-172 — Keep a flattened copy of banked memory, rebuilt only for dirty blocks

### Generic form
Before:
```text
function read(m, addr):                      // 16 banks of 4 KB, remappable
    return m.bank[m.map[addr >> 12]][addr & 4095]
function write(m, addr, v): m.bank[m.map[addr >> 12]][addr & 4095] = v
```
After:
```text
function write(m, addr, v):
    m.bank[m.map[addr >> 12]][addr & 4095] = v
    set_bit(m.dirty, addr / 512)
function begin_frame(m):                     // all bits start set; remapping a bank sets its 8
    for each set bit b in m.dirty:
        clear_bit(m.dirty, b)
        a = b * 512
        m.flat[a .. a + 512] = m.bank[m.map[a >> 12]][a & 4095 .. (a & 4095) + 512]
function read(m, addr): return m.flat[addr]
// 32,768 random reads per frame: 2.1-2.4x with 0 or 16 writes, 1.5-1.7x with 4,096
// readers see writes only after the next begin_frame; the flat copy doubles the memory
// a bank mapped at two places needs the bits of both places set on a write
```

## melonds-173 — Snapshot decoder state at the loop point to make looping free

### Generic form
Before:
```text
for each output sample:
    if pos == length:
        state = initial_state                  // decode the intro again to rebuild the state
        for k in 0..loop_start: decode(state, data[k])
        pos = loop_start
    out = decode(state, data[pos]);  pos += 1
```
After:
```text
for each output sample:
    if pos == length:
        state = saved;  pos = loop_start       // loop_start < length
    if pos == loop_start: saved = state        // state before the first looped sample
    out = decode(state, data[pos]);  pos += 1
// no gain when the loop starts at or near the beginning
```

## melonds-174 — Burst-prefetch source data into a small per-stream FIFO

### Generic form
Before:
```text
function next_sample(ch):
    v = bus_read(ch.start + ch.pos - ch.pos % 4)     // full memory dispatch for each byte
    ch.pos += 1
    return (v >> (((ch.pos - 1) % 4) * 8)) & 255
```
After:
```text
function next_sample(ch):                    // ch.fifo: 8 words, ch.filled = 0 at the start
    w = floor(ch.pos / 4)
    if w >= ch.filled:
        for k in 0..4:                       // one burst of 16 bytes
            ch.fifo[ch.filled % 8] = bus_read(ch.start + ch.filled * 4)
            ch.filled += 1
    v = ch.fifo[w % 8]
    ch.pos += 1
    return (v >> (((ch.pos - 1) % 4) * 8)) & 255
// 1.7-1.9x for 8-bit samples
// differs: reads up to 16 bytes ahead, so clip the burst at the end of the sample
// and expect older data when the source is written during playback
```
