# Before/after examples for ppsspp cards (190 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ppsspp-NNN /{p=1;print;next} /^## /{p=0} p' ppsspp.md

## ppsspp-003 — Defer and merge many small submissions into one batch

### Generic form
Before:
```text
function add_draw(q, d):
    set_state(d.key)
    draw(d.vertices)
```
After:
```text
function add_draw(q, d):                 // q.key starts as none, q.vertices as an empty list
    if q.key != d.key or len(q.vertices) + len(d.vertices) > MAX:
        flush(q)
        q.key = d.key
    extend(q.vertices, d.vertices)       // strips and fans: as separate triangles, see duckstation-070
function flush(q):                       // also at the end, and before anything reads the image
    if len(q.vertices) == 0:
        return
    set_state(q.key)
    draw(q.vertices)
    q.vertices = []
// counted, 1,000 draws, a key repeats 60% of the time: 608 calls instead of 3,000; see dolphin-123
```

## ppsspp-004 — Process unique elements once, then expand by index

### Generic form
Before:
```text
function f(vertices, indices):
    out = []
    for i in indices: out.append(transform(vertices[i]))   // shared vertices many times
    return out
```
After:
```text
function f(vertices, indices):
    if length(indices) == 0: return []
    lo = min(indices);  hi = max(indices)
    if length(indices) <= hi - lo + 1:                     // no reuse: go direct
        return [transform(vertices[i]) for i in indices]
    done = [transform(v) for v in vertices[lo : hi+1]]     // each once, in memory order
    return [done[i - lo] for i in indices]
// 2.6x at 6 references per vertex and a matrix transform with divide and square root
// without reuse the detour through the table lost (0.85x), hence the test
```

## ppsspp-005 — Hoist batch-invariant math out of the per-item loop

### Generic form
Before:
```text
for j in 0..taps:
    a = coef[j] + coef[last - j]         # same every outer iteration
    b = coef[j] - coef[last - j]
    acc += a * x[j] + b * y[j]
n = percent * count / 100
```
After:
```text
pre_a[j], pre_b[j] computed once for all j
for j in 0..taps:
    acc += pre_a[j] * x[j] + pre_b[j] * y[j]
n = percent * 0.01 * count
```

## ppsspp-007 — Hand over the source buffer when no conversion is needed

### Generic form
Before:
```text
fetch(pos, scratch)
    if needs_filter(pos)
        filter(source, pos, scratch)
    else
        copy(source at pos, scratch)
    return scratch
```
After:
```text
// the result is read-only and valid until source or scratch changes
fetch(pos, scratch)
    if needs_filter(pos)
        filter(source, pos, scratch)
        return (scratch, scratch_stride)
    return (source at pos, source_stride)
```

## ppsspp-008 — Compile a format descriptor into a step-function list, and cache it

### Generic form
Before:
```text
for v in vertices:
    for a in attributes:
        for c in 0..a.count:
            x = read(a.type, src + a.offset + c * size(a.type))   // switch per component
            if a.normalized: x = x / max(a.type)
            v[a.slot + c] = x
```
After:
```text
// built once per format and cached by the format key
steps = [ { fn: STEP[a.type][a.normalized][a.count], a.offset, a.slot } for a in attributes ]
for v in vertices:
    for s in steps: s.fn(src + s.offset, v + s.slot)
// loses for a few vertices (cache lookup) and against inlined, predictable format tests
```

## ppsspp-009 — Key caches by content hash, not by location

### Generic form
Before:
```text
function get_texture(addr, len):
    e = cache[addr]
    if e is none or e.source != memory[addr .. addr + len]:
        e = convert(memory[addr .. addr + len])              // same images again and again
        cache[addr] = e
    return e
```
After:
```text
function get_texture(addr, len):
    h = hash64(memory[addr .. addr + len])
    e = cache[(h, len, format)]              // the address is not part of the key
    if e is none:
        e = convert(memory[addr .. addr + len])
        cache[(h, len, format)] = e
    return e
// 5x with four 4 KB images taking turns at one address
// 0.8x where the conversion was vectorised and cheaper than the hash
// equal hashes are taken as equal contents: use 64 bits or more, or compare on a hit
```

## ppsspp-010 — Back off revalidation for items that keep proving stable

### Generic form
Before:
```text
function check(items, frame):                // every frame
    for e in items:
        h = hash(e.source)                   // 4 KB
        if h != e.hash: rebuild(e, h)
```
After:
```text
function check(items, frame):                // e.next = 0, e.interval = 1 at first
    for e in items:
        if frame < e.next: continue
        h = hash(e.source)
        if h != e.hash:
            rebuild(e, h)
            e.interval = 1
        else:
            e.interval = min(e.interval * 2, 16)
        e.next = frame + e.interval
// 64 items over 64 frames: 8x when nothing changes, 2.5x when 30% of the items change on every frame
// a stable item that changes is noticed up to 16 frames late: only for content where that is acceptable
```

## ppsspp-012 — Compute derived values lazily, and only once

### Generic form
Before:
```text
function load_palette(src):
    palette = copy(src)
    palette_hash = hash(palette)             // most loads are replaced before anyone draws
```
After:
```text
function load_palette(src):
    palette = copy(src)
    hash_valid = false

function get_palette_hash():
    if not hash_valid:
        palette_hash = hash(palette)
        hash_valid = true
    return palette_hash
// 10-11x when one load in ten is used; 1.0-1.1x when all are
// every write to palette must clear hash_valid
```

## ppsspp-014 — Replace element-wise copy loops with one bulk copy

### Generic form
Before:
```text
function save_context(out, cpu):
    for i in 0..32:
        out.r[i] = cpu.r[i]
    for i in 0..32:
        out.f[i] = cpu.f[i]
    for i in 0..128:
        out.v[i] = cpu.v[i]
```
After:
```text
function save_context(out, cpu):
    // r, f and v lie next to each other in the same order in both records
    copy_bytes(out, cpu, offset_of("r"), size_of("r") + size_of("f") + size_of("v"))
// 1.5-2.4x against loops the compiler had already vectorised, 8-10x against scalar loops
// assert the offsets of both records at compile time
```

## ppsspp-015 — SWAR: process several small values in one machine word

### Generic form
Before:
```text
for i in 0..n:                               // reverse the order of four 4-bit fields
    c = src16[i]
    out16[i] = (c >> 12) | ((c >> 4) & 0xf0) | ((c << 4) & 0xf00) | ((c << 12) & 0xf000)
```
After:
```text
// n is even; or round up when both buffers have room for one more pixel
for i in 0..n step 2:
    c = load_u32(src16, i)                   // two pixels
    store_u32(out16, i, ((c >>> 12) & 0x000f000f) | ((c >>> 4) & 0x00f000f0)
                      | ((c << 4) & 0x0f000f00) | ((c << 12) & 0xf000f000))
// 0.84-0.97x where the compiler vectorises the simple loop
// for CPUs without vector units, or code that a compiler does not see as a loop: half the operations
```

## ppsspp-016 — Specialize the loop for the common configuration

### Generic form
Before:
```text
function convert(src, n, cfg, out):
    for i in 0..n:                        // offset, mask and shift for each element
        out[i] = ((src[i & cfg.mask] + cfg.offset) >> cfg.shift) & cfg.mask
```
After:
```text
function convert(src, n, cfg, out):       // values and indices below 2^16
    if cfg.offset == 0 and cfg.shift == 0 and cfg.mask == 0xffff:
        copy_range(out, src, 0, n)        // the usual configuration: a plain copy
        return
    for i in 0..n:
        out[i] = ((src[i & cfg.mask] + cfg.offset) >> cfg.shift) & cfg.mask
// 1,024 elements: 18-24x; 16 elements: 2.3-3.2x
// one test per call; count first which configurations really occur
```

## ppsspp-017 — Ping-pong between scratch buffers to avoid in-place shuffling

### Generic form
Before:
```text
// buf holds n one-byte indexes at its start and gets n two-byte colours
for i in n-1 down to 0:                      // backwards, or unread indexes are overwritten
    buf16[i] = palette[buf8[i]]
```
After:
```text
// the stage before writes its n indexes into tmp instead
for i in 0..n: out16[i] = palette[tmp[i]]    // forwards, no overlap
// 1.75x for 64 pixels, 1.7-1.9x for 65,536
// needs a second buffer; the next stage can read out16 and write into tmp
```

## ppsspp-018 — Put the range field in the high bits of an ordered key

### Generic form
Before:
```text
function overlapping(map, low, high):        // key: (id << 32) | address
    out = []
    for (k, item) in map.items():            // addresses are scattered over the whole map
        a = k & 0xffffffff
        if a >= low and a < high: out.append(item)
    return out
```
After:
```text
function overlapping(map, low, high):        // key: (address << 32) | id
    out = []
    it = map.seek(low << 32)
    while it.valid() and it.key() < (high << 32):
        out.append(it.value())
        it.next()
    return out
// 262-274x for a narrow range of addresses, 1.0-1.3x when the range covers everything
// items that start below the range but reach into it need the largest item size subtracted from low
```

## ppsspp-021 — For small collections, a linear vector beats a tree map

### Generic form
Before:
```text
m = hash_map or tree with one node per entry
lookup(k): follow node pointers until key == k
```
After:
```text
e = contiguous array of (key, value)
lookup(k):
    for i in 0..n: if e[i].key == k: return e[i].value
    return none
// only for a few dozen entries
```

## ppsspp-022 — Keep a pending-work counter to skip empty scans

### Generic form
Before:
```text
function each_tick(threads):
    for t in threads:                    // all of them, to find nothing nearly every time
        if len(t.callbacks) > 0:
            run_callbacks(t)
```
After:
```text
function notify(k, t, cb):               // k.pending: how many there are in all threads together
    append(t.callbacks, cb)
    k.pending += 1
function each_tick(k):
    if k.pending == 0:
        return
    for t in k.threads:
        if len(t.callbacks) > 0:
            k.pending -= len(t.callbacks)
            run_callbacks(t)             // takes the whole list; may notify again
function on_thread_end(k, t):
    k.pending -= len(t.callbacks)        // forget this, and it never gets back to 0
    clear(t.callbacks)
// 64 threads, nothing to do: 31-77x (12-18 ns -> 0.4 ns)
// if something is nearly always pending, keep a list of those that have it (see netty-030)
```

## ppsspp-023 — Per-priority ready queues instead of scanning every task

### Generic form
Before:
```text
function wake(ready, task, prio):
    ready.append((task, prio))
function pick(ready):                // lowest prio number first, then longest waiting
    if not ready: return none
    k = 0
    for i in 1..length(ready):         // scan every ready task
        if ready[i][1] < ready[k][1]: k = i
    return ready.pop(k)[0]
```
After:
```text
function wake(q, task, prio):          // one FIFO per priority, plus a bitmap
    q.ready[prio].append(task)
    q.mask |= 1 << prio
function pick(q):
    if q.mask == 0: return none
    p = ctz(q.mask)                        // most urgent priority with a ready task
    task = q.ready[p].popleft()
    if not q.ready[p]: q.mask &= ~(1 << p)
    return task
// needs a small fixed number of priorities (one or a few mask words)
// 3.5x at 16 tasks, 35-50x at 256; no gain with 4 tasks
```

## ppsspp-026 — Gate diagnostics behind a cheap check

### Generic form
Before:
```text
for term in terms
    weight = idf(term)
    note = describe(term, weight)           // strings and vectors, always built
    append(weights, {value: weight, note: note})
```
After:
```text
for term in terms
    weight = idf(term)
    note = NONE
    if want_explanation
        note = describe(term, weight)
    append(weights, {value: weight, note: note})
```

## ppsspp-028 — Write the first contributor instead of clearing and then accumulating

### Generic form
Before:
```text
fill mix with 0
for ch in active channels:
    for i in 0..n: mix[i] += ch[i]
```
After:
```text
if no channel is active:
    fill mix with 0
else:
    for i in 0..n: mix[i] = first_channel[i]          // store, no read and no clear
    for ch in remaining channels:
        for i in 0..n: mix[i] += ch[i]
// largest gain with one or two channels; close to nothing with eight
```

## ppsspp-029 — Throttle periodic housekeeping

### Generic form
Before:
```text
function end_frame(cache, frame):
    for k in keys(cache):                    // a full scan on every frame
        if frame - cache[k].last_used > MAX_AGE:
            remove(cache, k)
```
After:
```text
countdown = 0
function end_frame(cache, frame):
    if countdown > 0:
        countdown -= 1
        return
    countdown = INTERVAL - 1                 // e.g. 13; differs from the other periodic jobs
    for k in keys(cache):
        if frame - cache[k].last_used > MAX_AGE:
            remove(cache, k)
// 10-11x over 13 frames
// differs: a stale entry can live INTERVAL - 1 frames longer; scan at once when memory is short
```

## ppsspp-031 — Tell tiled GPUs the old contents are garbage

### Generic form
Before:
```text
function begin(gpu, target):
    gpu.bind_target(target)              // a tiled GPU copies the old contents into its tiles before the first draw
```
After:
```text
function begin(gpu, target):             // when every pixel will be written or the old picture does not matter
    gpu.bind_target(target)
    gpu.clear(["colour", "depth", "stencil"])    // before any draw, without a scissor; or load operation: do not care
// computed for 1280 x 720 with 4 bytes of colour and 4 of depth: 7.4 MB less to read for each pass
// all of them: depth and stencil usually share their memory, so one that is kept loads both
```

## ppsspp-033 — Coalesce many small uploads into one call

### Generic form
Before:
```text
function set_bones(gpu, bones, dirty):
    for i in 0..length(bones):
        if dirty[i]:
            gpu.upload(i, [bones[i]])
            dirty[i] = false
```
After:
```text
function set_bones(gpu, bones, dirty):
    count = 0
    for d in dirty:
        if d:
            count += 1
    if count * 2 >= length(bones):       // most have changed: one call for the whole array
        gpu.upload(0, bones)
    else:
        for i in 0..length(bones):
            if dirty[i]:
                gpu.upload(i, [bones[i]])
    for i in 0..length(bones):
        dirty[i] = false
// counted: 1 call instead of up to one for each of 8 bones, at most twice the bytes
```

## ppsspp-034 — Accumulate invalidations and apply them on switch, not by broadcast

### Generic form
Before:
```text
function change(m, bit):                     // every change goes to all consumers
    for i in 0..len(m.dirty): m.dirty[i] |= bit
function switch_to(m, i): m.active = i
```
After:
```text
function change(m, bit):
    m.dirty[m.active] |= bit
    m.pending |= bit                         // what the others have not been told yet
function switch_to(m, i):
    if i == m.active: return
    for k in 0..len(m.dirty):
        if k != m.active: m.dirty[k] |= m.pending
    m.pending = 0
    m.active = i
// 16 consumers: 5.5-5.9x with 100 changes per switch, 1.8-2x with 4; 2 consumers 1.2-1.4x with 100
// loses (0.7-0.9x) with a switch at every change
// anything that reads the mask of an inactive consumer must OR in pending
```

## ppsspp-035 — Normalize cache keys so irrelevant bits don't create variants

### Generic form
Before:
```text
key = (shader, blend, renderPassObject,
       bufferOffset, ...)
pipeline = cache.getOrCreate(key)
```
After:
```text
key = (shader, blend,
       compatibilityClass(renderPassObject))
pipeline = cache.getOrCreate(key)
bindBuffer(buffer, bufferOffset)   // at draw time
```

## ppsspp-036 — Constant-fold through known register values at code-generation time

### Generic form
Before:
```text
function emit_add(c, d, a, b):
    emit("load", T0, a)
    emit("add from", T0, b)
    emit("store", d, T0)
```
After:
```text
function emit_add(c, d, a, b):           // c.known[r]: its value if that is a constant, or none
    x = c.known[a]
    y = c.known[b]
    if x != none and y != none:
        c.known[d] = (x + y) & 0xffffffff
        return                           // no code; memory gets it at the end of the block
    if x != none:
        a = b                            // the constant goes second
        y = x
    emit("load", T0, a)
    if y == none:
        emit("add from", T0, b)
    else if y != 0:
        emit("add constant", T0, y)
    emit("store", d, T0)
    c.known[d] = none
function end_block(c):                   // also before calls and side exits
    for r in 0..len(c.known):
        if c.known[r] != none:
            emit("store constant", r, c.known[r])
            c.known[r] = none
// counted, blocks of 20 additions, 3 of 8 registers set to constants before: 1.1x fewer instructions
```

## ppsspp-037 — Choose richer target instructions and fuse instruction pairs

### Generic form
Before:
```text
function reverse_bits(x):                // 32 bits
    r = 0
    for i in 0..32:
        r = u32((r << 1) | (x & 1))
        x = x >>> 1
    return r
```
After:
```text
function reverse_bits(x):                // swap neighbours, pairs, nibbles, bytes, halves
    x = ((x >>> 1) & 0x55555555) | ((x & 0x55555555) << 1)
    x = ((x >>> 2) & 0x33333333) | ((x & 0x33333333) << 2)
    x = ((x >>> 4) & 0x0f0f0f0f) | ((x & 0x0f0f0f0f) << 4)
    x = ((x >>> 8) & 0x00ff00ff) | ((x & 0x00ff00ff) << 8)
    return u32((x >>> 16) | (x << 16))
// timed: 9.5 to 12x faster
// lea in place of a copy and an add is only shorter: 0.98 to 1.1x
```

## ppsspp-038 — Inline the common case, branch out to the slow path

### Generic form
Before:
```text
v = load_helper(address)                 // call, then a switch on the region
```
After:
```text
if RAM_START <= address < RAM_END:       // the usual region, tested inline
    v = ram[(address - RAM_START) & RAM_MASK]
elif address - SCRATCH_START < SCRATCH_SIZE:     // unsigned compare
    v = scratch[address - SCRATCH_START]
else:
    v = load_helper(address)
// when regions are mixed at random, a page table of base pointers is faster
```

## ppsspp-039 — Keep hot globals next to a pointer already held in a register

### Generic form
Before:
```text
// five unrelated globals, five addresses to load
op = code[pc]
handler = dispatch_table[op]
hot_counters[pc & 63] -= 1
vm_state = RUNNING
```
After:
```text
// one block; g stays in a register for the whole loop
g = engine
op = code[pc]
handler = g.dispatch[op]
g.hot[pc & 63] -= 1
g.vm_state = RUNNING
```

## ppsspp-040 — Spill fewer registers: compute in the destination, flush only caller-saved

### Generic form
Before:
```text
function emit_call(out, slots, helper):  // slots: guest register in each host register, or none
    for s in 0..length(slots):
        if slots[s] != none:
            append(out, ["store", slots[s], s])
    append(out, ["call", helper])
    for s in 0..length(slots):
        if slots[s] != none:
            append(out, ["load", s, slots[s]])
```
After:
```text
VOLATILE = 4                             // host registers 0..4 may change in a call, the others not
function emit_call(out, slots, helper):  // helper must not look at the guest registers in memory
    for s in 0..min(VOLATILE, length(slots)):
        if slots[s] != none:
            append(out, ["store", slots[s], s])
    append(out, ["call", helper])
    for s in 0..min(VOLATILE, length(slots)):
        if slots[s] != none:
            append(out, ["load", s, slots[s]])
// timed: only 1.02 to 1.05x faster, a store and a load are cheap beside the call itself
// a helper that spares all registers gained 3x more, the operation written in place 3.5 to 4x
```

