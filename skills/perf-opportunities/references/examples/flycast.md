# Before/after examples for flycast cards (97 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## flycast-NNN /{p=1;print;next} /^## /{p=0} p' flycast.md

## flycast-002 — Chain predicated tests instead of repeated test-and-set

### Generic form
Before:
```text
hit = false
if a == KEY: hit = true                   // a test and a write for each condition
if b == KEY: hit = true
if c == KEY: hit = true
```
After:
```text
hit = (a == KEY) | (b == KEY) | (c == KEY)      // compare, compare, OR; one write, no branch
// predicated instructions do the same: each later compare runs only if the earlier ones failed
// against short circuit with "or": 1.12-1.22x; against the writes above: 0.98-1.17x
// keep "or" when a later test is expensive or not allowed after an earlier one
```

## flycast-003 — Recognize multi-instruction idioms and replace them with one operation

### Generic form
Before:
```text
function translate(block):                   // 32 times {op: "divide_step", q, r, d}
    out = []
    for x in block:
        append(out, x)                       // one quotient bit per instruction
    return out
```
After:
```text
function translate(block):
    out = []
    i = 0
    while i < len(block):
        x = block[i]
        i += 1
        if x.op == "divide_step" and run_length(block, i - 1) >= 32:         // equal, registers too
            x = {op: "divide32", q: x.q, r: x.r, d: x.d}
            i += 31
        append(out, x)
    return out
function divide32(cpu, x):
    if cpu[x.r] != 0 or cpu[x.d] == 0:       // not a plain 32-bit division: run the 32 steps
        return slow_divide(cpu, x)
    q = floor(cpu[x.q] / cpu[x.d])
    cpu[x.r] = cpu[x.q] - q * cpu[x.d]
    cpu[x.q] = q
// 6.3-8.2x for the whole division in an interpreter
```

## flycast-004 — Run cheap peephole passes over the IR before code generation

### Generic form
Before:
```text
function clean(block):
    return block
```
After:
```text
function clean(block):                   // instructions without a side effect whose result nobody reads
    live = filled(16, true)              // at the end of the block every register may be read
    keep = []
    for k in length(block) - 1..=0 step -1:
        i = block[k]
        if i.effect or live[i.d]:
            append(keep, i)
            if i.effect:                 // may leave the block: everything must be right here
                live = filled(16, true)
            else:
                live[i.d] = false
            live[i.a], live[i.b] = true, true
    return reversed(keep)
// timed: 1.5 to 1.8x faster in blocks of about 20 instructions, 1.0 to 1.05x in blocks of 4
// keep a switch that turns the pass off, to find out whether it causes an error
```

## flycast-010 — Decouple producer and renderer with a single-slot queue that drops when busy

### Generic form
Before:
```text
function submit(slot, frame):                // producer
    lock(slot.mutex)
    while slot.frame != none:                // runs at the speed of the renderer
        wait(slot.changed, slot.mutex)
    slot.frame = frame
    broadcast(slot.changed)
    unlock(slot.mutex)
```
After:
```text
function submit(slot, frame, pool):          // returns false if the frame was dropped
    lock(slot.mutex)
    busy = slot.frame != none
    if not busy:
        slot.frame = frame
        broadcast(slot.changed)
    unlock(slot.mutex)
    if busy:
        append(pool, frame)                  // the renderer is behind: recycle this one
    return not busy
// the producer never waits, and at most one frame is late; no gain in work done
// differs: frames are dropped, so nothing that a later frame builds on may live only in a frame
```

## flycast-011 — Evict cache entries by age, a few per frame

### Generic form
Before:
```text
function sweep(cache, now):
    for t in copy(cache.items):              // after a change of scene, hundreds at once
        if t.dirty:
            destroy(cache, t)
```
After:
```text
function sweep(cache, now):                  // t.dirty_since: frame number, 0 if clean
    n = 0
    for t in copy(cache.items):
        if t.dirty_since > 0 and now - t.dirty_since > 120:
            destroy(cache, t)
            n += 1
            if n == 5:
                return                       // the rest goes in the next frames
// the longest sweep frees 5 textures instead of all of them; the total work stays the same
// until then the memory stays in use: raise the 5 if more than that dies per frame in the long run
```

## flycast-013 — Keep expensive debug checks behind a runtime flag marked unlikely

### Generic form
Before:
```text
function draw(x):
    call_driver(x)
    e = read_error()                     // the driver has to finish everything before it answers
    if e != 0:
        report(e, x)
```
After:
```text
function draw(x):
    call_driver(x)
    if check_errors:                     // off by default; mark the branch as unlikely
        check(x)
function check(x):                       // not inlined, so the usual path stays short
    e = read_error()
    if e != 0:
        report(e, x)
// timed with a check of 18 ns: 49-68x, and as fast as a program without the check
```

## flycast-016 — Run work in fixed time slices and do bookkeeping between slices

### Generic form
Before:
```text
function run(cpu, end):
    while cpu.now < end:
        cpu.now += run_block(cpu)            // returns the cycles that the block took
        check_timers(cpu)                    // after every block
        check_interrupts(cpu)
```
After:
```text
function run(cpu, end):
    while cpu.now < end:
        budget = SLICE                       // 448 cycles
        while budget > 0:
            used = run_block(cpu)
            budget -= used
            cpu.now += used
        check_timers(cpu)
        check_interrupts(cpu)
// 0.98-1.26x when the checks are five loads and compares; it pays when they are calls or locks
// differs: events are seen up to one slice late, and the run may pass end by one slice
```

## flycast-017 — Pre-bind operands into closure arrays when you can't generate code

### Generic form
Before:
```text
for word in program:                         // same words decoded on every run
    (op, kind, dst, a, b, imm) = decode(word)     // nested opcode and operand tests
    execute(op, kind, dst, a, b, imm)
```
After:
```text
// once per block
steps = [ { fn: HANDLER[op][kind], dst, a, b, imm } for word in program,
          with (op, kind, dst, a, b, imm) = decode(word) ]
// every run
for s in steps:
    s.fn(state, s)
// drop the steps when the source words are overwritten
// a block that runs only once or twice, or words that decode with a few shifts, gain nothing
```

## flycast-018 — Duplicate dispatch code so each indirect call site has one target

### Generic form
Before:
```text
function execute(op, state, x):
    handlers[op](state, x)                // the only indirect call for all handlers
```
After:
```text
function execute_add(state, x): add(state, x)         // one copy per handler, made by a template
function execute_xor(state, x): xor(state, x)         // each holds a call with one fixed target
stubs = [execute_add, execute_xor]                    // translated code calls its stub directly
// interpreter that still calls through the table: 0.86-0.90x on Zen 4, random or repeating order
// current predictors use the history of branches; for old CPUs, or where the first call becomes direct
```

## flycast-020 — Fully unroll loops whose trip count is a compile-time constant

### Generic form
Before:
```text
function make_runner(n):
    return run_list
function run_list(g, ops):
    for i in 0..length(ops):
        ops[i].f(g, ops[i].x)
```
After:
```text
function run_1(g, ops):
    ops[0].f(g, ops[0].x)
function run_2(g, ops):
    ops[0].f(g, ops[0].x)
    ops[1].f(g, ops[1].x)                // each place has a branch of its own for the predictor
function run_3(g, ops):                  // made by a macro, up to 16 in the real thing
    ops[0].f(g, ops[0].x)
    ops[1].f(g, ops[1].x)
    ops[2].f(g, ops[2].x)
function run_list(g, ops):
    for i in 0..length(ops):
        ops[i].f(g, ops[i].x)
RUNNERS = [run_list, run_1, run_2, run_3]
function make_runner(n):                 // once for each list
    if n < length(RUNNERS):
        return RUNNERS[n]
    return run_list
// timed: 1.4 to 1.6x faster with 10 lists of 1 to 16 calls, 1.06 to 1.13x with 1,000 lists;
// with lists of 1 to 4 calls 0.9 to 1.3x and 0.70 to 0.76x: the choice of the runner is hard to predict
```

## flycast-021 — Cap unit size so fixed reservations and tables stay valid

### Generic form
Before:
```text
function translate(code, at):
    ops = []
    repeat:
        append(ops, code[at])            // can grow without limit: test and move while code is written
        if ends_block(code[at]):
            return ops
        at += 1
```
After:
```text
SOFT, HARD = 500, 512                    // one instruction adds at most 12 operations
function translate(code, at, ops):       // ops: a fixed array of HARD places; returns how many are used
    n = 0
    repeat:
        n = add_ops(ops, n, code[at])    // needs no test for room
        if ends_block(code[at]) or n >= SOFT:
            if n > HARD:
                fail("block too long")
            return n                     // the next block goes on from there
        at += 1
// counted for a run of 3,000 instructions without a jump: 6 blocks, no list ever grows
```

## flycast-022 — Bump-allocate the code cache and flush it all when full

### Generic form
Before:
```text
function store_code(cache, code):
    b = heap_allocate(len(code))             // blocks all over the memory, freed one by one
    copy_into(b, 0, code)
    return b
```
After:
```text
function store_code(cache, code):            // cache.at starts at 0; returns a position
    n = floor((len(code) + 15) / 16) * 16    // cache.size is a multiple of 16
    if n > cache.size:
        return -1                            // would never fit: interpret this block
    if cache.at + n > cache.size:
        clear(cache.block_of)                // forget every block, all jumps between them too
        cache.at = 0                         // not while one of them is still running
    p = cache.at
    copy_into(cache.data, p, code)
    cache.at += n
    return p
// 17x for storing and dropping blocks of 40 to 240 bytes (82 ns -> 5 ns)
// after a flush all code is translated again: size the cache so that this is rare
```

