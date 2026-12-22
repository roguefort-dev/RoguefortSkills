# Before/after examples for ares cards (68 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ares-NNN /{p=1;print;next} /^## /{p=0} p' ares.md

## ares-002 — Test whether a trigger falls inside the step you just took

### Generic form
Before:
```text
function advance(now, step, trigger):        // did we pass the trigger?
    hit = false
    for i in 0..step:
        now += 1
        if now == trigger: hit = true
    return now, hit
```
After:
```text
function advance(now, step, trigger):
    next = now + step
    return next, (trigger > now) and (trigger <= next)
// 4.7-11.7x for steps of 4, 22-64x for steps of 64
// a counter that wraps needs the comparison made on distances from now
```

## ares-004 — Poll idle waits at a coarse interval

### Generic form
Before:
```text
while not interrupt_pending(now): now += 1   // one unit per check
```
After:
```text
while not interrupt_pending(now): now += 16  // wakes up to 15 units late
// 16-32x fewer nanoseconds spent waiting, for waits of 1,000 and 100,000 units
// if the wake-up time is known, jump: now = max(now, next_event)
```

## ares-005 — Cooperative threads that sync only when one side gets ahead

### Generic form
Before:
```text
function run(main, other, end):              // both have a clock; step() runs one instruction
    while main.clock < end:
        main.step()
        while other.clock < main.clock:      // switches after every instruction
            other.step()
```
After:
```text
function catch_up(main, other):              // call before main reads or writes state of other
    while other.clock < main.clock:
        other.step()
function run(main, other, end):              // main.step calls catch_up where it touches other
    while main.clock < end:
        main.step()
        if main.clock - other.clock > MAX_LEAD:
            catch_up(main, other)            // backstop, for events that other raises by itself
    catch_up(main, other)
// a switch between two threads cost 26-54 ns, so this pays when a step is shorter than that
// no gain (0.7-1.0x) when step is a plain call on the same thread
```

## ares-007 — Absolute timestamps with a precomputed per-thread step scale

### Generic form
Before:
```text
function advance(threads, i, ticks):
    threads[i].ticks += ticks
function is_ahead(a, b):                     // compares ticks / frequency without dividing
    return a.ticks * b.frequency > b.ticks * a.frequency     // needs 128 bits
```
After:
```text
function set_frequency(t, hz):               // at the start and at every speed change
    t.scale = floor(SECOND / hz)             // SECOND = 2^62 / (seconds between two rebases)
function advance(threads, i, ticks):
    threads[i].clock += ticks * threads[i].scale
function is_ahead(a, b):
    return a.clock > b.clock
function rebase(threads):                    // every so often, before a clock can overflow
    low = threads[0].clock
    for t in threads:
        low = min(low, t.clock)
    for t in threads:
        t.clock -= low
// 1.5x per step with a compare, and a speed change keeps the elapsed time right
// scale is rounded down: the drift is below one part in SECOND / hz
```

## ares-008 — Synchronize at the coarsest grain that preserves correctness

### Generic form
Before:
```text
function run(a, b, end):
    while a.time < end:
        step(a)                          // one cycle, then the other unit gets its turn
        while b.time < a.time:
            step(b)
```
After:
```text
function run(a, b, end):                 // b works for itself except where a looks at it
    while a.time < end:
        if touches(a, b):
            catch_up(b, a.time)          // the only place where the order can be seen
        step(a)
    catch_up(b, end)
function catch_up(b, time):
    while b.time < time:
        step(b)
// counted, a looks at b every 100 cycles: 1,366 instead of 95,610 switches, with the same result
// needs a complete list of the places where one can see the other; interrupts that b raises must
// end the run of a
```

## ares-010 — Generate fast and exact variants from one description

### Generic form
Before:
```text
FAST = ["read", "add 3"]                 // two versions by hand: a correction in one is forgotten in the other
EXACT = ["tick", "tick", "read", "tick"]
function run(steps, m):
    for s in steps:
        m.step(s)
```
After:
```text
LOAD = ["wait", "wait", "read", "wait"]  // the only description
function make(steps, exact):             // runs when the program is built
    out = []
    waits = 0
    for s in steps:
        if s != "wait":
            append(out, s)
        else if exact:
            append(out, "tick")          // other parts of the machine may act here
        else:
            waits += 1
    if waits > 0:
        append(out, "add " + waits)      // one addition for the whole operation
    return out
FAST = make(LOAD, false)
EXACT = make(LOAD, true)
function run(steps, m):
    for s in steps:
        m.step(s)
// counted for this operation: 2 steps in the fast version, 4 in the exact one, from one text
// the fast version may be used only where nobody looks at the time in the middle of an operation
```

## ares-011 — Defer independent work to a batch, then run it in parallel

### Generic form
Before:
```text
function frame(machine, out):
    for y in 0..machine.lines:
        machine.run_line(y)
        out[y] = render(machine.registers, y)
```
After:
```text
function frame(pool, machine, out):
    kept = []
    for y in 0..machine.lines:
        machine.run_line(y)
        append(kept, copy_of(machine.registers))     // all that drawing the line needs
    pool.each(pool.size, machine.lines, y => draw(out, kept, y))     // returns when all are done
function draw(out, kept, y):
    out[y] = render(kept[y], y)
// timed for 12 independent units of 30 to 140 us: 2.9 to 3.3x faster with 4 threads, 5.0 to 6.3x with 12
// memory that lines read and the program changes during the frame must be copied too
```

## ares-016 — Build each line's working set once before the per-pixel pass

### Generic form
Before:
```text
function line(sprites, y, width):
    out = []
    for x in 0..width:
        color = 0
        for s in sprites:                    // first match wins
            if y >= s.y and y < s.y + s.h and x >= s.x and x < s.x + s.w:
                color = s.color
                break
        out.append(color)
    return out
```
After:
```text
function line(sprites, y, width):
    hits = []
    for s in sprites:                        // one scan of the table per line
        if y >= s.y and y < s.y + s.h: hits.append((s.x, s.x + s.w, s.color))
    out = []
    for x in 0..width:
        color = 0
        for (left, right, c) in hits:
            if x >= left and x < right:
                color = c
                break
        out.append(color)
    return out
// 8-19x with 128 sprites of which 1 to 8 touch the line, 1.4-1.5x for 4 of 8
// still 1.3-1.4x when all 128 touch it
```

## ares-018 — Store comparison operands in the form the hot test needs