## ppsspp-042 — Deduplicate constants and flush instruction caches incrementally

### Generic form
Before:
```text
function add_constant(c, v):
    append(c.pool, v)
    return len(c.pool) - 1
function end_block(c):
    flush_instruction_cache(c.start, c.size)             // the whole code area
```
After:
```text
function add_constant(c, v):          // c.seen: map, emptied with the pool; v: the bits, not the number
    k = c.seen[v]
    if k == none:
        k = len(c.pool)
        append(c.pool, v)
        c.seen[v] = k
    return k
function end_block(c):
    flush_instruction_cache(c.block_start, c.at - c.block_start)
    c.block_start = c.at
// counted, 300 uses of 40 constants: 40 entries instead of 300
// the pool must stay within reach of the instructions that use it: start a new one after some KB
```

## ppsspp-047 — Reset state by copying a prebuilt template

### Generic form
Before:
```text
reset(q)
    for i in 0..n
        v = ((m[i] * q) >> 4) + b[i]
        state[i] = clamp(v, 1, 126)
```
After:
```text
init()                                       // once
    for q in 0..levels
        for i in 0..n: ready[q][i] = clamp(((m[i] * q) >> 4) + b[i], 1, 126)
reset(q): copy n bytes from ready[q] to state
```

## ppsspp-051 — Split a dispatcher into specialized variants chosen once

### Generic form
Before:
```text
function call(id, x):
    f = flags_of(id)                      // table lookup and four tests in every call
    if f & NEEDS_LOCK: take_lock()
    if f & TRACED: trace(id, x)
    r = handler_of(id)(x)
    if f & NEEDS_LOCK: drop_lock()
    return r
```
After:
```text
function bind(id):                        // once, when the call is set up
    if flags_of(id) == 0: return handler_of(id)           // straight to the function
    if flags_of(id) == NEEDS_LOCK: return with_lock(handler_of(id))
    return general(id)                    // rare mixes keep the entry above
function call(bound, id, x):
    return bound[id](x)                   // bound[id] = bind(id)
// trivial handlers, no flags set: 7.0-7.5x
// flags that can change later must bind the entry again
```

### liquid-dsp ff9be9a2d 2011-02-21 · `src/fft/src/fft_create_plan.c` · `FFT(_create_plan_r2r_1d)`
Signal: a plan or setup routine that unconditionally selects one implementation of an algorithm whose fast variant is only faster for certain input sizes.
Source: https://github.com/jgaeddert/liquid-dsp/commit/ff9be9a2d (MIT)
Before:
```c
case FFT_REDFT11:
    // DCT-IV
    p->execute = &FFT(_execute_REDFT11);   // always FFT-based
    p->xc = (TC*) malloc(4*p->n*sizeof(TC));
    p->yc = (TC*) malloc(4*p->n*sizeof(TC));
    p->internal_plan = FFT(_create_plan)(4*p->n, p->xc, p->yc, FFT_FORWARD, _flags);
    break;
```
After:
```c
p->is_radix2 = fft_is_radix2(p->n);
/* ... */
case FFT_REDFT11:
    // DCT-IV
    if (p->is_radix2) {
        p->xc = (TC*) malloc(4*p->n*sizeof(TC));
        p->yc = (TC*) malloc(4*p->n*sizeof(TC));
        p->internal_plan = FFT(_create_plan)(4*p->n, p->xc, p->yc, FFT_FORWARD, _flags);
        p->execute = &FFT(_execute_REDFT11_fft4n);
    } else {
        // compute regular DCT
        p->execute = &FFT(_execute_REDFT11);
    }
    break;
```

## ppsspp-053 — Strength-reduce division

### Generic form
Before:
```text
for i in 0..n:
  q[i] = abs(coef[i]) / step            # divide per coefficient
# or: a huge table indexed by (coef, step)
```
After:
```text
recip = reciprocal_table[step_index]    # ceil(2^k / step), k >= bits(coef) + bits(step)
for i in 0..n:
  q[i] = (abs(coef[i]) * recip) >> k
```

## ppsspp-054 — Build constants from values you already have

### Generic form
Before:
```text
function emit_constant(r, v, regs):
    emit("move 64", r, v, 10)
    regs[r] = v
```
After:
```text
function emit_constant(r, v, regs):      // regs[x]: the constant that x holds now, or none
    for x in 0..len(regs):
        if regs[x] != none:
            d = v - regs[x]
            if d == 0 and x == r:
                return
            if -128 <= d and d <= 127:
                emit("add to", r, x, d, 4)               // r = x + d in one instruction
                regs[r] = v
                return
    emit("move 64", r, v, 10)
    regs[r] = v
// every other write to a register must set its entry to none, and so must a jump target
// counted, constants as they occur in code: 6.5 instead of 10.0 bytes, 5.1 with the
// shortest encoding for the rest (dolphin-201), which alone gives 6.4
```

## ppsspp-055 — Use semantics to emit less code

### Generic form
Before:
```text
function emit_return(e, cache):
    for r in cache.dirty:
        e.store_home(r)
    cache.dirty = []
    e.jump_return()
```
After:
```text
function emit_return(e, cache):          // only for programs that keep to the calling convention
    for r in cache.dirty:
        if not (r in SCRATCH):           // dead after a return: nobody may read them
            e.store_home(r)
    cache.dirty = []
    e.jump_return()
SCRATCH = [8, 9, 10, 11, 12, 13, 14, 15, 24, 25]
// counted: no store for the temporary registers that are still in use
// different on purpose: their places in memory keep old values. Hand-written code may read them: make it an option
```

## ppsspp-056 — Pick operand order and instruction form to avoid extra loads

### Generic form
Before:
```text
// mix_into(dst, src): dst = f(dst xor src), the only form of the instruction
fn update(s) {                        // new s[i] = f(s[i - 1]) xor s[i]
  let r = [], n = s.length
  for i in 0..n {
    let t = copy_register(s[(i + n - 1) % n])     // also read in another step
    mix_into(t, ZERO)
    r.push(xor(t, s[i]))
  }
  return r
}
```
After:
```text
// mix_into(dst, src): dst = f(dst xor src), the only form of the instruction
fn update(s) {                        // new s[i] = f(s[i - 1]) xor s[i]
  let r = [], n = s.length
  for i in 0..n {
    let t = zero_register()           // a constant may be overwritten
    mix_into(t, s[(i + n - 1) % n])
    r.push(xor(t, s[i]))
  }
  return r
}
```

## ppsspp-057 — Keep short vectors in SIMD registers and move them whole

### Generic form
Before:
```text
function scale_vec(regs, d, s, k):           // register file in memory, 4 values per vector
    for c in 0..4:
        regs[4 * d + c] = regs[4 * s + c] * k      // four loads, four multiplies, four stores
```
After:
```text
function scale_vec(regs, d, s, k):
    store(regs, 4 * d, mul(load(regs, 4 * s, 4), fill(4, k)))     // one of each
// 2.2x per operation in an interpreter or simple translator
// reading one component right after the wide store is fine; four narrow stores before the wide load stall
```

## ppsspp-058 — Fuse neighbouring operations that share an expensive subresult

### Generic form
Before:
```text
function step(a, x):
    a.gain = exp(-x) + a.offset              // two operations next to each other
    a.level = exp(-x) * a.scale
    return a
```
After:
```text
function step(a, x):
    e = exp(-x)                              // recognised as a pair, computed once
    a.gain = e + a.offset
    a.level = e * a.scale
    return a
// 1.8-1.9x for two steps that share an exponential
```

## ppsspp-059 — Hold rarely used heavy members behind a pointer

### Generic form
Before:
```text
struct Node: key: u64, extra: list             // an embedded list in every node, nearly always empty
function add_extra(node, x): node.extra.append(x)
function count_extra(node): return len(node.extra)
```
After:
```text
struct Node: key: u64, extra: pointer          // starts as none
function add_extra(node, x):
    if node.extra == none: node.extra = []     // allocated on first use
    node.extra.append(x)
function count_extra(node):
    if node.extra == none: return 0
    return len(node.extra)
// 1% of nodes with extras: 1.4-3.2x to build and free, 3.9-7x to scan the keys
// loses when every node has extras: building runs at 0.46-0.49x
```

## ppsspp-061 — Don't throw away caches when they are still valid

### Generic form
Before:
```text
function save_state(m):
    clear_compiled_code(m)               // to be on the safe side
    clear_textures(m)
    return copy_memory(m)
function load_state(m, s):
    clear_compiled_code(m)
    clear_textures(m)
    set_memory(m, s)
```
After:
```text
function save_state(m):                  // reads only
    write_back_pending(m)                // what lives in the caches and nowhere else
    return copy_memory(m)
function load_state(m, s):
    set_memory(m, s)
    clear_compiled_code(m)               // after the change, so nothing old is built in between
    clear_textures(m)
// simulated, a state saved every 60 steps: 400 instead of 15,128 pieces of code compiled again
// a snapshot format that contains the caches needs them in a fixed state
```

## ppsspp-062 — Precompute shift/mask pairs for table-driven decoding

### Generic form
Before:
```text
function decode(levels, T, op):      // level: shift, bits, base; LEAF marks a final entry
    k = 0
    while true:
        L = levels[k]
        e = T[L.base + ((op >> L.shift) & ((1 << L.bits) - 1))]
        if (e & LEAF) != 0: return e & ~LEAF
        k = e
```
After:
```text
function prepare(levels):            // once
    for L in levels: L.mask = (1 << L.bits) - 1
function decode(levels, T, op):
    k = 0
    while true:
        L = levels[k]
        e = T[L.base + ((op >> L.shift) & L.mask)]
        if (e & LEAF) != 0: return e & ~LEAF
        k = e
// 1.06-1.1x with AVX-512, 1.1-1.3x in a baseline x86-64 build
// if all levels together use about 12 bits, one flat table was 1.7-4.6x faster than nested ones
```

## ppsspp-064 — Stay in the fast loop for common control-flow events

### Generic form
Before:
```text
function run(cpu, events):
    i = 0
    while i < length(events):
        i = inner(cpu, events, i)
        cpu.left = budget(cpu)           // back in the scheduler at each event
function inner(cpu, events, i):
    while i < length(events):
        cpu.left -= 1
        cpu.sum = u32(cpu.sum * 31 + cpu.left)
        i += 1
        if events[i - 1] != 0:
            return i
    return i
```
After:
```text
function run(cpu, events):
    for e in events:
        cpu.left -= 1
        cpu.sum = u32(cpu.sum * 31 + cpu.left)
        if e != 0:                       // common after all: new budget here, the loop goes on
            cpu.left = budget(cpu)
    if length(events) > 0:               // the outer loop did this once at the end
        cpu.left = budget(cpu)
// timed: 1.04 to 1.5x faster with an event per 10 steps, 1.0 to 1.1x with one per 1,000: count them first
```

## ppsspp-065 — Write code the compiler can keep in registers

### Generic form
Before:
```text
function add_all(s, data):               // s and data may overlap for all the compiler knows
    for i in 0..length(data):
        x = data[i] * s.gain
        s.sum += x                       // read and written in memory for each item
        s.peak = max(s.peak, x)
        data[i] = x
```
After:
```text
function add_all(s, data):               // data must not be a part of s
    sum, peak, gain = s.sum, s.peak, s.gain
    for i in 0..length(data):
        x = data[i] * gain
        sum += x                         // stays in a register, or in lanes
        peak = max(peak, x)
        data[i] = x
    s.sum, s.peak = sum, peak
// timed: 1.2 to 2.7x faster with 16 items, 1.1 to 17x from 1,000 on (more with wide lanes)
// others see the totals only at the end; one number read from behind a pointer gains nothing (0.97 to 1.1x, down to 0.19x with 16 items)
```

## ppsspp-067 — Intersect dirty bits with an “applicable” mask computed once

### Generic form
Before:
```text
function update(dirty, exists, apply):       // 32 targets
    for i in 0..32:
        if ((dirty >> i) & 1) != 0 and ((exists >> i) & 1) != 0: apply(i)
```
After:
```text
function update(dirty, exists_mask, apply):  // exists_mask is built when the object is created
    m = dirty & exists_mask
    while m != 0:                            // zero returns at once
        apply(count_trailing_zeros(m))
        m &= m - 1
// 4 of 32 targets exist: 40-44x at 10% dirty bits, 7.6-7.8x at 100%
// all exist: 7-10x at 10%, 1.0-1.3x at 100%
// an AND followed by the same 32-step loop ran at 0.5-0.9x when most targets exist: walk the set bits
```

## ppsspp-069 — Let the consumer read with a stride instead of repacking

### Generic form
Before:
```text
function upload(target, source, w, h, stride):       // stride >= w
    packed = array(w * h)
    for y in 0..h:
        copy(packed, y * w, source[y * stride..y * stride + w])
    store_rows(target, packed, w, h, w)
```
After:
```text
function upload(target, source, w, h, stride):
    store_rows(target, source, w, h, stride)         // the consumer steps by the stride itself
// 2.1-2.3x for 64x64 and 480x272 pixels of 4 bytes: one pass instead of two
```

## ppsspp-070 — Push per-element fixups into the shader

### Generic form
Before:
```text
function upload(gpu, t, pixels):
    out = zeros(length(pixels))
    for i in 0..length(pixels) step 4:
        out[i..i + 4] = [pixels[i + 2], pixels[i + 1], pixels[i], pixels[i + 3]]     // blue comes first in the source
    gpu.write(t, out)
function pixel(t, i):
    return t.read(i)
```
After:
```text
function upload(gpu, t, pixels):
    gpu.write(t, pixels)                 // as they are
function pixel(t, i):                    // in the shader
    c = t.read(i)
    return [c[2], c[1], c[0], c[3]]      // costs nothing: any order can be read
// computed: no copy of the picture and no loop over its pixels; a format or view with that order is as good
```

## ppsspp-071 — Recognize an idiom and handle it in bulk

### Generic form
Before:
```text
function run(m, list):
    for c in list:
        step(m, c)                       // dispatch for every command
```
After:
```text
function run(m, list):
    i = 0
    while i < length(list):
        if list[i].op == "set" and is_matrix(list, i):
            for k in 0..12:              // one test, then a plain copy
                m[k] = list[i + k].x
            i += 12
        else:
            step(m, list[i])
            i += 1
function is_matrix(list, i):             // exact shape: 12 loads, to places 0, 1, .. 11
    if i + 12 > length(list):
        return false
    for k in 0..12:
        if list[i + k].op != "set" or list[i + k].to != k:
            return false
    return true
// timed with 3 of 4 commands in such runs: 1.55 to 2.4x faster
// the real test should look at the cheapest difference first
```

## ppsspp-072 — Remove false dependencies that force batches to be split

### Generic form
Before:
```text
function set_state(g, name, v):
    if g.state[name] != v:
        flush(g)                         // for every change
        g.state[name] = v
```
After:
```text
function set_state(g, name, v):         // USED_BY_BATCH: what the vertices in the queue still depend on
    if g.state[name] != v:
        if contains(USED_BY_BATCH, name):
            flush(g)
        g.state[name] = v                // others were applied when the vertices were added
// counted, half of the changes only concern the transformation done on the CPU: 2.0x fewer batches
```

## ppsspp-073 — Pass work to pooled threads by reference, without per-task closures

### Generic form
Before:
```text
function parallel_for(p, n, piece, f):
    for start in 0..n step piece:
        e = min(start + piece, n)
        send(p, make_closure(f, start, e))       // memory and a message for each piece
    wait_for_all(p)
```
After:
```text
function parallel_for(p, n, piece, f):   // the job lies on the stack of the caller
    job = {f: f, n: n, piece: piece, next: 0, busy: p.size}
    for w in 0..p.size:
        give_job(p, w, job)              // one reference for each thread
    while load(job.busy) > 0:            // not before all have let go of it
        cpu_relax()
function run_job(job):                   // in each thread
    repeat:
        start = fetch_add(job.next, job.piece)
        if start >= job.n:
            break
        job.f(start, min(start + job.piece, job.n))
    fetch_sub(job.busy, 1)               // the last access to job
// timed with 4 threads: 4,096 values in pieces of 64: 1.7 instead of 12.7 us; 262,144 values in
// pieces of 1,024: 26 to 29 instead of 38 to 53 us; no clear difference in pieces of 16,384
```

## ppsspp-076 — Cap expensive optional work per frame and defer the rest

### Generic form
Before:
```text
function frame(waiting, clock):
    for t in waiting:                    // 40 at once: one frame takes 80 ms
        upscale(t)
    clear(waiting)
```
After:
```text
function frame(waiting, clock):          // waiting: queue, oldest first; until then the plain image is used
    start = clock()
    while length(waiting) > 0:
        upscale(take_first(waiting))     // at least one, or a tiny budget would never finish
        if clock() - start >= 4:         // milliseconds
            break
// counted with 40 pieces of 2 ms: 20 frames with 4 ms more each instead of one with 80 ms more
```

## ppsspp-077 — Detect change with sampled hashes and staggered rechecks

### Generic form
Before:
```text
function changed(t, data, frame):            // on every use
    h = hash(data)
    r = h != t.hash
    t.hash = h
    return r
```
After:
```text
function changed(t, data, frame):
    if frame < t.next_full:
        return sample_hash(data) != t.sample         // a few words spread over the data
    h = hash(data)
    r = h != t.hash
    t.wait = if r then 1 else min(2 * t.wait, 64)    // steady data is checked less and less
    t.next_full = frame + t.wait + (t.id & 7)        // not all of them in one frame
    t.hash = h
    t.sample = sample_hash(data)
    return r
// 15-16x for data that does not change
// a change outside the samples goes unseen until the next full check
```

## ppsspp-081 — Hoist per-call setup out of per-element functions

### Generic form
Before:
```text
function put_pixel(reg, x, y, c):
    f = decode_target(reg)                   // base, stride and format from three registers
    a = f.base + y * f.stride + x * 2
    store_pixel(a, f.format, c)
function fill_span(reg, y, colors):
    for x in 0..len(colors): put_pixel(reg, x, y, colors[x])
```
After:
```text
function fill_span(f, y, colors):            // f = decode_target(reg), once per draw
    row = f.base + y * f.stride
    for x in 0..len(colors): store_pixel(row + x * 2, f.format, colors[x])
// 2.8-3.3x for spans of 4 to 512 pixels when decode_target is a call that is not inlined
// if everything is inlined the compiler may hoist it already: check before rewriting
```

## ppsspp-082 — Bind SIMD variants at compile time where you can, at runtime where you must

### Generic form
Before:
```text
function find(data, key):
  // always goes through the runtime pointer,
  // or gives up the best version if detection is unavailable
  return implementation(data, key)
```
After:
```text
build-time choice:
  if target guarantees WIDE:        find = find_wide
  elif runtime detection available: find = call through pointer
  elif target guarantees BASIC:     find = find_basic
  else:                             find = find_scalar
```

## ppsspp-083 — Prefer branch-free arithmetic to a large lookup table