## flycast-023 — Direct-mapped address-to-handler table

### Generic form
Before:
```text
function handler_at(map, address):
    h = map.get(address >> 1)                // hashing for every jump
    if h == null: return compile_stub
    return h
```
After:
```text
function handler_at(table, address):         // one slot per 2-byte instruction, filled with the stub
    return table[(address >> 1) & (len(table) - 1)]
// 10-12x against a hash map with 20,000 entries; two table levels, which save memory: 6.6-7.3x
// the flat table costs a pointer per possible address
```

## flycast-025 — Bring up a new JIT with per-op interpreter fallback, then widen native coverage

### Generic form
Before:
```text
function step(cpu):                      // interpreter: decode and dispatch at every execution
    word = cpu.code[cpu.pc]
    cpu.pc += 1
    handler(word >> 24)(cpu, word)
function run_block(cpu, n):
    for i in 0..n:
        step(cpu)
```
After:
```text
function translate(cpu, start, n, native):
    out = []                             // native: operations that have a translation so far
    for i in start..start + n:
        op = cpu.code[i] >> 24
        if has(native, op):
            append(out, get(native, op)(cpu.code[i]))
        else:                            // works from the first day, one operation after the other is added
            append(out, call_of(handler(op), cpu.code[i]))
    append(out, set_pc(start + n))
    return out                           // machine code, kept for the next visits
function run_block(cpu, block):
    for piece in block:                  // straight-line code, no loop in the real thing
        piece(cpu)
// timed: calls alone run at 0.38 to 0.64x of an interpreter that keeps decoded instructions, so this
// is a way to start; with every operation translated it was 2 to 10x faster, with registers pinned 9 to 84x
```

## flycast-027 — Rasterize in blocks with trivial accept and reject

### Generic form
Before:
```text
for y in box rows:
    for x in box columns:
        if e0(x,y) >= 0 and e1(x,y) >= 0 and e2(x,y) >= 0: shade(x, y)
```
After:
```text
for each 8x8 block (bx, by) that touches the box:
    for i in 0..3: e[i] = edge i at the block corner
    if any e[i] + highest_change[i] < 0: continue        // all outside one edge
    if all e[i] + lowest_change[i] >= 0:
        shade the 64 pixels, no tests
    else:
        for y, x in block: step e by its increments; shade if (e0 or e1 or e2) >= 0
// highest_change[i] = 7 * (max(a[i],0) + max(b[i],0)); lowest uses min
// the target must be padded to whole blocks;  slower than single pixels for tiny triangles
// use the full box of the triangle: if the box is clipped, also mask the lanes outside it
```

## flycast-028 — Shade four pixels per instruction with lane masks

### Generic form
Before:
```text
function shade_row(p, y, depth, color):
    for x in 0..len(depth):
        z = p.zx * x + p.zy * y + p.z0
        if z >= depth[x]:
            depth[x] = z
            color[x] = clamp(p.cx * x + p.cy * y + p.c0, 0.0, 255.0)
```
After:
```text
function shade_row(p, y, depth, color):      // len(depth) is a multiple of 4
    xs = lanes [0.0, 1.0, 2.0, 3.0]
    for x in 0..len(depth) step 4:
        z = p.zx * xs + p.zy * y + p.z0
        old = load 4 lanes from depth at x
        m = z >= old                         // all ones or all zeros per lane
        if any lane of m is set:
            c = clamp(p.cx * xs + p.cy * y + p.c0, 0.0, 255.0)
            store at depth[x]: (z and m) or (old and not m)
            store at color[x]: (c and m) or ((load 4 lanes from color at x) and not m)
        xs += 4.0
// rows of 256 pixels: 3.1-3.7x all visible, 2.6-2.9x half visible at random, 3.0-3.3x all hidden
// writes hidden pixels back unchanged: not allowed if another thread draws them
```

## flycast-031 — Pre-expand data into the layout the inner loop consumes

### Generic form
Before:
```text
sample(u, v):
    x1 = (x + 1) mod W;  y1 = (y + 1) mod H
    q = decode(tex[y][x]), decode(tex[y][x1]), decode(tex[y1][x]), decode(tex[y1][x1])
    return blend(q, fraction(u), fraction(v))
```
After:
```text
// once per texture upload: 16 aligned bytes per texel
for y in 0..H: for x in 0..W:
    quad[y][x] = decode(tex[y][x]),  decode(tex[y][x1]),
                 decode(tex[y1][x]), decode(tex[y1][x1])        // x1, y1 wrap around
sample(u, v):
    return blend(quad[y][x], fraction(u), fraction(v))          // one load
// 8 times the memory of a 16-bit texture: random access into a large one can lose the gain
```

## flycast-032 — Cull primitives that can't contribute before rasterizing them

### Generic form
Before:
```text
function draw(triangles):
    n = 0
    for t in triangles:
        s = setup(t)                         // slopes and bounds, also for those that show nothing
        if s.area > 0: n += fill(s)
    return n
```
After:
```text
function draw(triangles):
    n = 0
    for t in triangles:
        area = (t[2] - t[0]) * (t[5] - t[1]) - (t[4] - t[0]) * (t[3] - t[1])
        if area <= 0: continue               // faces away, or has no surface
        n += fill(setup(t))
    return n
// 2.0x when half of the triangles are culled
// no gain or loss (0.98-1.0x) when none are
```

## flycast-033 — Split the output into bands, one per thread, with all mutable state per thread

### Generic form
Before:
```text
function draw_all(tris, image, threads):     // threads share the triangles
    for k in 0..len(tris):                   // run in parallel, in any order
        t = tris[k]
        for y in t.top..t.bottom:
            lock(image.row_locks[y])         // two threads may hit the same row
            fill_span(image, t, y)
            unlock(image.row_locks[y])
```
After:
```text
function draw_band(tris, image, me, threads):            // on each thread, me in 0..threads
    first = floor(me * image.height / threads)
    last = floor((me + 1) * image.height / threads)
    for t in tris:                           // every thread sees all, in the original order
        for y in max(t.top, first)..min(t.bottom, last):
            fill_span(image, t, y)           // nobody else writes this row
// 4 threads, 40,000 triangles: 3.5-4x over the row locks when they are spread evenly
// 1.3-2.3x when 90% of them lie in one band: see the interleaved form
```

## flycast-034 — Compare and range-check floats as integers

### Generic form
Before:
```text
function f(x, y):                    // 32-bit floats, no NaN and no negative zero
    return x >= 0.0 and y >= 0.0 and x <= 1024.0 and y <= 1024.0
```
After:
```text
function f(x, y):
    a = signed_bits_of_f32(x)        // non-negative floats order like their signed bits
    b = signed_bits_of_f32(y)
    return ((a | b) >= 0) and (max(a, b) <= 0x44800000)        // bits of 1024.0
// 1.2-1.6x with AVX-512 or unpredictable outcomes
// slower (0.8x) in a baseline x86-64 build when outcomes are predictable
// negative zero counts as negative here
```

## flycast-035 — Put the FPU in fast mode and reprogram it only when the mode changes

### Generic form
Before:
```text
function set_mode(m):
    write_control_register(m)            // waits for all operations under way
```
After:
```text
function set_mode(s, m):                 // s.mode: what this thread has set last; starts as none
    if s.mode != m:
        write_control_register(m)
        s.mode = m
// counted, 100,000 calls where 1 in 50 brings another mode: 2,000 writes
// library code that changes the register must restore it, or set s.mode to none afterwards
```

## flycast-036 — Swap through a scalar temporary, not a temporary array

### Generic form
Before:
```text
function exchange(a, b):
    tmp = new array of len(a)
    copy(a, tmp)
    copy(b, a)
    copy(tmp, b)
```
After:
```text
function exchange(a, b):                     // same length, no overlap
    for i in 0..len(a):
        t = a[i]                             // stays in a register
        a[i] = b[i]
        b[i] = t
// 14x for 16 numbers, where the allocation dominates, 1.4-1.9x for 1,000, 10-19x for 1,000,000
// when whole buffers change owner, swap the pointers instead
```

## flycast-038 — Decode images at the size you display them, and free them promptly

### Generic form
Before:
```text
function cover_for(file, w, h):          // small covers in a list of games
    picture = decode(file)               // all pixels, for example 4096 x 3072
    return shrink(picture, w, h)         // the big picture stays until somebody frees it
```
After:
```text
function cover_for(file, w, h):
    f = size_in_header(file)
    part = 8                             // blocks of 8 x 8 can be decoded at 1/8, 1/4 or 1/2 size
    while part > 1 and (f.w / part < w or f.h / part < h):
        part = part / 2
    picture = decode_at(file, part)      // never smaller than what is shown
    cover = shrink(picture, w, h)
    free(picture)
    return cover
// timed: decoding at 1/4 was 32 to 47x faster, at 1/8 46 to 70x; 3 or 0.8 MB instead of 48
// differs on purpose: small points by up to 10 of 250, because fine detail is left out, not averaged
```

## flycast-039 — Cache remote assets on local storage

### Generic form
Before:
```text
function install(name, version):
    data = download(name, version)
    write_program(data)
```
After:
```text
function install(name, version):
    file = CACHE_DIR + name + "@" + version
    if file exists:
        data = read_file(file); touch(file)
    else:
        data = download(name, version)
        write data to a temporary file, then rename it to file
        delete oldest entries beyond MAX_ENTRIES
    write_program(data)
```