### Generic form
Before:
```text
contains(c, p):
  return p >= c.start and p < c.start + c.count * c.item_size
```
After:
```text
grow(c, n):
  c.count += n
  c.byte_limit = c.count * c.item_size    # updated with the count

contains(c, p):
  return unsigned(p - c.start) < c.byte_limit
```

## ares-020 — Range checks as a compile-time mask compare

### Generic form
Before:
```text
for x in in:
    inside = (x >= 0xD800) and (x <= 0xDFFF)
```
After:
```text
// length 0x800 is a power of two and divides 0xD800
for x in in:
    inside = (x & ~0x7FF) == 0xD800   // same width as x
```

## ares-021 — Remove type-erased callbacks from hot paths

### Generic form
Before:
```text
class Register { value, on_write: optional callable }
write(r, v):
    if r.on_write exists: v = r.on_write(v)  // tested and called through a pointer
    r.value = v
```
After:
```text
// only one register has a special case, so test for it directly
write(index, v):
    if index == SPECIAL: v = adjust(v)
    value[index] = v
```

## ares-023 — Index registers by array instead of switching on the number

### Generic form
Before:
```text
function read(r, n):                 // n is 0..=3 here; 16 cases in the measured version
    if n == 0: return r.d0
    if n == 1: return r.d1
    if n == 2: return r.a0
    return r.sp
```
After:
```text
function read(r, n):                 // the four fields are one array, in number order
    return r.reg[n & 3]              // the mask replaces a range check
// 5-24x for reads and 2.6-12x for updates against a 16-case switch; most when the number is unpredictable
```

## ares-031 — Use a recursive IIR instead of a long FIR where phase allows

### Generic form
Before:
```text
function low_pass(x, taps):                  // 64 taps for a steep cut
    out = []
    for i in 0..len(x):
        s = 0
        for k in 0..min(len(taps), i + 1): s += taps[k] * x[i - k]
        out.append(s)
    return out
```
After:
```text
function low_pass(x, sections):              // three of [b0, b1, b2, a1, a2], a similar cut
    state = [[0, 0] for c in sections]
    out = []
    for v in x:
        for i in 0..len(sections):
            c, z = sections[i], state[i]
            y = c[0] * v + z[0]
            z[0] = c[1] * v - c[3] * y + z[1]
            z[1] = c[2] * v - c[4] * y
            v = y
        out.append(v)
    return out
// 9x for 3 sections against 64 taps
// 0.8x against 8 taps. The phase changes with frequency, and the state carries over: not for random access
```

## ares-036 — Spend precision only where you need it

### Generic form
Before:
```text
function run_line(m):                    // the light gun reports the exact dot of the beam
    while m.dot < m.dots:
        step_instruction(m)              // one dot at a time inside, to see the gun's dot
        for d in m.old_dot..m.dot:
            if d == m.gun_dot:
                m.latched = d
```
After:
```text
function run_line(m):
    while m.dot < m.dots:
        step_instruction(m)              // may pass several dots
        if m.latched == none and m.old_dot <= m.gun_dot and m.gun_dot < m.dot:
            m.latched = m.old_dot        // differs on purpose: early by less than one instruction
// timed: 16 to 22x faster than looking at every dot
// check that the user of the value accepts the error; "run until the next event" was exact and just as
// fast (17 to 21x) where the time of the event is known beforehand
```

## ares-037 — Pre-decode a run of instructions into a chain of direct calls

### Generic form
Before:
```text
function run_block(pc, count):
    for i in 0..count:
        word = memory[pc + i]                // fetched and taken apart on each execution
        HANDLERS[op_of(word)](state, a_of(word), b_of(word))
```
After:
```text
function decode_block(pc, count):
    list = []
    for i in 0..count:
        word = memory[pc + i]
        list.append({run: HANDLERS[op_of(word)], a: a_of(word), b: b_of(word)})
    blocks.set(pc, list)
    return list
function run_block(pc, count):
    list = blocks.get(pc)
    if list == null: list = decode_block(pc, count)
    for x in list: x.run(state, x.a, x.b)
// 0.84-1.0x for a regular encoding that takes a few shifts: the indirect calls cost the same as before
// it pays for irregular encodings, slow fetches (address translation, checks), or as a base for fused operations
// a write to memory[pc..pc + count] must drop the block
```

## ares-041 — Synchronise only with the party that already orders everyone else

### Generic form
Before:
```text
function sync(p, others):                // p: one processor of a simulated machine
    for q in others:
        if q.time < p.time:
            switch_to(q)                 // each one waits for each other one
```
After:
```text
function sync(p, hub):                   // the hub touches all others and syncs with each of them
    if p == hub:
        for q in hub.others:
            if q.time < hub.time:
                switch_to(q)
    else if hub.time < p.time:
        switch_to(hub)                   // whatever the others do reaches p through the hub
// counted, 5 processors that sync in random order: 3.2x fewer switches
// only if the others never talk to each other directly
```

## ares-043 — Fold lock-step tasks into one thread of control

### Generic form
Before:
```text
function run(scheduler, a, b, n):        // two coroutines that change after every step
    for i in 0..n:
        scheduler.resume(a)
        scheduler.resume(b)
```
After:
```text
function run(scheduler, a, b, n):        // same order, no scheduler
    for i in 0..n:
        a.step()
        b.step()
// timed for tiny steps: 14 to 20x faster than two coroutines with a plain register swap
// only for parts that always advance at the same rate and never wait in the middle of a step
```

## ares-046 — Drive subordinate components with catch-up loops instead of threads

### Generic form
Before:
```text
function run(main, parts, steps):            // each part is a coroutine or a thread
    for i in 0..steps:
        t = main.step()
        for p in parts:
            p.time_owed += t
            resume(p)                        // a switch there and back, often for nothing
```
After:
```text
function run(main, parts, steps):            // p.debt starts at 0; parts are plain objects
    for i in 0..steps:
        t = main.step()
        for p in parts:
            p.debt -= t
            while p.debt < 0:
                p.debt += p.step()           // returns the time that the step took, above 0
// 27-56x per hand-over: 1 ns for a call instead of 26-54 ns between two spinning threads
// a part that has to stop in the middle of a step needs a coroutine after all
```

## ares-048 — Key a compilation cache by content hash so swapped-in code is reused

### Generic form
Before:
```text
on overwrite of the code region:
    drop all compiled code
on run:
    if compiled is missing: compiled = translate(region)
    run(compiled)
```
After:
```text
store = map from hash to compiled code      // survives overwrites
on run:
    h = hash(region bytes)
    if h not in store: store[h] = translate(region)
    run(store[h])
// pays when translation costs much more than the hash and the same programs return
```