### Generic form
Before:
```text
// WIDE = array of 65536 32-bit floats (256 KB), one per half-float
function to_f32(WIDE, h):
    return WIDE[h]
```
After:
```text
function to_f32(h):                  // h: unsigned 16-bit half-float
    v = f32_from_bits((h & 0x7FFF) << 13)
    v = v * TWO_POW_112              // rebias the exponent; also normalises subnormals
    bits = bits_of_f32(v)
    if v >= 65536.0: bits = bits | 0x7F800000        // infinity or NaN: a select, no branch
    return f32_from_bits(bits | ((h & 0x8000) << 16))
// 3.3-5x over a warm table with AVX-512, 0.9-1.6x in a baseline x86-64 build
// needs subnormal inputs enabled (no denormals-are-zero mode)
```

## ppsspp-084 — Extract bit fields a word at a time

### Generic form
Before:
```text
value = 0
for i in 0..n:
    bit = (buf[pos / 8] >> (7 - pos mod 8)) & 1
    value = value * 2 + bit
    pos += 1
```
After:
```text
i = pos / 32; end = pos mod 32 + n
pos += n; mask = (1 << n) - 1          # aligned words only
if end <= 32:
    value = (load_be32(i) >> (32 - end)) & mask
else:
    value = ((load_be32(i) << (end - 32))
             | (load_be32(i + 1) >> (64 - end))) & mask
```

## ppsspp-086 — Detect identity or degenerate cases and take the trivial path

### Generic form
Before:
```text
for each plane:
  forward_transform(plane)
  attenuate(plane, strength[plane])
  inverse_transform(plane)
```
After:
```text
for each plane:
  if strength[plane] == 0:
    copy_block(out, plane); continue
  forward_transform(plane)
  attenuate(plane, strength[plane])
  inverse_transform(plane)
```

## ppsspp-087 — Fold a summary into the append instead of a second pass

### Generic form
Before:
```text
function record(items):
    list = []
    for x in items: list.append(x)
    h = 0
    for x in list: h = ((h * 31) + x) & 0xFFFFFFFF       // a second pass over everything
    return {list: list, hash: h}
```
After:
```text
function record(items):
    list = []; h = 0
    for x in items:
        list.append(x)
        h = ((h * 31) + x) & 0xFFFFFFFF        // x is still in a register
    return {list: list, hash: h}
// 1.3x for 100 and for 1 million 16-byte items
// anything that edits an item later must recompute the hash
```

## ppsspp-089 — Read contiguous blocks with one large request

### Generic form
Before:
```text
function load(f, first, count, out):
    for i in 0..count:
        b = read_file_at(f, (first + i) * BLOCK, BLOCK)
        append_bytes(out, b)
```
After:
```text
function load(f, first, count, out):     // out: room for the whole run
    at = first * BLOCK
    end = at + (count * BLOCK)
    while at < end:
        b = read_file_at(f, at, min(end - at, 1 << 20))      // up to 1 MB per call
        if len(b) == 0:
            return                       // the file is shorter
        append_bytes(out, b)
        at += len(b)
// 8 MB from the file cache: 14x against blocks of 2 KB, 1.3x against 64 KB
// no gain when only one block is wanted
```

## ppsspp-090 — Hide slow storage behind a block cache with read-ahead

### Generic form
Before:
```text
function read_block(d, b):
    x = get(d.blocks, b)
    if x == none:
        x = slow_read(d.file, b)
        put(d.blocks, b, x)              // d.blocks: a cache with a limit
    return x
```
After:
```text
function read_block(d, b):               // d.asked: blocks on their way, starts empty
    x = get(d.blocks, b)
    if x == none:
        if has(d.asked, b):
            wait_for(d, b)               // until block_arrived has run for it
        else:
            put(d.blocks, b, slow_read(d.file, b))
        x = get(d.blocks, b)
    for k in b + 1..min(b + 1 + AHEAD, d.count):
        if get(d.blocks, k) == none and not has(d.asked, k):
            add(d.asked, k)
            start_read(d.file, k)        // a worker reads it, then calls block_arrived
    return x
function block_arrived(d, k, data):      // the cache must hold more than AHEAD blocks
    put(d.blocks, k, data)
    remove(d.asked, k)
// simulated, 10 ms per block and 12 ms of work on it: waits 25 s -> 0.5 s for blocks in order
// random order: 3.5x MORE waiting; read ahead only after two blocks in a row
```

## ppsspp-092 — Run latency-sensitive output on its own thread

### Generic form
Before:
```text
function main_loop(app):
    while app.running:
        draw_frame(app)                  // 5 to 60 ms
        fill_sound(app)                  // too late after a long frame
```
After:
```text
function main_loop(app):
    t = start_thread(sound_loop, app)
    while app.running:
        draw_frame(app)
    t.join()
function sound_loop(app):                // raised priority; no allocations, no lock that others hold for long
    while app.running:
        app.sound.wait_for_period()      // returns when the program ends, too
        n = mix_ready_samples(app)       // only what is there
        app.sound.write(n)
// simulated for a sound buffer of 40 ms and one frame of 60 ms in ten: no gap instead of one for each long frame
```

## ppsspp-094 — Dirty bits gate expensive state derivation

### Generic form
Before:
```text
for draw in draws:
    apply_state_changes(draw)
    pipeline = pipelines[hash(state)]        // hash and lookup in every draw
```
After:
```text
dirty = true
for draw in draws:
    if apply_state_changes(draw): dirty = true               // returns true if a value changed
    if dirty:
        pipeline = pipelines[hash(state)]
        dirty = false
// 15-16x with one change in 20 draws
// a setter that forgets the bit draws with old state; use one bit per group of inputs
```

## ppsspp-095 — Table-driven side effects instead of per-entry callbacks

### Generic form
Before:
```text
function run(commands, state):
    for (i, v) in commands: handlers[i](state, i, v)   // most only store and mark something dirty
```
After:
```text
function run(commands, state):               // dirty_mask[i]: plain data beside the table
    for (i, v) in commands:
        state.values[i] = v
        state.dirty = state.dirty | dirty_mask[i]
        if special[i] != null: special[i](state, i, v)
// 10.5-10.9x for random commands of 6 kinds; the test for special ones was not part of the measurement
```

## ppsspp-096 — Inner loop for runs of the same command

### Generic form
Before:
```text
while pos < length:
    size = sequence_length(input[pos])      # 1, 2, 3 or 4, switch per item
    pos += size
```
After:
```text
while pos < length:                         # sequences are complete and valid
    while pos < length and is_3_byte_lead(input[pos]): pos += 3
    while pos < length and is_1_byte(input[pos]):      pos += 1
    while pos < length and is_2_byte_lead(input[pos]): pos += 2
    while pos < length and is_4_byte_lead(input[pos]): pos += 4
```

## ppsspp-100 — Hoist inner-loop invariants into a precomputed row

### Generic form
Before:
```text
function grid(p, n, m):              // weight() is a cubic polynomial
    out = []
    for i in 0..n:
        for j in 0..m: out.append(weight(p, i, n) * weight(p, j, m))       // 2 * n * m evaluations
    return out
```
After:
```text
function grid(p, n, m):
    row = array(m, 0)
    for j in 0..m: row[j] = weight(p, j, m)    // depends on j only
    out = []
    for i in 0..n:
        w = weight(p, i, n)
        for j in 0..m: out.append(w * row[j])
    return out                       // n + m evaluations
// 3x for a 64 by 64 grid with four weights per axis
```

## ppsspp-101 — Turn divisions into multiplies and constant divisors

### Generic form
Before:
```text
x0 = a0 / w;  x1 = a1 / w;  x2 = a2 / w;  x3 = a3 / w
```
After:
```text
r = 1 / w
x0 = a0 * r;  x1 = a1 * r;  x2 = a2 * r;  x3 = a3 * r
// the last bit of a result can differ
```

## ppsspp-103 — SIMD for bulk sample and pixel format conversion

### Generic form
Before:
```text
for i in 0..n:                               // 16-bit samples to -1.0 .. 1.0
    out[i] = to_float(samples[i]) / 32768
```
After:
```text
i = 0
while i + 8 <= n:
    s = load(samples, i, 8)
    store(out, i, scale(to_float(widen_low(s)), 1 / 32768))
    store(out, i + 4, scale(to_float(widen_high(s)), 1 / 32768))
    i += 8
while i < n:
    out[i] = to_float(samples[i]) / 32768
    i += 1
// 1.7-1.9x for blocks of 8. For 1,024 samples a compiler vectorises the plain loop: 0.6-0.97x
// write it by hand only when the machine code of the plain loop is still scalar
```

### Opus d4494e6e 2024-09-11 · `celt/arm/celt_neon_intr.c` · `celt_float2int16_neon`
Signal: a loop that converts each float sample to a 16-bit integer by scaling, rounding and clamping one element at a time.
Source: https://github.com/xiph/opus/commit/d4494e6e (BSD-3-Clause)
Before:
```c
void celt_float2int16_c(const float * OPUS_RESTRICT in, short * OPUS_RESTRICT out, int cnt)
{
   int i;
   for (i = 0; i < cnt; i++)
   {
      out[i] = FLOAT2INT16(in[i]);   /* scale by 32768, round, clamp to int16 */
   }
}
```
After:
```c
void celt_float2int16_neon(const float * OPUS_RESTRICT in, short * OPUS_RESTRICT out, int cnt)
{
   int i = 0;
   const int BLOCK_SIZE = 16;
   const int blockedSize = cnt / BLOCK_SIZE * BLOCK_SIZE;
   for (; i < blockedSize; i += BLOCK_SIZE)
   {
      float32x4_t orig_a = vld1q_f32(&in[i +  0]);
      float32x4_t orig_b = vld1q_f32(&in[i +  4]);
      /* ... c, d ... */
      int16x4_t asShort_a = vqmovn_s32(vroundf(vmulq_n_f32(orig_a, CELT_SIG_SCALE)));
      int16x4_t asShort_b = vqmovn_s32(vroundf(vmulq_n_f32(orig_b, CELT_SIG_SCALE)));
      /* ... c, d ... */
      vst1_s16(&out[i +  0], asShort_a);
      vst1_s16(&out[i +  4], asShort_b);
      /* ... c, d ... */
   }
   for (; i < cnt; i++)
      out[i] = FLOAT2INT16(in[i]);
}
```

### Opus f8f12e7f 2021-07-08 · `dnn/vec_neon.h` · `sgemv_accum8x4`
Signal: a scalar loop converting each float of a vector to a signed byte via scale and floor(x+.5).
Source: https://github.com/xiph/opus/commit/f8f12e7f (BSD-3-Clause)
Before:
```c
signed char x[MAX_INPUTS];
for (i=0;i<cols;i++) x[i] = (int)floor(.5+127*_x[i]);
```
After:
```c
signed char x[MAX_INPUTS];
const float32x4_t const127 = vdupq_n_f32(127.);
for (i=0;i<cols;i+=8) {
   int32x4_t xi0, xi4;
   int16x8_t x_short;
   xi0 = vcvtnq_s32_f32(vmulq_f32(const127, vld1q_f32(&_x[i])));
   xi4 = vcvtnq_s32_f32(vmulq_f32(const127, vld1q_f32(&_x[i+4])));
   x_short = vcombine_s16(vmovn_s32(xi0), vmovn_s32(xi4));
   vst1_s8(&x[i], vmovn_s16(x_short));
}
```

## ppsspp-104 — Vector scan with OR-accumulators and per-row early exit

### Generic form
Before:
```text
err = zero
for b in 0 .. blocks:
    err |= check(block(in, b))
    if any(err): return false        // tested every 64 bytes
return true
```
After:
```text
err = zero
for b in 0 .. blocks:
    err |= check(block(in, b))
    if b % 16 == 15 and any(err): return false
return not any(err)
```

## ppsspp-106 — Open-addressing hash map with a separate state array

### Generic form
Before:
```text
m = hash_map or tree with one node per entry
lookup(k): follow node pointers until key == k
```
After:
```text
keys and values in one flat array of 2^b slots, at most half full
lookup(k):
    i = mix(k) & mask
    while slot[i].key != EMPTY:
        if slot[i].key == k: return slot[i].value
        i = (i + 1) & mask
    return none
```

## ppsspp-107 — Memoize expensive external queries

### Generic form
Before:
```text
on ask(input):
    return expensive(input)
```
After:
```text
memo = hash_map()
on ask(input):
    if input not in memo:
        memo[input] = expensive(input)
    return memo[input]
// loses when inputs rarely repeat; a direct array is faster for dense ids
```

## ppsspp-108 — Know metadata at generation time instead of querying the driver

### Generic form
Before:
```text
function draw(g, p, values):
    for name in values:
        at = ask_driver_for_location(p, name)            // text search in the driver, for each draw
        if at >= 0:
            set_uniform(at, values[name])
```
After:
```text
function generate(p, s):
    code = []
    p.uses = []
    if s.fog:
        append(code, FOG_CODE)
        append(p.uses, "fog")            // noted where the code is written
    if s.alpha_test:
        append(code, ALPHA_CODE)
        append(p.uses, "alpha_ref")
    p.program = compile(code)
    p.at = map()
    for name in p.uses:
        p.at[name] = ask_driver_for_location(p.program, name)
function draw(g, p, values):
    for name in p.uses:
        set_uniform(p.at[name], values[name])
// counted, 1,000 draws with 20 programs: 17 questions to the driver instead of 2,000
```

## ppsspp-109 — Parse and split without temporary allocations

### Generic form
Before:
```text
function find_host(line):
    n = 0
    for t in split(line, " "):               // a list and one string per token
        if lowercase(t) == "host": n += 1    // and one more
    return n
```
After:
```text
function find_host(line):
    n = 0; i = 0
    loop:
        start = i
        while i < len(line) and line[i] != " ": i += 1
        if i - start == 4 and equals_ignoring_case(line[start..i], "host"): n += 1
        if i == len(line): return n
        i += 1
// 30-47x for a line of 58 bytes with 7 tokens
// compares ASCII letters only; a lowercase() that knows Unicode also changes other characters
```

## ppsspp-111 — Load tree nodes on demand

### Generic form
Before:
```text
function open_tree(ref):
    node = {ref: ref, children: []}
    for r in read_children(ref):
        append(node.children, open_tree(r))  // reads the whole hierarchy
    return node
```
After:
```text
function open_tree(ref):
    return {ref: ref, children: none}        // none: not read yet; []: read, and empty
function children_of(node):                  // the only way to the children
    if node.children == none:
        node.children = []
        for r in read_children(node.ref):
            append(node.children, open_tree(r))
    return node.children
// 200x or more for 3 paths in a tree of 4,096 leaves in memory; every saved disk read adds to that
// a full walk costs the same as before
```

## ppsspp-112 — Amortize cache eviction: run it rarely and only under pressure

### Generic form
Before:
```text
function end_frame(cache, frame):
    for k, e in cache:                       // every entry, every frame
        if e.last_used + 200 < frame:
            drop(cache, k)
```
After:
```text
function end_frame(cache, frame):
    if frame % 32 != 0:
        return                               // entries live up to 31 frames longer
    max_age = 200
    if cache.bytes > HIGH_WATER:
        max_age = 30                         // memory is short: be strict
    for k, e in cache:
        if e.last_used + max_age < frame:
            drop(cache, k)
// 31x for 5,000 entries; the scan costs the same as before, once in 32 frames
// a tick that costs 90 us instead of 3 us can still be seen: spread it if that matters
```

## ppsspp-113 — Hysteresis: stop optimizing data that keeps changing

### Generic form
Before:
```text
function use_texture(t, frame):
    if t.changed:
        t.big = upscale(t.data)          // 100 times the work of an upload
        t.changed = false
    return t.big
```
After:
```text
function use_texture(t, frame):          // t.calm starts as 0, t.big as none
    if t.changed:                        // on purpose: new contents are shown unscaled at first
        t.calm = frame + 10
        t.big = none
        t.changed = false
    if t.big == none:
        if frame < t.calm:
            return t.data
        t.big = upscale(t.data)
    return t.big
// counted: a texture that changes in each frame is never upscaled, one that rests for 10 frames once
```

## ppsspp-114 — Limit work to the region actually used

### Generic form
Before:
```text
function checksum(buffer, used):             // the whole buffer, whatever was drawn from it
    return hash_words(buffer, 0, len(buffer))
```
After:
```text
function checksum(buffer, used):             // used: highest index any consumer read, plus one
    return hash_words(buffer, 0, used)
// 8-8.6x when an eighth of the buffer is used
// a change behind the used part no longer changes the result
```

## ppsspp-115 — Track which copy is current to skip redundant transfers

### Generic form
Before:
```text
function before_cpu_reads(r):
    copy_to_cpu(r)                       // waits for the device, each time
function before_gpu_reads(r):
    copy_to_gpu(r)
```
After:
```text
function cpu_wrote(r):                   // r.newest starts as "both"
    r.newest = "cpu"                     // write all of r, or call before_cpu_reads first
function gpu_wrote(r):
    r.newest = "gpu"
function before_cpu_reads(r):
    if r.newest == "gpu":
        copy_to_cpu(r)
        r.newest = "both"
function before_gpu_reads(r):
    if r.newest == "cpu":
        copy_to_gpu(r)
        r.newest = "both"
// counted for random use: 5x fewer copies
// every path that writes has to set the flag: a forgotten one shows old data
```

## ppsspp-116 — Defer a decision until the information that settles it exists

### Generic form
Before:
```text
function begin_target(g, target):
    if target.has_old_content:
        copy_in(g, target)               // before it is known what will be drawn
function draw(g, target, d):
    draw_now(g, target, d)
```
After:
```text
function begin_target(g, target):
    target.needs_copy = target.has_old_content
function draw(g, target, d):
    if target.needs_copy:
        if not (d.covers_all and d.is_opaque):
            copy_in(g, target)
        target.needs_copy = false
    draw_now(g, target, d)
function read_target(g, target):         // whoever reads it has to settle it as well
    if target.needs_copy:
        copy_in(g, target)
        target.needs_copy = false
    return target.pixels
// counted, most first draws cover everything: 574 instead of 900 copies
// every way to look at the target has to settle the question first
```

## ppsspp-117 — Analyze data before it is expanded

### Generic form
Before:
```text
function prepare(src, w, h):
    big_one = upscale(src, w, h, 4)
    opaque = true
    for p in big_one:                        // sixteen times as many pixels
        if (p >>> 24) != 255: opaque = false
    return big_one, opaque
```
After:
```text
function prepare(src, w, h):
    opaque = true
    for p in src:                            // enlarging cannot change the answer
        if (p >>> 24) != 255: opaque = false
    return upscale(src, w, h, 4), opaque
// the test itself: 16-28x for a 64 by 64 picture enlarged four times
```

## ppsspp-121 — Split parallel work along the longer axis