## flycast-040 — Pass settings through a direct call, not a file round-trip

### Generic form
Before:
```text
function apply(ui, engine):
    text = ""
    for name, value in ui.settings:
        text = text + name + "=" + value + "\n"
    write_file("settings", text)
    engine.reload()                      // reads and parses it
```
After:
```text
function apply(ui, engine):
    for name, value in ui.settings:
        engine.set(name, value)          // write the file once, when the program ends
// timed for 20 settings on Windows: under 0.1 us instead of 0.5 to 2.6 ms
```

## flycast-041 — Send input across the boundary when it changes, not every frame

### Generic form
Before:
```text
function each_frame(i):
    for k in 0..4:
        send_across(k, i.state[k])       // an expensive border, for a state that is mostly the same
```
After:
```text
function on_input(i, k, v):              // from the event handler, at once
    if i.state[k] != v:
        i.state[k] = v
        send_across(k, v)
function on_connect(i):                  // the other side starts without a state
    for k in 0..4:
        send_across(k, i.state[k])
// counted, 60 frames per second, 5 changes per second: 48x fewer calls, and no wait for the next frame
```

## flycast-043 — Offer cheaper framebuffer formats and hardware-accelerated surfaces

### Generic form
Before:
```text
function create_targets(gpu, w, h):
    return [gpu.target(w, h, "colour 8-8-8-8"), gpu.target(w, h, "depth 32")]
```
After:
```text
function create_targets(gpu, w, h, setting):     // setting: "auto", "fast" or "exact", the choice of the user
    small = setting == "fast" or (setting == "auto" and gpu.slow_memory)
    if small and gpu.supports("colour 5-6-5") and gpu.supports("depth 16"):
        return [gpu.target(w, h, "colour 5-6-5"), gpu.target(w, h, "depth 16")]
    return [gpu.target(w, h, "colour 8-8-8-8"), gpu.target(w, h, "depth 32")]
// computed for 1280 * 720: 3.7 instead of 7.4 MB for each full write of both
// smooth colours show steps and far surfaces flicker; no gain where the drawing is held up by something else
```

## flycast-045 — Parallelize builds to the core count and keep per-target object directories

### Generic form
Before:
```text
function build(files, target, disk, tool):
    old = []
    for f in files:
        name = "obj/" + f                // the same place for every target: they overwrite each other
        if get(disk, name) != target:
            append(old, [f, name])
    tool.compile_all(old, target, 4)     // 4 at a time, on every machine
    for o in old:
        set(disk, o[1], target)
```
After:
```text
function build(files, target, disk, tool):
    old = []
    for f in files:
        name = "obj-" + target + "/" + f
        if get(disk, name) != target:
            append(old, [f, name])
    jobs = min(tool.processors, floor(tool.free_memory / tool.memory_of_a_job))
    tool.compile_all(old, target, max(jobs, 1))
    for o in old:
        set(disk, o[1], target)
// simulated for 120 equal files and 24 processors: 5 instead of 30 rounds; 0 instead of 120 files on the way back to the first target
```

## flycast-048 — Remember which register already holds a value

### Generic form
Before:
```text
function emit_block(ops):
    for o in ops:
        for k in 0..len(o.reads):
            emit("load", k, o.reads[k])
        emit_op(o)                       // result in register 0
        emit("store", 0, o.dst)
```
After:
```text
function emit_block(ops):
    held = filled(4, none)               // which value each scratch register has
    for o in ops:
        for k in 0..len(o.reads):
            if held[k] != o.reads[k]:
                j = index_of(held, o.reads[k])
                if j == none:
                    emit("load", k, o.reads[k])
                else:
                    emit("move", k, j)
                held[k] = o.reads[k]
        emit_op(o)
        held[0] = none                   // the operation overwrote it
        for k in 0..4:
            if held[k] == o.dst:
                held[k] = none           // an old copy
        emit("store", 0, o.dst)
        held[0] = o.dst
// calls that destroy the registers, and jump targets, must set all of held to none
// counted, half of the operations use the last result: 2.0x fewer loads; stores stay as they are
```

## flycast-050 — Map 4-wide math onto SIMD lanes

### Generic form
Before:
```text
function transform(m, points, out):          // column-major 4 x 4 matrix
    for p in 0..len(points):
        for i in 0..4:
            s = 0.0
            for j in 0..4: s += m[j * 4 + i] * points[p][j]
            out[p][i] = s
```
After:
```text
function transform(m, points, out):
    c0, c1, c2, c3 = the four columns of m, 4 lanes each
    for p in 0..len(points):
        v = points[p]
        out[p] = c0 * v[0] + c1 * v[1] + c2 * v[2] + c3 * v[3]     // each v[j] copied to 4 lanes
// 1.5x for one point, 1.2-1.6x for 1,024: the compiler already vectorises part of the plain form
```

## flycast-057 — Check the time budget inside each block, and branch out only when it runs out

### Generic form
Before:
```text
function run(m):
    while true:
        run_block(m)                     // returns after each block
        m.left -= m.last_cost
        if m.left < 0:
            serve_events(m)              // sets m.left again
```
After:
```text
function block_code(m, b):               // at the start of each block; blocks jump to each other
    m.left -= b.cost                     // m.left stays in a register
    if m.left < 0:                       // predicted: not taken
        serve_events(m)
    run_body(m, b)
    jump_to(b.next)
// counted, 1 event in 40 blocks: 0 returns to the outer loop instead of 4,000
// the event is served before the block that crosses the line, not after it: differs by design
```

## flycast-059 — Don't discard derived caches on unrelated invalidation signals

### Generic form
Before:
```text
function on_control_write(cpu, value):
    if (value & CLEAR_CACHE) != 0:
        cpu.code_cache.clear()           // some programs send this all the time
CLEAR_CACHE = 2048
function on_code_write(cpu, page):
    cpu.memory_changed[page] = true
```
After:
```text
function on_control_write(cpu, value):
    return                               // says nothing about the code itself
function on_code_write(cpu, page):       // the pages with translated code are protected or checked
    cpu.memory_changed[page] = true
    cpu.code_cache.drop_page(page)
// counted: with a clear in every frame and no changed code nothing is translated again
// only right if every way to change code is noticed, DMA too
```

## flycast-061 — Use immediate operands and set up a stack frame only when needed

### Generic form
Before:
```text
function emit_add(e, d, a, b):           // b: a register or a constant
    if b.is_constant:
        e.set(SCRATCH, b.value)
        e.add(d, a, SCRATCH)
    else:
        e.add(d, a, b.reg)
SCRATCH = 15
```
After:
```text
function emit_add(e, d, a, b):
    if not b.is_constant:
        e.add(d, a, b.reg)
    else if b.value >= MIN and b.value <= MAX:
        e.add_constant(d, a, b.value)    // the constant is part of the instruction
    else:
        e.set(SCRATCH, b.value)
        e.add(d, a, SCRATCH)
SCRATCH = 15
MIN = -2048                              // what the target can encode
MAX = 2047
// timed on x86-64 with 4 constants in a row: 1.2 to 1.4x faster, and SCRATCH stays free
```

## flycast-063 — Compile small fixed programs into straight-line native code

### Generic form
Before:
```text
function run(dsp, program):                  // 128 words, the same for every sample
    for w in program:
        a = dsp.mem[w & 127]                 // fields extracted again for every sample
        b = dsp.mem[(w >> 7) & 127]
        dsp.mem[(w >> 14) & 127] = (a + b * ((w >> 21) & 255)) & 0xffff
```
After:
```text
function compile(program):                   // when the program changes
    steps = []
    for w in program:
        append(steps, {a: w & 127, b: (w >> 7) & 127, out: (w >> 14) & 127, k: (w >> 21) & 255})
    return steps
function run(dsp, steps):
    for s in steps:
        dsp.mem[s.out] = (dsp.mem[s.a] + dsp.mem[s.b] * s.k) & 0xffff
// 1.1x for decoding once; the memory accesses remain
// native code for the steps also removes the loop and can keep accumulators in registers (not measured)
```

## flycast-066 — Copy fixed-size packets as aligned SIMD blocks, with an early exit for the common case

### Generic form
Before:
```text
function push_packet(q, s):              // s: 8 numbers of 4 bytes, on a multiple of 32
    for k in 0..8:
        q.data[(q.at + k) % length(q.data)] = s[k]
    q.at = (q.at + 8) % length(q.data)
    if s[0] % 8 == 1:
        end_of_list(q)
    else if s[0] % 8 == 2:
        new_state(q, s)
```
After:
```text
function push_packet(q, s):              // length(q.data): a power of two and a multiple of 8
    q.data[q.at..q.at + 8] = s           // one or two vector loads and stores; never wraps inside
    q.at = (q.at + 8) & (length(q.data) - 1)
    kind = s[0] & 7
    if kind == 0:                        // data: nearly all packets
        return
    if kind == 1:
        end_of_list(q)
    else if kind == 2:
        new_state(q, s)
// timed: two vectors 1.4 to 1.6x faster, one vector of 32 bytes 1.65 to 2.2x
// both addresses must be aligned, or a plain unaligned copy has to be used
```

## flycast-071 — Use a minimal shader for depth-only passes

### Generic form
Before:
```text
depthPass(material):
  bind(material.fullVertexShader)
  // computes normals, uv, tangents: unused
```
After:
```text
depthPass(material):
  if material.movesVertices or material.discards:
    bind(material.depthVertexShader)
  else:
    bind(defaultDepthShader)   // shared
```