## ares-049 — Make cache entries smaller so partial overwrites don't evict everything

### Generic form
Before:
```text
function block_at(m, pc):                // one entry for 1024 words
    k = pc >> 10
    e = m.entry[k]
    if e == none or not same_words(m.ram, e.words, k << 10):
        e = {words: slice(m.ram, k << 10, (k + 1) << 10), code: zeros(1024)}
        m.entry[k] = e
    if e.code[pc & 1023] == 0:
        e.code[pc & 1023] = translate(m, pc)
    return e.code[pc & 1023]
```
After:
```text
function block_at(m, pc):                // one entry for 64 words; a block ends at the edge of its slice
    k = pc >> 6
    e = m.entry[k]
    if e == none or not same_words(m.ram, e.words, k << 6):    // in practice a flag set by writes
        e = {words: slice(m.ram, k << 6, (k + 1) << 6), code: zeros(64)}
        m.entry[k] = e
    if e.code[pc & 63] == 0:
        e.code[pc & 63] = translate(m, pc)
    return e.code[pc & 63]
// timed: 1.3 to 1.8x faster than blocks of a whole page when writes hit near code and blocks run often,
// 1.0 to 1.4x when they run rarely, 0.72 to 0.99x when no write comes near code
```

## ares-051 — Two-level lookup: a direct-mapped fast path backed by a content-hashed store, with dirty bits

### Generic form
Before:
```text
on run:
    h = hash(region bytes)                  // hashed on every run
    if h not in store: store[h] = translate(region)
    run(store[h])
```
After:
```text
on write to the region:
    dirty = dirty | bits of the chunks written
on run at entry e:
    if dirty != 0:
        for each front[k]: if chunks(front[k]) and dirty: front[k] = none
        dirty = 0
    if front[e] is none:
        h = hash(the bytes this block covers, and e)
        if h not in store: store[h] = translate(block at e)
        front[e] = store[h]
    run(front[e])
```

## ares-052 — Emit short direct calls when the target is within reach

### Generic form
Before:
```text
function emit_call(c, target):           // machine code for x86-64
    append(c.code, {op: "load address", value: target, size: 10})
    append(c.code, {op: "call register", size: 2})
    c.at += 12
```
After:
```text
function emit_call(c, target):           // c.at: address of the next instruction
    d = target - (c.at + 5)              // counted from the end of the short call
    if -0x80000000 <= d and d <= 0x7fffffff:
        append(c.code, {op: "call relative", value: d, size: 5})
        c.at += 5
    else:
        append(c.code, {op: "load address", value: target, size: 10})
        append(c.code, {op: "call register", size: 2})
        c.at += 12
// counted, 95% of the targets within 2 GB: 2.3x fewer bytes for calls, and no indirect jump to predict
// code that is moved after it was written needs its distances corrected
```

## ares-054 — Share one exit sequence per generated function

### Generic form
Before:
```text
function emit_function(c, body):
    emit(c, PROLOGUE)
    for ins in body:
        emit(c, ins)
        if ins.can_stop:
            skip = emit_jump_if_zero(c)
            emit(c, EPILOGUE)            // restores the registers and returns: 8 bytes or more
            patch_to_here(c, skip)
    emit(c, EPILOGUE)
```
After:
```text
function emit_function(c, body):
    emit(c, PROLOGUE)
    exits = []
    for ins in body:
        emit(c, ins)
        if ins.can_stop:
            append(exits, emit_jump_if_not_zero(c))      // not taken on the normal way
    for e in exits:
        patch_to_here(c, e)              // all of them come to the one at the end
    emit(c, EPILOGUE)
// counted, 30 instructions of which 10 can stop: 226 instead of 306 bytes
```

## ares-056 — Address state relative to a base register, biased so offsets fit in one byte

### Generic form
Before:
```text
function emit_load_field(c, r):          // registers of the guest: 32 of 8 bytes, base at entry 0
    d = r * 8
    if -128 <= d and d <= 127:
        emit(c, "load", BASE, d, 4)      // distance in one byte: only entries 0 to 15
    else:
        emit(c, "load", BASE, d, 7)
```
After:
```text
function emit_load_field(c, r):          // BASE was set to the address of entry 16 at the entry
    d = (r - 16) * 8                     // -128..=120: always fits in one byte
    emit(c, "load", BASE, d, 4)
// counted, all 32 registers used alike: 4 instead of 5.5 bytes for each access
```

## ares-063 — Model only the cost of a cache, not its contents

### Generic form
Before:
```text
function load_cost(addr):
    line = addr >> 5; s = line & 255
    if tag[s] != line:
        tag[s] = line
        copy(memory[line * 32..line * 32 + 32], data[s])
        clock += 20
    else: clock += 1
    return data[s][addr & 31]
```
After:
```text
function load_cost(addr):
    line = addr >> 5; s = line & 255
    if tag[s] != line:
        tag[s] = line                        // only the tags are modelled
        clock += 20
    else: clock += 1
    return memory[addr]                      // the value comes from memory itself
// 1.5-2.4x for sequential reads, 2.1-2.2x for random ones
// differs when memory changes behind the cache: programs that rely on stale lines need the full model
```

## ares-065 — Gate SIMD per feature at compile time, with a scalar fallback

### Generic form
Before:
```text
function run(program, op):
    if HAS_AVX2:                         // the whole vector part needs the newest processor
        return vector_op(program, op)
    return plain_op(op)
```
After:
```text
// set by the compiler's options, one switch for each feature: HAS_BMI2, HAS_SSSE3, HAS_AVX2
function run(program, op):
    if op.kind == "deposit" and HAS_BMI2:    // the compiler removes tests that are always false
        return deposit_instruction(op)
    if op.kind == "shuffle" and HAS_SSSE3:
        return shuffle_instruction(op)
    return plain_op(op)
// timed for "deposit": 2.1 to 9.2x faster in a build for the processor, 1.0x in a build for any
// so ship several builds, or choose once at the start of a long loop, which gave 1.6 to 9.2x in both
```

## ares-067 — Cache compiler output across rebuilds