### Generic form
Before:
```text
function process_image(pool, w, h, body):    // body(x0, x1, y0, y1); x1 and y1 are left out
    slices = min(pool.workers, h)            // 3 rows: 3 slices, whatever their length
    for s in 0..slices:
        submit(pool, body, 0, w, floor(h * s / slices), floor(h * (s + 1) / slices))
    wait_all(pool)
```
After:
```text
function process_image(pool, w, h, body):
    if h >= pool.workers or h >= w:          // enough rows: whole rows are best for the cache
        slices = min(pool.workers, h)
        for s in 0..slices:
            submit(pool, body, 0, w, floor(h * s / slices), floor(h * (s + 1) / slices))
    else:
        slices = min(pool.workers, w)
        for s in 0..slices:
            submit(pool, body, floor(w * s / slices), floor(w * (s + 1) / slices), 0, h)
    wait_all(pool)
// 3 long rows on 8 workers: 2.3x (5.7 ms -> 2.4 ms)
// 0.5x when the job took only 0.2 ms and threads were started for it: 8 starts cost more than 3
// columns of neighbouring slices share cache lines: cut x at multiples of 64 bytes
```

## ppsspp-123 — Early-out in a shader when the effect would not be visible

### Generic form
Before:
```text
function pixel(b, source, x, y):         // b.scale: pixels of the source for one of the target
    return smooth_filter(source, x * b.scale, y * b.scale)       // 16 reads
```
After:
```text
function pixel(b, source, x, y):
    if b.scale == 1:                     // the same for all pixels of the draw: such a branch is cheap
        return source.at(x, y)           // the filter would return exactly this
    return smooth_filter(source, x * b.scale, y * b.scale)
// counted: 1 instead of 16 reads for each pixel when nothing is scaled
// a condition that differs from pixel to pixel gains less: neighbours run together
```

## ppsspp-126 — Fuse adjacent operations that share work

### Generic form
Before:
```text
function rotate_pair(angle):                 // two instructions with the same angle
    first = [cos(angle), sin(angle)]
    second = [-sin(angle), cos(angle)]       // both functions evaluated again
    return [first, second]
```
After:
```text
function rotate_pair(angle):                 // the translator saw both instructions together
    [s, c] = sin_cos(angle)                  // one call, one argument reduction
    return [[c, s], [-s, c]]
// 2.0x for rows of a rotation matrix
// the first instruction must not write the register that holds the angle
```

## ppsspp-127 — Forward stored values to subsequent loads

### Generic form
Before:
```text
function translate(block):                   // {op, reg, base, offset}
    return block
```
After:
```text
function translate(block):
    out = []
    p = none                                 // the instruction before, if it was a store
    for x in block:
        if x.op == "load" and p != none and x.base == p.base and x.offset == p.offset:
            if x.reg != p.reg:
                append(out, {op: "move", reg: x.reg, base: p.reg, offset: 0})
            // same register: nothing to do
        else:
            append(out, x)
        p = none
        if x.op == "store":
            p = x
    return out
// 0.95-1.04x in an interpreter: the dispatch costs as much as a load that hits the cache
// pays where a load needs an address translation. Not for device registers or partial widths
```

## ppsspp-128 — Constant and copy propagation over a linear IR

### Generic form
Before:
```text
function translate(block):                   // {op, out, a, b}: "set" a value, "add_const", "add"
    return block
```
After:
```text
function translate(block):
    value = array(REGISTERS, none)           // what is known at compile time
    out = []
    for x in block:
        v = none
        if x.op == "set":
            v = x.b
        else if value[x.a] != none and x.op == "add_const":
            v = (value[x.a] + x.b) & 0xffff
        else if value[x.a] != none and x.op == "add" and value[x.b] != none:
            v = (value[x.a] + value[x.b]) & 0xffff
        if v != none:
            append(out, {op: "set", out: x.out, a: 0, b: v})
        else:
            append(out, x)
        value[x.out] = v
    return out
// 1.2-1.6x together with the removal of dead writes, for a constant built in 5 steps
// start again with "nothing known" where a jump can enter
```

## ppsspp-130 — Register allocator: discard dead values instead of writing them back

### Generic form
Before:
```text
function free_slot(s, block, i):         // before instruction i
    if s.reg != none:
        emit_store(s.n, s.reg)
    s.reg = none
    s.dirty = false
```
After:
```text
function free_slot(s, block, i):
    if s.reg != none and s.dirty and not is_dead(s.reg, block, i):
        emit_store(s.n, s.reg)
    s.reg = none
    s.dirty = false
function is_dead(r, block, i):
    for k in i..min(i + LOOK, len(block)):
        if contains(block[k].reads, r) or block[k].can_leave:
            return false                 // can_leave: a branch or a fault shows the state outside
        if contains(block[k].writes, r):
            return true
    return false                         // not known: the code after the block may read it
// counted, random blocks with 1 exit in 10 instructions: 2.4x fewer stores
```

## ppsspp-131 — Cache a derived host pointer in the register itself

### Generic form
Before:
```text
function emit_access(c, op, v, r, d):    // r: register with a guest address
    emit("add", T0, BASE, r)
    emit(op, v, T0, d)
```
After:
```text
function emit_access(c, op, v, r, d):    // c.is_pointer[r]: starts as false
    if not c.is_pointer[r]:
        emit("add", r, BASE, r)          // from now on r holds the address in the host
        c.is_pointer[r] = true
    emit(op, v, r, d)
    if op == "load":
        c.is_pointer[v] = false          // v has a new value: a plain one
function as_number(c, r):                // before any other use, and before r is stored
    if c.is_pointer[r]:
        emit("subtract", r, r, BASE)
        c.is_pointer[r] = false
// counted, runs of 1 to 8 accesses through one register: 1.4x fewer instructions
// BASE aligned so that the lower half is 0: a store of the lower 32 bits needs no subtraction
```

## ppsspp-134 — Use the widest load/store the data allows

### Generic form
Before:
```text
function copy12(dst, d, src, s):     // copy(..., 4) is one 32-bit load and store
    copy(dst, d, src, s, 4)
    copy(dst, d + 4, src, s + 4, 4)
    copy(dst, d + 8, src, s + 8, 4)
```
After:
```text
function copy12(dst, d, src, s):
    copy(dst, d, src, s, 8)          // one unaligned 64-bit load and store
    copy(dst, d + 8, src, s + 8, 4)
// 1.5-2.9x while the data fits in cache, 1.04x at 1 million records
// needs a target that allows unaligned 64-bit access
```

## ppsspp-135 — Page-bucket index for range invalidation

### Generic form
Before:
```text
function touching(items, a, end):    // items overlapping a..end, a < end; items are never empty
    out = set()
    for x in items:
        if x.start < end and x.end > a: out.add(x)
    return out
```
After:
```text
function insert(bucket, x):          // bucket: a map from page number to items; pages of 4 KB
    for p in (x.start >> 12)..=((x.end - 1) >> 12):
        if not bucket.has(p): bucket.put(p, [])
        bucket.get(p).append(x)
function touching(bucket, a, end):
    out = set()                      // an item on two pages must count once
    for p in (a >> 12)..=((end - 1) >> 12):
        if bucket.has(p):
            for x in bucket.get(p):
                if x.start < end and x.end > a: out.add(x)
    return out
// 64-byte ranges: 7-10x with 30 items, 70-220x with 2,000
// loses for a 1 MB range: 0.05-0.07x with 30 items, 0.24-0.82x with more; scan all items there
```

## ppsspp-136 — Skip per-item teardown when the whole set is discarded

### Generic form
Before:
```text
fn trim(list, keep, free) {
  let steps = 0
  while list.items.length > keep {
    free(list.items.shift())                   // repair after each removal
    steps += 1
  }
  return steps
}
```
After:
```text
fn trim(list, keep, free) {
  let n = list.items.length
  if n <= keep { return 0 }                    // nothing to do
  if keep == 0 {
    let old = list.items
    list.items = []                            // new empty structure
    for x in old { free(x) }
    return n
  }
  for i in 0..n - keep { free(list.items.shift()) }
  return n - keep
}
```

## ppsspp-137 — Loop fission: count first, then fetch in one batch

### Generic form
Before:
```text
function fill(source, room):
    out = []
    while room > 0 and source.available() > 0:
        out.append(source.pop_one())         // checks and cursor update per item
        room -= 1
    return out
```
After:
```text
function fill(source, room):
    n = min(room, source.available())        // decide how much first
    return source.pop_many(n)                // one check, one block copy
// 6-10x for 64 items
// 0.37-0.40x for 2 items: a small count is better served one by one
```

## ppsspp-138 — Stream GPU uploads through linear sub-allocated buffers

### Generic form
Before:
```text
for each upload:
  b = createBuffer(size)
  copyMemory(b, data)
  recordCopy(b -> destination)
```
After:
```text
for each upload, size <= BLOCK:
  start = alignUp(head, ALIGNMENT)
  if start + size > BLOCK:
    block = nextFreeBlock(); start = 0
  head = start + size
  copyMemory(block + start, data)
  recordCopy(block at start -> destination)
```

## ppsspp-140 — Pick the hash function per target from benchmarks

### Generic form
Before:
```text
function hash_of(data):
    return hash32(data)                  // words of 32 bits on every machine
```
After:
```text
hash_of = choose_hash()
function choose_hash():                  // decided when the program is built or at its start, from measurements
    if WORD_BITS == 64:
        return hash64
    return hash32                        // on a 32-bit processor each 64-bit product costs several steps
// timed for xxHash on x86-64: 1.7 to 2.2x faster from 1 KB on, no clear difference for 16 to 64 bytes (0.94 to 1.3x)
// the values differ between the two: never store them in a file that another build reads
```

## ppsspp-142 — Back off polling of absent devices

### Generic form
Before:
```text
function poll_slots(slots):              // in each frame
    for s in slots:
        s.state = read_device(s.index)   // slowest for a slot where nobody answers
```
After:
```text
function poll_slots(slots, frame):       // s.next_try starts at 0
    for s in slots:
        if frame < s.next_try:
            continue
        s.state = read_device(s.index)
        if s.state == none:
            s.next_try = frame + 60 + s.index    // + index: not all in the same frame
// simulated: 98% fewer calls to empty slots; a new device was seen after 58 frames at most
```

## ppsspp-143 — Post notifications asynchronously instead of waiting for them

### Generic form
Before:
```text
function on_state_change(e, s):
    call_in_ui_thread(show, s)           // waits until the window has drawn it, and for ever if the
                                         // window waits for this thread
```
After:
```text
function on_state_change(e, s):
    lock(e.mutex)
    e.shown = copy(s)                    // only the newest state counts; s goes on changing
    first = not e.posted
    e.posted = true
    unlock(e.mutex)
    if first:
        post_to_ui_thread(on_posted, e)
function on_posted(e):
    lock(e.mutex)
    s = e.shown
    e.posted = false                     // before the drawing: a later change posts again
    unlock(e.mutex)
    show(s)
// simulated, 2,000 random schedules: the caller never waits for the window, 6.7 instead of 10
// messages for 10 changes, and the last state is always shown
```

## ppsspp-144 — Rebuild derived objects only when their inputs changed

### Generic form
Before:
```text
function show_menu(menu, items, language):
    menu.entries = build_entries(items, language)
    return menu.entries
```
After:
```text
function show_menu(menu, items, language):           // menu.items = none before the first call
    if menu.items != none and menu.language == language and same(menu.items, items):
        return menu.entries
    menu.items = clone(items)
    menu.language = language
    menu.entries = build_entries(items, language)
    return menu.entries
// 23x for 50 unchanged items; the compare is lost work when the list changes on every call
```

## ppsspp-145 — Move tiny hot methods into the header so they inline

### Generic form
Before:
```text
// ref_index lives in another source file: a real call for every item
fn run(v, start) {
  let h = 0, n = v.length
  for i in 0..n { h = mix(h, v[ref_index(i, start, n)]) }
  return h
}
```
After:
```text
// private header, body visible in every file that uses it; 0 <= r, start < n
fn ref_index_local(r, start, n) {
  let i = start + r - n
  if i < 0 { return i + n }
  return i
}
fn run(v, start) {
  let h = 0, n = v.length
  for i in 0..n { h = mix(h, v[ref_index_local(i, start, n)]) }
  return h
}
```

### Opus fd8fda99 2008-03-27 · `libcelt/entcode.h` · `ec_byte_bytes`
Signal: One-statement getter or reset functions defined in a .c file and declared in a header, called from other compilation units.
Source: https://github.com/xiph/opus/commit/fd8fda99 (BSD-3-Clause)
Before:
```c
/* entcode.h */
void ec_byte_reset(ec_byte_buffer *_b);
long ec_byte_bytes(ec_byte_buffer *_b);
/* entcode.c */
void ec_byte_reset(ec_byte_buffer *_b){
  _b->ptr=_b->buf;
}
long ec_byte_bytes(ec_byte_buffer *_b){
  return _b->ptr-_b->buf;
}
```
After:
```c
/* entcode.h */
static inline void ec_byte_reset(ec_byte_buffer *_b){
   _b->ptr=_b->buf;
}
static inline long ec_byte_bytes(ec_byte_buffer *_b){
   return _b->ptr-_b->buf;
}
```

### curl bb8ec5eb65 2026-08-25 · `lib/strcase.h` · `Curl_raw_toupper`
Signal: a helper whose whole body is one lookup in a file-private table, defined out of line in another source file and called per byte from comparison loops elsewhere
Source: https://github.com/curl/curl/commit/bb8ec5eb65 (curl)
Before:
```c
/* strcase.c */
static const unsigned char touppermap[256] = { /* ... */ };

char Curl_raw_toupper(char in)
{
  return (char)touppermap[(unsigned char)in];
}

/* strcase.h */
char Curl_raw_toupper(char in);
```
After:
```c
/* strcase.c */
const unsigned char Curl_touppermap[256] = { /* ... */ };

/* strcase.h */
extern const unsigned char Curl_touppermap[256];

static CURL_INLINE char Curl_raw_toupper(char in)
{
  return (char)Curl_touppermap[(unsigned char)in];
}
```

## ppsspp-146 — A tight inner loop for the hot subset of commands

### Generic form
Before:
```text
function run(commands, s):
    for c in commands:
        s.count += 1
        if s.dirty: flush(s)              // the full bookkeeping for each command
        dispatch(c, s)
```
After:
```text
function run(commands, s):
    i = 0; n = len(commands)
    while i < n:
        start = i
        while i < n and (commands[i] & 255) < 2:          // the two that make up most of the stream
            if (commands[i] & 255) == 0: s.a += commands[i] >> 8
            else: s.b = s.b ^ (commands[i] >> 8)
            i += 1
        s.count += i - start
        if i < n:
            s.count += 1
            if s.dirty: flush(s)
            dispatch(commands[i], s); i += 1
// 95% hot commands: 1.15-1.24x; more when the full bookkeeping is heavy
// 50% hot at random: 0.72-0.89x, each switch of loop is mispredicted. Measure the run lengths
```

## ppsspp-149 — Cache recipes, not outputs, and warm the cache in the background

### Generic form
Before:
```text
function on_exit(cache, file):
    file.write(cache.driver_blobs())     // large, and useless after a new driver
function on_start(cache, file):
    cache.load_blobs(file.read())        // the start waits
```
After:
```text
function on_exit(cache, file):
    keys = []
    for k in cache.keys:                 // what is needed to build each entry; a set, so none is there twice
        append(keys, k)
    file.write({version: VERSION, keys: keys})
function on_start(cache, file):
    f = file.read()
    if f == none or f.version != VERSION:        // the meaning of the keys has changed
        return
    start_thread(x => build_all(cache, f.keys))
function build_all(cache, keys):
    for k in keys:
        cache.get_or_build(k)            // the same function as in use: no entry is built twice
VERSION = 3
// computed for 3,000 entries: 72 KB for keys of 24 bytes instead of 60 MB for results of 20 KB
```

## ppsspp-150 — Process only the delta, not the whole accumulated set

### Generic form
Before:
```text
function step(s, found):             // s.all: everything so far; s.index: a set of what was processed
    extend(s.all, found)
    for x in s.all: s.index.add(x)   // everything again at each step
```
After:
```text
function step(s, found):
    for x in found: s.index.add(x)   // only what is new
    extend(s.all, found)
// 2.8x after 10 steps, 62-64x after 300: the old cost is quadratic
// only when old items never need another look because of the new ones
```

## ppsspp-152 — Make rejected pixels invisible instead of discarding them

### Generic form
Before:
```text
function make_shader(state):
    return ["if alpha < limit: discard", "return colour"]        // the depth test must wait for the shader
```
After:
```text
function make_shader(state):
    invisible = state.blend == "alpha, 1 - alpha" and not state.writes_depth and not state.writes_stencil
    if invisible:                        // an alpha of 0 leaves the target as it is
        return ["if alpha < limit: alpha = 0", "return colour"]
    return ["if alpha < limit: discard", "return colour"]
// simulated with 3 of 4 pixels hidden: 1 instead of 4 shaded; the picture is the same
// only if the alpha of the target is blended in the same way or not written
```

## ppsspp-155 — Convert data into the SIMD layout once, outside the hot loop

### Generic form
Before:
```text
function accumulate(points, weights, out):   // colour is packed in 4 bytes
    for w in 0..len(weights):
        s = fill(4, 0)
        for i in 0..16:
            c = scale(to_float(unpack_bytes(points[i].color)), 1 / 255)    // again for each output
            s = mul_add(c, fill(4, weights[w][i]), s)
        out[w] = s
```
After:
```text
function accumulate(points, weights, out):
    colors = []
    for i in 0..16: append(colors, scale(to_float(unpack_bytes(points[i].color)), 1 / 255))
    for w in 0..len(weights):
        s = fill(4, 0)
        for i in 0..16: s = mul_add(colors[i], fill(4, weights[w][i]), s)
        out[w] = s
// 1.9-2.1x for 16 to 256 outputs, 0.54x for a single one
// 1.0x where the compiler moved the conversion out of the loop itself (enough registers, all inlined)
```

## ppsspp-156 — Memoize parameter-only tables

### Generic form
Before:
```text
function weights(u, v): return compute_weights(u, v)      // u and v: small whole numbers
```
After:
```text
cache = new_map()
function weights(u, v):
    key = (u << 8) | v                       // both below 256
    t = cache.get(key)
    if t == null:
        t = compute_weights(u, v)
        cache.set(key, t)
    return t
// 4.2-4.4x for tables of 16 sines from 64 parameter pairs
// 0.3x when the pairs never repeat, and the map then grows without end
```

## ppsspp-157 — Hoist invariant products and use the smallest matrix that does the job

### Generic form
Before:
```text
function transform(points, bones, world):
    for p in points:
        r = zero()
        for w in p.weights:
            add_to(r, scale(apply(multiply(world, bones[w.bone]), p.pos), w.value))
        p.out = r
```
After:
```text
function transform(points, bones, world, m):             // m: a matrix for each bone, scratch
    for b in 0..len(bones):
        m[b] = multiply(world, bones[b]) // does not depend on the point
    for p in points:
        r = zero()
        for w in p.weights:
            add_to(r, scale(apply(m[w.bone], p.pos), w.value))
        p.out = r
// counted, 1,000 points with 4 weights, 20 bones: 20 products of matrices instead of 4,000
// fewer points than bones: compute a product at its first use
```

## ppsspp-159 — Check an atomic flag before taking a lock