## flycast-072 — Replace a fitted approximation with a texture lookup

### Generic form
Before:
```text
for each tap:
    w = expensive_kernel(|x|)
```
After:
```text
# start-up
for i in 0..128:
    table[i] = to_snorm16(expensive_kernel(2 * i / 127))
# per tap
w = sample_linear(table, (|x| / 2 * 127 + 0.5) / 128)   # texel centres
```

## flycast-077 — Split data-parallel image work statically across cores

### Generic form
Before:
```text
for i in 0..n: out[i] = f(in[i])
// or: one queued task per item
```
After:
```text
run on every thread t of T:
    for i in n*t/T .. n*(t+1)/T:     // no shared state while running
        out[i] = f(in[i])
join
// best when all items cost about the same
```

## flycast-078 — Tile vertical passes by column blocks

### Generic form
Before:
```text
for x in 0..width:
    for y in 1..height-1:
        out[y][x] = f(in[y-1][x], in[y][x], in[y+1][x])   // new cache line per step
```
After:
```text
for x0 in steps of BLOCK over 0..width:
    for y in 1..height-1:
        for x in x0 .. min(x0 + BLOCK, width):
            out[y][x] = f(in[y-1][x], in[y][x], in[y+1][x])
// neighbouring rows of the block stay cached
```

## flycast-079 — Load assets on a background thread and remember misses

### Generic form
Before:
```text
function get_texture(c, key):
    t = c.table[key]
    if t == none:
        t = load_file(key)               // the picture waits for the disk, also for missing files
        c.table[key] = t
    return t
```
After:
```text
function get_texture(c, key):            // c.table[key]: none, LOADING, MISSING or the texture
    lock(c.mutex)
    t = c.table[key]
    ask = t == none
    if ask:
        c.table[key] = LOADING           // asked for once
        append(c.queue, key)
    unlock(c.mutex)
    if ask:
        signal(c.wake)
    if t == none or t == LOADING or t == MISSING:
        return none                      // draw with the original one for now
    return t
function loader(c):
    repeat:
        lock(c.mutex)
        while len(c.queue) == 0 and not c.stop:
            wait(c.wake, c.mutex)
        if c.stop:
            unlock(c.mutex)
            return
        key = pop_front(c.queue)
        unlock(c.mutex)
        t = load_file(key)               // without the lock; MISSING if there is no such file
        lock(c.mutex)
        c.table[key] = t
        unlock(c.mutex)
// simulated, 1,500 random schedules: each file is asked for once, also a missing one, and no
// picture waits for the disk
```

## flycast-082 — Pass absolute deadlines to timed waits

### Generic form
Before:
```text
function wait_for_frame(e, timeout):
    lock(e.mutex)
    while not e.ready:
        if timed_wait(e.cond, e.mutex, timeout) == TIMEOUT:      // 16 ms after 1970: returns at once
            break
    r = e.ready
    e.ready = false
    unlock(e.mutex)
    return r
```
After:
```text
function wait_for_frame(e, timeout):     // nanoseconds; the clock that belongs to e.cond
    until = clock_time()                 // {seconds, nanos}
    until.nanos += timeout % 1000000000
    until.seconds += floor(timeout / 1000000000)
    if until.nanos >= 1000000000:
        until.nanos -= 1000000000        // a value of a full second or more is an error
        until.seconds += 1
    lock(e.mutex)
    while not e.ready:                   // waking for nothing does not start the time again
        if timed_wait(e.cond, e.mutex, until) == TIMEOUT:
            break
    r = e.ready
    e.ready = false
    unlock(e.mutex)
    return r
// simulated: waits the 16 ms also with two wake-ups for nothing; before, it came back after 0 ms
// and the loop around it was spinning
```

## flycast-083 — Detect changes by content hash, not write counters

### Generic form
Before:
```text
function refresh(cached, bytes, write_count):
    if cached.write_count != write_count:    // written: decode again, even if nothing changed
        cached.picture = decode(bytes)
        cached.write_count = write_count
    return cached.picture
```
After:
```text
function refresh(cached, bytes, write_count):
    if cached.write_count != write_count:
        h = hash(bytes)
        if h != cached.hash:
            cached.picture = decode(bytes)
            cached.hash = h
        cached.write_count = write_count
    return cached.picture
// 1.7-1.85x when the same bytes are written again, with a cheap decoder; a dearer one gains more
// 0.63x when the content really changes each time
```

## flycast-084 — Watch address ranges cheaply and act only when dirty

### Generic form
Before:
```text
function write(m, addr, v): m.bytes[addr] = v
function present(m):
    convert(m.bytes, m.start, m.count, m.screen)           // every frame
```
After:
```text
function write(m, addr, v):
    m.bytes[addr] = v
    if not m.dirty and addr >= m.start and addr < m.start + m.count: m.dirty = true
function present(m):                         // m.dirty starts true
    if m.dirty:
        convert(m.bytes, m.start, m.count, m.screen)
        m.dirty = false
// 16 KB range, no write inside it: 64x with 64 writes per frame, 1.3x with 4,096
// a tie with 64 writes and 0.83-0.86x with 4,096 when every frame has a write inside: the test is on each write
```

## flycast-085 — Fast-path no-op instructions and decode fields only where used

### Generic form
Before:
```text
function step(cpu, w):
    op = w & 7
    d = (w >> 3) & 31
    a = (w >> 8) & 31
    b = (w >> 13) & 31
    imm = w >>> 16                           // every field, for every instruction
    if op == 1:
        cpu.r[d] = cpu.r[a] + cpu.r[b]
    else if op == 2:
        cpu.r[d] = imm
```
After:
```text
function step(cpu, w):
    if w == 0:                               // no operation: frequent in sparse programs
        return
    op = w & 7
    if op == 1:
        cpu.r[(w >> 3) & 31] = cpu.r[(w >> 8) & 31] + cpu.r[(w >> 13) & 31]
    else if op == 2:
        cpu.r[(w >> 3) & 31] = w >>> 16      // only what this case needs
// 2.2-2.8x with 30% zero instructions, when the unused fields are really computed
// an optimising compiler often removes unused decoding by itself: look at the code
```

## flycast-095 — Give volatile entries their own cache area so they don't flush the stable ones

### Generic form
Before:
```text
function room_for(c, size):
    if c.main.used + size > c.main.size:
        discard_all(c.main)              // a few blocks that change all the time fill it up
        c.main.used = 0
    c.main.used += size
    return c.main
```
After:
```text
function room_for(c, size, start):       // c.failures[start]: how often its source had changed
    a = c.main
    if c.failures[start] > 5:
        a = c.small                      // e.g. 1/8 of the size
    if a.used + size > a.size:
        discard_all(a)
        a.used = 0
    a.used += size
    return a
// counted, 2,000 blocks of which 10 change in every frame: 0 stable blocks compiled again
// instead of 282,580
```

## flycast-097 — Offer a cheaper validation level

### Generic form
Before:
```text
function still_valid(m, b):              // before every run of the block
    for i in 0..b.words:
        if m.mem[b.start + i] != b.copy[i]:
            return false
    return true
```
After:
```text
function still_valid(m, b):
    if m.mem[b.start] != b.copy[0]:
        return false
    return b.quick or same_rest(m, b)    // quick: chosen by the user, or for code from a loader
function same_rest(m, b):
    for i in 1..b.words:
        if m.mem[b.start + i] != b.copy[i]:
            return false
    return true
// counted, blocks of 16 words: 1 compare instead of 16; finds 100% of the changes when other code
// is loaded over it, but only 6% when a single word is patched: then the block runs with old code
```

## flycast-099 — Run SSA optimization passes on the IR before code generation

### Generic form
Before:
```text
function emit_all(block):
    out = []
    for i in block:
        append(out, i)
    return out
```
After:
```text
function emit_all(block):                // one walk with the known values; const: d = value
    known, out = filled(16, none), []
    for i in block:
        x, y = known[i.a], known[i.b]
        if i.op == "const":
            r = i.value
        else if x != none and y != none:
            r = evaluate(i.op, x, y)     // the interpreter's own function, so results cannot differ
        else if i.op == "xor" and i.a == i.b:
            r = 0
        else:
            r = none
        known[i.d] = r
        if r != none:
            append(out, {op: "const", d: i.d, a: 0, b: 0, value: r})
        else:
            append(out, i)
    return out                           // constants that nobody reads now go with the dead instructions
// timed: 1.1 to 1.2x faster where 1 in 10 values was known, 0.98 to 1.05x with 400 blocks
```

## flycast-100 — Jump straight past trampoline blocks

### Generic form
Before:
```text
function link_exit(site, target):
    patch_jump(site, block_at(target))   // the block there may only jump on to another one
```
After:
```text
function link_exit(site, target):
    patch_jump(site, block_at(final_target(target)))
function final_target(a):
    for hop in 0..8:                     // a limit: jumps can form a ring
        ins = decode(a)
        if not ins.is_plain_jump:        // no condition, no register written, nothing in the delay slot
            return a
        a = ins.target
    return a
// counted, 1 in 6 targets is only a jump: 1.2x fewer blocks entered
// the skipped jumps must be counted in the time of the block, and watched for writes like its own code
```

## flycast-107 — Flat page table for translation, with partial flushes