### Generic form
Before:
```text
function build(files, flags, tool):
    objects = []
    for f in files:
        append(objects, tool.compile(f, flags))
    return objects
```
After:
```text
function build(files, flags, tool, store):       // store: kept between builds, may be shared by machines
    objects = []
    for f in files:
        text = tool.preprocess(f, flags)         // with all headers in it: a changed header changes the key
        key = tool.hash([tool.version, flags, text])
        object = get(store, key)
        if object == none:
            object = tool.compile(f, flags)
            set(store, key, object)
        append(objects, object)
    return objects
// counted for 100 files, to another branch with 10 changed files and back: 110 instead of 300 compilations
// a build in which everything is new gets slower: the preprocessor and the hash come on top
```

## ares-069 — Keep a decoded shadow copy, updated on write

### Generic form
Before:
```text
function write(m, i, word):          // word holds four 4-bit pixels, leftmost in the top bits
    m.packed[i] = word
function line(m, start, n, palette):
    out = []
    for i in start..start + n:
        out.append(palette[(m.packed[i >> 2] >> (12 - 4 * (i & 3))) & 15])
    return out
```
After:
```text
function write(m, i, word):          // updates both copies
    m.packed[i] = word
    for k in 0..4: m.pixel[4 * i + k] = (word >> (12 - 4 * k)) & 15
function line(m, start, n, palette):
    out = []
    for i in start..start + n: out.append(palette[m.pixel[i]])
    return out
// reading: 2.4-2.7x for whole lines, 1.5-1.6x for random pixels
// writing is 7-8x slower and memory is 3x as large: pays only when reads far outnumber writes
```

## ares-070 — Track state from events instead of polling a syscall

### Generic form
Before:
```text
function is_pressed(k):
    return ask_system_for_key(k)         // a system call, thousands of times per frame
```
After:
```text
function on_key(s, k, down):             // called by the system when something changes
    s.down[k] = down
function on_focus_lost(s):
    for k in 0..len(s.down):
        s.down[k] = false                // the release goes to another window
function is_pressed(s, k):
    return s.down[k]
// counted, 1,000 questions and 1 change per frame: 1 event instead of 1,000 calls
// the state changes only while events are handled: inside a frame all questions agree
```

## ares-071 — Make huge bitmaps sparse: hash table of 64-bit words

### Generic form
Before:
```text
visited = set()                      // hash set with one entry per 64-bit key
function visit(key):                 // returns true the first time
    if visited.has(key): return false
    visited.add(key)
    return true
```
After:
```text
words = map()                        // hash map: key >> 6 -> 64-bit mask of the low six bits
function visit(key):
    old = 0
    if words.has(key >> 6): old = words.get(key >> 6)
    bit = 1 << (key & 63)
    if (old & bit) != 0: return false
    words.put(key >> 6, old | bit)
    return true
// dense runs of keys: 32x less memory, 2.9x faster when tested in order, a tie in random order
// loses with isolated keys: 0.56-1.2x and twice the memory of a plain set
```

## ares-073 — Table-driven translation with a likely fast path for the common mode

### Generic form
Before:
```text
function translate(m, address):
    for w in m.windows:
        if address >= w.first and address <= w.last:
            return address - w.first + w.target
    return FAULT
```
After:
```text
function set_mode(m):                    // again after each change of the mapping
    for i in 0..256:                     // the top 8 of 32 bits, unsigned
        m.table[i] = describe(m, i)      // {direct, target}; not direct: a window covers only a part
function translate(m, address):
    e = m.table[address >> 24]
    if e.direct:                         // nearly always
        return e.target + (address & 0xffffff)
    return translate_slowly(m, address)  // the loop from before
// counted, addresses in the usual windows: 1 table entry and 1 test instead of 2 compares for
// each window that is looked at
```

## ares-074 — Schedule context-switch code for the pipeline

### Generic form
Before:
```text
function switch_to(cpu, from, to):       // both: areas for the saved registers
    for r in SAVED:
        from[r] = cpu[r]
    for r in SAVED:
        cpu[r] = to[r]
    cpu.return_to(cpu["link"])           // known last
SAVED = ["r19", "r20", "r21", "r22", "stack", "link"]
```
After:
```text
function switch_to(cpu, from, to):       // from and to are different areas
    for r in SAVED:                      // stack and link first, each load next to its store
        x = cpu[r]
        cpu[r] = to[r]
        from[r] = x
    cpu.jump_to(cpu["link"])             // a jump: a return would not match the last call
SAVED = ["stack", "link", "r19", "r20", "r21", "r22"]
// timed on x86-64: 1.9 to 2.6x faster than stores, then loads, then a return
```

## ares-075 — Skip an expensive init phase, but charge its time

### Generic form
Before:
```text
function start(m):
    while not m.ready:
        run_setup_step(m)                // millions of steps that always end in the same state
```
After:
```text
function start(m):                       // SETUP_TIME: measured once with the full setup
    if m.wants_full_setup:               // to measure again, or if someone watches the setup
        while not m.ready:
            run_setup_step(m)
        return
    copy_state(m, READY_STATE)
    advance_clock(m, SETUP_TIME)         // later code reads the clock, and timers must have run
    m.ready = true
// counted: 0 instead of 1,000 steps, with the same clock and the same timers fired
// only if the setup depends on nothing outside, such as inserted media or saved settings
```

## ares-077 — Lazy invalidation with dirty bitmasks and generation counters

### Generic form
Before:
```text
function write(c, addr, v):                  // 512 words per region, 16 entries of 32 words each
    c.mem[addr] = v
    r = addr / 512
    for e in 0..16:                          // evict on every write
        if addr >= r * 512 + e * 32 and addr < r * 512 + e * 32 + 32: c.valid[r * 16 + e] = false
function read(c, e):
    if not c.valid[e]:
        c.value[e] = derive(c.mem[e * 32 .. e * 32 + 32])
        c.valid[e] = true
    return c.value[e]
```
After:
```text
function write(c, addr, v):
    c.mem[addr] = v
    c.dirty[addr / 512] |= 1 << ((addr % 512) / 8)         // 64 blocks of 8 words, one bit each
function read(c, e):
    r = e / 16
    if c.dirty[r] != 0:
        for i in 0..16:                      // entry i covers four blocks
            if ((c.dirty[r] >> (4 * i)) & 15) != 0: c.valid[r * 16 + i] = false
        c.dirty[r] = 0
    if not c.valid[e]:
        c.value[e] = derive(c.mem[e * 32 .. e * 32 + 32])
        c.valid[e] = true
    return c.value[e]
// 3.2x with 64 writes per read, 1.5x with 8, 1.1x with one write per read
// loses when reads dominate: 0.98x at 16 reads per write, 0.8x for reads only (the extra mask test)
```