### Generic form
Before:
```text
function poll():
    lock(m)
    item = queue.pop() or none               // nearly always none
    unlock(m)
    return item
```
After:
```text
function push(item):
    lock(m); queue.push(item); has_work.store(true, release); unlock(m)

function poll():
    if not has_work.load(acquire): return none
    lock(m)
    item = queue.pop() or none
    has_work.store(queue is not empty, release)              // changed only under the lock
    unlock(m)
    return item
// empty queue: 8x on 1 thread, 230-480x on 4, 290-520x on 12
// a poll can miss an item pushed at that moment: fine when polling again, not before going to sleep
```

## ppsspp-160 — Fast path for the aligned, full-size case

### Generic form
Before:
```text
function read_block(tex, w, x, y, off, turned):
    out = array(16, 0)
    for j in 0..4:
        for i in 0..4:
            u = if turned then x + j else x + i
            v = if turned then y + i else y + j
            out[(4 * j + i + off) & 15] = tex[(v % w) * w + u % w]
    return out
```
After:
```text
function read_block(tex, w, x, y, off, turned):
    out = array(16, 0)
    if off == 0 and not turned and x + 4 <= w and y + 4 <= w:
        for j in 0..4:                       // four whole rows
            copy_row(out, 4 * j, tex[(y + j) * w + x..(y + j) * w + x + 4])
        return out
    for j in 0..4:
        for i in 0..4:
            u = if turned then x + j else x + i
            v = if turned then y + i else y + j
            out[(4 * j + i + off) & 15] = tex[(v % w) * w + u % w]
    return out
// 2.3-2.4x when all blocks are plain; the test is wasted work for the others
```

## ppsspp-162 — Merge consecutive passes that target the same output

### Generic form
Before:
```text
function run_passes(passes):
    for p in passes:
        begin_pass(p.target, LOAD)
        for d in p.draws:
            draw(d)
        end_pass(p.target, STORE)
```
After:
```text
function run_passes(passes):             // the whole frame was recorded first
    out = []
    for p in passes:
        k = len(out) - 1
        while k >= 0 and out[k].target != p.target and not depends(p, out[k]):
            k -= 1                       // p may move in front of out[k]
        if k >= 0 and out[k].target == p.target:
            extend(out[k].draws, p.draws)
            extend(out[k].reads, p.reads)
        else:
            append(out, {target: p.target, draws: copy_of(p.draws), reads: copy_of(p.reads)})
    for p in out:
        begin_pass(p.target, LOAD)
        for d in p.draws:
            draw(d)
        end_pass(p.target, STORE)
function depends(p, q):                  // targets are different here
    return contains(p.reads, q.target) or contains(q.reads, p.target)
// counted, frames of 20 passes on 4 targets: 2.3x fewer loads and stores of a whole image
```

## ppsspp-163 — Tell the hardware what you won't need, and fold transitions into the pass

### Generic form
Before:
```text
function end_pass(p):
    for a in p.attachments:
        store_to_memory(a)               // a tile based GPU writes each one out
    for a in p.attachments:
        barrier(a, READABLE)
```
After:
```text
function plan_pass(p, later):            // later: passes that follow in this frame
    for a in p.attachments:
        a.store = a.kept or read_by_any(later, a)       // kept: needed after the frame, or by the guest
        if a.store:
            a.final_layout = READABLE    // the change is part of the end of the pass
function end_pass(p):
    for a in p.attachments:
        if a.store:
            store_to_memory(a)
// counted, color, depth and stencil, only color is read later: 1 image written instead of 3, no barrier
// an attachment that is not stored has undefined contents: later passes must clear it, not load it
```

## ppsspp-165 — Fixed-size and stack buffers instead of heap containers on hot paths

### Generic form
Before:
```text
function count_distinct(regs):               // register numbers 0..32
    seen = new list of 32 flags              // on the heap, for every call
    for r in regs: seen[r] = true
    return number of set flags in seen
```
After:
```text
function count_distinct(regs):
    flags seen[32] = all false               // fixed size, on the stack
    for r in regs: seen[r] = true
    return number of set flags in seen
// 2.8-3.1x for 6 registers
// only for a small, known maximum; check r < 32 when it comes from outside
```

## ppsspp-168 — Don't verify what you already know

### Generic form
Before:
```text
function get_texture(entry, source):
    h = hash(source)                         // reads all of the source
    if h != entry.hash:
        entry.hash = h
        entry.image = convert(source)
    return entry.image
```
After:
```text
function get_texture(entry, source):
    if entry.kind == "constant" and entry.image != none:
        return entry.image                   // nobody can write this memory
    if entry.kind == "video":
        entry.image = convert(source)        // new on every frame, so the hash decides nothing
        return entry.image
    h = hash(source)
    if h != entry.hash:
        entry.hash = h
        entry.image = convert(source)
    return entry.image
// 4-8x for a 512x272 video frame that only needs a byte swap; a paused video is converted again
```

## ppsspp-169 — Generate repeating integer patterns with vector adds

### Generic form
Before:
```text
function quad_indices(n, base, out):         // 16-bit, two triangles per quad
    for i in 0..n:
        b = base + 4 * i
        out[6 * i .. 6 * i + 6] = [b, b + 1, b + 2, b + 2, b + 1, b + 3]
```
After:
```text
PATTERN = the 24 indices of quads 0 to 3 with base 0       // constant, three vectors of 8 lanes
function quad_indices(n, base, out):
    v0, v1, v2 = the vectors of PATTERN, each + base
    i = 0
    while i + 4 <= n:
        store v0, v1, v2 at out[6 * i], out[6 * i + 8], out[6 * i + 16]
        v0, v1, v2 += 16
        i += 4
    finish quads i..n one at a time as before
// 4,096 quads: 3.2x, 1.3x where the compiler vectorises the plain loop with 512-bit registers
// loses (0.1-0.3x) for 1 to 7 quads when PATTERN is built per call: use a constant, or the plain loop
```

## ppsspp-170 — Overshoot the end instead of writing a scalar tail

### Generic form
Before:
```text
i = 0
while i + LANES <= n: store(dst + i, f(load(src + i))); i += LANES
while i < n: dst[i] = f(src[i]); i += 1      # scalar tail
```
After:
```text
# src readable and dst writable up to LANES - 1 elements past n
i = 0
while i < n:
    store(dst + i, f(load(src + i)))          # last store may overshoot
    i += LANES
end = dst + n                                # advance by the true count
```

## ppsspp-172 — Split big flat loops across a thread pool, with a minimum chunk size

### Generic form
Before:
```text
filter_frame(in, out):
  for y in 0..height:
    process_row(in, out, y)
```
After:
```text
job(j, jobs):
  for y in height*j/jobs .. height*(j+1)/jobs:
    process_row(in, out, y)
filter_frame(in, out):
  run_parallel(job, jobs = min(height, thread_count))
# single still image or unused graph: thread_count = 1
```

## ppsspp-173 — An unrolled vector copy when alignment is guaranteed

### Generic form
Before:
```text
function copy_page(dst, src, n):             // n and both addresses are multiples of 64
    copy_block(dst, src, n)                  // tests size and alignment first
```
After:
```text
function copy_page(dst, src, n):
    for i in 0..n step 64:
        a = load(src, i, 16); b = load(src, i + 16, 16)
        c = load(src, i + 32, 16); d = load(src, i + 48, 16)
        store(dst, i, a); store(dst, i + 16, b)
        store(dst, i + 32, c); store(dst, i + 48, d)
// 1.5x for one block of 64 bytes
// 0.5-1.0x at 4 KB, 0.8-1.0x from 1 MB on: the library uses wider moves and string instructions
```

## ppsspp-175 — One bulk query instead of N per-item lookups

### Generic form
Before:
```text
function list_folder(path):
    out = []
    for name in list_names(path):
        s = file_info(path + "/" + name)     // one more call for each entry
        append(out, {name: name, size: s.size, is_dir: s.is_dir})
    return out
```
After:
```text
function list_folder(path):              // the listing call returns the attributes as well
    out = []
    for e in list_entries(path):
        append(out, {name: e.name, size: e.size, is_dir: e.is_dir})
    return out
// 500 entries: 78x (9 ms -> 0.12 ms) on Windows
// only for attributes that the listing really carries; on Linux that may be the type alone
```

## ppsspp-176 — Attempt the operation instead of checking first

### Generic form
Before:
```text
function load(path):
    if not file_exists(path):
        return none
    n = file_info(path).size             // the path is looked up three times
    f = open_file(path)                  // and the file may be gone by now
    b = read_file(f, n)
    close(f)
    return b
```
After:
```text
function load(path):
    f = open_file(path)
    if f == none:                        // "not found" is an answer, not a crash
        return none
    n = size_of(f)                       // from the open file
    b = read_file(f, n)
    close(f)
    return b
// 2.2x for a file that exists; no gain when it is usually missing
```

## ppsspp-178 — A coarse index into a sorted linked structure

### Generic form
Before:
```text
function find(list, a):              // ranges linked in address order; the first starts at 0
    n = list.first
    while n.next != none and n.next.start <= a: n = n.next
    return n
```
After:
```text
function find(list, a):              // head[s]: the range that contains address s << 16
    n = list.head[a >> 16]
    while n.next != none and n.next.start <= a: n = n.next
    return n
function split(list, n, at):         // n.start < at < end of n
    m = {start: at, next: n.next}
    n.next = m
    for s in ((at + 0xFFFF) >> 16)..len(list.head):
        if list.head[s] != n: return           // slices from at to the end of the old range
        list.head[s] = m
    return
// 64-68x with 100 ranges, over 10,000x with 20,000
// merging must redirect the slices that pointed to the removed range
```

## ppsspp-179 — Compile asynchronously and key caches by futures

### Generic form
Before:
```text
function get_pipeline(c, key):
    p = c.table[key]
    if p == none:
        p = compile(key)                 // the thread that only records commands waits
        c.table[key] = p
    return p
```
After:
```text
function get_pipeline(c, key):           // one thread asks; the result is a promise
    p = c.table[key]
    if p == none:
        p = {done: false, value: none, mutex: new_mutex(), ready: new_condition()}
        c.table[key] = p                 // the promise itself can be part of other keys
        start_task(compile_task, p, key)
    return p
function compile_task(p, key):
    v = compile(key)
    lock(p.mutex)
    p.value = v
    p.done = true
    unlock(p.mutex)
    broadcast(p.ready)
function value_of(p):                    // called where it is really used, on another thread
    lock(p.mutex)
    while not p.done:
        wait(p.ready, p.mutex)
    v = p.value
    unlock(p.mutex)
    return v
// simulated, 2,000 random schedules: each pipeline is compiled once, and the recording thread
// never waits
```

## ppsspp-180 — A lock-free single-slot handoff in front of the queue

### Generic form
Before:
```text
function submit(w, t):
    lock(w.mutex)
    append(w.queue, t)
    unlock(w.mutex)
    signal(w.wake)
```
After:
```text
function submit(w, t):
    if not cas(w.slot, none, t):         // free nearly always
        lock(w.mutex)
        append(w.queue, t)
        fetch_add(w.queued, 1)
        unlock(w.mutex)
    if load(w.sleeping):
        lock(w.mutex)                    // so that the signal cannot come before the wait
        unlock(w.mutex)
        signal(w.wake)
function next_task(w):
    repeat:
        t = swap(w.slot, none)
        if t != none:
            return t
        lock(w.mutex)
        if load(w.queued) > 0:
            fetch_sub(w.queued, 1)
            t = pop_front(w.queue)
            unlock(w.mutex)
            return t
        store(w.sleeping, true)
        if load(w.slot) == none:         // looked at again after "sleeping" is visible
            wait(w.wake, w.mutex)
        store(w.sleeping, false)
        unlock(w.mutex)
// simulated, 5,000 random schedules of 2 callers: every task runs once, no wake-up lost; a task
// for a busy worker with a free slot takes no lock
// tasks can overtake each other: only for tasks without an order
```

## ppsspp-181 — Separate pools for blocking I/O and CPU work

### Generic form
Before:
```text
function submit(p, t):
    push(p.queue, t)                     // 8 reads from a slow disk, and no thread is left to compute
```
After:
```text
function submit(p, t):
    if t.can_block:
        push(p.io.queue, t)              // many threads that mostly sleep, e.g. 32
    else:
        push(p.compute.queue, t)         // as many as there are cores
// simulated, 8 reads of 100 ms and then 80 short tasks on 8 cores: the short ones are done after
// 10 instead of 110 ms
```

## ppsspp-182 — Hand workers batches, not single items

### Generic form
Before:
```text
function worker(pool):
    loop:
        lock(pool.mutex)
        if len(pool.items) == 0:
            unlock(pool.mutex)
            return
        item = pop(pool.items)
        unlock(pool.mutex)
        process(item)                        // may be shorter than the lock
```
After:
```text
function worker(pool):
    batch = []
    loop:
        lock(pool.mutex)
        n = min(16, len(pool.items))
        for i in 0..n:
            append(batch, pop(pool.items))
        unlock(pool.mutex)
        if n == 0:
            return
        for item in batch:
            process(item)
        clear(batch)
// 8 workers: 6-7.5x for items of 5 ns (37 ns -> 6 ns), 1.02x for items of 1.8 us
// a long item delays the rest of its batch: use small batches when lengths vary
// items in one batch must not depend on items another worker may hold
```

## ppsspp-183 — Derive state once per state change, not once per item

### Generic form
Before:
```text
function shade(v, reg):                      // called per vertex
    fog = (reg[1] & 255) / 255.0
    light = ((reg[1] >> 8) & 255) / 255.0
    bias = (reg[2] & 0xFFFF) / ((reg[2] >> 16) + 1.0)
    out = v[0] * fog + v[1] * light + bias
    if (reg[0] & 1) != 0: out += v[2]
    if ((reg[3] >> 4) & 3) == 3: out *= v[3]
    return out
```
After:
```text
function begin_batch(reg):
    return {fog: (reg[1] & 255) / 255.0, light: ((reg[1] >> 8) & 255) / 255.0,
            bias: (reg[2] & 0xFFFF) / ((reg[2] >> 16) + 1.0),
            add: (reg[0] & 1) != 0, scale: ((reg[3] >> 4) & 3) == 3}
function shade(v, s):
    out = v[0] * s.fog + v[1] * s.light + s.bias
    if s.add: out += v[2]
    if s.scale: out *= v[3]
    return out
// 3-4x for batches of 16 to 1,024 vertices (1.7-1.8x with AVX-512); about a tie (0.86-1.2x) for one vertex
// a register write in the middle of a batch must start a new batch
```

## ppsspp-184 — Reject or short-circuit the common trivial case first

### Generic form
Before:
```text
function draw_sprite(screen, s):
    row = array(1024)                        // set up before anything is known
    load_palette(row, s)
    for y in max(s.y, 0)..min(s.y + s.h, screen.h):
        for x in max(s.x, 0)..min(s.x + s.w, screen.w):
            put_pixel(screen, x, y, row)
```
After:
```text
function draw_sprite(screen, s):
    if s.x >= screen.w or s.y >= screen.h or s.x + s.w <= 0 or s.y + s.h <= 0:
        return                               // nothing of it can be seen
    row = array(1024)
    load_palette(row, s)
    for y in max(s.y, 0)..min(s.y + s.h, screen.h):
        for x in max(s.x, 0)..min(s.x + s.w, screen.w):
            put_pixel(screen, x, y, row)
// 20 ns -> 0.4 ns per rejected sprite, more with a costly set-up
// only 1.1x overall when 1 sprite in 10 is visible and drawing it takes 1 us
```

## ppsspp-185 — Synchronize only when ranges overlap; skip copies when data is identical

### Generic form
Before:
```text
function upload(gpu, dst, src):
    flush(gpu)                               // may be pointless: nothing reads dst
    copy_into(gpu.memory, dst, src)
    mark_changed(gpu, dst, len(src))
```
After:
```text
function upload(gpu, dst, src):
    if equal(gpu.memory, dst, src):
        return                               // same bytes: no copy, no flush, no new texture
    if dst < gpu.busy_last and gpu.busy_first < dst + len(src):
        flush(gpu)                           // drawing in progress reads or writes this range
    copy_into(gpu.memory, dst, src)
    mark_changed(gpu, dst, len(src))
// simulated with small random uploads, half of them unchanged: 163 flushes instead of 2,000
// the compare costs as much as the copy (0.8-1.2x): skip it for data that always changes
```

## ppsspp-186 — Bit-deposit and extract instructions for format conversion, gated by vendor

### Generic form
Before:
```text
// spread the low 10 bits of x, two zero bits between them
r = 0
for b in 0..10:
    r = r | (((x >> b) & 1) << (3 * b))
```
After:
```text
// 32-bit x; bits of x go to the set bits of the mask, low first
if cpu_has_fast_bit_deposit:         // test vendor and family too
    r = bit_deposit(x, 0x09249249)
else:
    r = table[x & 1023]              // or masked shifts
```

## ppsspp-187 — Restructure compute shaders around the input, and drop needless square roots

### Generic form
Before:
```text
function scale_up(src, w, h):            // N x N pixels for each one of the source
    out = filled(w * N * h * N, 0)
    for y in 0..h * N:
        for x in 0..w * N:
            e = analyse(src, floor(x / N), floor(y / N))         // the same for N * N pixels
            out[y * w * N + x] = shade(e, x % N, y % N)
    return out
```
After:
```text
function scale_up(src, w, h):            // a compute shader: one run for each source pixel
    out = filled(w * N * h * N, 0)
    for y in 0..h:
        for x in 0..w:
            e = analyse(src, x, y)
            for j in 0..N:
                for i in 0..N:
                    out[(y * N + j) * w * N + x * N + i] = shade(e, i, j)
    return out
// counted, N = 4: 16x fewer runs of analyse
// writes to a storage image can be slower than drawing: pays when analyse is the larger part
```

## ppsspp-189 — Sequence counters instead of a side tracking table

### Generic form
Before:
```text
function touch(obj):
    list = by_key.get(obj.key)               // to be kept in step on each create and delete as well
    list.splice(index_in(list, obj), 1)
    list.append(obj)
function newest(key): return by_key.get(key).last()
```
After:
```text
// clock = 0, a 64-bit counter
function touch(obj):
    clock += 1
    obj.used = clock
function newest(key):
    best = null
    for o in objects_with(key):              // a few candidates
        if best == null or o.used > best.used: best = o
    return best
// 10x for 20,000 uses and 200 questions with 4 objects per key
// each question looks at all candidates: with many of them and frequent questions keep a list
```

## ppsspp-190 — Spread I/O across frames with a time budget and a loader thread

### Generic form
Before:
```text
function use(cache, name):
    if not has(cache, name):
        put(cache, name, load(name))     // the frame waits, for as long as it takes
    return get(cache, name)
```
After:
```text
function use(cache, wanted, name):
    a = get(cache, name)
    if a == none:
        put(cache, name, PLACEHOLDER)    // so that it is asked for only once
        append(wanted, name)
        return PLACEHOLDER
    return a
function load_some(cache, wanted, budget_us):    // once per frame
    start = now_us()
    while len(wanted) > 0:               // at least one, or a slow load would never happen
        name = pop_front(wanted)
        put(cache, name, load(name))
        if now_us() - start >= budget_us:
            return
// simulated, 20 loads of 0.4 ms at once: longest frame 8 ms -> 1.2 ms
// differs: the placeholder is seen for a few frames; one load can still exceed the budget
```