### Generic form
Before:
```text
function translate(va):                   // for each access
    p = directory[va >> 22]
    if p == null: return fault(va)
    return p[(va >> 12) & 1023] | (va & 4095)
```
After:
```text
function translate(va):                   // flat: one entry per page of the address space, 0 = unknown
    e = flat[va >> 12]
    if e != 0: return (e & ~4095) | (va & 4095)       // shift, load, test: small enough to inline
    e = walk(va)                          // the two levels above, page address | 1; faults itself
    flat[va >> 12] = e
    return (e & ~4095) | (va & 4095)
function unmap(first, last):              // pages; clear only what changed
    for p in first..=last: flat[p] = 0
// 2.6-2.9x with 64 or 65,536 pages in use, the table already filled
// 4 MB for 2^20 entries of 4 bytes: reserve address space and let the system fill it on demand
```

## flycast-109 — Replace if-chains with a switch on dense keys

### Generic form
Before:
```text
fn property(code) {
  for block in blocks {
    if code >= block.first and code <= block.last {
      return values[block.offset + code - block.first]
    }
  }
  return DEFAULT
}
```
After:
```text
// by_page[p]: the blocks that contain a code with (code >> 12) == p. Usually none or one.
fn property(code) {
  let page = code >> 12
  if page >= by_page.length { return DEFAULT }
  for block in by_page[page] {
    if code >= block.first and code <= block.last {
      return values[block.offset + code - block.first]
    }
  }
  return DEFAULT
}
```

## flycast-112 — Bypass translation for accesses known to be physical

### Generic form
Before:
```text
function read_word(m, address):          // for the code of the machine and for its devices
    page = m.pages[address >> 12]        // look the page up, test for devices and rights
    if page == none:
        return read_device(m, address)
    return page[address & 4095]
function copy_to_device(m, from, n):
    out = []
    for i in 0..n:
        append(out, read_word(m, from + i))
    return out
```
After:
```text
function read_word(m, address):
    page = m.pages[address >> 12]
    if page == none:
        return read_device(m, address)
    return page[address & 4095]
function read_physical(m, address):      // the caller knows that this is main memory
    return m.ram[address & (length(m.ram) - 1)]
function copy_to_device(m, from, n):     // devices use physical addresses, so nothing to translate
    out = []
    for i in 0..n:
        append(out, read_physical(m, from + i))
    return out
// timed: 3x faster in the cache, 1.7 to 2.3x with random reads over 16 MB
// only where the address cannot name a device; a debug build should test that
```

## flycast-115 — Collapse a family of lookup tables into one

### Generic form
Before:
```text
// one table per axis and size: XT[k][x], YT[k][y], 64 KB
function build():
    XT = [[spread(x) << 1 for x in 0..1024] for k in 0..11]
    YT = [[spread(y) for y in 0..1024] for k in 0..11]
    return (XT, YT)
function offset(XT, YT, k, x, y):    // x and y below 2^k
    return XT[k][x] + YT[k][y]
```
After:
```text
function build():                    // spread(v): bit i of v moves to bit 2i
    return [spread(v) for v in 0..1024]        // 4 KB, serves both axes and all sizes
function offset(S, x, y):
    return (S[x] << 1) | S[y]
// mixing 8 sizes: 1.3x with AVX-512, 2x there with cold tables
// slower (0.7-0.8x) in a baseline build with warm tables; no gain with a single size
```

## flycast-119 — Drop empty work items before they reach the GPU

### Generic form
Before:
```text
function begin(list, state):
    append(list, {state: state, vertices: 0})
function submit(gpu, list):
    for d in list:
        gpu.set(d.state)
        gpu.draw(d.vertices)
```
After:
```text
function begin(list, state):             // the entry before may have stayed empty
    if length(list) > 0 and list[length(list) - 1].vertices == 0:
        list[length(list) - 1].state = state
    else:
        append(list, {state: state, vertices: 0})
function submit(gpu, list):
    for d in list:
        if d.vertices > 0:               // the last one can be empty as well
            gpu.set(d.state)
            gpu.draw(d.vertices)
// counted: no state change and no draw for lists without vertices
```

## flycast-120 — Build indices in a separate pass and merge compatible strips

### Generic form
Before:
```text
function draw_strips(gpu, strips):       // strip: state, first vertex, number of vertices
    for s in strips:
        gpu.set_state(s.state)
        gpu.draw_strip(s.first, s.count)
```
After:
```text
function make_draws(strips):             // a pass of its own, when all strips are known
    draws, indices = [], []
    last = none
    for s in strips:
        if s.count < 3:
            continue
        if last != none and last.state == s.state:
            append(indices, indices[length(indices) - 1])
            append(indices, s.first)     // two repeated vertices: only triangles without area between the strips
            if last.count % 2 == 1:
                append(indices, s.first) // every second triangle is turned over: start at an even place
        else:
            last = {state: s.state, first: length(indices), count: 0}
            append(draws, last)
        for i in 0..s.count:
            append(indices, s.first + i)
        last.count = length(indices) - last.first
    return draws, indices                // then one indexed draw for each entry
// counted for 1,000 strips in runs of about 10 with one state: 97 instead of 1,000 draws
// where the hardware can restart a strip at a special index, that needs one entry instead of two or three
```

## flycast-121 — Use the expensive algorithm only when the input needs it

### Generic form
Before:
```text
function draw(pixels, passes):
    for p in passes:
        for l in p.layers:
            for i in 0..length(pixels):
                append(pixels[i].layers, {depth: l.depth, colour: l.colour})
        for x in pixels:
            sort_far_first(x.layers)     // keeps the order of equal depths
            blend(x)                     // adds x.layers to the colour, then empties the list
```
After:
```text
function draw(pixels, passes):
    for p in passes:
        if p.sorted_by_the_program:      // drawn in the order in which it was sent
            for l in p.layers:
                for x in pixels:
                    blend_one(x, l.colour)
        else:
            for l in p.layers:
                for x in pixels:
                    append(x.layers, {depth: l.depth, colour: l.colour})
            for x in pixels:
                sort_far_first(x.layers)
                blend(x)
// timed: 1.2 to 1.85x faster when no pass needs the sorting, 0.95 to 1.3x when all of them do
// the flag must come from the program that draws; a wrong flag shows wrong colours
```

## flycast-123 — Push constants for small per-draw parameters

### Generic form
Before:
```text
function draw_all(gpu, items):
    for it in items:
        at = gpu.ring.allocate(64)       // room in a buffer, at a multiple of 256 bytes
        gpu.ring.write(at, it.values)
        gpu.bind_constants(gpu.ring, at)
        gpu.draw(it.first, it.count)
```
After:
```text
function draw_all(gpu, items):           // values: at most 128 bytes, the size that every device offers
    for it in items:
        gpu.push(it.values)              // copied into the list of commands itself
        gpu.draw(it.first, it.count)
// counted for 1,000 draws: 2,000 instead of 4,000 calls, no buffer to fill, flush or keep until the GPU is done
// larger or shared constants stay in a buffer
```

## flycast-125 — Linear tiling for small textures that change often

### Generic form
Before:
```text
function update(gpu, t, pixels):         // an image in the order that is best for the texture unit
    s = gpu.staging(length(pixels))
    gpu.write(s, pixels)
    gpu.transition(t, "copy target")
    gpu.copy(s, t)
    gpu.transition(t, "shader reads")
```
After:
```text
function update(gpu, t, pixels):         // t.linear: the answer of wants_linear when it was made; the GPU no longer reads t
    if t.linear:
        for y in 0..t.height:            // rows can be longer in memory than in the image
            t.memory[y * t.pitch..y * t.pitch + t.width] = pixels[y * t.width..(y + 1) * t.width]
        return
    s = gpu.staging(length(pixels))
    gpu.write(s, pixels)
    gpu.transition(t, "copy target")
    gpu.copy(s, t)
    gpu.transition(t, "shader reads")
function wants_linear(gpu, w, h, format, changes_often):
    return changes_often and w * h <= 65536 and gpu.can_sample_linear(format)
// counted: 1 copy and no transition instead of 2 copies and 2 transitions for each update
// reading such an image is slower: only for small ones that change nearly every frame
```

## flycast-126 — Record uploads into one command buffer per frame

### Generic form
Before:
```text
function upload_texture(g, t):
    cb = begin_commands()                // allocated, submitted and waited for by itself
    record_copy(cb, t)
    submit(cb)
```
After:
```text
function upload_texture(g, t):           // g.uploads starts as none
    if g.uploads == none:
        g.uploads = begin_commands()
    record_copy(g.uploads, t)
function end_frame(g, draws):
    if g.uploads != none:
        submit_both(g.uploads, draws)    // the uploads first, in the same call
        g.uploads = none
    else:
        submit(draws)
// counted, 12 uploads in a frame: 1 submit instead of 13
// the staging memory must live until the frame is done
```

## flycast-128 — Pack per-element records into fewer bits

### Generic form
Before:
```text
function total(records):                     // {mode, depth_test, z, r, g, b, a, pad}: 32 bytes
    s = 0
    for p in records:
        if p.mode == 1 and p.depth_test < 4:
            s += p.r + p.g + p.b
    return s
```
After:
```text
function pack(p):                            // mode < 4, depth_test < 8, colors < 256
    return p.mode | (p.depth_test << 2) | (p.r << 8) | (p.g << 16) | (p.b << 24)
function total(words):                       // unsigned 32-bit words, only what the consumer reads
    s = 0
    for w in words:
        if (w & 3) == 1 and ((w >> 2) & 7) < 4:
            s += ((w >> 8) & 255) + ((w >> 16) & 255) + ((w >> 24) & 255)
    return s
// 7-27x for 2 million records, which no longer fit in cache as 32-byte structs
// 1.3x (baseline) to 6.6x (native vectors) for 1,000 records
```