## ares-081 — Frequency-counted front cache before a linear search

### Generic form
Before:
```text
function find(entries, page):        // returns an index or -1; pages are distinct
    for i in 0..len(entries):
        if entries[i].page == page: return i
    return -1
```
After:
```text
slot = array(4, 0)                   // indexes of recently found entries
uses = array(4, 0)                   // 0 means the slot is empty
function find(entries, page):
    for k in 0..4:
        if uses[k] != 0 and entries[slot[k]].page == page:
            uses[k] += 1             // saturate at the counter's maximum
            return slot[k]
    for i in 0..len(entries):
        if entries[i].page == page:
            k = 0
            for j in 1..4:
                if uses[j] < uses[k]: k = j
            slot[k] = i; uses[k] = 1
            return i
    return -1
// set every use count to 0 whenever an entry changes
// 5x with 90% of lookups on 3 of 32 entries; 0.75x when the match is always the first entry, 0.84-1.5x when uniform
```

## ares-082 — A pared-down fast path for lookups that were already validated

### Generic form
Before:
```text
function load_word(m, a):
    if a % 4 != 0:
        return raise(m, a)
    t = look_up(m, a, true)              // checks rights, may raise, reports to the debugger
    if t == none:
        return raise(m, a)
    return m.data[t.at]
```
After:
```text
function load_word(m, a):                // the caller has tested alignment and rights for this a
    e = m.quick[floor(a / PAGE) % QUICK]
    if e != none and e.page == floor(a / PAGE):
        return m.data[e.base + a % PAGE]
    return load_word_full(m, a)          // fills m.quick; everything unusual is decided there
function on_mapping_change(m):           // also when rights or the debugger change
    clear(m.quick)
// counted: 7,650 instead of 20,000 full lookups
// see that the check was made for exactly this address and this kind of access, or it is a hole and
// not an optimization
```

## ares-083 — Move the loop inside the callee

### Generic form
Before:
```text
function kernel(d, base, m):
    for j in 0..m:
        t = d[base + m + j] * tw[j]
        if inverse: t = -t
        d[base + m + j] = d[base + j] - t
        d[base + j] = d[base + j] + t
for g in 0..groups:
    kernel(d, g * 2 * m, m)
```
After:
```text
function kernel(d, groups, m):
    s = 1
    if inverse: s = -1                # decided once
    for g in 0..groups:
        base = g * 2 * m
        for j in 0..m:
            t = d[base + m + j] * tw[j] * s
            d[base + m + j] = d[base + j] - t
            d[base + j] = d[base + j] + t
kernel(d, groups, m)
```

## ares-087 — Tiered synchronization budgets between cooperating threads

### Generic form
Before:
```text
function run(a, b, ticks):
    for t in 0..ticks:
        a.step(t)
        b.run_until(t + 1)               // a switch at every tick
```
After:
```text
function run(a, b, ticks):
    for t in 0..ticks:
        if a.touches(b, t):              // a is about to use something that b may have changed
            b.run_until(t)
        a.step(t)
        if (t + 1) % LIMIT == 0:
            b.run_until(t + 1)
    b.run_until(ticks)
LIMIT = 64                               // one for each pair, found by trying real programs
// timed: 5.8 to 9.1x faster with 64 ticks, 3.7 to 5.3x with 8
// the result is the same only if every access to shared state is noticed; otherwise b lags up to LIMIT ticks
```

## ares-089 — Cut a batch short when something needs attention

### Generic form
Before:
```text
function run_batch(cpu):
    left = BATCH
    while left > 0:
        cpu.step()                           // may raise cpu.pending
        left -= 1
    if cpu.pending:                          // seen up to BATCH steps late
        cpu.pending = false
        handle_event(cpu)
```
After:
```text
function raise_event(cpu):                   // called from inside step
    cpu.pending = true
    cpu.left = 0                             // the batch ends after the current step
function run_batch(cpu):                     // returns the steps done, for the caller's clock
    cpu.left = BATCH
    done = 0
    while cpu.left > 0:
        cpu.left -= 1                        // before step, so that raise_event wins
        cpu.step()
        done += 1
    if cpu.pending:
        cpu.pending = false
        handle_event(cpu)
    return done
// an event is handled after the current step instead of up to BATCH - 1 steps later
// costs nothing when no event comes: the loop tests left anyway
```

## ares-091 — Move per-step invariant maintenance to the writers

### Generic form
Before:
```text
function step(cpu, x):
    execute(cpu, x)
    cpu.r[0] = 0                             // register 0 is always 0: repaired after everything
```
After:
```text
function translate(x):                       // once per instruction
    if x.out == 0 and not has_side_effect(x):
        return {op: "nop", out: 0, a: 0, b: 0}
    if x.out == 0:
        x.out = SCRATCH                      // a register that no program can name
    return x
function step(cpu, x):
    execute(cpu, x)
// 0.97-0.98x in an interpreter: one store to a cached line is free there
// pays in generated code, where the store disappears together with the useless operation
```

## ares-094 — Batch ticks with compile-time counts and unswitch loops

### Generic form
Before:
```text
function step(t, n):
    for i in 0..n:
        tick(t)
function tick(t):                        // a call for each tick
    if not t.on:
        return
    t.count -= 1
    if t.count == 0:
        t.count = t.reload
        t.fired += 1
    if t.has_sweep and t.sweep > 0:
        t.sweep -= 1
```
After:
```text
function step_plain(t, n):               // for timers without a sweep; n is a constant at each caller
    if not t.on:                         // nothing in the loop changes t.on
        return
    for i in 0..n:
        t.count -= 1
        if t.count == 0:
            t.count = t.reload
            t.fired += 1
function step_sweep(t, n):               // for the one timer that has it
    step_plain(t, n)
    if t.on:
        t.sweep = max(0, t.sweep - n)
function step(t, n):
    if t.has_sweep:
        step_sweep(t, n)
    else:
        step_plain(t, n)
// timed with 8 ticks at a time: 2.9 to 3.6x faster, 2.2 to 3.5x of it from the loop inside the function
```

## ares-096 — Compute small calendar facts arithmetically

### Generic form
Before:
```text
function f(year, month):             // days in the month, 1 to 12
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]    // built on every call
    if leap(year): days[1] = 29
    return days[month - 1]
```
After:
```text
function f(year, month):
    if month == 2: return 29 if leap(year) else 28
    return 30 + ((month + (month >> 3)) & 1)
// 31 for odd months up to July and for even months from August on
// 1.4-2.3x, 2.2-5.8x where the compiler vectorises the loop over dates
// a constant table that is not rebuilt gains about the same (1.3-3.4x)
```