## ppsspp-196 — Append uninitialized slots and fill them in place

### Generic form
Before:
```text
function add_draw(list, count, state):
    c = zeroed_command()             // 128 bytes, most of them unused by this kind
    c.kind = 1; c.count = count; c.state = state
    push_copy(list, c)               // and all 128 are copied
```
After:
```text
function add_draw(list, count, state):
    c = next_slot(list)              // advances the length; contents undefined
    c.kind = 1; c.count = count; c.state = state         // 12 bytes written
// 2.1-2.4x
// write every field that this kind of command reads, and never read the others
```

## ppsspp-197 — Match wakeups to work

### Generic form
Before:
```text
function worker(q):
    while not q.stopped:
        sleep_until_next_tick()              // wakes for nothing, and adds up to a tick of delay
        if len(q.items) > 0:
            handle(pop_front(q.items))       // one item per tick
```
After:
```text
function add_item(q, x):
    lock(q.mutex)
    append(q.items, x)
    signal(q.changed)                        // only when there is something to do
    unlock(q.mutex)
function worker(q):                          // to stop: set stopped under the lock, then signal
    lock(q.mutex)
    loop:
        while len(q.items) > 0:              // until empty: signals may have merged
            x = pop_front(q.items)
            unlock(q.mutex)
            handle(x)
            lock(q.mutex)
        if q.stopped:
            break
        wait(q.changed, q.mutex)
    unlock(q.mutex)
// up to one tick less delay per item, and no wakeups without work
// a tick is still right when items may wait and should be handled together
```

## ppsspp-198 — Don't allocate, load, store or transition attachments a pass doesn't use

### Generic form
Before:
```text
begin_pass(color, depth)       // loads both from memory
draw_scene()
end_pass()                     // stores both to memory
```
After:
```text
begin_pass(color, depth,
           load = { color: CLEAR, depth: CLEAR })
draw_scene()
end_pass(store = { color: KEEP, depth: DISCARD })
```

## ppsspp-199 — Batch API calls into arrays, and narrow what each barrier waits for

### Generic form
Before:
```text
function prepare(images):
    for i in images:
        barrier([{image: i, wait_for: EVERYTHING, before: EVERYTHING}])  // the GPU runs empty each time
```
After:
```text
function prepare(images):
    list = []
    for i in images:
        if i.layout == READABLE:
            continue                     // done before, and not written since
        append(list, {image: i, wait_for: i.last_use, before: FRAGMENT_READ})
        i.layout = READABLE
    if len(list) > 0:
        barrier(list)
// counted, 8 images: 1 call instead of 8, and work of other stages goes on
```

## ppsspp-202 — Canonicalize state from the actual data to reach a cheaper path

### Generic form
Before:
```text
function draw(dst, src):                     // the program has switched blending on
    for i in 0..len(src):
        a = src[i].alpha
        dst[i].color = floor((src[i].color * a + dst[i].color * (255 - a)) / 255)
```
After:
```text
function draw(dst, src):
    lowest = 255
    for s in src:                            // or keep this from when the pixels were decoded
        lowest = min(lowest, s.alpha)
    if lowest == 255:                        // blending with 255 is a plain copy
        for i in 0..len(src):
            dst[i].color = src[i].color
        return
    for i in 0..len(src):
        a = src[i].alpha
        dst[i].color = floor((src[i].color * a + dst[i].color * (255 - a)) / 255)
// 10x (native build 3.2x) for 65,536 opaque pixels, scan included; one wasted scan otherwise
```

## ppsspp-206 — Defer metadata queries until a caller needs the answer

### Generic form
Before:
```text
function read_directory(dir):
    for name in list_names(dir):
        entries[name] = stat(dir + "/" + name)
    return entries
function kind(entry): return entry.kind
```
After:
```text
function read_directory(dir):
    for name in list_names(dir):
        entries[name] = {path: dir + "/" + name, known: false}
    return entries
function kind(entry):                  // under the entry's lock
    if not entry.known:
        entry.details = stat(entry.path)
        entry.known = true
    return entry.details.kind
```

## ppsspp-208 — Touch only the bytes the answer needs

### Generic form
Before:
```text
function picture_size(path):
    img = decode_image(read_whole_file(path))
    return img.width, img.height
```
After:
```text
function picture_size(path):
    f = open_file(path)
    h = read_file(f, HEADER_BYTES)       // e.g. 24 for PNG: signature, then width and height
    close(f)
    if len(h) < HEADER_BYTES or not is_known_header(h):
        img = decode_image(read_whole_file(path))    // unusual file: the long way
        return img.width, img.height
    return width_in(h), height_in(h)
// the read no longer depends on the size of the file
// a wrong or damaged header gives a wrong answer without an error: check its fields
```

## ppsspp-210 — Pad or convert during the final copy, not in stored data

### Generic form
Before:
```text
function load(image, pw, ph):                // stored with padding: pw * ph pixels
    p = array(pw * ph)
    for y in 0..image.h:
        copy(p, y * pw, image.pixels[y * image.w..(y + 1) * image.w])
    return p
function copy_to(target, stored, pw, ph):
    copy(target, 0, stored)
```
After:
```text
function load(image, pw, ph):
    return image                             // stored as it is: w * h pixels
function copy_to(target, stored, pw, ph):
    for y in 0..stored.h:
        copy(target, y * pw, stored.pixels[y * stored.w..(y + 1) * stored.w])
        for x in stored.w..pw:
            target[y * pw + x] = 0
    for i in stored.h * pw..pw * ph:
        target[i] = 0
// 1.5x per copy for 300x200 inside 512x256, and 46% of the memory: less data is read
```

## ppsspp-211 — Cache derived results, with explicit or scoped invalidation

### Generic form
Before:
```text
// columns: a list of { name, type }
fn schema() {
    let s = new Map()
    for c in columns {
        s.set(c.name, c.type)             // rebuilt by every caller
    }
    return s
}
fn add_column(c) {
    push(columns, c)
}
```
After:
```text
let cached = null
fn schema() {
    if cached == null {
        cached = new Map()
        for c in columns {
            cached.set(c.name, c.type)
        }
    }
    return cached                         // shared; callers must not change it
}
fn add_column(c) {
    push(columns, c)
    cached = null
}
```

## ppsspp-212 — Reuse uploaded resources by content hash

### Generic form
Before:
```text
function use_image(cache, pixels):
    return upload(pixels)                // although the program hands over the same few images
```
After:
```text
function use_image(cache, pixels):
    h = hash_of(pixels)                  // reads every pixel
    for e in entries_with(cache, h):
        if e.count == length(pixels):    // compare the pixels too where a mix-up would do harm
            return e.image
    image = upload(pixels)
    add_entry(cache, h, {count: length(pixels), image: image})
    return image
// counted: 10 of 40 uploads left when 90% had been seen before
// timed with an upload that costs as much as one copy: 1.7 to 3x slower with 90% repeats, because the
// hash reads as much; it pays when an upload costs more than about 2 to 3 copies, or for its memory
```

## ppsspp-213 — Flat hash tables and cheap hashes for small keys

### Generic form
Before:
```text
table = map with one heap node per entry
for i in 0..n:
    if key[i] not in table:
        table[key[i]] = size(table)
    result[i] = table[key[i]]
```
After:
```text
size = smallest power of two >= n * 5/4 + 1   // never full
slot_key = array(size); slot_id = array(size, EMPTY)
count = 0
for i in 0..n:
    p = mix(key[i]) & (size - 1)    // mix must stir the low bits
    step = 0
    while slot_id[p] != EMPTY and slot_key[p] != key[i]:
        step = step + 1
        p = (p + step) & (size - 1) // visits every slot
    if slot_id[p] == EMPTY:
        slot_key[p] = key[i]; slot_id[p] = count
        count = count + 1
    result[i] = slot_id[p]
// no deletion; grow the table if n is not known
```

## ppsspp-214 — One-entry “last lookup” cache in front of a locked map

### Generic form
Before:
```text
find(key):
    lock(m);  value = map[key];  unlock(m)
    return value
change(key, value):
    lock(m);  map[key] = value;  unlock(m)
```
After:
```text
per thread: last_key, last_value, last_version = none
find(key):
    if last_version == load(version, acquire) and last_key == key:
        return last_value                      // no lock, no probe
    lock(m);  value = map[key];  v = version;  unlock(m)
    last_key = key;  last_value = value;  last_version = v
    return value
change(key, value):                            // also for removals
    lock(m);  map[key] = value;  store(version, version + 1, release);  unlock(m)
// read the version under the lock: clearing other threads' memos instead can race with a find in progress
// gains only when the same key repeats: slightly slower when every lookup has a new key
```

## ppsspp-215 — Build packed pixels in a register and store one word

### Generic form
Before:
```text
function pack_color(c, out, at):             // four floats, nominally 0..=1
    for k in 0..4:
        x = c[k]
        if x < 0: x = 0                      // two branches per channel
        else if x > 1: x = 1
        out[at + k] = round(x * 255)         // four byte stores
```
After:
```text
function pack_color(c, out, at):
    v = round_lanes(mul(load(c, 0, 4), fill(4, 255)))    // to 32-bit integers
    v = saturate_to_u8(saturate_to_i16(v))               // the narrowing clamps to 0..=255
    store_u32(out, at, v)                                // one store
// 9.3-21x
// values beyond the 32-bit range and NaN convert to the lowest integer, so they become 0
```

## ppsspp-216 — Vectorize the hottest inner kernel with narrow integer or float lanes

### Generic form
Before:
```text
for x in 0..width:                      # one output sample per iteration
    acc = 0
    for t in 0..taps: acc += src[pos[x] + t] * coef[x][t]
    dst[x] = clip(acc >> shift)
```
After:
```text
for x in 0..(width - width mod 4) step 4:   # four outputs per iteration
    for t in 0..taps step 2 (or 4):
        load source pairs for 4 outputs; multiply-add with 4 coefficient pairs
    add lanes; shift; saturate; store 4 results
last width mod 4 outputs: scalar loop
# selected per filter size and instruction set through a function pointer
```

## ppsspp-218 — Write loops the autovectorizer can handle

### Generic form
Before:
```text
function mix(out, a, b):                 // a: 8 bits, b: 16 bits, total: 64 bits
    total = 0
    for i in 0..length(out):
        out[i] = a[i] + b[i]
        total += a[i]
        total += b[i]
    return total
```
After:
```text
function mix(out, a, b):                 // out overlaps neither a nor b
    for i in 0..length(out):
        out[i] = a[i] + b[i]
    return sum_of(a, length(out)) + sum_of(b, length(out))
function sum_of(v, n):                   // a loop for one width: many lanes, no change of width inside
    total = 0
    for from in 0..n step 65536:
        part = 0                         // 32 bits hold 65,536 numbers of 16 bits
        for i in from..min(n, from + 65536):
            part += v[i]
        total += part
    return total
// timed: 1.1 to 2.2x faster from 1,000 items on, 0.58 to 1.2x with 16
```

## ppsspp-219 — Specialize SIMD loops for the common small sizes

### Generic form
Before:
```text
function add_strip(out, base, n):            // n > 0 triangles; 8 triangles = 24 indices = 3 registers
    a = add(fill(8, base), OFFS[0]); b = add(fill(8, base), OFFS[1]); c = add(fill(8, base), OFFS[2])
    at = 0
    while n > 0:
        store(out, at, a); store(out, at + 8, b); store(out, at + 16, c)
        a = add(a, fill(8, 8)); b = add(b, fill(8, 8)); c = add(c, fill(8, 8))
        at += 24
        n -= 8
```
After:
```text
function add_strip(out, base, n):            // out has room for whole groups of 8 triangles
    store(out, 0, add(fill(8, base), OFFS[0]))
    if n <= 2: return                        // two triangles: the most common strip
    store(out, 8, add(fill(8, base), OFFS[1]))
    if n <= 5: return
    add_strip_long(out, base, n)             // the loop above
// 1.3-1.5x for 2 triangles, 1.2-1.4x for 5, 0.90x for 40
// choose the exits from a histogram of real sizes
```

## ppsspp-220 — Fold constant branches and forward stores to loads in the IR

### Generic form
Before:
```text
function clean_up(ops):
    return ops
```
After:
```text
function clean_up(ops, known):           // known: map from register to constant, for this block
    out = []
    last = none                          // the last store: {addr, off, size, value}
    for o in ops:
        if o.op == BRANCH_IF_EQUAL and known[o.a] != none and known[o.b] != none:
            if known[o.a] == known[o.b]:
                append(out, {op: JUMP, target: o.target})
                return out               // the rest is never reached
            continue                     // never taken: drop it
        if o.op == LOAD and last != none and same_place(o, last):
            append(out, {op: MOVE, dst: o.dst, src: last.value})
        else:
            append(out, o)
        if o.op == STORE:
            last = o
        note_constants(known, o)
        if last != none and o.op != STORE and (o.dst == last.addr or o.dst == last.value):
            last = none                  // the register does not hold the same any more
    return out
function same_place(o, s):
    return o.addr == s.addr and o.off == s.off and o.size == s.size and is_plain_memory(o)
// counted, random blocks: 1.1x fewer loads and branches
// a narrow store followed by a load needs the value cut to size as well: here only full words
```

## ppsspp-221 — Peephole-fuse common instruction pairs into one op

### Generic form
Before:
```text
function run(code):
    for x in code:
        if x.op == ADD: acc += x.value       // one dispatch each
        else if x.op == XOR_SHIFTED: acc = acc xor (x.value << 3)
```
After:
```text
function fuse(code):                         // once, after decoding
    out = []
    i = 0
    while i < len(code):
        if i + 1 < len(code) and code[i].op == ADD and code[i + 1].op == XOR_SHIFTED:
            out.append({op: ADD_XOR, value: code[i].value, second: code[i + 1].value})
            i += 2
        else:
            out.append(code[i])
            i += 1
    return out
function run(code):
    for x in code:
        if x.op == ADD_XOR: acc = (acc + x.value) xor (x.second << 3)
        else if x.op == ADD: acc += x.value
        else if x.op == XOR_SHIFTED: acc = acc xor (x.value << 3)
// 1.7x when all instructions form pairs. No jump may lead to the second half of a pair
```

## ppsspp-222 — Keep vector values in vector form across operations

### Generic form
Before:
```text
function lower(ops):                     // ops on 4 lanes each: {op, d, a, b}
    out = []
    for o in ops:
        for i in 0..4:
            append(out, {op: o.op, d: o.d + i, a: o.a + i, b: o.b + i, lanes: 1})
    return out
```
After:
```text
function lower(ops):                     // d, a and b are first lanes of whole vectors
    out = []
    for o in ops:
        if o.d % 4 == 0 and o.a % 4 == 0 and o.b % 4 == 0:
            append(out, {op: o.op, d: o.d, a: o.a, b: o.b, lanes: 4})
        else:                            // registers that overlap: one lane after the other, as before
            for i in 0..4:
                append(out, {op: o.op, d: o.d + i, a: o.a + i, b: o.b + i, lanes: 1})
    return out
// timed for a product and a sum: 1.5 to 2.8x faster than lanes that are split and joined again
```

## ppsspp-224 — Low-level code generation habits for hot generated loops

### Generic form
Before:
```text
function emit_dot(e, d, a, b):           // 4 lanes
    e.dot_product(d, a, b)               // one instruction, but many internal steps
```
After:
```text
function emit_dot(e, d, a, b):           // register 1 is free
    e.mul(d, a, b)                       // x y z w
    e.shuffle(1, d, 1, 0, 3, 2)          // y x w z
    e.add(d, d, 1)                       // x+y . z+w .
    e.shuffle(1, d, 2, 3, 0, 1)
    e.add(d, d, 1)
// timed: 1.4 to 1.7x faster on Zen 4; same order of additions as dpps
```

## ppsspp-225 — Flat layouts for compiler bookkeeping: arenas and flag arrays

### Generic form
Before:
```text
function flagged(ops):               // tests a flag inside every 24-byte record
    out = []
    for i in 0..len(ops):
        if ops[i].flag != 0: out.append(i)
    return out
```
After:
```text
function flagged(flags):             // one byte per record, 0 or 1, in an array of their own
    out = []; i = 0
    while i + 8 <= len(flags):
        if load64(flags, i) != 0:    // eight flags in one load
            for k in i..i + 8:
                if flags[k] != 0: out.append(k)
        i += 8
    for k in i..len(flags):
        if flags[k] != 0: out.append(k)
    return out
// 1.9-5x with few flags set
// with 1 in 8 set: 2-2.7x with SSE2 but 0.69-0.95x with AVX-512
```

## ppsspp-226 — Tighten an interpreter's dispatch loop

### Generic form
Before:
```text
function run_block(cpu, block):
    cpu.left = len(block.code)
    i = 0
    while cpu.left > 0:                      // a counter in memory, loaded and stored each time
        op = block.code[i]
        execute(cpu.regs, op)                // reaches the registers through cpu every time
        i += 1
        cpu.left -= 1
```
After:
```text
function finish_block(block):                // when the block is decoded
    append(block.code, {kind: END})
function run_block(cpu, block):
    code = block.code                        // locals stay in machine registers
    regs = cpu.regs
    i = 0
    loop:
        op = code[i]
        if op.kind == END:                   // one more case of the switch, not an extra test
            return
        execute(regs, op)
        i += 1
// 1.35x for blocks of 40 cheap instructions
// every block must end with END, or the loop runs past it
```

## ppsspp-228 — Extend the current batch on a fast path instead of starting a new one

### Generic form
Before:
```text
function add(state, first, count):
    batches.append({state: state, first: first, count: count})           // each one costs a submission
```
After:
```text
function add(state, first, count):
    if len(batches) > 0:
        b = batches.last()
        if b.state == state and b.first + b.count == first:
            b.count += count
            return
    batches.append({state: state, first: first, count: count})
// 10-12x when 16 requests in a row share the state (submission cost only), 1.0x when each differs
// anything that must happen between two requests has to close the open batch
```

## ppsspp-229 — Replace a remapping table with direct index arithmetic

### Generic form
Before:
```text
for i in 0..count:
  p = COLUMN_ORDER[size][i]        // table per size
  y = p >> x_bits; x = p & x_mask
  visit(x, y, p)
```
After:
```text
for i in 0..count:
  x = i >> y_bits
  y = i & y_mask
  p = (y << x_bits) | x
  visit(x, y, p)
```

## ppsspp-230 — Conservative cheap culling with transformed planes

### Generic form
Before:
```text
function hidden(vertices, world, planes):    // planes: [a, b, c, d], inside when >= 0
    out = array(len(planes), 0)
    for v in vertices:
        w = transform(world, v)              // every vertex into world space first
        for k in 0..len(planes):
            if dot4(planes[k], w) < 0: out[k] += 1
    return max_of(out) == len(vertices)
```
After:
```text
function hidden(vertices, world, planes):
    local = [plane_times_matrix(p, world) for p in planes]    // the planes into object space, once per draw
    out = array(len(planes), 0)
    for v in vertices:
        for k in 0..len(planes):
            if dot4(local[k], v) < 0: out[k] += 1
    return max_of(out) == len(vertices)      // all behind one plane: surely invisible
// 1.8-1.9x for 2 vertices per draw, 1.1-1.24x for 8, 1.3-1.7x for 64, with 6 planes
// if the matrix stays the same, keep the converted planes
```