## flycast-129 — Cache descriptor bindings by resource identity

### Generic form
Before:
```text
function bind_texture(g, t, s):
    d = allocate_set()
    write_set(d, t.view, sampler_for(s))
    bind_set(d)
```
After:
```text
function bind_texture(g, t, s):          // g.sets: map; the number of a view is never used twice
    k = key_of(t.view.number, s)
    d = g.sets[k]
    if d == none:
        d = allocate_set()
        write_set(d, t.view, sampler_for(s))
        g.sets[k] = d
    bind_set(d)
function on_texture_freed(g, t):         // when the GPU is done with it as well
    for s in 0..SAMPLERS:
        k = key_of(t.view.number, s)
        if g.sets[k] != none:
            free_set(g.sets[k])
            remove(g.sets, k)
// counted, 2,000 draws in a frame with 150 textures: 2,000 sets written in every frame -> 150 in the
// first one, then none
```

## flycast-130 — Read contiguous data in one pass

### Generic form
Before:
```text
function read_picture(out, src, width, rows):
    for field in 0..2:                   // rows of the two fields lie next to each other
        for y in field..rows step 2:
            put(out, y * width, slice(src, y * width, (y + 1) * width))
```
After:
```text
function read_picture(out, src, width, rows):
    put(out, 0, slice(src, 0, rows * width))    // one buffer without gaps
// timed: 1.0 to 1.2x faster with 480 rows of 1,440 bytes, 0.6 to 1.7x with 4,800; more for a device or a
// disk, where each row is a call: counted 1 instead of one for each row
```

## flycast-131 — Measure throughput and shed optional work when behind

### Generic form
Before:
```text
function run_frame(e):
    simulate(e)
    draw(e)
    write_sound(e)                       // waits while the queue is full
```
After:
```text
function run_frame(e):                   // e.speed: 1.0 at first; e.skipped: 0
    start = now()
    simulate(e)
    if e.speed > 0.98 or e.skipped >= 3:           // never without a picture for long
        draw(e)
        e.skipped = 0
    else:
        e.skipped += 1
    if e.speed > 0.98:
        write_sound(e)
    else:
        write_sound_without_waiting(e)   // drops what does not fit
    wait_for_next_frame(e)
    took = now() - start
    e.speed = 0.9 * e.speed + 0.1 * min(PERIOD / took, 1)
// simulated, 5 of 12 s are too heavy: 719 instead of 688 steps in the time for 719, with 490
// instead of 688 pictures
```

## flycast-137 — Pool large per-frame objects and recycle idle ones

### Generic form
Before:
```text
for item in items:
  buffer = allocate(size(item))    // fresh pages, faults
  process(item, buffer)
  free(buffer)
```
After:
```text
acquire(pool, size):
  lock(pool); b = pop(pool.free_list); unlock(pool)
  if b != null and b.size != size:
    free(b); b = null
  if b == null: b = allocate(size); b.size = size
  return b                         // content is undefined
release(pool, b):
  lock(pool); push(pool.free_list, b); unlock(pool)
```

## flycast-139 — Don't zero buffers you'll overwrite, and swap instead of copy

### Generic form
Before:
```text
function take_packet(queue, src):
    p = {data: array(4096, 0)}               // cleared, only to be written over
    copy_bytes(p.data, src, 4096)
    append(queue, p)
function drain(queue):
    items = copy_all(queue)                  // copies every packet
    clear(queue)
    return items
```
After:
```text
function take_packet(queue, src):            // src holds 4,096 bytes
    p = {data: uninitialized(4096)}
    copy_bytes(p.data, src, 4096)            // all of it, or stale memory would leak out
    append(queue, p)
function drain(queue, spare):                // spare: an empty list
    swap(queue, spare)                       // exchanges the pointers of the two lists
    return spare
// without clearing: 2-2.5x for 4 KB in cache, 1.5x for 1 MB
// swap costs the same for any number of packets
```

## flycast-140 — Track dirty pages with memory protection; switch it off when unused

### Generic form
Before:
```text
function save_changes(m, copy):          // called for each snapshot; copy: the memory last time
    out = []
    for p in 0..m.pages:
        if not same_page(m, p, copy):    // reads all of the memory each time
            append(out, {page: p, data: copy_page(m, p)})
            copy[p] = copy_page(m, p)
    return out
```
After:
```text
function start(m):                       // only while snapshots are wanted
    m.dirty = []
    protect_all(m, READ_ONLY)
function on_write_fault(m, p):           // once for each page and snapshot
    append(m.dirty, p)
    unprotect(m, p)
function save_changes(m):
    out = []
    for p in m.dirty:
        protect(m, p, READ_ONLY)         // first the protection, then the copy
        append(out, {page: p, data: copy_page(m, p)})
    m.dirty = []
    return out
// counted, 1 MB of 256 pages, 200 stores to about 20 pages between snapshots: 20 faults instead
// of 256 page compares
// a page that is written in every interval costs a fault each time: save it without asking
```

## flycast-141 — Don't guard memory you already know will be rewritten

### Generic form
Before:
```text
function add_cached(c, e):
    for p in e.first_page..=e.last_page:
        protect(p, READ_ONLY)            // also where the producer writes in every frame
```
After:
```text
function add_cached(c, e):               // c.faults[p]: faults on this page lately, halved now and then
    e.check = NEVER
    for p in e.first_page..=e.last_page:
        if c.faults[p] >= LIMIT:
            e.check = BY_HASH            // compare the content before use instead
    if e.check == NEVER:
        for p in e.first_page..=e.last_page:
            c.users[p] += 1
            if c.users[p] == 1:
                protect(p, READ_ONLY)
function drop_cached(c, e):
    if e.check == NEVER:
        for p in e.first_page..=e.last_page:
            c.users[p] -= 1
            if c.users[p] == 0:
                unprotect(p)             // at once, not with the next cleanup
// simulated, 2 of 8 entries rewritten in each of 200 frames: 8 faults instead of 1600; those
// entries are compared by hash from then on (the fault counts are never lowered here)
```

## flycast-143 — Memoize per-object GPU bindings within a frame

### Generic form
Before:
```text
function draw_pass(gpu, objects):
    for o in objects:
        gpu.bind(gpu.write_bindings(o))
        gpu.draw(o)
```
After:
```text
function draw_pass(gpu, objects, made):  // made: map of this frame, emptied when a new frame starts
    for o in objects:
        b = get(made, o.id)
        if b == none:
            b = gpu.write_bindings(o)
            set(made, o.id, b)
        gpu.bind(b)
        gpu.draw(o)
// counted: with 4 passes over the same objects a quarter of the bindings is written
// an object that changes between two passes needs a new entry
```

## flycast-145 — Primitive restart instead of degenerate triangles

### Generic form
Before:
```text
function join_strips(strips):            // strips: lists of vertex numbers
    out = []
    for s in strips:
        if len(out) > 0:
            append(out, out[len(out) - 1])               // empty triangles between two strips
            append(out, s[0])
            if len(out) % 2 == 1:
                append(out, s[0])        // the strip must begin at an even place: facing side
        extend(out, s)
    return out
```
After:
```text
function join_strips(strips):            // the pipeline is set to treat RESTART as the end of a strip
    out = []
    for s in strips:
        if len(out) > 0:
            append(out, RESTART)         // the largest index value: not a vertex
        extend(out, s)
    return out
// counted, strips of 4 to 12 vertices: 9.2 index values per strip and no empty triangle, instead of
// 10.6
// and 4.4 empty ones; as separate triangles 18.5 values, but then also joined with fans and lists
```

## flycast-146 — Do shared work once in the producer, not in every consumer

### Generic form
Before:
```text
function draw(scene, back_ends):
    for b in back_ends:
        list = copy(scene.items)
        sort(list)                           // the same order found again by each consumer
        b.draw(list)
```
After:
```text
function finish(scene): sort(scene.items)    // once, by the stage that builds the scene
function draw(scene, back_ends):
    for b in back_ends: b.draw(scene.items)  // must not modify the list
// 3.9x for 4 consumers, 1.0x for one
// a consumer that needs another order, or none, now pays for this one
```

## flycast-148 — Move per-vertex transforms from CPU to GPU

### Generic form
Before:
```text
function draw(gpu, mesh, matrix):
    out = []
    for v in mesh.vertices:
        append(out, transform(matrix, v))
    gpu.write_vertices(out)              // all of them, in every frame
    gpu.draw(length(out), as_is)
```
After:
```text
function draw(gpu, mesh, matrix):        // mesh.buffer: the vertices, sent once when the mesh was loaded
    gpu.bind_vertices(mesh.buffer)
    gpu.push(matrix)                     // 64 bytes
    gpu.draw(length(mesh.vertices), vertex)
function vertex(v, matrix):              // in the shader
    return transform(matrix, v)
// computed for 10,000 vertices of 12 bytes: 64 bytes instead of 120 KB for each object and frame
// code on the processor that needs the positions, such as a sort by depth, loses them
```

## flycast-149 — Hoist per-state decoding out of per-item loops

### Generic form
Before:
```text
function shade(items):
    for it in items:
        c = unpack(it.color)                 // divisions for three channels, same color as the item before
        out.append(scale(c, it.light))
```
After:
```text
function shade(items):
    last = null
    for it in items:
        if it.color != last:
            last = it.color
            c = unpack(last)
        out.append(scale(c, it.light))
// 3.9x when the color changes every 100 items in a baseline build, 0.77x when it changes every time
// with wide vectors the plain loop vectorizes and wins: 0.67x and 0.14x. There, loop over runs of equal color
```