## ares-097 — Store a counter in the unit its hottest consumer uses

### Generic form
Before:
```text
function add_time(t, n):
    t.cycles += n
function read_time(t):                   // called in each step of the loop
    return floor(t.cycles * 9 / 7)       // the reader counts in another unit
```
After:
```text
function add_time(t, n):                 // rare
    t.scaled += n * 9                    // units of 1/7: nothing is rounded here
    t.time = floor(t.scaled / 7)         // converted when it changes, not when it is read
function read_time(t):
    return t.time
// timed, read in each step and changed in 1 of 64: 0.34 instead of 1.1 ns for a step
```

## ares-099 — Reserve only what was used, and zero on demand

### Generic form
Before:
```text
function reset(arena):
    fill(arena.words, 0)                     // the whole arena
    arena.at = 0
function alloc(arena, n):                    // the caller checks that n words are left
    p = arena.at
    arena.at += n
    return p
```
After:
```text
function reset(arena):
    arena.at = 0
function alloc(arena, n):
    p = arena.at
    arena.at += n
    fill(arena.words[p..p + n], 0)           // only what is handed out
    return p
// 17-19x with 800 of 131,072 words used between resets
// 0.25x with 64,000 words used by 8,000 small objects: one big fill beats many tiny ones when most is used
```

## ares-100 — Reference-count nested protection toggles

### Generic form
Before:
```text
enter():
    atomic_store(my_epoch, current_epoch | ACTIVE)
    full_fence()

leave():
    atomic_store(my_epoch, INACTIVE)
// not safe to nest: the inner leave() ends the outer section
```
After:
```text
enter():
    depth = depth + 1                // private, starts at 0
    if depth == 1:
        atomic_store(my_epoch, current_epoch | ACTIVE)
        full_fence()

leave():
    depth = depth - 1
    if depth == 0:
        atomic_store(my_epoch, INACTIVE)
```

## ares-104 — Sleep for the computed drain time instead of spinning

### Generic form
Before:
```text
function push_samples(d, samples):
    while queued_bytes(d) > TARGET:      // a system call each time, and a busy core
        cpu_pause()
    queue_bytes(d, samples)
```
After:
```text
function push_samples(d, samples):
    extra = queued_bytes(d) - TARGET
    while extra > 0:
        sleep_us(ceil(extra * 1000000 / BYTES_PER_SECOND))   // when the device is that far
        extra = queued_bytes(d) - TARGET
    queue_bytes(d, samples)
// simulated: 3,500x fewer calls
// sleeping can take 1-15 ms too long: keep TARGET above that, or raise the timer resolution
```

## ares-105 — Bound producer queues to the latency target

### Generic form
Before:
```text
function push_sample(q, x):
    append(q, x)                         // the producer ran ahead: that delay stays for ever
```
After:
```text
function push_sample(q, x):              // LIMIT = samples per second * accepted delay
    if len(q) == LIMIT:
        pop_front(q)                     // the oldest one goes
    append(q, x)
// the delay stays below LIMIT samples; costs one comparison
// differs: samples are lost when the producer is ahead
```

## ares-106 — Load in the background and block only on unloaded bytes

### Generic form
Before:
```text
function open_image(path):
    return {data: read_whole_file(path)}     // nothing happens for seconds
function read_at(m, at, n):
    return view(m.data, at, at + n)
```
After:
```text
function loader(m):                      // worker; m.data has room for m.size, m.loaded is 0
    while m.loaded < m.size:
        b = read_file_at(m.file, m.loaded, min(CHUNK, m.size - m.loaded))
        copy_into(m.data, m.loaded, b)   // before m.loaded moves on
        lock(m.mutex)
        store_release(m.loaded, m.loaded + len(b))
        if len(b) == 0:
            m.failed = true
        broadcast(m.more)
        unlock(m.mutex)
        if len(b) == 0:
            return
function read_at(m, at, n):              // at + n <= m.size; none: reading has failed
    if load_acquire(m.loaded) < at + n:
        lock(m.mutex)
        while m.loaded < at + n and not m.failed:
            wait(m.more, m.mutex)
        unlock(m.mutex)
        if m.loaded < at + n:
            return none
    return view(m.data, at, at + n)
// the start no longer waits; a read waits only for the part that is not there yet
// the first read at the end of the file still waits for all of it
```

## ares-107 — Use a single-instruction rounding intrinsic, guarded by feature macros

### Generic form
Before:
```text
for i in 0..n:
    out[i] = round_library(x[i])             // a call that reads the rounding mode
```
After:
```text
for i in 0..n:
    out[i] = round_nearest_even(x[i])        // one instruction, the mode is part of it
// 6.3x over the library call
// when the compiler may use the instruction itself it also vectorises: 6x faster than one value at a time
// so prefer the build flag; write the instruction only where the flag is not possible, with a fallback
```

## ares-108 — Raise the ISA baseline and check it before startup

### Generic form
Before:
```text
compile -O3 alloc.c
# atomic_or -> loop: load exclusive, or, store exclusive, retry
```
After:
```text
if target == arm64 and not user_disabled:
  flags += -march=armv8.1-a        # single-instruction atomics
if target == x64 and user_enabled:
  flags += -march=haswell -mavx2   # fast bit scans, vector compare
compile -O3 flags alloc.c
```

## ares-109 — Unity builds for whole-module optimization

### Generic form
Before:
```text
library(name, sources = [alloc.c, free.c, page.c, arena.c, ...])
```
After:
```text
# all.c:  #include "alloc.c"  #include "free.c"  #include "page.c" ...
if release: library(name, sources = [all.c])
else:       library(name, sources = [alloc.c, free.c, page.c, ...])
```

## ares-114 — Accumulate cycle counts and flush only where they can be observed

### Generic form
Before:
```text
function run_block(m):                       // eight fixed operations, one is shown
    m.r0 += m.r1; tick(m, 2)
    m.r1 ^= m.r2; tick(m, 3)
    // ... six more, costs 2 4 2 3 2 4
function tick(m, cycles):
    m.clock += cycles
    if m.clock >= m.next_event: fire_events(m)
```
After:
```text
function run_block(m):
    m.r0 += m.r1
    m.r1 ^= m.r2
    // ... six more
    tick(m, 22)                              // the sum is known when the block is translated
// 4.4-7.3x when tick is a call, 1.2-1.7x when it is inlined; a single block gains 1.6x or nothing
// an operation that reads the clock must see the partial sum: flush before it
```