## ppsspp-231 — Use a hardware feature to drop a software fallback path

### Generic form
Before:
```text
function draw_flat(gpu, indices):        // the colour comes from the last corner, the hardware takes the first
    out = []
    for i in 0..length(indices) step 3:
        append(out, indices[i + 2], indices[i], indices[i + 1])  // turned, not mirrored: the front stays the front
    gpu.draw(out, "first corner")
```
After:
```text
function draw_flat(gpu, indices):
    if gpu.can_use_last_corner:          // an extension, asked for at the start
        gpu.draw(indices, "last corner")
        return
    out = []
    for i in 0..length(indices) step 3:
        append(out, indices[i + 2], indices[i], indices[i + 1])
    gpu.draw(out, "first corner")
// counted: no index rewritten; strips can stay strips, which turned triangles cannot
```

## ppsspp-233 — Keep producer–consumer queues partly full, and parallelize when safe

### Generic form
Before:
```text
function drain(p):                       // moves jobs to the worker; q is a ring of SIZE entries
    for j in p.pending:
        push_blocking(p.q, j)            // waits as soon as the ring is full
    p.pending = []
```
After:
```text
function drain(p, flush):
    limit = SIZE / 2                     // room for the next drain, enough work for the worker
    if flush:
        limit = SIZE
    n = 0
    while n < len(p.pending) and (flush or used(p.q) < limit):
        push_blocking(p.q, p.pending[n]) // waits only in a flush
        n += 1
    p.pending = p.pending[n..len(p.pending)]
// simulated, jobs in bursts, before the last flush: the caller is blocked for 0 instead of 3500
// units of time, same order
```

## ppsspp-235 — Schedule waits and long jobs for overlap and bounded latency

### Generic form
Before:
```text
function end_of_frame(f):
    sleep_until(f.next)                  // the other processor has nothing to do meanwhile
    submit(f.commands)
```
After:
```text
function end_of_frame(f):
    submit(f.commands)                   // it works while this thread sleeps
    sleep_until(f.next)
    f.next += f.period
// simulated, 9 ms of work here, 10 ms there, 16 ms for each frame: a picture is ready 10 instead
// of 17 ms after its commands
// input is read before the sleep in both; read it after the sleep to keep the delay short
```

## ppsspp-236 — Use non-owning string views for parsing and lookups

### Generic form
Before:
```text
function find_value(lines, wanted_key):
    for line in lines:
        t = clone(line)
        p = index_of(t, "=")
        if p >= 0:
            k = clone(trim(clone(t[0..p])))          // four strings per line
            v = clone(trim(clone(t[p + 1..len(t)])))
            if k == wanted_key:
                return v
    return none
```
After:
```text
function find_value(lines, wanted_key):
    for line in lines:                       // views: pointer and length into the text
        p = index_of(line, "=")
        if p >= 0 and trim(line[0..p]) == wanted_key:
            return clone(trim(line[p + 1..len(line)]))       // copy only what is kept
    return none
// 9-10x for a file of 200 lines
// a view is not terminated and must not outlive the text
```

## ppsspp-237 — Block-linked byte queue with per-block scanning

### Generic form
Before:
```text
function push(data): queue.extend(data)
function take(n):                            // n <= len(queue)
    out = queue[0..n]
    queue.remove_front(n)                    // moves all the rest
    return out
```
After:
```text
function push(data):                         // blocks: list of 4,096-byte blocks
    while len(data) > 0:
        if blocks is empty: blocks.append(new_block()); start = 0; end = 0
        else if end == 4096: blocks.append(new_block()); end = 0
        n = min(len(data), 4096 - end)       // end: fill of the last block
        copy(data[0..n], last(blocks)[end..end + n])
        end += n; data = data[n..len(data)]
function take(out):                          // returns the number of bytes delivered
    got = 0
    while got < len(out) and blocks is not empty:
        limit = end if len(blocks) == 1 else 4096
        n = min(limit - start, len(out) - got)
        copy(first(blocks)[start..start + n], out[got..got + n])
        got += n; start += n
        if start == limit: recycle(blocks.pop_front()); start = 0
    return got
// 1.2-1.5x with 1,000 bytes queued, 71-74x with 100,000, 240-260x with 1,000,000
```

## ppsspp-238 — Virtualize long lists and cache their source data

### Generic form
Before:
```text
every frame:
    rows = load_rows()                       // rebuilt every frame
    for i in 0..len(rows): draw_row(i, rows[i])
```
After:
```text
if data_changed: rows = load_rows()          // cached between frames
every frame:
    first = clamp(floor(scroll_y / row_height), 0, len(rows))
    last = clamp(ceil((scroll_y + view_height) / row_height), first, len(rows))
    for i in first..last: draw_row(i, rows[i])
    set_content_height(len(rows) * row_height)               // keeps the scroll bar right
// 215-223x with 30 of 5,000 rows visible
// needs rows of equal height, or a prefix sum of heights with a binary search
```

## ppsspp-239 — Evaluate edge functions for a group of pixels at once

### Generic form
Before:
```text
for y in box rows:
    for x in box columns:
        if e0(x,y) >= 0 and e1(x,y) >= 0 and e2(x,y) >= 0: shade(x, y)
```
After:
```text
left = box left rounded down to a multiple of 4          // rows hold whole groups of 4
for i in 0..3: E[i] = edge i at (left, top) + a[i] * [0,1,2,3]
for y in box rows:
    F = E
    for x from left to box right, step 4:
        outside = sign bits of (F[0] or F[1] or F[2])    // one bit test for 4 pixels
        if not all 4 are outside: shade the group, store only the lanes inside
        for i in 0..3: F[i] += 4 * a[i] in every lane
    for i in 0..3: E[i] += b[i] in every lane
// use the full box of the triangle: if the box is clipped, also mask the lanes outside it
```

## ppsspp-240 — Vectorize across independent items, not within one

### Generic form
Before:
```text
function normalize_all(v):                   // v[i] = {x, y, z}
    for p in v:
        k = 1.0 / sqrt(p.x * p.x + p.y * p.y + p.z * p.z)
        p.x *= k
        p.y *= k
        p.z *= k
```
After:
```text
function normalize_all(x, y, z):             // three arrays, one item per lane
    for i in 0..len(x) step 4:               // the compiler does this alone; tail one at a time
        a, b, c = load 4 lanes from x, y, z at i
        k = 1.0 / sqrt(a * a + b * b + c * c)
        store a * k, b * k, c * k at x[i], y[i], z[i]
// 1,024 vectors: 1.3-1.7x; 4 vectors: 1.1-1.4x
// needs the data to be stored that way already; the cost of converting was not measured
```

### Opus 735c4070 2023-11-17 · `silk/x86/NSQ_del_dec_avx2.c` · `silk_noise_shape_quantizer_del_dec_avx2`
Signal: A per-sample loop that iterates over a small fixed number of independent candidate states, each running identical fixed-point filter arithmetic on its own copy of the state.
Source: https://github.com/xiph/opus/commit/735c4070 (BSD-3-Clause)
Before:
```c
typedef struct { opus_int32 sLPC_Q14[...]; opus_int32 sAR2_Q14[...]; /* ... */ } NSQ_del_dec_struct;
for( k = 0; k < nStatesDelayedDecision; k++ ) {
    psDD = &psDelDec[ k ];
    psLPC_Q14 = &psDD->sLPC_Q14[ NSQ_LPC_BUF_LENGTH - 1 + i ];
    /* short-term prediction, one state */
    out = silk_RSHIFT( order, 1 );
    out = silk_SMLAWB( out, psLPC_Q14[  0 ], a_Q12[ 0 ] );
    out = silk_SMLAWB( out, psLPC_Q14[ -1 ], a_Q12[ 1 ] );
    /* ... up to order taps ... */
    /* noise shaping, RD cost, etc. per state */
}
```
After:
```c
typedef struct { __m128i sLPC_Q14[...]; __m128i sAR2_Q14[...]; /* one lane per state */ } NSQ_del_dec_struct;
static OPUS_INLINE __m128i short_prediction_x4(const __m128i *buf32, const opus_int16 *coef16, opus_int order)
{
    __m256i out = _mm256_set1_epi32(order >> 1);
    out = _mm256_add_epi32(out, _mm256_mul_epi32(_mm256_cvtepi32_epi64(buf32[-0]), _mm256_set1_epi32(coef16[0] << 16)));
    out = _mm256_add_epi32(out, _mm256_mul_epi32(_mm256_cvtepi32_epi64(buf32[-1]), _mm256_set1_epi32(coef16[1] << 16)));
    /* ... up to order taps ... */
    return silk_cvtepi64_epi32_high(out);
}
/* per sample, all states at once: */
LPC_pred_Q14 = short_prediction_x4(&psDelDec->sLPC_Q14[NSQ_LPC_BUF_LENGTH - 1 + i], a_Q12, predictLPCOrder);
```

### Opus 43db5622 2016-09-01 · `silk/arm/biquad_alt_neon_intr.c` · `silk_biquad_alt_stride2_neon`
Signal: a scalar loop that updates S[0..3] for two interleaved channels with paired multiply-shift-accumulate statements and saturates each output separately to 16 bits.
Source: https://github.com/xiph/opus/commit/43db5622 (BSD-3-Clause)
Before:
```c
for( k = 0; k < len; k++ ) {
    out32_Q14[ 0 ] = silk_LSHIFT( silk_SMLAWB( S[ 0 ], B_Q28[ 0 ], in[ 2 * k + 0 ] ), 2 );
    out32_Q14[ 1 ] = silk_LSHIFT( silk_SMLAWB( S[ 2 ], B_Q28[ 0 ], in[ 2 * k + 1 ] ), 2 );
    S[ 0 ] = S[ 1 ] + silk_RSHIFT_ROUND( silk_SMULWB( out32_Q14[ 0 ], A0_L_Q28 ), 14 );
    S[ 2 ] = S[ 3 ] + silk_RSHIFT_ROUND( silk_SMULWB( out32_Q14[ 1 ], A0_L_Q28 ), 14 );
    S[ 0 ] = silk_SMLAWB( S[ 0 ], out32_Q14[ 0 ], A0_U_Q28 );
    S[ 2 ] = silk_SMLAWB( S[ 2 ], out32_Q14[ 1 ], A0_U_Q28 );
    /* ... S[1], S[3] similarly ... */
    out[ 2 * k + 0 ] = (opus_int16)silk_SAT16( silk_RSHIFT( out32_Q14[ 0 ] + (1<<14) - 1, 14 ) );
    out[ 2 * k + 1 ] = (opus_int16)silk_SAT16( silk_RSHIFT( out32_Q14[ 1 ] + (1<<14) - 1, 14 ) );
}
```
After:
```c
/* kernel: S_s32x4 holds {S0,S1 for ch0/ch1, S2,S3} */
*out32_Q14_s32x2 = vadd_s32( vget_low_s32( *S_s32x4 ), t_s32x2 );
*S_s32x4         = vcombine_s32( vget_high_s32( *S_s32x4 ), vdup_n_s32( 0 ) );
*out32_Q14_s32x2 = vshl_n_s32( *out32_Q14_s32x2, 2 );
out32_Q14_s32x4  = vcombine_s32( *out32_Q14_s32x2, *out32_Q14_s32x2 );
t_s32x4          = vqdmulhq_s32( out32_Q14_s32x4, A_L_s32x4 );
*S_s32x4         = vrsraq_n_s32( *S_s32x4, t_s32x4, 14 );
t_s32x4          = vqdmulhq_s32( out32_Q14_s32x4, A_U_s32x4 );
*S_s32x4         = vaddq_s32( *S_s32x4, t_s32x4 );
t_s32x4          = vqdmulhq_s32( in_s32x4, B_Q28_s32x4 );
*S_s32x4         = vaddq_s32( *S_s32x4, t_s32x4 );
/* main loop: two sample pairs per iteration, then */
out_s16x4 = vqshrn_n_s32( vaddq_s32( out32_Q14_s32x4, offset_s32x4 ), 14 );
vst1_s16( &out[ 2 * k ], out_s16x4 );
```

## ppsspp-241 — Pre-compose a chain of transforms into one cached matrix

### Generic form
Before:
```text
function to_screen(points, proj, scale, off):
    out = []
    for p in points:
        c = apply(proj, p)
        v = apply(scale, c)
        out.append(apply(off, v))
    return out
```
After:
```text
function to_screen(points, all):             // all = off * scale * proj, rebuilt when one of them changes
    out = []
    for p in points: out.append(apply(all, p))
    return out
// 2.05-2.4x for 1,024 points, even with the product rebuilt for that batch
// about 1x for 4 points per rebuild and 0.5x for one: cache the product across batches
```

## ppsspp-242 — Make the parallel-for as thin as the work allows

### Generic form
Before:
```text
function parallel_for(pool, count, body):
    for i in 0..count:
        lock(pool.mutex)
        append(pool.tasks, make_closure(body, i))    // an allocation per slice
        unlock(pool.mutex)
    wake_all(pool)
    help_until_done(pool)                    // locks once more for each task
```
After:
```text
function parallel_for(pool, count, body):
    if count <= 1:
        for i in 0..count:
            body(i)                          // nothing to share: no wake-up
        return
    job = {next: new_atomic(0), count: count, body: body}
    run_on_workers(pool, take_slices, job)   // the same function on each; returns when all are done
function take_slices(job):
    loop:
        i = atomic_add(job.next, 1)          // returns the old value
        if i >= job.count:
            return
        job.body(i)
// 8 workers: 2.5-3.3x for slices of 15 ns; slices above some 10 us hide the difference
// job may live on the caller's stack only because the call waits for every worker
```

## ppsspp-243 — Use the narrowest multiply that fits the operand range

### Generic form
Before:
```text
for i in 0..n step 4:                        // 32-bit lanes, but every value fits in signed 16 bits
    x = load(a, i, 4); y = load(b, i, 4)
    even = mul_u32_wide(even_half(x), even_half(y))    // no 32-bit lane multiply: two wide ones
    odd = mul_u32_wide(odd_half(x), odd_half(y))
    store(out, i, merge_low_words(even, odd))
```
After:
```text
for i in 0..n step 4:
    x = load(a, i, 4)
    y = bit_and(load(b, i, 4), fill(4, 0xffff))        // upper 16 bits zero: contributes nothing
    store(out, i, multiply_add_16(x, y))               // x.low * y.low + x.high * 0
// 1.6-1.9x over the emulated multiply; a real 32-bit lane multiply is as fast or slower (0.7-1.1x)
// wrong without notice for a value outside -32768..=32767: assert it in debug builds
```

## ppsspp-247 — Read every source into temporaries before writing any destination

### Generic form
Before:
```text
view.ptr = str.data()               # branch: inline or heap
view.len = str.size()               # same branch again, reloaded
```
After:
```text
p = str.data();  n = str.size()     # both read before any store
view.ptr = p
view.len = n
```

## ppsspp-249 — Batch instruction-cache maintenance

### Generic form
Before:
```text
function patch_all(cpu, patches):
    for p in patches:
        cpu.write(p.at, p.bytes)
        cpu.flush_code(p.at, p.at + length(p.bytes))     // cleaning and barriers each time
```
After:
```text
function patch_all(cpu, patches):        // none of this code may run before the end
    if length(patches) == 0:
        return
    first, last = patches[0].at, 0
    for p in patches:
        cpu.write(p.at, p.bytes)
        first = min(first, p.at)
        last = max(last, p.at + length(p.bytes))
    cpu.flush_code(first, last)
// timed with the system call of Windows on x86-64: 1.5 to 1.7x faster for 2 places, 3.7 to 9.0x for 20 to 200
// on ARM a flush works on each line of the range: clean the pieces one by one there and share only the barriers
```

## ppsspp-250 — Compact finished entries so a scan stays linear

### Generic form
Before:
```text
function f(due, steps):              // due[t]: when the check started at step t finishes
    pending = [];  log = []
    for t in 0..steps:
        for p in pending:                  // finished entries are walked for ever
            if not p.done and p.due <= t: p.done = true;  log.append((t, p.id))
        pending.append(node(id = t, due = due[t], done = false))
    return log
```
After:
```text
function f(due, steps):
    pending = [];  log = []
    for t in 0..steps:
        w = 0
        for i in 0..length(pending):
            p = pending[i]
            if p.due <= t: log.append((t, p.id))
            else: pending[w] = p;  w += 1      // keep the live ones, in order
        pending[w:] = []
        pending.append(node(id = t, due = due[t]))
    return log
// 3x at 50 steps, 60-80x at 2000, when entries live for a few steps only
```

## ppsspp-252 — Keep append-heavy buffers allocation-free and reuse their capacity

### Generic form
Before:
```text
function run(passes, input):
    cur = copy(input)
    for p in passes:
        out = []                             // grows from nothing in every pass
        p(cur, out)
        cur = out
    return cur
```
After:
```text
a = []; b = []                               // kept between calls, with their capacity
function run(passes, input):
    a.clear(); a.extend(input)
    for p in passes:
        b.clear()
        p(a, b)                              // reads a, appends to b
        swap(a, b)
    return a                                 // valid until the next call
// six passes: 5-9x for 64 bytes, 1.6-2.1x for 1,000, 1.1x for 30,000
// one pair of buffers per thread
```

## ppsspp-253 — Record a summary while producing data, and skip passes it rules out

### Generic form
Before:
```text
function optimize(code):
    code = fold_constants(code)          // each pass reads and copies the whole block
    code = simplify_loads(code)
    code = merge_vectors(code)
    return code
```
After:
```text
function emit(b, op):                    // b.kinds starts at 0
    append(b.code, op)
    b.kinds = b.kinds | KIND_OF[op.code]
function optimize(b):
    if (b.kinds & HAS_CONSTANT) != 0:
        fold_constants(b)                // passes emit into b as well: new kinds are added
    if (b.kinds & HAS_LOAD) != 0:
        simplify_loads(b)
    if (b.kinds & HAS_VECTOR) != 0:
        merge_vectors(b)
// counted, blocks of 20 instructions, few with vectors: 2.2x fewer instructions read by passes
// a bit may be set for nothing, but must never be missing
```

## ppsspp-257 — Read trapping system registers once

### Generic form
Before:
```text
function cpu_kind():
    return read_id_register()            // some systems catch this and answer in the kernel: about 1 us
```
After:
```text
kind = none
function cpu_kind():
    if kind == none:
        k = read_id_register()
        if k == 0:
            k = SAFE_DEFAULT             // hidden by the system
        kind = k                         // threads that come here together write the same value
    return kind
// counted, 10,000 calls: 1 read; not for a value that differs between the cores of one machine
```

## ppsspp-258 — Re-validate cached results by hash only when the invalidation is ambiguous