## flycast-157 — Use fused multiply-add when the CPU has it

### Generic form
Before:
```text
t   = multiply lanes(a, b)
acc = add lanes(acc, t)
```
After:
```text
acc = fused multiply-add lanes(a, b, acc)
```

## flycast-160 — Reserve patch space at link sites

### Generic form
Before:
```text
function emit_exit(code, target):        // short jump: 1 word; the far one needs 3
    append(code, "jump " + target)
function link(code, at, target, far):
    if far:
        return "translate again"         // no room for the long form
    code[at] = "jump " + target
    return "ok"
```
After:
```text
function emit_exit(code, target):
    append(code, "jump " + target)
    append(code, "nothing")              // behind the jump: never runs, costs only space
    append(code, "nothing")
function link(code, at, target, far):    // no other thread may run this place now; then clear the instruction cache
    if far:
        code[at..at + 3] = ["load high " + target, "load low " + target, "jump to register"]
    else:
        code[at..at + 3] = ["jump " + target, "nothing", "nothing"]
    return "ok"
// counted for 1,000 exits of which 100 become long: none instead of 100 blocks translated again, for 8 KB more code
```

## flycast-165 — Specialize on access width with templates, not a runtime size argument

### Generic form
Before:
```text
read(address, size):
    match size: 1 -> load byte,  2 -> load 16 bits,  4 -> load 32 bits
v = read(a, 4)
```
After:
```text
read<T>(address) -> T:                   // width known at compile time
    return load T at address
v = read<u32>(a)
```

## flycast-168 — Move loops to the far side of a chatty protocol

### Generic form
Before:
```text
function step_over(client, from, to):
    pc = ask(client, "step")
    while pc >= from and pc < to:        // a round trip for each instruction
        pc = ask(client, "step")
    return pc
```
After:
```text
function step_over(client, from, to):
    return ask(client, {op: "step_while_in", from: from, to: to})
function on_step_while_in(cpu, from, to):    // runs next to the thing that it steps
    pc = step(cpu)
    while pc >= from and pc < to and not stop_requested(cpu):    // it may never leave
        pc = step(cpu)
    return pc
// counted: 7 round trips -> 1
// the server has to look for "stop" itself, or a loop without end blocks it
```

## flycast-169 — Preallocate a bounded worst-case buffer instead of growing it

### Generic form
Before:
```text
function on_samples(b, data):
    if b.used + len(data) > b.capacity:
        b.capacity = b.capacity * 2
        b.data = resize(b.data, b.capacity)      // a stall of the reader makes it grow and grow
    copy_into(b.data, b.used, data)
    b.used += len(data)
```
After:
```text
function on_samples(b, data):            // capacity: the longest normal gap and some more, fixed
    n = min(len(data), b.capacity - b.used)
    copy_into(b.data, b.used, data[0..n])
    b.used += n
    b.dropped += len(data) - n           // on purpose: old sound is worth nothing
// simulated, the reader stalls for 300 blocks: at most 10 blocks of lag instead of 301
```

## flycast-170 — Let fixed-function hardware interpolate, via shader variants

### Generic form
Before:
```text
function corner(p):                      // p.w: the distance; the division is done here
    return {pos: [p.x / p.w, p.y / p.w, 1], u: p.u / p.w, v: p.v / p.w, q: 1 / p.w}
function pixel(i):                       // u, v and q arrive interpolated in a straight line on the screen
    return texel(i.u / i.q, i.v / i.q)
```
After:
```text
function corner(p):                      // a second version of the shader, chosen where a measurement says so
    return {pos: [p.x, p.y, p.w], u: p.u, v: p.v}        // the last number is the distance
function pixel(i):                       // the hardware has corrected u and v for the distance
    return texel(i.u, i.v)
// counted: no division in each pixel instead of 2; triangles that reach behind the viewer need no cutting by the processor
// the results differ in the last bits; some GPUs are as fast with the first version
```

## flycast-175 — Do the indirection lookup in the shader, filter by hand

### Generic form
Before:
```text
function set_palette(gpu, image, palette):
    pixels = []
    for i in image.indices:
        append(pixels, palette[i])
    gpu.write(image.texture, pixels)     // the whole image again
function pixel(image, u, v):             // in units of pixels, at least 0.5 from the edge
    return image.texture.filtered(u, v)
```
After:
```text
function set_palette(gpu, image, palette):       // the indices were sent once
    gpu.write(image.palette, palette)    // 256 colours
function pixel(image, u, v):             // filter colours, never indices: the mean of two indices is a third colour
    x, y = floor(u - 0.5), floor(v - 0.5)
    fx, fy = u - 0.5 - x, v - 0.5 - y
    a = image.palette.at(image.texture.at(x, y))
    b = image.palette.at(image.texture.at(x + 1, y))
    c = image.palette.at(image.texture.at(x, y + 1))
    d = image.palette.at(image.texture.at(x + 1, y + 1))
    return mix(mix(a, b, fx), mix(c, d, fx), fy)
// computed for 256 x 256 pixels: a new palette sends 1 KB instead of 262 KB
// 8 reads for each pixel instead of 1: for images whose palette changes often
```

## flycast-176 — Present each frame once, and draw overlays only when they are visible

### Generic form
Before:
```text
function present(gpu, image, overlays):
    gpu.blit(image, gpu.screen)
    for o in overlays:
        gpu.blend_over_screen(o)         // a pass over all pixels, also for an empty one
    gpu.blit(image, gpu.screen)          // left over from an older way to present
    for o in overlays:
        gpu.blend_over_screen(o)
    gpu.swap()
```
After:
```text
function present(gpu, image, overlays):
    gpu.blit(image, gpu.screen)          // exactly once: look at a frame in a graphics debugger
    for o in overlays:
        if o.visible and o.alpha > 0:
            gpu.blend_over_screen(o)
    gpu.swap()
// counted with 3 overlays, none of them visible: 1 instead of 8 passes over the screen
```

## flycast-179 — Hash the payload and skip uploads that would change nothing

### Generic form
Before:
```text
function upload(t, data):
    send_to_gpu(t, data)
```
After:
```text
function upload(t, data):                // t.sum and t.size start as none
    h = hash(data)                       // 64 bits; the data goes through the cache once
    if t.sum == h and t.size == len(data):
        return
    send_to_gpu(t, data)
    t.sum = h
    t.size = len(data)
// counted, a table written 60 times a second that changes 3 times a second: 20x fewer uploads
// data that always changes: only the cost of the hash; a flag set by the writer is cheaper still
```

## flycast-181 — Let the vertex fetch unit normalise integers

### Generic form
Before:
```text
COLOUR = {type: "4 bytes", as: "whole numbers"}
function vertex(v):                      // in the shader
    c = to_float(v.colour)
    return [c[0] / 255.0, c[1] / 255.0, c[2] / 255.0, c[3] / 255.0]
```
After:
```text
COLOUR = {type: "4 bytes", as: "0.0 to 1.0"}     // the unit that fetches vertices divides by 255
function vertex(v):
    return v.colour
// computed: the same values with 8 operations less for each vertex
```

## flycast-183 — Follow vendor best-practice hints for sampler state

### Generic form
Before:
```text
function make_sampler(gpu, wrap_u, wrap_v, levels):
    return gpu.create_sampler({wrap_u: wrap_u, wrap_v: wrap_v, wrap_w: "clamp", highest_level: levels - 1})
```
After:
```text
function make_sampler(gpu, wrap_u, wrap_v, levels):      // for flat textures
    key = wrap_u + "/" + wrap_v
    s = gpu.samplers[key]
    if s == none:                        // the third direction is never used: let it match, or some GPUs are slower
        s = gpu.create_sampler({wrap_u: wrap_u, wrap_v: wrap_v, wrap_w: wrap_v, highest_level: "no limit"})
        gpu.samplers[key] = s            // the view of the texture already limits the levels
    return s
// counted for 1,000 textures: 4 instead of 1,000 samplers with the same result
```

## flycast-185 — Stream in small chunks and decrypt only right before use

### Generic form
Before:
```text
function start_transfer(card, at):
    card.buffer = decrypt(card.rom.read(at, 32768))      // all at once, even if 500 bytes are wanted
    card.at = 0
function next_bytes(card, n):
    card.at += n
    return card.buffer[card.at - n..card.at]
```
After:
```text
function start_transfer(card, at):
    card.from = at
    card.buffer = []
    card.at = 0
function next_bytes(card, n):            // n: at most PART
    out = []
    while length(out) < n:
        if card.at == length(card.buffer):       // just before it is needed
            card.buffer = decrypt(card.rom.read(card.from, PART))
            card.from += length(card.buffer)
            card.at = 0
        k = min(n - length(out), length(card.buffer) - card.at)
        append_all(out, card.buffer[card.at..card.at + k])
        card.at += k
    return out
PART = 1024
// counted for a transfer of 500 bytes: 1,024 instead of 32,768 bytes decrypted
// the cipher must be able to start at any multiple of PART
```

## flycast-186 — Fault in content by segment, tracked with a bitmap

### Generic form
Before:
```text
function open(file): return {image: decrypt(file, 0, file.size)}
function read(f, addr): return f.image[addr]
```
After:
```text
function open(file): return {file, image: zeroed(file.size), loaded: bitset(file.size / 16384)}
function read(f, addr):                      // the size is a multiple of the 16 KB segment
    s = addr / 16384
    if not f.loaded[s]:
        f.image[s * 16384 .. (s + 1) * 16384] = decrypt(f.file, s * 16384, 16384)
        f.loaded[s] = true
    return f.image[addr]
// 1 MB image: 9-13x when 1% of it is touched, 3.4-4x at 10%
// loses when all of it is touched (0.5-0.56x with 2,000 reads); then load eagerly or in the background
```