## ares-128 — Pack the valid flag into the tag word

### Generic form
Before:
```text
function hit(line, tag):             // tag is a multiple of 2: bit 0 is always 0
    return line.valid and line.tag == tag
function fill(line, tag): line.valid = true; line.tag = tag
function drop(line): line.valid = false
```
After:
```text
function hit(line, tag):
    return line.key == (tag | 1)     // one load, one compare
function fill(line, tag): line.key = tag | 1
function drop(line): line.key = 0
// 1.2x, in cache and with 1 million lines
```

## ares-131 — Store emulated flags in the host's bit layout

### Generic form
Before:
```text
function set_flags(host):                // the host's flags after an operation -> those of the guest
    f = 0
    if (host & HOST_CARRY) != 0: f = f | GUEST_CARRY
    if (host & HOST_ZERO) != 0: f = f | GUEST_ZERO
    if (host & HOST_SIGN) != 0: f = f | GUEST_SIGN
    if (host & HOST_OVERFLOW) != 0: f = f | GUEST_OVERFLOW
    return f
```
After:
```text
function set_flags(host):                // kept in the layout of the host
    return host & (HOST_CARRY | HOST_ZERO | HOST_SIGN | HOST_OVERFLOW)
function read_as_guest(f):               // only when the program looks at the whole register
    g = 0
    if (f & HOST_CARRY) != 0: g = g | GUEST_CARRY
    if (f & HOST_ZERO) != 0: g = g | GUEST_ZERO
    if (f & HOST_SIGN) != 0: g = g | GUEST_SIGN
    if (f & HOST_OVERFLOW) != 0: g = g | GUEST_OVERFLOW
    return g
// counted, 1 read in 50 operations: 6.9x fewer steps
// some hosts invert the carry of a subtraction: correct that where it is produced
```

## ares-134 — Resolve argument moves as a parallel copy

### Generic form
Before:
```text
function move_args(moves):               // list of {to, from}, all registers; each to occurs once
    for m in moves:
        emit("push", m.from)             // through memory, so that no move destroys a source
    for m in reversed(moves):
        emit("pop", m.to)
```
After:
```text
function move_args(moves):               // SPARE: a register that is neither source nor target
    todo = []
    for m in moves:
        if m.to != m.from:
            append(todo, {to: m.to, from: m.from})
    while len(todo) > 0:
        k = 0
        while k < len(todo) and is_source(todo, todo[k].to):
            k += 1
        if k < len(todo):
            emit("move", todo[k].to, todo[k].from)       // nobody needs the old value there
            remove(todo, todo[k])
        else:                            // only rings are left: open one of them
            emit("move", SPARE, todo[0].from)
            old = todo[0].from
            for m in todo:
                if m.from == old:
                    m.from = SPARE
function is_source(todo, r):
    for m in todo:
        if m.from == r:
            return true
    return false
// counted, random moves of up to 6 arguments: 2.7 moves instead of 6.0 pushes and pops
```

## ares-136 — Turn per-access timing calls into a counter add

### Generic form
Before:
```text
function run_block(m, accesses, cost):
    s = 0
    for a in accesses:
        s ^= read(a)
        step_time(m, cost[a])                // adds, then tests for a due event
    return s
```
After:
```text
function run_block(m, accesses, cost):
    s = 0
    pending = 0
    for a in accesses:
        s ^= read(a)
        pending += cost[a]
    step_time(m, pending)                    // one call at the end of the block
    return s
// 3-5.4x with 8 accesses per block, 5-7.4x with 64; a tie with one
// events now fire at block ends: a read that can observe one must flush pending first
```

## ares-138 — Overlap work and wait only when its result is consumed

### Generic form
Before:
```text
cull_objects()
cull_lights()
render_shadows()
cells = assign_lights_to_cells()
render_colors(cells)
```
After:
```text
lights = start(cull_lights)
cull_objects()
wait(lights)
cells = start(assign_lights_to_cells)
render_shadows()
render_colors(wait(cells))
```

## ares-139 — Prefetch the predicted next item on a background thread

### Generic form
Before:
```text
function next_picture(s):
    return decode(s.file, s.at)          // the viewer waits each time
```
After:
```text
function next_picture(s):                // s.job: {at, done, picture} of the helper thread, or none
    j = s.job
    if j != none and j.at == s.at:
        wait_for(j)                      // done long ago if the viewer took its time
        p = j.picture
    else:
        if j != none:
            cancel(j)                    // a wrong guess; its result belongs to nobody
        p = decode(s.file, s.at)
    s.job = start_decode(s.file, s.at + 1)
    return p
// simulated, 9 of 10 steps go to the next picture: 1.0 instead of 10.0 ms of waiting, 10 ms for
// each decoding
```

## ares-140 — Precompute resampling weights once

### Generic form
Before:
```text
for channel in 0..3:
    for x in 0..out_width:
        a = x * ratio;  b = min(a + ratio, in_width)
        sum = 0;  total = 0
        for i in floor(a) .. ceil(b):
            w = overlap of [i, i+1) with [a, b)
            sum += in[i][channel] * w;  total += w
        out[x][channel] = sum / total
```
After:
```text
// once per pair of widths
for x in 0..out_width: col[x] = { first, weights[], total }
// every line
for x in 0..out_width:
    sum = [0, 0, 0]
    for j in 0..length(col[x].weights):
        for c in 0..3: sum[c] += in[col[x].first + j][c] * col[x].weights[j]
    for c in 0..3: out[x][c] = sum[c] / col[x].total
```

## ares-141 — Use fixed-point instead of float for normalized blending

### Generic form
Before:
```text
for each pixel:
    w = alpha / 255.0
    for each channel:
        out = to_byte((a/255.0 * w + b/255.0 * (1 - w)) * 255 + 0.5)
```
After:
```text
expand(v) = (v << 8) or v                      // 0..255 -> 0..65535
mul(x, y) = (64-bit x * y) >> 16
for each pixel:
    w = expand(alpha);  u = 65535 - w
    for each channel:
        s = mul(expand(a), w) + mul(expand(b), u)
        out = min(s + 128, 65535) >> 8
// differs from the float result by at most 1
```

## ares-142 — Reject invisible items before doing per-item work