### Generic form
Before:
```text
function invalidate(blocks, code, first, last):      // code[first..last] may have changed
    for b in blocks:
        if b.valid and hash(code[b.start..b.end]) != b.hash:
            b.valid = false
```
After:
```text
function invalidate(blocks, code, first, last, exact):
    for b in blocks:
        if exact:                            // the caller wrote these bytes: only overlap matters
            if b.start < last and first < b.end:
                b.valid = false
        else if b.valid and hash(code[b.start..b.end]) != b.hash:
            b.valid = false                  // vague signal: keep what still matches
// exact 256-byte write among 1,000 blocks: 22x without vectors, 111x with AVX-512, against rehashing all
// vague signal: rehashing ran 3.4-4.5x faster than a trivial rebuild of the blocks
// differs: an exact write of equal bytes drops the block too
```

## ppsspp-259 — Index intervals in a sorted array, with outliers kept apart

### Generic form
Before:
```text
function f(items, s, e):             // how many intervals overlap [s, e)
    hits = 0
    for (a, b) in items:
        if a < e and s < b: hits += 1
    return hits
```
After:
```text
function build(items, LIMIT):
    small = [t for t in items if t[1] - t[0] <= LIMIT];  sort(small)    // by start
    large = [t for t in items if t[1] - t[0] > LIMIT]                   // few, kept apart
    return (small, large)
function f(index, LIMIT, s, e):
    (small, large) = index
    hits = sum(1 for (a, b) in large if a < e and s < b)
    i = lower_bound(small, (s - LIMIT, 0))     // nothing earlier can reach s
    while i < length(small) and small[i][0] < e:
        if s < small[i][1]: hits += 1
        i += 1
    return hits
// LIMIT must bound every small interval; pick it so that large stays a handful
```

## ppsspp-260 — Multiply by lane to keep a matrix in four registers

### Generic form
Before:
```text
splat = []
for i in 0..16: append(splat, fill(4, m[i]))     // 16 registers live in the loop: some are spilled
for i in 0..n step 4:
    p = transpose(points, i)                     // four points as xxxx, yyyy, zzzz, wwww
    q = []
    for c in 0..4: append(q, add(add(mul(p[0], splat[c]), mul(p[1], splat[4 + c])),
                                 add(mul(p[2], splat[8 + c]), mul(p[3], splat[12 + c]))))
    store_transposed(out, i, q)
```
After:
```text
col = []
for k in 0..4: append(col, load(m, 4 * k, 4))    // four registers
for i in 0..n:
    p = points[i]
    r = mul(repeat_lane(p, 0), col[0])           // multiply by one lane, or shuffle and multiply
    for k in 1..4: r = add(r, mul(repeat_lane(p, k), col[k]))
    out[i] = r
// 1.2x with 16 vector registers, 1.75x when the compiler can fuse multiply and add
// the splat form can win with 32 registers, or when only x, y, z planes are needed
```

## ppsspp-261 — Make the conflict test exact before waiting on a worker

### Generic form
Before:
```text
function write_memory(mem, worker, at, bytes):
    if worker.busy:
        wait_idle(worker)                    // for any write at all
    store_bytes(mem, at, bytes)
```
After:
```text
function write_memory(mem, worker, at, bytes):
    if worker.busy and touches(worker.ranges, at, at + len(bytes)):
        wait_idle(worker)
    store_bytes(mem, at, bytes)
function touches(ranges, first, last):       // what the worker reads or writes: {first, last}
    for r in ranges:                         // [first, last), added before the job starts
        if first < r.last and r.first < last:
            return true
    return false                             // different region: go on at once
// simulated with 0 to 2 small ranges: 24 waits instead of 500; a check of 3 ranges costs 0.4 ns
// a range that is missing from the list is a race
```

## ppsspp-266 — Separate producer and consumer fields onto their own cache lines

### Generic form
Before:
```text
struct Ring:
    head: atomic                             // written by the consumer
    tail: atomic                             // written by the producer
    slots: [N]
```
After:
```text
struct Ring:
    align(128) head: atomic
    align(128) tail: atomic
    align(128) slots: [N]
// one producer, one consumer: 1.3-1.6x
// 256 bytes more per ring; no gain when one thread uses it alone
```

## ppsspp-268 — Route to the vectorized general path when the scalar fast path won't apply

### Generic form
Before:
```text
function draw_span(s, n):
    for i in 0..n:
        if not fast_pixel(s, i):         // tests again for each pixel and mostly says no
            slow_pixel(s, i)
```
After:
```text
function draw_span(s, n):
    if s.blend == "copy" and not s.depth_test:   // all that fast_pixel depends on
        copy_pixels(s, 0, n)
        return
    i = 0
    while i + 4 <= n:
        four_pixels(s, i)                // general, but four at a time
        i += 4
    while i < n:
        slow_pixel(s, i)
        i += 1
// counted, 3 of 4 states need the general routine: 3.9x fewer calls of it, and no failed attempt
// for each pixel
```

## ppsspp-270 — Record commands on one thread, encode them on another, and merge passes first

### Generic form
Before:
```text
function draw(gpu, target, item):        // calls the slow interface at once
    if gpu.target != target:
        gpu.end_pass()
        gpu.begin_pass(target)
        gpu.target = target
    gpu.encode(item)
```
After:
```text
function draw(list, target, item):       // the program only writes down what it wants
    if length(list) == 0 or list[length(list) - 1].target != target:
        append(list, {target: target, items: [], reads: item.reads})
    p = list[length(list) - 1]
    append(p.items, item)
    p.reads = union(p.reads, item.reads)
function merge(list):                    // in another thread, before the commands are encoded
    out = []
    for p in list:
        i = length(out) - 1              // look back for a pass to the same target
        while i >= 0 and out[i].target != p.target and independent(out[i], p):
            i -= 1
        if i >= 0 and out[i].target == p.target:
            for x in p.items:
                append(out[i].items, x)
            out[i].reads = union(out[i].reads, p.reads)
        else:
            append(out, p)
    return out
function independent(a, b):
    return not has(a.reads, b.target) and not has(b.reads, a.target)
// counted for 100 items that change between two independent targets: 2 instead of 100 passes
// one more frame of delay is possible if the other thread falls behind
```

## ppsspp-271 — Compile behind a future and persist the keys for a warm start

### Generic form
Before:
```text
function get_pipeline(cache, key):
    p = get(cache, key)
    if p == none:
        p = compile(key)                 // the thread that records commands waits
        set(cache, key, p)
    return p
```
After:
```text
function get_pipeline(cache, pool, key): // returns a promise at once
    p = get(cache, key)
    if p == none:
        p = pool.start(x => compile(key))
        set(cache, key, p)
    return p
function use(gpu, p):                    // in the thread that needs the result
    gpu.bind(p.wait())
function on_exit(cache, file):
    file.write(keys_of(cache))
function on_start(cache, pool, file):    // behind the loading screen
    for key in file.read():
        get_pipeline(cache, pool, key)
// simulated for 40 pipelines of 20 ms and 8 threads: 100 instead of 800 ms; nothing in the middle of the next session
```

## ppsspp-273 — Iterate parsed data in place instead of materializing copies

### Generic form
Before:
```text
function visit_section(section, visit):
    m = {}                                   // copy into a sorted map: two strings per entry
    for [k, v] in section.lines:
        m[k] = v
    for k in sorted_keys(m):
        visit(k, m[k])
```
After:
```text
function visit_section(section, visit):      // keys are unique; the visitor needs no order
    for [k, v] in section.lines:
        visit(k, v)
// 110x for 300 pairs of a 24-character key and a file name
// differs: file order instead of sorted order, and duplicates are all visited
```

## ppsspp-274 — Parallelize bulk copies only above a size threshold, with a thread cap

### Generic form
Before:
```text
copy(dst, src, n)
```
After:
```text
if n < 256 KB:
    copy(dst, src, n)
else:
    T = min(pool.size, 4)
    part = ceil_div(n, T)
    parallel for t in 0..T:                  // on a pool that is already running
        a = min(t * part, n)
        b = min(a + part, n)
        copy(dst + a, src + a, b - a)
// 1 MB: 4.3-4.6x on 4 threads, 6.3x on 12; 64 MB: 1.2x and 1.9x; 16 KB: 0.2-1.0x
// starting new threads for it: 0.2x at 1 MB, 1.25x at 64 MB
// measure the threshold; the 256 KB here lies between the sizes tested
```

## ppsspp-275 — Work in machine words, and defer expensive inversions

### Generic form
Before:
```text
function multiply(a, b):                     // 32 bytes each, lowest first
    out = array(64, 0)
    for i in 0..32:
        carry = 0
        for j in 0..32:                      // 1,024 steps
            t = out[i + j] + a[i] * b[j] + carry
            out[i + j] = t & 255
            carry = t >> 8
        out[i + 32] = carry
    return out
```
After:
```text
function multiply(a, b):                     // 4 words of 64 bits each, lowest first
    out = array(8, ZERO)
    for i in 0..4:
        carry = ZERO
        for j in 0..4:                       // 16 steps
            t = out[i + j] + a[i] * b[j] + carry         // 128 bits; cannot overflow
            out[i + j] = low_64(t)
            carry = high_64(t)
        out[i + 4] = carry
    return out
// 55-62x, conversion from and to bytes included; byte strings from outside may have the highest byte first
// for secret numbers the time must not depend on the values: no early exits
```

## ppsspp-276 — Shape coefficient vectors so results land in storage order

### Generic form
Before:
```text
// upsample stereo by 2: history = L0 R0 L1 R1 ..; two output phases a and b, 8 taps each
for i in 0..n:
    left = []; right = []
    for k in 0..8:
        append(left, history[2 * (i + k)])           // split the channels for each output
        append(right, history[2 * (i + k) + 1])
    out[4 * i] = sum_lanes(mul(left, a)); out[4 * i + 1] = sum_lanes(mul(right, a))
    out[4 * i + 2] = sum_lanes(mul(left, b)); out[4 * i + 3] = sum_lanes(mul(right, b))
```
After:
```text
// once: tap[k] = [a[k], a[k], b[k], b[k]]
for i in 0..n:
    s = fill(4, 0)
    for k in 0..8:
        l = history[2 * (i + k)]; r = history[2 * (i + k) + 1]
        s = mul_add([l, r, l, r], tap[k], s)         // one load that repeats a pair, no shuffle
    store(out, 4 * i, s)                             // already L R L R
// 1.4-1.55x over vector code that splits channels and sums across lanes
// one register per tap: with many taps the split form reads fewer registers per product
```

## ppsspp-277 — Cache expensive layout results, and look them up without allocating

### Generic form
Before:
```text
function draw_text(text, width):
    return emit(text, wrap(text, width))             // measures every word on every frame
```
After:
```text
cache = {}                                   // cleared when the font or the scale changes
function draw_text(text, width):
    k = make_key(text, width)                // hash of the text plus the width, no allocation
    if has(cache, k) and cache[k].text == text:
        return emit(text, cache[k].lines)
    lines = wrap(text, width)
    cache[k] = {text: text, lines: lines}
    return emit(text, lines)
// 4-5x for paragraphs of 60 words with table-driven character widths, more with a real font
// needs a size limit for text that changes all the time
```

## ppsspp-278 — Limit incremental work to what actually changed

### Generic form
Before:
```text
function add_code(m, first, last):
    m.functions = []
    for a in 0..m.size:
        if starts_function(m, a):
            append(m.functions, a)       // the whole memory for each new piece
```
After:
```text
function add_code(m, first, last):       // first..last changed; m.functions is sorted
    lo = max(0, first - REACH)           // starts_function(a) looks at a..a + REACH
    new_ones = []
    for a in lo..last:
        if starts_function(m, a):
            append(new_ones, a)
    i = first_not_below(m.functions, lo)
    k = first_not_below(m.functions, last)
    m.functions = join(m.functions[0..i], new_ones, m.functions[k..len(m.functions)])
// counted, pieces of up to 100 places in 4,000: 75x fewer places looked at, the same list
```

## ppsspp-282 — Threaded dispatch with computed goto

### Generic form
Before:
```text
loop:
    op = code[pc]; pc += 1
    switch op:                 // one shared, hard to predict jump
        ADD: add(); continue
        LOAD: load(); continue
        STOP: return
```
After:
```text
// every handler ends with its own jump through the table
handler ADD:
    add()
    op = code[pc]; pc += 1
    jump handlers[op]
handler LOAD:
    load()
    op = code[pc]; pc += 1
    jump handlers[op]
handler STOP:
    return
```

## ppsspp-283 — Chain directly into the next compiled block inside the interpreter

### Generic form
Before:
```text
function run_block(m, b):
    for op in b.ops:
        op.f(m, op.a)
    m.pc = b.next[m.taken]
    m.left -= b.cost
function run(m):
    while m.left > 0:
        run_block(m, find_or_compile(m, m.pc))
```
After:
```text
function run(m):
    while m.left > 0:
        b = find_or_compile(m, m.pc)
        while b != none:                 // go on without leaving
            for op in b.ops:
                op.f(m, op.a)
            m.pc = b.next[m.taken]
            m.left -= b.cost
            if m.left <= 0:              // events are due
                return
            b = find_compiled(m, m.pc)   // none: the outer loop compiles it
// timed: 1.07 to 1.18x faster with 2 to 8 operations in a block, no gain with 32
// a link kept in the block instead of the lookup was slower with 2 operations (0.7x) and no faster
// with more
```

## ppsspp-284 — Shadow array indexed by address for block lookup

### Generic form
Before:
```text
function find_block(cache, pc):      // hash map from address to compiled block
    if cache.has(pc): return cache.get(pc)
    return none
```
After:
```text
function find_block(slot, pc):       // one entry per 4-byte instruction of a 2^12-byte region
    return slot[(pc & 0xFFF) >> 2]   // none where nothing is compiled
// 1.9-4x
// pc must be aligned and inside the region, or the mask silently aliases another address
// memory grows with the address range: reserve it lazily when the range is large
```

## ppsspp-286 — A final pass that rewrites code into interpreter-friendly variants

### Generic form
Before:
```text
function finish(ops):
    return ops                           // "add d, a, constant" also where d and a are the same
```
After:
```text
function finish(ops):                    // the last pass before the interpreter
    cycles = 0
    out = [none]                         // the first place of every block is for the cycles
    for op in ops:
        if op.name == "count":
            cycles += op.n
        else if op.name == "add constant" and op.to == op.a:
            append(out, {name: "increase", to: op.to, n: op.n})  // two fields to read instead of three
        else if op.name == "move" and op.to == op.a:
            continue                     // does nothing
        else:
            append(out, op)
    out[0] = {name: "count", n: cycles}
    return out
// counted for a loop with 3 counts, 2 increments and a move to itself: 4 instead of 7 operations
// only if nothing in the middle of a block needs the exact number of cycles
```

## ppsspp-287 — Generate the decoder as nested switches from the opcode tables

### Generic form
Before:
```text
function decode(table, word):                // entry: {next, shift, mask, handler}
    e = table[word >>> 26]
    while e.next != none:                    // one load per level, then an indirect call
        e = e.next[(word >>> e.shift) & e.mask]
    return e.handler(word)
```
After:
```text
// generated from the same tables; run the generator again when they change
function decode(word):
    major = word >>> 26
    if major == 0:                           // a switch in the real output, not a chain of tests
        minor = word & 63
        if minor == 32:
            return op_add(word)
        if minor == 38:
            return op_xor(word)
        return op_unknown(word)
    if major == 9:
        return op_addi(word)
    return op_unknown(word)
// 2.3-2.8x for two levels and tiny handlers, which the compiler can now inline
// large handlers hide the difference
```

## ppsspp-288 — Hand-specialized decoders for the most common formats

### Generic form
Before:
```text
function decode(format, src, n, out):
    for i in 0..n:
        for step in format.steps: step(src, i, out)      // an indirect call per attribute and vertex
```
After:
```text
// when the format is first seen: format.run = specialised[format.id], or the general loop if there is none
function decode(format, src, n, out):
    format.run(src, n, out)                  // one indirect call for all vertices
function decode_uv8_color565_pos16(src, n, out):
    for i in 0..n:
        uv8(src, i, out)                     // known here, so all three are inlined
        color565(src, i, out)
        pos16(src, i, out)
// 1.5x for 3 attributes in 12 bytes; write one only for the few formats that dominate
// test each against the general loop: both must give the same bits
```

## ppsspp-291 — Hand tasks to idle workers' private queues, with separate compute and I/O pools

### Generic form
Before:
```text
function submit(p, t):
    lock(p.mutex)                        // one queue: all workers and all callers meet here
    append(p.queue, t)
    unlock(p.mutex)
    signal(p.wake)
```
After:
```text
function submit(p, t):                   // w.load: tasks given to w and not finished
    for k in 0..len(p.workers):
        w = p.workers[(p.start + k) % len(p.workers)]
        if cas(w.load, 0, 1):
            lock(w.mutex)
            append(w.queue, t)           // only the caller and w use this lock
            unlock(w.mutex)
            signal(w.wake)
            return
    lock(p.mutex)
    append(p.queue, t)
    fetch_add(p.queued, 1)
    unlock(p.mutex)
    wake_idle(p)                         // one may have become idle just now
function after_task(p, w):               // returns the next task, or none: then w sleeps
    repeat:
        if load(p.queued) > 0:
            lock(p.mutex)
            t = pop_front(p.queue)       // none if another one was faster
            if t != none:
                fetch_sub(p.queued, 1)
            unlock(p.mutex)
            if t != none:
                return t
        store(w.load, 0)                 // from here on others may give it a task
        if load(p.queued) == 0 or not cas(w.load, 0, 1):
            return none
// simulated, 4,000 random schedules of 2 callers and 2 workers: every task runs exactly once;
// with an idle worker the shared queue is not touched
```

## ppsspp-292 — Pin the hottest guest registers to host registers

### Generic form
Before:
```text
function translate(block):               // guest registers live in memory
    out = []
    for i in block:
        append(out, ["load", 0, i.a])
        append(out, ["load", 1, i.b])
        append(out, [i.op, 0, 0, 1])
        append(out, ["store", i.d, 0])
    return out
```
After:
```text
PINNED = [8, 9, 10, 11]                  // host registers for guest 0..4, loaded once by the dispatcher
function place(out, g, scratch):
    if g < 4:
        return PINNED[g]
    append(out, ["load", scratch, g])
    return scratch
function translate(block):
    out = []
    for i in block:
        a, b = place(out, i.a, 0), place(out, i.b, 1)
        if i.d < 4:
            append(out, [i.op, PINNED[i.d], a, b])
        else:
            append(out, [i.op, 0, a, b])
            append(out, ["store", i.d, 0])
    return out                           // the dispatcher stores 0..4 when it returns to other code
// timed with all 16 registers pinned: 1.3 to 1.6x faster than registers kept inside each block
// choose the most used ones, in host registers that a call does not change
```

## ppsspp-293 — Pack color channels with multiply-add instead of shifts

### Generic form
Before:
```text
for each pixel c (A<<24 | B<<16 | G<<8 | R):
    out = R>>3 | (G>>3)<<5 | (B>>3)<<10 | (A>>7)<<15
```
After:
```text
for each block of 8 pixels:
    t1 = pairwise_multiply_add_16bit(c & 0x00F800F8, (1, 1024)) >> 3    // R and B placed
    t2 = pairwise_multiply_add_16bit((c >> 1) & 0x40007C00, (1, -64)) >>arith 5  // G and A placed
    out = saturating_narrow_32_to_16(t1 | t2)   // negative alpha term keeps the narrow exact
```