## flycast-189 — Keep block-entry checks out of the common mode

### Generic form
Before:
```text
function emit_entry(e, block):
    e.check_unit_enabled()               // needed only if the block uses the floating-point unit
    e.check_address(block)
    e.check_code(block)
```
After:
```text
function emit_entry(e, mode, block):
    e.check_code(block)
    if mode.has_mmu:                     // without it addresses are what they seem
        e.check_address(block)           // the usual reason to leave comes first
        if block.uses_floats:
            e.check_unit_enabled()
// counted: 1 instead of 3 checks at each entry without address translation
// without translation the program is trusted to have the unit enabled
```

## flycast-190 — Turn on the expensive mode only when the guest actually needs it

### Generic form
Before:
```text
function translate_address(cpu, a):
    return search_mapping(cpu, a)        // for every access of every program
```
After:
```text
function translate_address(cpu, a):
    if cpu.full:
        return search_mapping(cpu, a)
    return a & cpu.simple_mask           // what nearly all programs use
function on_mapping(cpu, m):
    set_mapping(cpu, m)
    if m.valid and not is_simple(m) and not cpu.full:
        cpu.full = true                  // stays on; the simple ones are in the table as well
        discard_compiled_code(cpu)       // it contains the simple form
// counted: 0 instead of 5,000 searches for a program that needs only the simple form, 2,000 for one
// that adds another mapping after 3,000
// one wrong trigger costs the whole gain, so write down what caused the switch
```

## flycast-191 — Test feature macros by value, not by existence

### Generic form
Before:
```text
COMPILER = "on"
if is_defined("ON_SIMULATOR"):           // the header defines it everywhere, as 0 or as 1
    COMPILER = "off"
```
After:
```text
COMPILER = "on"
if is_defined("ON_SIMULATOR") and value_of("ON_SIMULATOR") != 0:
    COMPILER = "off"
// counted for the cases 0, 1 and not defined: right in 3 instead of 2; on real devices the fast path was off
```

## flycast-193 — Allocation-free ring buffer for diagnostics

### Generic form
Before:
```text
lines = []                                   // at most 100 strings, oldest first
function log(time, msg):
    if len(lines) == 100:
        pop_front(lines)                     // frees a string
    append(lines, format_line(time, msg))    // allocates one or more
function history():
    return lines
```
After:
```text
slots = array(100, "")                       // fixed text slots of 128 bytes
next = 0
count = 0
function log(time, msg):
    slots[next] = cut(format_line(time, msg), 128)       // formatted straight into the slot
    next = (next + 1) % 100
    count = min(count + 1, 100)
function history():
    out = []
    for i in 0..count:
        append(out, slots[(next + 100 - count + i) % 100])
    return out
// 3.7x per message and no malloc, so it also works while a crash in malloc is logged
// differs: longer lines are cut at 128 bytes
```

## flycast-194 — Point existing file code at a memory stream

### Generic form
Before:
```text
function quick_save(machine):
    f = open_file("quick.state")
    write_state(machine, f)
    f.close()
```
After:
```text
function quick_save(machine, slot):      // slot: a buffer that stays allocated
    f = memory_file(slot)                // fmemopen or a stream class: write_state does not notice
    write_state(machine, f)
    f.close()
// timed for 8 MB: 27 to 113x faster than a file that is not even flushed
// gone when the program ends
```

## flycast-197 — Unprotect only the bytes you patch

### Generic form
Before:
```text
function patch(memory, area, at, bytes):
    memory.allow_write(area.start, area.size)
    memory.write(at, bytes)
    memory.forbid_write(area.start, area.size)
```
After:
```text
function patch(memory, area, at, bytes):
    first = at - at % PAGE               // the bytes may reach into the next page
    size = at + length(bytes) - first    // the system rounds up to whole pages
    memory.allow_write(first, size)
    memory.write(at, bytes)
    memory.forbid_write(first, size)
PAGE = 4096
// timed on Windows: 4.5 to 5.4x faster with 1 MB of code, 45 to 64x with 16 MB, 425 to 501x with 128 MB
// other threads must not run the page meanwhile, unless it stays executable
```

## flycast-198 — Bound the producer–consumer queue and drop stale frames

### Generic form
Before:
```text
function send(q, m):
    lock(q.mutex)
    append(q.items, m)                       // a slow display falls behind more and more
    unlock(q.mutex)
```
After:
```text
function send(q, m):
    lock(q.mutex)
    frames = 0
    oldest = -1
    for i in 0..len(q.items):                // short: MAX_FRAMES frames and some commands
        if q.items[i].kind == FRAME:
            frames += 1
            if oldest < 0:
                oldest = i
    if m.kind == FRAME and frames == MAX_FRAMES:
        recycle(q.items[oldest])
        remove_at(q.items, oldest)           // drop the stalest, keep other commands and order
    append(q.items, m)
    unlock(q.mutex)
// no gain in speed: the delay stays at MAX_FRAMES frames instead of growing
// frames that others read back later must not be dropped
```

## flycast-203 — Move heavy implementations out of widely included headers

### Generic form
Before:
```text
// format.h: interface, implementation, ranges, dates, dynamic arguments
include "format.h"                   // in every file that logs a line
```
After:
```text
// base.h:   print declarations, argument packing, compile-time checks
// format.h: includes base.h, adds the implementation
// args.h, ranges.h, chrono.h: rarely needed parts
include "base.h"                     // files that only print
```

## flycast-208 — Tag the page table's pointer bits with a handler id or mirror shift

### Generic form
Before:
```text
function read(pages, a):                     // entry: {base, mask, handler}, 16 bytes
    e = pages[a >> 16]
    if e.base != 0:
        return memory(e.base + (a & e.mask))
    return HANDLERS[e.handler](a)
```
After:
```text
function make_entry(e):                      // bases are aligned to 64 bytes, so 6 bits are free
    if e.base != 0:
        return e.base + popcount(e.mask)     // mask = 2^k - 1: k fits in the free bits
    return e.handler                         // below 64
function read(pages, a):                     // entry: one word
    e = pages[a >> 16]
    low = e & 63
    if e != low:                             // a base is present
        return memory(e - low + (a & ((1 << low) - 1)))
    return HANDLERS[low](a)
// halves the table; 0.86-1.06x for reads through a table of 256 entries that stays in cache
```

## flycast-215 — Specialise the parser per record type and continue through a function pointer

### Generic form
Before:
```text
for v in vertices:
    if format.uv == U8:  ...  elif format.uv == U16: ...       // same answers every time
    if format.color == PACKED16: ...  elif ...
    if format.pos == I16: ...  else ...
```
After:
```text
parse<UV, COLOR, POS>(src, vertices):    // one copy per format
    for v in vertices:
        read UV at a fixed offset with a fixed type
        read COLOR ...
        read POS ...
// once per batch
PARSERS[format.uv][format.color][format.pos](src, vertices)
```

## flycast-221 — Recompile a small program only when it changes, and skip it when empty

### Generic form
Before:
```text
function step(dsp):
    code = compile(dsp.program)
    code(dsp)
```
After:
```text
function step(dsp):                      // dirty starts true
    if dsp.dirty:
        dsp.dirty = false
        dsp.stopped = is_all_zero(dsp.program)
        if not dsp.stopped:
            dsp.code = compile(dsp.program)
    if not dsp.stopped:                  // an empty program changes nothing
        dsp.code(dsp)
function write_program(dsp, at, x):
    dsp.program[at] = x
    dsp.dirty = true
// counted: one compilation for each change instead of one for each step
```

## flycast-222 — Size the entry table to the maximum guest RAM and mask once

### Generic form
Before:
```text
function find_block(cpu):
    pc = cpu.pc
    if pc >= cpu.ram_size:               // 4096 or 16384 words, depends on the machine
        pc = pc % cpu.ram_size
    return get(cpu.blocks, pc)           // map from address to code
function add_block(cpu, pc, b):
    set(cpu.blocks, pc, b)
```
After:
```text
LARGEST = 16384                          // the largest memory of all machines
function start(cpu):                     // never none: the entry leads to the translator
    cpu.entry = filled(LARGEST, cpu.translate)
function find_block(cpu):
    return cpu.entry[cpu.pc & (LARGEST - 1)]    // no size, no test, no search
function add_block(cpu, pc, b):          // a smaller memory repeats, so enter the block at each copy
    for a in pc..LARGEST step cpu.ram_size:
        cpu.entry[a] = b
// timed: 1.4 to 2x faster than a hash map, 128 KB for 16,384 entries of 8 bytes
```

## flycast-227 — Short-circuit hot guest system calls at a magic address

### Generic form
Before:
```text
function call(m, address):
    run_until_return(m, address)         // thousands of instructions of the guest system to read a clock
```
After:
```text
FAST = {0xfffffde7: read_clock}          // only entries whose effect is known completely
function call(m, address):
    f = FAST[address]
    if f == none or not m.system_is_known:
        run_until_return(m, address)
        return
    f(m)
    m.cycles -= 100                      // time still has to pass, or loops that wait for it never end
    m.pc = m.return_address
function read_clock(m):
    m.r[0] = floor(m.now * 1000 / CLOCK)
CLOCK = 200000000
// simulated for a routine of 2,000 instructions: 0 instead of 2,000 of them run
```