### Generic form
Before:
```text
function draw_all(items):
    for it in items:
        pixels = fetch_and_decode(it)
        for y in 0..it.h:
            for x in 0..it.w:
                if inside(it.x + x, it.y + y): plot(it.x + x, it.y + y, pixels[y * it.w + x])
```
After:
```text
function draw_all(items):
    for it in items:
        if it.x >= WIDTH or it.x + it.w <= 0: continue
        if it.y >= HEIGHT or it.y + it.h <= 0: continue
        pixels = fetch_and_decode(it)
        for y in 0..it.h:
            for x in 0..it.w:
                if inside(it.x + x, it.y + y): plot(it.x + x, it.y + y, pixels[y * it.w + x])
// 1.2-1.35x with 5% visible and cheap 20 x 20 items without decoding; 0.98-1.0x when all are visible
// the gain grows with the cost of fetch_and_decode, which now runs for visible items only
```

## ares-143 — Initialize state directly instead of simulating up to it

### Generic form
Before:
```text
function start_at(steps):                    // random power-on position
    x, line = 0, 0
    for i in 0..steps:
        x += 1
        if x == 341:
            x = 0
            line += 1
            if line == 262: line = 0
    return x, line
```
After:
```text
function start_at(steps):
    return steps % 341, (steps / 341) % 262
// 760x and more for positions up to 4,000
// only if stepping has no other effect that must happen on the way
```

## ares-145 — Sort once at construction rather than at every use

### Generic form
Before:
```text
function make(entries): return {entries: entries}
function at_rank(t, k):
    s = sort(t.entries)                      // on every call
    return s[k]
```
After:
```text
function make(entries): return {entries: sort(entries)}      // the content is fixed from here on
function at_rank(t, k): return t.entries[k]
// 16x for 200 entries read 16 times
// no gain if it is read once; anything added later must go to its sorted place
```

## ares-148 — Keep the device buffer small and the queue deep

### Generic form
Before:
```text
function open_sound(device, rate, delay):        // delay: milliseconds
    device.open({rate: rate, buffer: floor(rate * delay / 1000)})        // asks for all of it at once, rarely
```
After:
```text
function open_sound(device, rate, delay):
    period = floor(rate / 100)           // 10 ms, whatever the user has chosen
    device.open({rate: rate, buffer: period})
    device.queue_size = max(floor(rate * delay / 1000), 2 * period)      // samples that may wait in the program
function write(device, samples):
    while length(device.queue) + length(samples) > device.queue_size and length(device.queue) > 0:
        device.wait_for_callback()       // paces the producer
    append_all(device.queue, samples)
// simulated at 48,000 Hz, 40 ms, frames of 17 ms: no gap instead of 50 in 2 seconds, with the same delay
```

## ares-152 — Fixed-capacity binary heap with wraparound-safe compares

### Generic form
Before:
```text
function insert(events, t):          // t: 32-bit clock value that wraps
    events.append(t)
function pop(events):
    k = 0
    for i in 1..length(events):        // scan all for the earliest
        if before(events[i], events[k]): k = i
    return events.pop(k)
```
After:
```text
function insert(h, t):                 // h.at: fixed array with room for t
    i = h.n;  h.n += 1
    while i > 0 and before(t, h.at[(i-1) div 2]):
        h.at[i] = h.at[(i-1) div 2];  i = (i-1) div 2
    h.at[i] = t
function pop(h):                       // h.n >= 1
    top = h.at[0];  h.n -= 1;  t = h.at[h.n];  i = 0
    while 2*i+1 < h.n:
        c = 2*i+1
        if c+1 < h.n and before(h.at[c+1], h.at[c]): c += 1
        if not before(h.at[c], t): break
        h.at[i] = h.at[c];  i = c
    h.at[i] = t
    return top      // before(a, b) = 0 < (b - a) mod 2^32 < 2^31; the scan won at 8 events (0.87x), heap 3x at 64
```

## ares-154 — Round memories up to a power of two and pre-fill the mirrors

### Generic form
Before:
```text
function read(data, addr): return data[addr mod len(data)]     // 3 * 4096 bytes, not a power of two
```
After:
```text
// once: pad to the next power of two and fill the padding with what the mirror would return
size = next_power_of_two(len(data))
for i in len(data)..size: data.append(data[i mod old_length])
function read(data, addr): return data[addr & (size - 1)]
// 2.2x when each address depends on the byte read before
// 0.6-1.25x for independent reads: a fast divider hides the cost, and at 48 MB the padding costs cache misses
```

## ares-156 — Build an exact three-operand saturating add from SIMD min/max

### Generic form
Before:
```text
function add3(a, b, carry, out):             // signed 16-bit values, carry is 0 or 1
    for i in 0..len(out):
        out[i] = clamp(int32(a[i]) + b[i] + carry[i], -32768, 32767)
```
After:
```text
function add3(a, b, carry, out):             // 8 lanes; add_sat saturates at the signed 16-bit limits
    i = 0
    while i + 8 <= len(out):
        x = load 8 lanes from a at i
        y = load 8 lanes from b at i
        c = load 8 lanes from carry at i
        store at out[i]: add_sat(add_sat(min(x, y), c), max(x, y))
        i += 8
    finish i..len(out) one value at a time as before
// 2.7-3.2x for 1,024 to 65,536 values with 8 lanes; 0.6-0.7x for 16 values
// loses (0.45-0.9x) where the compiler vectorises the wide form with 512-bit registers
// exact for a carry of 0 or 1, checked at the limits
```

## ares-162 — Render whole scanlines, and skip rendering frames that won't be shown

### Generic form
Before:
```text
function draw_frame(m):
    for y in 0..m.height:
        for x in 0..m.width:
            m.out[y][x] = 0
            for l in m.layers:           // which layer, which tile: again for each dot
                c = tile_dot(l, x, y)
                if c != 0:
                    m.out[y][x] = c
```
After:
```text
function draw_frame(m):
    if m.will_be_dropped:                // only its effect on the state matters
        return
    for y in 0..m.height:                // registers changed within a line: draw this line by dots
        line = m.out[y]
        for x in 0..m.width:
            line[x] = 0
        for l in m.layers:
            for t in 0..m.width step 8:
                row = tile_row(l, t, y)  // one lookup for 8 dots
                if not row.empty:
                    for i in 0..min(8, m.width - t):
                        if row.dots[i] != 0:
                            line[t + i] = row.dots[i]
// counted, 256 x 224 dots and 3 layers: 21,504 instead of 172,032 lookups of a tile
// a dropped frame must still raise its interrupts and set its flags
```
