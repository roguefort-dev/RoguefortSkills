# Before/after examples for duckstation cards (205 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## duckstation-NNN /{p=1;print;next} /^## /{p=0} p' duckstation.md

## duckstation-001 — Batch draw calls and flush only when state really changes

### Generic form
Before:
```text
for line in lines:
    set_colour(line.colour)
    upload(line.vertices)
    draw(2 vertices)
```
After:
```text
count = 0
for line in lines:
    if count + 2 > CAPACITY: flush()
    vertices[count..count + 2] = line.vertices
    colours[count..count + 2] = line.colour
    count += 2
flush()
function flush():
    if count == 0: return
    upload(vertices[0..count], colours[0..count])
    draw(count vertices)
    count = 0
```

## duckstation-002 — Move per-draw parameters into vertex data so batches stay intact

### Generic form
Before:
```text
function add_quad(q, d):
    if q.key != d.key or q.alpha != d.alpha:             // alpha is a value for the whole draw call
        flush(q)
        q.key = d.key
        q.alpha = d.alpha
    for v in d.vertices:
        append(q.vertices, {x: v.x, y: v.y})
```
After:
```text
function add_quad(q, d):
    if q.key != d.key:
        flush(q)
        q.key = d.key
    for v in d.vertices:
        append(q.vertices, {x: v.x, y: v.y, alpha: d.alpha})     // the shader reads it from there
// counted, 1,000 quads, the key changes in 1 of 20, alpha in 1 of 2: 45 draw calls instead of 521
// costs a few bytes per vertex; a bit that is still free in a vertex or in its texture number costs
// none
```

## duckstation-003 — Decode data on the fly in the shader instead of building derived copies

### Generic form
Before:
```text
function draw_all(gpu, items):           // item: page and palette of its image, 4 bits per pixel
    for it in items:
        t = gpu.decoded[it.page + ":" + it.palette]
        if t == none:
            t = gpu.decode_pass(it.page, it.palette)     // a texture for every pair, made again after a change
            gpu.decoded[it.page + ":" + it.palette] = t
        gpu.draw(t, [it])
```
After:
```text
function draw_all(gpu, items):           // one source for all; page and palette travel with the vertices
    if length(items) > 0:
        gpu.draw(gpu.memory, items)
function pixel(memory, it, u, v):        // in the shader
    word = memory.at(it.page * 64 + (u >> 2), v)
    index = (word >> ((u & 3) * 4)) & 15
    return memory.at(it.palette * 16 + index, PALETTE_ROW)
PALETTE_ROW = 255
// counted for 500 items with 60 pairs of page and palette: 1 draw and no pass instead of 500 draws and 60 passes
// two reads for each pixel instead of one, and no filtering by the hardware
```

## duckstation-006 — Track a dirty rectangle instead of invalidating everything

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
on write(area, v):
    src[area] = v
    dirty = bounding_box(dirty, area)
on read(area):
    if intersects(dirty, area):
        copy dst[dirty] = src[dirty]
        dirty = empty
// cheapest for clustered writes; two far-apart writes dirty everything between
```

## duckstation-007 — Stream uploads through a ring buffer instead of temporary allocations

### Generic form
Before:
```text
function upload(data):
    b = new_buffer(len(data))            // an allocation, and often one more copy in the driver
    copy_into(b, 0, data)
    use(b, 0, len(data))
    free_when_done(b)
```
After:
```text
function upload(s, data):             // s.at: next free byte; s.done: all before it was read by the GPU
    n = len(data)                        // both only ever go up; n <= SIZE
    if s.at % SIZE + n > SIZE:
        s.at += SIZE - s.at % SIZE       // the rest of the ring is too short: skip it
    while s.at + n - s.done > SIZE:
        s.done = wait_for_oldest(s)      // submits first, if the oldest was not submitted yet
    copy_into(s.ring, s.at % SIZE, data) // mapped once, for good
    use(s.ring, s.at % SIZE, n)
    s.at += n
// counted, 10,000 uploads of up to 4 KB, a ring of 1 MB, GPU 200 uploads behind: no allocation, 0 waits
// a ring that is too small waits all the time: about 3 frames of data
```

## duckstation-008 — Upload raw data and convert it on the GPU

### Generic form
Before:
```text
function upload(gpu, texture, words, w, h):      // 5 bits for each colour
    pixels = zeros(w * h)
    for i in 0..w * h:
        pixels[i] = expand(words[i])
    gpu.write(texture, pixels)
```
After:
```text
function upload(gpu, texture, words, w, h):
    gpu.write(gpu.raw, words)            // a buffer kept from frame to frame, at least w * h words
    gpu.dispatch(shader, w, h, {raw: gpu.raw, out: texture, w: w})
function shader(b, x, y):                // runs once for each pixel, many at the same time
    b.out.set(x, y, expand(b.raw.at(y * b.w + x)))
function expand(c):
    r, g, b = c & 31, (c >> 5) & 31, (c >> 10) & 31
    return [(r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2), 255]
// computed: half the bytes over the bus, and no loop over pixels on the processor
// not for a few pixels: starting a dispatch and its barrier cost more than converting them
```

## duckstation-009 — Shrink data on the GPU before reading it back

### Generic form
Before:
```text
function read_words(gpu, texture, w, h): // the program wants 16 bits for each pixel; w is even
    pixels = gpu.read_back(texture, w, h)        // 32 bits each
    out = zeros(w * h)
    for i in 0..w * h:
        out[i] = pack(pixels[i])
    return out
```
After:
```text
function read_words(gpu, texture, w, h):
    half = gpu.create(floor(w / 2), h)   // kept for the next time in a real program
    gpu.draw_to(half, packed, texture)
    return gpu.read_back_words(half)     // already in the wanted form
function packed(texture, x, y):          // in the shader: two pixels in 32 bits
    return pack(texture.at(x * 2, y)) | (pack(texture.at(x * 2 + 1, y)) << 16)
function pack(c):
    return (c[0] >> 3) | ((c[1] >> 3) << 5) | ((c[2] >> 3) << 10)
// computed: half the bytes over the bus and no loop on the processor; the wait for the GPU stays
```

## duckstation-010 — Process buffers where they lie instead of copying them first

### Generic form
Before:
```text
function feed(fifo, words):                  // a command: length of its arguments, then the arguments
    for w in words:
        append(fifo, w)                      // every word is copied first
        if len(fifo) > fifo[0]:
            execute(fifo[0..len(fifo)])
            truncate(fifo, 0)
```
After:
```text
function feed(fifo, words):
    i = 0
    while i < len(words) and len(fifo) > 0:          // finish a command cut by the last block
        append(fifo, words[i])
        i += 1
        if len(fifo) > fifo[0]:
            execute(fifo[0..len(fifo)])
            truncate(fifo, 0)
    while i < len(words) and i + words[i] < len(words):
        execute(words[i..i + words[i] + 1])          // a view into the producer's memory
        i += words[i] + 1
    extend(fifo, words[i..len(words)])               // incomplete tail
// 6x for commands of 4 words
// the producer's block must stay unchanged until feed returns
```

## duckstation-012 — Never read back from write-combined memory

### Generic form
Before:
```text
r = pointer into mapped buffer
r.v0 = a; r.v1 = b; r.v2 = c
r.normal = normal_of(r.v0, r.v1, r.v2)      // reads mapped memory
```
After:
```text
local r
r.v0 = a; r.v1 = b; r.v2 = c
r.normal = normal_of(r.v0, r.v1, r.v2)      // reads the cache
copy r to the mapped buffer                 // forward writes only
```

## duckstation-018 — Revalidate cached artefacts by content before throwing them away

### Generic form
Before:
```text
function get(e, source):                     // a write to the source clears e.valid
    if not e.valid:
        e.result = compile(source)
        e.valid = true
    return e.result
```
After:
```text
function get(e, source):
    if not e.valid:
        if e.input is none or e.input != source:     // compare with the bytes it was built from
            e.result = compile(source)
            e.input = copy(source)
        e.valid = true
    return e.result
// 50x when the writes store the same bytes, 2x when half of them differ
// a tie when all differ, because compiling costs far more than the compare and the copy; needs memory for the input
```

## duckstation-019 — Link translated blocks to skip the dispatcher

### Generic form
Before:
```text
next = hash_map.find(next_address)     // after every block
```
After:
```text
// each block remembers the last two successors it was left for
for link in block.links:               // 2 entries, empty at first
    if link.address == next_address: next = link.block;  goto found
next = hash_map.find(next_address)
block.links[1] = block.links[0]
block.links[0] = { next_address, next }
found:
// clear the links that point to a block when that block is invalidated
```

## duckstation-021 — Keep guest state in host registers and write it back lazily

### Generic form
Before:
```text
function translate(block):               // slots: host registers 0..8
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
function slot_of(out, c, g, fill):       // c.of: guest register in each slot, or none
    for s in 0..8:
        if c.of[s] == g:
            c.used[s] = c.now
            return s
    s = 0
    for k in 1..8:                       // oldest one; those of this instruction carry the newest time
        if c.used[k] < c.used[s]:
            s = k
    if c.dirty[s]:
        append(out, ["store", c.of[s], s])
    c.of[s], c.dirty[s], c.used[s] = g, false, c.now
    if fill:
        append(out, ["load", s, g])
    return s
function translate(block):
    out, c = [], {of: filled(8, none), dirty: filled(8, false), used: zeros(8), now: 0}
    for i in block:
        c.now += 1
        a, b = slot_of(out, c, i.a, true), slot_of(out, c, i.b, true)
        d = slot_of(out, c, i.d, true)
        append(out, [i.op, d, a, b])
        c.dirty[d] = true
    for s in 0..8:                       // also before every point where others can see the registers
        if c.dirty[s]:
            append(out, ["store", c.of[s], s])
    return out
// timed: 1.2x faster in long blocks, 1.0 to 1.2x with 400 blocks, 0.84 to 1.02x in blocks of 4 instructions,
// but together with the removal of dead work and moves 1.7 to 2.9x (1.3 to 1.4x in the short ones)
```

## duckstation-024 — Pick the cheaper equivalent instruction

### Generic form
Before:
```text
function emit_branch_if_clear(e, reg, bit, target):
    e.bit_test(reg, bit)                 // copies the bit to the carry flag
    e.jump_if_not_carry(target)
```
After:
```text
function emit_branch_if_clear(e, reg, bit, target):
    if bit < 31:                         // the mask is sign-extended in 64-bit forms: bit 31 is left out
        e.test(reg, 1 << bit)            // the processor fuses test and jump into one operation
        e.jump_if_zero(target)
    else:
        e.bit_test(reg, bit)
        e.jump_if_not_carry(target)
// timed: 1.1 to 1.2x faster with 8 predictable branches, 0.90 to 1.6x with one
// no gain when the branch is random (0.99 to 1.1x)
```

## duckstation-026 — Count up toward a deadline instead of updating two counters

### Generic form
Before:
```text
function advance(t, n):
    t.elapsed += n
    t.left -= n                              // a second value to load and store
    if t.left <= 0:
        t.left += t.period
        return true
    return false
```
After:
```text
function advance(t, n):
    t.elapsed += n
    if t.elapsed >= t.target:                // the target changes only when it is reached
        t.target += t.period
        return true
    return false
// 1.1-1.27x for a call per step
```

## duckstation-027 — Check rare conditions only where they can arise

### Generic form
Before:
```text
function run(s):
    while s.time < s.end:
        if s.pc % 4 != 0:                // before each instruction
            raise_error(s)
        step(s)
```
After:
```text
function jump_to(s, target):             // the only place where a bad address can come from
    s.pc = target
    if target % 4 != 0:
        raise_error(s)                   // sets s.pc to the handler
function run(s):                         // loading a saved state goes through jump_to as well
    while s.time < s.end:
        debug_check(s.pc % 4 == 0)
        step(s)
// counted, 1 jump in 5 instructions: 1 test instead of 5
```

## duckstation-029 — Compile diagnostics out of hot functions

### Generic form
Before:
```text
fn push(job) {
  if log_enabled { emit(EVENT_PUSH, worker_id(), job_address(job)) }     // in every build
  queue_push(own_queue, job)
  if log_enabled { emit(EVENT_PUSHED, worker_id(), queue_length()) }
  notify()
}
```
After:
```text
fn push(job) {
  queue_push(own_queue, job)
  notify()
}
```

## duckstation-032 — Copy bulk transfers with a single memcpy

### Generic form
Before:
```text
function dma(dst, words):
    for i in 0..len(words): write32(dst + 4 * i, words[i])   // tests the address every time
```
After:
```text
function dma(dst, words):
    n = 4 * len(words)
    if dst + n <= RAM_SIZE:                  // the whole range is plain memory
        copy(bytes of words, ram[dst..dst + n])
        return
    for i in 0..len(words): write32(dst + 4 * i, words[i])   // devices, mixed ranges
// 5-5.7x for 16 words, 38-46x for 1,024, 0.8x for a single word
// needs the machine's byte order to be that of the memory image, and no write hooks in the range
```

## duckstation-033 — Use fixed-point arithmetic instead of float round trips

### Generic form
Before:
```text
v = to_float(sample) * to_float(volume)  // the scale depends on the sign
out = to_int16(v)                        // scale, clamp, convert back
```
After:
```text
out = clamp((sample * volume) >> 15, -32768, 32767)       // 32-bit integers
// results can differ from the float version by one or two units
```

## duckstation-037 — Coalesce and debounce persistent writes

### Generic form
Before:
```text
function set_option(s, k, v):
    s.values[k] = v
    write_file(s.path, serialize(s.values))              // for each step of a slider
```
After:
```text
function set_option(s, k, v):
    if s.values[k] == v:
        return
    s.values[k] = v
    s.dirty = true
    s.due = now() + 1000                 // moves on with every change
    if s.latest == none:
        s.latest = now() + 10000         // but not for ever
function on_timer(s):
    if s.dirty and (now() >= s.due or now() >= s.latest):
        save(s)
function save(s):                        // also called at the end of the program
    if s.dirty:
        s.dirty = false
        s.latest = none
        write_file(s.path, serialize(s.values))
// simulated, bursts of 100 changes: 20 writes instead of 2,000
// a crash loses the last second: not for data that was promised to be stored
```

## duckstation-038 — Cache derived metadata keyed by file path, size and mtime

### Generic form
Before:
```text
function load(path):
    return read_file(path)
```
After:
```text
function load(path):
    stamp = file_stamp(path)           // or UNUSABLE, if too recent
    if stamp != UNUSABLE and path in cache:
        if cache[path].stamp == stamp:
            return cache[path].data
    data = read_file(path)
    if stamp != UNUSABLE:
        cache[path] = {stamp, data}
    return data
```

## duckstation-040 — Use one ring buffer between producer and consumer, and notify outside the lock

### Generic form
Before:
```text
function on_samples(q, s):
    append(q.filling, s)
    if len(q.filling) == BLOCK:          // the consumer gets nothing before the block is full
        lock(q.mutex)
        append(q.full, q.filling)
        notify_listener(q)               // foreign code while the lock is held
        unlock(q.mutex)
        q.filling = []
```
After:
```text
function on_samples(q, s):               // one ring; q.used entries from q.read on
    lock(q.mutex)
    ok = q.used < SIZE
    if ok:
        q.ring[(q.read + q.used) % SIZE] = s
        q.used += 1
    unlock(q.mutex)
    if ok:
        notify_listener(q)               // may take the lock itself
    return ok
function take_samples(q, want):          // as much as there is, whole block or not
    lock(q.mutex)
    n = min(want, q.used)
    out = []
    for i in 0..n:
        append(out, q.ring[(q.read + i) % SIZE])
    q.read = (q.read + n) % SIZE
    q.used -= n
    unlock(q.mutex)
    return out
// counted, 48,000 samples per second, blocks of 1,024: a sample waits 0 instead of up to 21 ms
// before the consumer can have it
```

## duckstation-042 — Make string literals free: no copy, no refcount

### Generic form
Before:
```text
function literal(text):                      // runs each time the line with the literal runs
    s = {refs: 1, bytes: copy(text)}         // heap block
    return s
function share(s):
    s.refs += 1
    return s
function release(s):
    s.refs -= 1
    if s.refs == 0:
        free(s)
```
After:
```text
function literal(text):                      // text: static data
    return {static: true, bytes: text}       // two words by value, or a constant made at build time
function share(s):
    if not s.static:
        s.refs += 1
    return s
function release(s):
    if s.static:
        return
    s.refs -= 1
    if s.refs == 0:
        free(s)
// 20x for creating a literal and sharing it twice; other strings pay one extra branch
```

## duckstation-043 — Apply targeted updates instead of re-running global reconfiguration

### Generic form
Before:
```text
function on_volume_slider(app, value):
    app.settings.volume = value
    app.apply_all_settings()             // compares and checks every part, for each step of the slider
```
After:
```text
function on_volume_slider(app, value):
    app.settings.volume = value
    app.sound.set_volume(value)          // the only part that uses it
function on_slider_released(app):
    app.save_settings()                  // once
// counted for a drag of 100 steps through 20 parts: 100 instead of 2,000 updates
```

## duckstation-044 — Raise OS timer resolution for sleep-based pacing

### Generic form
Before:
```text
function wait_a_bit():
    sleep_ms(1)                          // Windows wakes sleepers at its next tick, by default every 15.6 ms
```
After:
```text
function start_playing():
    set_timer_period(1)
function wait_a_bit():
    sleep_ms(1)
function stop_playing():
    clear_timer_period(1)                // finer ticks cost energy: give them back
// timed on Windows 11: a sleep of 1 ms takes 2.0 ms (2.7 in one run) instead of 7 to 16, depending on
// what other running programs have asked for
```

## duckstation-050 — Use a software page table where you can't remap memory

### Generic form
Before:
```text
v = load_helper(address)                 // switch on the region
```
After:
```text
// one host pointer per page; none means "take the slow path"
base = read_pages[address >> PAGE_BITS]
if base is not none: v = base[address & PAGE_MASK]
else:                v = load_helper(address)
// a separate table for writes lets read-only pages hold none
```

## duckstation-052 — Propagate constants at compile time to pick the access path

### Generic form
Before:
```text
function emit_load(out, d, a, offset, known):
    append(out, ["load", 0, a])
    append(out, ["add_const", 0, offset])
    append(out, ["read_by_table", 0, 0]) // looks the page up, calls the device when it is not memory
    append(out, ["store", d, 0])
```
After:
```text
function emit_load(out, d, a, offset, known):
    if known[a] != none:                 // value of the guest register at this point, or none
        address = u32(known[a] + offset)
        if is_ram(address):
            append(out, ["read_at", 0, address])
        else:                            // a device: call it at once, no lookup first
            append(out, ["read_device", 0, address])
    else:
        append(out, ["load", 0, a])
        append(out, ["add_const", 0, offset])
        append(out, ["read_by_table", 0, 0])
    append(out, ["store", d, 0])
// timed: 1.5 to 1.8x faster than the table; equal to a reserved address range (0.95 to 1.05x)
// a change of the memory map must throw this code away
```

## duckstation-053 — Peephole-specialize trivially decidable instructions

### Generic form
Before:
```text
function emit_branch_equal(e, a, b, target):
    e.load(1, a)
    e.load(2, b)
    e.compare(1, 2)
    e.jump_if_equal(target)
```
After:
```text
function emit_branch_equal(e, a, b, target):
    if a == b:                           // the same register on both sides: always taken
        e.jump(target)
        return
    e.load(1, a)
    e.load(2, b)
    e.compare(1, 2)
    e.jump_if_equal(target)
// counted: 1 instead of 4 instructions; code behind such a branch belongs to another block
```

## duckstation-055 — Return error codes from slow-path helpers so the fast path stores no context

### Generic form
Before:
```text
function access(m, addr, pc):            // the generated code passes pc and stores it each time
    m.current_pc = pc                    // only a fault will ever look at it
    v = load_checked(m, addr)
    if v == FAULT:
        raise(m, m.current_pc)
        return 0
    return v
```
After:
```text
function access(m, addr):                // returns the error; knows nothing about the caller
    return load_checked(m, addr)
function emitted_code(m, addr):          // pc is a constant in this copy of the code
    v = access(m, addr)
    if v == FAULT:                       // out of line; the value needs a spare bit or a second result
        raise(m, PC_HERE)
        return 0
    return v
// counted, one fault in 1,000 accesses: 0 stores of the position instead of 1,000
```

## duckstation-057 — Spend registers carefully around calls

### Generic form
Before:
```text
function emit_calls(e, cached, helpers): // cached: registers that a call may overwrite, all in use
    for h in helpers:
        for r in cached:
            e.push(r)
        e.call(h)
        for i in 0..length(cached):
            e.pop(cached[length(cached) - 1 - i])
```
After:
```text
function emit_calls(e, cached, helpers):
    if length(helpers) == 0:
        return
    for r in cached:
        e.store_home(r)                  // to its place in the guest's state, once
    for h in helpers:
        e.call(h)                        // helpers may read the state, but must not change these values
    for r in cached:
        e.load_home(r)                   // better: only when it is used again
// timed: 1.1 to 1.4x faster with 3 calls and 4 cached values
```

## duckstation-059 — Pass inputs and let the callee recompute derived values

### Generic form
Before:
```text
function emit_add(e, d, a, b):
    e.add(d, a, b)
    e.call(track_add, [d, a, b])         // the result travels along, three registers stay in use
function track_add(shadow, result, a, b):
    shadow.sum = shadow.sum ^ result ^ (a & b)
```
After:
```text
function emit_add(e, d, a, b):           // d may be a or b: the hook runs before they are overwritten
    e.call(track_add, [a, b])
    e.add(d, a, b)
function track_add(shadow, a, b):
    shadow.sum = shadow.sum ^ u32(a + b) ^ (a & b)
// counted: 2 instead of 3 values are moved for each call
// only when the result is cheap to compute again
```

## duckstation-060 — Keep a sorted linked list when reschedules move items only a little

### Generic form
Before:
```text
each step:
    for every component: if component.due(now): run it
```
After:
```text
events = linked list sorted by deadline
loop:
    e = head; run until e.deadline; fire(e)
    e.deadline = new_deadline
    walk from e's old position to its new one; relink
// pays for few events that move only a place or two
```

## duckstation-061 — Use plain function pointers with a context pointer instead of std::function

### Generic form
Before:
```text
handler: boxed closure with captured state   // allocation, call through a vtable
handler(x)
```
After:
```text
handler: { fn: plain function pointer, context: pointer }
handler.fn(handler.context, x)               // one indirect call, no allocation
// about 1.2x per call; still far slower than a call the compiler can inline
```

## duckstation-062 — Compute the exact next wake-up instead of polling on a short interval

### Generic form
Before:
```text
function next_event(timer):
    return 512                               // "ask again soon": 99 of 100 wake-ups do nothing
function run_until(timer, end):
    now = 0
    while now < end:
        d = min(next_event(timer), end - now)
        now += d
        advance(timer, d)
```
After:
```text
function next_event(timer):                  // cycles until the next interrupt can happen
    left = timer.target - timer.count
    if left <= 0:                            // past the target: it must wrap first
        left += timer.period
    return left
function run_until(timer, end):
    now = 0
    while now < end:
        d = min(next_event(timer), end - now)
        now += d
        advance(timer, d)
// 70-80x less scheduler time with one interrupt in 100 polls
// a write to count, target or mode must compute the event again
```

## duckstation-063 — Use coarse time slices by default and fine ones only when needed

### Generic form
Before:
```text
function run(a, b, end):
    t = 0
    while t < end:
        t += FINE                        // always short, for the few programs that need it
        run_until(a, t)
        run_until(b, t)
```
After:
```text
function run(a, b, end):
    t = 0
    while t < end:
        slice = COARSE
        if t < b.fine_until:             // set when a and b talk to each other: t + FINE_FOR
            slice = FINE
        t = min(t + slice, end)
        b.wake_early = false             // a write from a to b sets it, and ends the slice of a
        t = run_until_or_wake(a, b, t)   // returns the time that a has reached
        run_until(b, t)
// counted, the units talk every 700 steps: 12,202 instead of 93,706 switches, and a message is seen
// no later than before
// b must be able to ask for fine slices as well, when it waits for a
```

## duckstation-066 — Pad buffers with history so boundary checks disappear

### Generic form
Before:
```text
for i in 0..n:
    y[i] = 0
    for j in 0..taps:
        k = i - (taps - 1) + j
        if k < 0: v = hist[k + taps - 1]
        else: v = x[k]
        y[i] += c[j] * v
hist = last(hist, x, taps - 1)
```
After:
```text
# buf holds taps - 1 old samples, then room for a block
for i in 0..n: buf[taps - 1 + i] = x[i]
for i in 0..n:
    y[i] = 0
    for j in 0..taps:
        y[i] += c[j] * buf[i + j]
for j in 0..taps - 1: buf[j] = buf[n + j]
```

## duckstation-068 — Hoist rarely true or invariant work out of the inner loop

### Generic form
Before:
```text
for k in 0..blocks:
    first = (k == 0)
    a = special(k) if first else load(k)
    out[k] = combine(a, k)
```
After:
```text
if blocks > 0: out[0] = combine(special(0), 0)
for k in 1..blocks:
    out[k] = combine(load(k), k)
```

## duckstation-070 — Convert every primitive type to triangles so draws batch together

### Generic form
Before:
```text
function add_shape(q, s):
    if q.kind != s.kind:                 // points, lines, strips, triangles: a draw call for each
        flush(q)
        q.kind = s.kind
    extend(q.vertices, s.vertices)
```
After:
```text
function add_shape(q, s):                // everything becomes triangles
    v = s.vertices
    if s.kind == LINE:                   // a thin rectangle of 2 triangles
        e = across(v[0], v[1])           // half a pixel at a right angle to the line
        a = plus(v[0], e)
        b = minus(v[0], e)
        c = plus(v[1], e)
        d = minus(v[1], e)
        extend(q.vertices, [a, b, c, c, b, d])
    else if s.kind == STRIP:
        for i in 2..len(v):
            if i % 2 == 0:
                extend(q.vertices, [v[i - 2], v[i - 1], v[i]])
            else:
                extend(q.vertices, [v[i - 1], v[i - 2], v[i]])       // keeps the facing side
    else:
        extend(q.vertices, v)
// counted, shapes of 3 kinds in random order: 1 draw call instead of 346
// lines can differ by a pixel from what the hardware draws; more vertices: see flycast-145
```

## duckstation-072 — Specialize shaders and vertex formats to the features actually enabled

### Generic form
Before:
```text
LAYOUT = ["position", "colour", "uv", "limits"]          // 12 + 4 + 8 + 8 bytes for every vertex
function pixel(v, texture, options):     // one shader for all
    c = v.colour
    if options.textured:
        u = v.uv
        if options.clamped:
            u = min(max(u, v.limits[0]), v.limits[1])
        c = c * texture.at(u)
    return c
```
After:
```text
function layout(f):                      // f: what this pipeline needs, known when it is made
    out = ["position", "colour"]
    if f.textured:
        append(out, "uv")
    if f.textured and f.clamped:
        append(out, "limits")
    return out
function shader(f):                      // text for the compiler: only the lines that count
    if not f.textured:
        return "return v.colour"
    if not f.clamped:
        return "return v.colour * texture.at(v.uv)"
    return "return v.colour * texture.at(min(max(v.uv, v.limits[0]), v.limits[1]))"
// computed: 16 or 24 instead of 32 bytes for a vertex, no tests and no unused reads
// each variant is a compilation: make only those that occur, before they are needed
```

## duckstation-074 — Keep upload/download buffers persistently mapped

### Generic form
Before:
```text
function upload(b, at, data):
    p = b.map()                          // a call of the driver; it may wait for the GPU
    p[at..at + length(data)] = data
    b.unmap()
```
After:
```text
function on_create(b):
    b.p = b.map()                        // stays mapped until the buffer is destroyed
function upload(b, at, data):            // the caller knows that the GPU does not use this range now
    b.p[at..at + length(data)] = data
    if not b.coherent:
        first = floor(at / b.unit) * b.unit      // whole units, as the driver demands
        end = min(ceil((at + length(data)) / b.unit) * b.unit, b.size)
        b.flush(first, end - first)      // only what was written
// measured with memory shared between two views on Windows, not with a GPU: 259 to 371 times as fast for 256 bytes, 50 to 58 for 4 KB, 10 to 13 for 64 KB, 8.2 to 9.3 for 1 MB
```

## duckstation-077 — Allocate immutable texture storage

### Generic form
Before:
```text
function make_texture(gpu, w, h, levels):
    t = gpu.create()
    for i in 0..levels:                  // any size could follow: the driver checks at each use whether all fit
        gpu.define_level(t, i, max(w >> i, 1), max(h >> i, 1), "rgba8")
    return t
```
After:
```text
function make_texture(gpu, w, h, levels):        // levels: at most 1 + floor(log2(max(w, h)))
    t = gpu.create()
    gpu.reserve(t, levels, "rgba8", w, h)        // size and format can never change: checked once
    return t
// counted: 1 call instead of one for each level, and no check at each use
// another size needs a new texture
```

## duckstation-078 — Defer destroying GPU objects until the frame's fence passes

### Generic form
Before:
```text
function destroy(gpu, object):
    wait_until_idle(gpu)
    free_object(gpu, object)
```
After:
```text
function destroy(gpu, object):
    append(gpu.frames[gpu.current].dead, object)    // work of this frame may still use it
function begin_frame(gpu):
    gpu.current = (gpu.current + 1) % FRAMES
    f = gpu.frames[gpu.current]
    wait_for_fence(gpu, f.fence)         // already passed unless the processor is FRAMES ahead
    for object in f.dead:
        free_object(gpu, object)
    f.dead = []
function shut_down(gpu):                 // the lists of all frames are freed here
    wait_until_idle(gpu)
    for f in gpu.frames:
        for object in f.dead:
            free_object(gpu, object)
        f.dead = []
// simulated, 500 frames with one object destroyed in each: 1 instead of 500 waits for the graphics
// processor
// memory comes back some frames later: when it runs out, wait after all
```

## duckstation-079 — Convert pixel formats with SIMD directly into mapped memory

### Generic form
Before:
```text
function present(src, stride):               // 15-bit pixels, red in the low bits
    for i in 0..len(src):
        staging[i] = swap_red_blue(src[i])   // one pixel at a time
    mapped = map_texture()
    copy_words(mapped, staging, len(src))
    unmap_texture()
```
After:
```text
function present(src):
    out = map_texture()                      // write only: never read from it
    i = 0
    while i + 8 <= len(src):
        v = load8(src, i)                    // 8 lanes of 16 bits
        store8(out, i, lanes(v, "((x & 31) << 11) | ((x & 992) << 1) | ((x >> 10) & 31)"))
        i += 8
    while i < len(src):
        out[i] = swap_red_blue(src[i])
        i += 1
    unmap_texture()
// 2.4x, native build 28x, for 65,536 pixels in normal memory
// the texture row must have the same width as src here; otherwise convert row by row
```

## duckstation-080 — Offload heavy consumers through a single-producer ring buffer

### Generic form
Before:
```text
function on_command(q, c):
    lock(q.mutex)
    append(q.list, c)
    unlock(q.mutex)
    signal(q.wake)                       // a call to the system for each small command
```
After:
```text
function on_command(q, c):               // one producer; q.ring: SIZE entries; read, write count up
    while q.write - load(q.read) == SIZE:
        wake_consumer(q)
        cpu_relax()                      // full: the consumer is behind
    q.ring[q.write % SIZE] = c
    store(q.write, q.write + 1)          // only after the entry is complete
    if q.write - load(q.read) >= BATCH:
        wake_consumer(q)
function flush(q):                       // at the end of a frame, or before waiting for a result
    wake_consumer(q)
function wake_consumer(q):
    if load(q.sleeping) and swap(q.sleeping, false):
        post(q.semaphore)
function consumer(q):
    while not load(q.stop):
        while load(q.write) != q.read:
            execute(q.ring[q.read % SIZE])
            store(q.read, q.read + 1)
        store(q.sleeping, true)
        if load(q.write) != q.read and swap(q.sleeping, false):
            continue                     // something came in between
        take(q.semaphore)
// simulated, 3,000 random schedules with a ring of 4 entries: all in order, none lost, no thread
// left asleep; at most 1 wake-up for each BATCH of commands or flush
// all of it with full ordering: "sleeping" must be visible before write is read again
```

## duckstation-082 — Hold locks only for the hand-off, and skip them when there is nothing to take

### Generic form
Before:
```text
function run_posted(q):                      // consumer, every frame
    loop:
        lock(q.mutex)                        // once per item, and once when there is none
        f = none
        if len(q.items) > 0:
            f = pop_front(q.items)
        unlock(q.mutex)
        if f == none:
            return
        f()
```
After:
```text
private = []                                 // keeps its memory from frame to frame
function post(q, f):
    lock(q.mutex)
    append(q.items, f)
    store_release(q.count, len(q.items))
    unlock(q.mutex)
function run_posted(q):
    if load_acquire(q.count) == 0:           // a stale 0 only delays an item by one frame
        return
    lock(q.mutex)
    spare = private
    private = q.items                        // swap: the lock is held for a few stores
    q.items = spare
    store_release(q.count, 0)
    unlock(q.mutex)
    for f in private:                        // f may post again: it runs in the next frame
        f()
    clear(private)
// 10x or more for an empty queue, 1.5x for 1 item, 6x for 16
// differs: an item posted by f runs in the next frame, not in this one
```

## duckstation-083 — Use a condition variable rather than a pipe for in-process signaling

### Generic form
Before:
```text
function notify(q):
    write_pipe(q.out, 1)                 // two calls to the system for each message
function wait_for_message(q):
    read_pipe(q.in_end, 1)
```
After:
```text
function notify(q):
    lock(q.mutex)
    q.count += 1
    unlock(q.mutex)
    signal(q.cond)
function wait_for_message(q):
    lock(q.mutex)
    while q.count == 0:
        wait(q.cond, q.mutex)
    q.count -= 1                         // counts, like the bytes in the pipe
    unlock(q.mutex)
// timed, a round trip of two messages: 0.4 to 0.5 instead of 12 to 18 us; 11 to 15 instead of 11
// to 16 us if the peer works for 50 us first
// keep the pipe if the thread must wait for sockets at the same time
```

## duckstation-084 — Pace frames against absolute deadlines with precise sleeps

### Generic form
Before:
```text
function pace(p):
    left = p.last + PERIOD - now()
    if left > 0:
        sleep(left)                      // wakes up a little late each time
    p.last = now()                       // and the next frame starts from there: the delays add up
```
After:
```text
function pace(p):                        // p.next starts as now() + PERIOD
    t = now()
    if t > p.next + PERIOD * 4:
        p.next = t                       // far behind, e.g. after a pause: do not hurry to catch up
    else if t < p.next:
        sleep(p.next - t)
    p.next += PERIOD                     // a late frame shortens the next wait
// simulated, sleep wakes up 0 to 1 ms late, 60 per second: after 1 minute 0.3 ms late, not 1772 ms
// single frames still come up to 1 ms late: see duckstation-117; with vsync on, do not wait here at all
```

## duckstation-085 — Rate-limit synchronous device writes to changes plus a heartbeat

### Generic form
Before:
```text
function each_frame(d, value, now):
    send_to_device(d, value)             // 4 ms on a slow link, 60 times per second
```
After:
```text
function each_frame(d, value, now):      // d.sent starts as none
    if value == d.sent and now - d.sent_at < REFRESH:
        return
    send_to_device(d, value)
    d.sent = value
    d.sent_at = now                      // the refresh keeps the device from timing out
// simulated, a new value every 3 s: 62x fewer calls
// a device that was unplugged and came back needs d.sent = none
```

## duckstation-091 — Stop optimizing code that keeps changing

### Generic form
Before:
```text
function run_block(m, b):
    if b.code == none or not same_source(m, b):
        compile(m, b)                    // may be used once and then thrown away
    run_code(m, b)
```
After:
```text
function run_block(m, b):                // b.tries and b.first start as 0
    if b.given_up:
        interpret(m, b)
        return
    if b.code == none or not same_source(m, b):
        if m.frame - b.first > 100:
            b.first = m.frame
            b.tries = 0
        b.tries += 1
        if b.tries > 20:                 // changed 20 times within 100 frames
            b.given_up = true
            interpret(m, b)
            return
        compile(m, b)
    run_code(m, b)
// simulated, compile 500 steps, run 10, interpret 150: a block that changes before every run 151
// instead of 510 steps per run; one that switches between 3 versions: 151, where keeping old versions
// (melonds-091) needs 30
```

## duckstation-095 — Settle deferred bookkeeping only on the slow path

### Generic form
Before:
```text
function access(m, addr, cost):          // cost: cycles since the counter was last brought up to date
    m.cycles += cost                     // on every access, in case the slow way looks at it
    if is_ram(addr):
        return m.ram[addr]
    return device_read(m, addr)
```
After:
```text
function access(m, addr, cost):          // cost is a constant in the generated code
    if is_ram(addr):
        return m.ram[addr]
    m.cycles += cost                     // exact while the device looks at it
    v = device_read(m, addr)
    m.cycles -= cost                     // the end of the block adds everything at once
    return v
// counted, 2% of the accesses go to a device: 7.2x fewer updates of the counter
// differs by design: the caller now adds the cycles of the whole block at its end
```

## duckstation-098 — Order operations to keep fewer values live at once

### Generic form
Before:
```text
function emit_load_left(e, rt, address):         // merge a part of a word into rt
    value = e.temp()
    e.load_word(value, address)          // a call: what is held now must survive or is held after it
    shift = e.temp()
    mask = e.temp()
    e.shift_of(shift, address)
    e.mask_of(mask, shift)
    e.merge(rt, value, mask, shift)
    e.free(value, shift, mask)
```
After:
```text
function emit_load_left(e, rt, address):
    shift = e.temp()
    mask = e.temp()
    e.shift_of(shift, address)
    e.mask_of(mask, shift)
    e.bit_and(rt, rt, mask)              // the mask is used up before the load
    e.free(mask)
    value = e.temp()
    e.load_word(value, address)
    e.merge_shifted(rt, value, shift)
    e.free(value, shift)
// counted: 2 instead of 3 temporary registers at the worst moment
// if the load can fault, rt must be restored or changed only after it
```

## duckstation-099 — Two-level sparse table with pre-biased pointers

### Generic form
Before:
```text
map = new HashMap
lookup(key): return map.get(key) or NONE
```
After:
```text
# start: every root entry points to one shared, read-only EMPTY leaf
bias(leaf, high): return address(leaf) - high * LEAF_SIZE * ENTRY
for h in 0..ROOT_SIZE: root[h] = bias(EMPTY, h)
insert(key, value):
  h = key >> LEAF_BITS
  if root[h] == bias(EMPTY, h): root[h] = bias(newZeroedLeaf(), h)
  store(root[h] + key * ENTRY, value)
lookup(key):                       # shift, two loads, no mask
  return load(root[key >> LEAF_BITS] + key * ENTRY)
```

## duckstation-100 — Invalidate caches on rollback instead of discarding them

### Generic form
Before:
```text
function on_restore(blocks):
    for pc in keys(blocks):
        remove(blocks, pc)                   // every block is compiled again
function get_block(blocks, ram, pc):
    if not has(blocks, pc):
        blocks[pc] = {src: ram[pc..pc + SIZE], code: compile(ram[pc..pc + SIZE])}
    return blocks[pc].code
```
After:
```text
function on_restore(blocks):
    for pc in keys(blocks):
        blocks[pc].valid = false
function get_block(blocks, ram, pc):
    if has(blocks, pc):
        b = blocks[pc]
        if not b.valid:
            b.valid = same(b.src, ram[pc..pc + SIZE])
        if b.valid:
            return b.code
    blocks[pc] = {src: ram[pc..pc + SIZE], code: compile(ram[pc..pc + SIZE]), valid: true}
    return blocks[pc].code
// comparing 128 source bytes ran 18-21x faster than a very cheap compile, hashing them 5-7x
// a real compiler costs far more; keeping the source needs SIZE extra bytes per block, a hash needs 8
```

## duckstation-101 — Decode addresses with masks instead of a switch

### Generic form
Before:
```text
function word_index(addr):           // unsigned 32-bit address
    p = addr & 0x1FFFFFFF
    if (addr >> 24) in [0x00, 0x80, 0xA0]:
        if p < 0x800000: return (p mod 0x200000) >> 2
    else if (addr >> 24) in [0x1F, 0x9F]:
        if p >= 0x1F800000 and p <= 0x1F8003FF: return 0x80000 + ((p - 0x1F800000) >> 2)
    return none
```
After:
```text
function word_index(addr):
    p = addr & 0x1FFFFFFF            // drops the mirror bits
    if (p & ~0x3FF) == 0x1F800000: return 0x80000 + ((p & 0x3FF) >> 2)     // 1 KB region
    if p < 0x800000: return (p & 0x1FFFFF) >> 2                            // 2 MB, mirrored
    return none
// 1.2-2.3x; regions must be aligned powers of two
// here it also accepts mirrors that the switch left out (0x20..., 0xBF...)
```

## duckstation-102 — Remove dead fields from per-element structs

### Generic form
Before:
```text
struct Entry {key: 32 bits, value: 32 bits, hits: 64 bits, last_frame: 64 bits, debug_id: 64 bits}
s = 0
for e in entries: s += e.key + e.value       // two entries per cache line
```
After:
```text
struct Entry {key: 32 bits, value: 32 bits}  // nobody read the other three
s = 0
for e in entries: s += e.key + e.value       // eight per cache line
// 32 to 8 bytes: 1.4-3.2x for 100 entries, 1.7-4x for 10,000, 3.1-4.5x for 1,000,000
```

## duckstation-103 — Specialize hot loops with templates, but limit how many variants you create

### Generic form
Before:
```text
function draw(dst, src, s):              // LOOPS: 9 * 5 * 2 * 2 * 2 = 360 copies, one for every setting
    LOOPS[s.texture][s.blend][s.dither][s.mask][s.tint](dst, src)
```
After:
```text
function pixel_loop(dst, src, s, textured, blended):     // compiled 4 times: the last two are constants
    for i in 0..length(dst):
        if s.mask and dst[i] >= 32768:
            continue
        v = src[i]
        if textured:
            v = texel(s.texture, v)      // tells the 8 kinds of texture apart at run time
        if s.tint:
            v = v >> 1
        if blended:
            v = mix(s.blend, dst[i], v)  // and the 4 kinds of blending
        if s.dither:
            v = v ^ (i & 1)
        dst[i] = v
function draw(dst, src, s):
    LOOPS[s.texture > 0][s.blend > 0](dst, src, s)
// computed: 4 instead of 360 copies in the instruction cache and in the build
// not measured: keep a setting as a constant only if its test in the innermost loop shows in a measurement
```

## duckstation-105 — Mark leaf classes final so calls can be devirtualized

### Generic form
Before:
```text
class_open = {sample: read_sample}       // others may extend it, so each call looks the function up
function read_sample(v):
    return v.data[v.at & 7]
function mix(voices, n):
    s = 0
    for v in voices:
        for i in 0..n:
            s += v.type.sample(v)
            v.at += 1
    return s
```
After:
```text
function mix(voices, n):                 // class marked final: the compiler knows the function
    s = 0
    for v in voices:
        for i in 0..n:
            s += v.data[v.at & 7]        // and puts its body here
            v.at += 1
    return s
// timed with reader and handler marked: 4.2 to 6.5x faster
// calls through a base class stay slow unless the compiler can see the real type
```

## duckstation-106 — Make hot-path assertions debug-only and force-inline only in release builds

### Generic form
Before:
```text
define FORCE_INLINE = always_inline        # all builds
```
After:
```text
if build == RELEASE:
    define FORCE_INLINE = always_inline
else:
    define FORCE_INLINE = (nothing)
```

## duckstation-108 — Use clear commands for solid fills instead of drawing

### Generic form
Before:
```text
function fill(gpu, r, colour):
    gpu.bind_pipeline(gpu.fill_pipeline)
    gpu.push(colour)
    gpu.set_scissor(r)
    gpu.draw(0, 3)
```
After:
```text
function fill(gpu, r, colour):
    if r.wraps or r.every_second_line or r.keeps_marked_pixels:
        gpu.bind_pipeline(gpu.fill_pipeline)     // needs a decision for each pixel
        gpu.push(colour)
        gpu.set_scissor(r)
        gpu.draw(0, 3)
    else:
        gpu.clear_rectangles(colour, [r])        // inside the pass; no shader runs
// counted: 1 call instead of 4 and no change of pipeline for the draws around it
```

## duckstation-109 — Handle edge cases on the GPU instead of reading data back to the CPU

### Generic form
Before:
```text
function copy_rect(gpu, r):              // in a memory of W x H pixels whose edges wrap around
    if r.to_x + r.w > W or r.to_y + r.h > H or r.from_x + r.w > W or r.from_y + r.h > H:
        m = gpu.read_back()              // waits; everything crosses the bus twice
        old = copy_of(m)
        for y in 0..r.h:
            for x in 0..r.w:
                to = ((r.to_y + y) & (H - 1)) * W + ((r.to_x + x) & (W - 1))
                m[to] = old[((r.from_y + y) & (H - 1)) * W + ((r.from_x + x) & (W - 1))]
        gpu.write(m)
    else:
        gpu.draw(r, inside)
```
After:
```text
function copy_rect(gpu, r):              // W and H are powers of two
    if r.to_x + r.w > W or r.to_y + r.h > H or r.from_x + r.w > W or r.from_y + r.h > H:
        gpu.draw({to_x: 0, to_y: 0, w: W, h: H, rect: r}, wrapped)       // over the whole memory
    else:
        gpu.draw(r, inside)
function wrapped(old, r, px, py):        // in the shader; old: a copy if source and target can overlap
    dx = (px - r.to_x) & (W - 1)         // distance from the corner, around the edge
    dy = (py - r.to_y) & (H - 1)
    if dx >= r.w or dy >= r.h:
        return none                      // leave this pixel as it is
    return old.at((r.from_x + dx) & (W - 1), (r.from_y + dy) & (H - 1))
// counted: no read-back for rectangles that wrap; the variant without the test stays for all others
```

## duckstation-111 — Give the shader compiler what it needs to know

### Generic form
Before:
```text
function make_pixel_shader(f):
    return [
        "buffer table",
        "loop i < count",                // a number that the compiler does not know
        "if uses_mask and alpha == 0: discard",
        "return colour"]
```
After:
```text
function make_pixel_shader(f):           // f: what is known when the pipeline is made
    out = []
    append(out, "readonly restrict buffer table")        // no write can change it: values may stay in registers
    append(out, "unroll loop i < " + f.count)
    if f.uses_mask:
        append(out, "if alpha == 0: discard")    // its mere presence can move the depth test behind the shader
    append(out, "return colour")
    return out
// simulated, 4 layers of which the nearest comes first: 1 instead of 4 shaded pixels where nothing is discarded
```

## duckstation-115 — Shorten the presentation queue to cut latency

### Generic form
Before:
```text
function open_display(gpu):
    n = gpu.fewest_images + 1            // one more, so that there is always a free one
    return gpu.create_chain({images: n, frames_ahead: n - 1})
```
After:
```text
function open_display(gpu):              // for a program that is paced by its own clock
    n = max(gpu.fewest_images, 2)
    return gpu.create_chain({images: n, frames_ahead: 1})        // at most one finished frame waits
// simulated at 60 Hz: a new input is seen after 33 instead of 50 ms
// a frame that takes longer than one period now shows at once as a stutter: keep three images if that is common
```

## duckstation-117 — Hit precise deadlines by sleeping first and spinning at the end

### Generic form
Before:
```text
function wait_until(t):
    left = t - now()
    if left > 0:
        sleep(left)
```
After:
```text
function wait_until(t):
    left = t - now() - SPIN              // SPIN: a little more than sleep is usually late, e.g. 1 ms
    if left > 0:
        sleep(left)
    while now() < t:                     // a clock that never jumps back
        cpu_relax()
// simulated, sleep wakes up 0 to 1 ms late: 0.000 ms late on average instead of 0.46, for 0.5 ms of
// spinning each time; errors do not add up either way, that is duckstation-084
```

## duckstation-118 — Keep a parallel CPU replica of GPU-side state to avoid readbacks

### Generic form
Before:
```text
function run(gpu, command):
    gpu.queue(command)
function read_pixel(gpu, x, y):
    return gpu.read_back(x, y)           // waits for the whole queue, then starts it anew
```
After:
```text
function run(gpu, twin, command):        // twin: a simple renderer on another processor core
    gpu.queue(command)                   // the picture that is shown, in high quality
    twin.queue(command)                  // the same at the original size
function read_pixel(gpu, twin, x, y):
    twin.wait_until_done()               // only for work that is still in its own queue
    return twin.at(x, y)
// counted: no read-back instead of one for each read; costs a core
// both must follow the same rules, or the program sees other values than the user
```

## duckstation-119 — Read ahead into a ring buffer on a background thread

### Generic form
Before:
```text
function get_block(r, b):
    return read_file_block(r.file, b)
```
After:
```text
function get_block(r, b):                // b is below r.total; one consumer
    lock(r.mutex)
    if r.first != b:                     // a jump: what was read ahead is useless
        r.first = b
        r.gen += 1
        clear(r.ready)
        signal(r.room)
    while len(r.ready) == 0:
        wait(r.filled, r.mutex)
    data = pop_front(r.ready)
    r.first += 1                         // block number of r.ready[0]
    signal(r.room)
    unlock(r.mutex)
    return data
function reader(r):                      // the thread that reads ahead, up to AHEAD blocks
    lock(r.mutex)
    while not r.stopping:                // set under the mutex, then signal room
        b = r.first + len(r.ready)
        if len(r.ready) == AHEAD or b >= r.total:
            wait(r.room, r.mutex)
            continue
        gen = r.gen
        unlock(r.mutex)
        data = read_file_block(r.file, b)    // without the lock
        lock(r.mutex)
        if r.gen == gen:                 // else the consumer has jumped meanwhile
            append(r.ready, data)
            signal(r.filled)
    unlock(r.mutex)
// simulated: 63% of the blocks were ready at once although one read in five jumped
// random reads: each one starts reads that nobody needs
```

## duckstation-120 — Preload the whole working set into RAM when it fits

### Generic form
Before:
```text
function read_block(image, i):
    return unpack(image.file.read(i))    // from the disk, at a time that suits nobody
```
After:
```text
function open_image(image, progress):
    if image.size > free_memory() / 2:
        return                           // as before
    image.blocks = zeros(image.count)
    for i in 0..image.count:
        image.blocks[i] = unpack(image.file.read(i))
        progress(i + 1, image.count)     // the user sees what is going on
function read_block(image, i):
    if image.blocks != none:
        return image.blocks[i]
    return unpack(image.file.read(i))
// counted for 1,000 blocks read 3 times: 1,000 instead of 3,000 reads, all of them before the start
// a waste if only a small part is ever used
```

## duckstation-121 — Turn off integrity checks and decoding you don't use

### Generic form
Before:
```text
function read_block(file, i):
    b = unpack(file.read(i))
    if checksum(b) != file.sums[i]:
        fail("damaged block")
    b.extra = unpack_extra(file, i)      // nobody uses it
    return b
```
After:
```text
function read_block(file, i):            // for data that was checked when it arrived
    return unpack(file.read(i))
function check_file(file):               // on demand, or once after copying
    for i in 0..file.count:
        if checksum(unpack(file.read(i))) != file.sums[i]:
            return i
    return none
// measured for blocks of 2,352 bytes with simple unpacking and CRC-32: 9.0x over a check byte by byte,
// 2.8-7.0x over one with 8 bytes at a time; next to a real decompressor the check weighs less
// damaged data now goes on into the program: not for data from outside
```

## duckstation-123 — Compress as a stream, not as a buffer-then-compress pass

### Generic form
Before:
```text
function save_state(path, parts):
    all = []
    for p in parts:
        extend(all, serialize(p))        // everything once in memory
    write_file(path, compress(all))      // and once more compressed
```
After:
```text
function save_state(path, parts):
    f = create_file(path + ".tmp")
    c = open_compressor(f)               // buffers of fixed size; writes when one is full
    for p in parts:
        write(c, serialize(p))
    finish(c)                            // the last block; without it the file cannot be read
    close(f)
    rename(path + ".tmp", path)          // a failure halfway leaves the old file as it was
// counted, a state of 3.2 MB in 16 parts: at most 0.5 instead of 3.9 MB of buffers, and one pass
// instead of three
```

## duckstation-125 — Leave large, rarely changing data out of frequent snapshots

### Generic form
Before:
```text
function save(ring, frame, state):           // state = small registers + a large blob
    slot = ring[frame % len(ring)]
    slot.small = copy(state.small)
    slot.blob = copy(state.blob)
```
After:
```text
function save(ring, frame, state):
    slot = ring[frame % len(ring)]
    slot.small = copy(state.small)
    slot.has_blob = (state.blob_changed_at == frame)
    if slot.has_blob: slot.blob = copy(state.blob)
// restore must take the blob from the newest slot at or before the target that has one,
// so keep one full copy from before the oldest slot
// 5-6x with a 4 KB blob, over 2,000x with 1 MB, both unchanged; a tie (0.9-1.0x) when it changes every frame
```

## duckstation-126 — Size auxiliary output to what's displayed, not to the source resolution

### Generic form
Before:
```text
function thumbnail(scene, w, h, step):       // full size: w * step by h * step
    full = array(w * step * h * step)
    for y in 0..h * step:
        for x in 0..w * step:
            full[y * w * step + x] = render_pixel(scene, x, y)
    out = array(w * h)
    for y in 0..h:
        for x in 0..w:
            out[y * w + x] = full[y * step * w * step + x * step]
    return out
```
After:
```text
function thumbnail(scene, w, h, step):
    out = array(w * h)
    for y in 0..h:
        for x in 0..w:
            out[y * w + x] = render_pixel(scene, x * step, y * step)
    return out
// 16x for step 4 (1024x768 shown at 256x192): the cost follows the target size
// equal to point sampling; a filtered downscale of the full image looks smoother
```

## duckstation-127 — Build asset tables only from what the code actually references

### Generic form
Before:
```text
function glyphs():
    return [{first: 0xE000, last: 0xF8FF}]       // 6,400 icons, 60 of them used
```
After:
```text
function glyph_ranges(texts):            // at build time, over all sources and translations
    used = []
    for t in texts:
        for c in t:
            if c >= FIRST_ICON:
                append(used, c)
    sort_unique(used)
    out = []
    for c in used:
        if len(out) > 0 and out[len(out) - 1].last == c - 1:
            out[len(out) - 1].last = c
        else:
            append(out, {first: c, last: c})
    return out
// counted: 52 symbols in 43 ranges instead of 6,400
// text that arrives at run time is not in it: add its symbols by hand
```

## duckstation-130 — Dispatch through a two-level table of code pointers and link blocks directly

### Generic form
Before:
```text
code = hash_map.find(address)
if code is missing: code = translate(address)
```
After:
```text
// first level by the high bits, second level by the low bits
// address ranges without code all share one default table of COMPILE entries
sub  = level1[address >> HIGH_SHIFT]
code = sub[(address >> ALIGN_BITS) & SUB_MASK]
if code == COMPILE: code = translate(address)      // gives the range its own table
// jumps with a fixed target can be patched to go straight to the target block
```

## duckstation-132 — Map the same memory twice to drop software write checks

### Generic form
Before:
```text
function write(m, a, v):                 // stores of the program and of trusted code
    if m.is_code[a >> 12]:               // tested for every store
        discard_code(m, a >> 12)
    m.memory[a] = v
```
After:
```text
function setup(m, shared, size):         // the same memory at two addresses
    m.guarded = map_view(shared, size)
    m.open = map_view(shared, size)
function code_was_compiled(m, page):
    protect(m.guarded, page, READ_ONLY)
function write(m, a, v):                 // stores of the program
    store_to(m.guarded, a, v)            // no test: the processor traps
function on_fault(m, a):                 // then the store is repeated
    discard_code(m, a >> 12)
    protect(m.guarded, a >> 12, READ_WRITE)
function write_trusted(m, a, v):         // loaders and debuggers; tell discard_code if it matters
    store_to(m.open, a, v)               // never traps
// simulated, 10,000 stores and code compiled twice in a page that is written: 2 faults instead of
// 10,000 tests
```

## duckstation-135 — Liveness-driven register allocation with constant propagation in a block compiler

### Generic form
Before:
```text
function write_backs(block):             // stores after each instruction whose result is in a register
    out = []
    for k in 0..length(block):
        append(out, [k, block[k].d])
    return out
```
After:
```text
function write_backs(block):             // backwards: is the value replaced before anyone can see it?
    replaced = new_set()
    out = []
    for k in length(block) - 1..=0 step -1:
        i = block[k]
        if not has(replaced, i.d):
            append(out, [k, i.d])
        add(replaced, i.d)               // reads in the block use the host register, not the memory
        if i.can_leave:                  // an error or a call in i: all earlier results must be stored
            replaced = new_set()
    return out                           // last store first
// timed: 1.01 to 1.07x faster when only the stores go away
// where the instruction itself is dead, drop it as well (1.5 to 1.8x with many dead results)
```

## duckstation-138 — Reorder instructions to remove pipeline-hazard bookkeeping

### Generic form
Before:
```text
function translate_branch(e, branch, slot):      // slot: the instruction behind it, runs before the jump
    e.save_condition(branch)
    e.save_target(branch)
    e.emit(slot)
    e.jump_saved()
```
After:
```text
function translate_branch(e, branch, slot):
    if not slot.is_branch and not slot.can_fault and not (slot.writes in branch.reads):
        e.emit(slot)                     // same effect, and the branch is an ordinary one
        e.jump_direct(branch)
    else:
        e.save_condition(branch)
        e.save_target(branch)
        e.emit(slot)
        e.jump_saved()
// counted: 2 instead of 4 steps for each branch whose slot can move
// a branch that also writes a register must not write one that the slot uses
```

## duckstation-140 — Materialize a base register on first use, not up front

### Generic form
Before:
```text
function translate(code, out):
    emit(out, "load base")               // in every block, also if it never touches memory
    for op in code:
        if op.needs_base:
            emit(out, "use base " + op.name)
        else:
            emit(out, op.name)
```
After:
```text
function translate(code, out):
    loaded = false
    for op in code:
        if op.is_target:                 // can be reached by another way, without the load
            loaded = false
        if op.needs_base:
            if not loaded:
                emit(out, "load base")
                loaded = true
            emit(out, "use base " + op.name)
        else:
            emit(out, op.name)
        if op.may_change_base:           // a call, or a register that is reused
            loaded = false
// counted, half of 500 short blocks use no memory: no load in those, 276 instead of 500 loads in
// all
// a block with many calls or jump targets loads more often than once at the top would
```

## duckstation-141 — Don't optimize the pathological case; punt it to the slow path

### Generic form
Before:
```text
function plan(code, start):              // the instructions of one block and the pages to watch for changes
    ops = []
    pages = new_set()
    i = start
    repeat:
        append(ops, i)
        add(pages, i >> 10)
        if code[i].jump:
            append(ops, i + 1)           // the instruction behind a jump runs before the jump takes effect
            add(pages, (i + 1) >> 10)
            if code[i + 1].jump:         // hardly ever: one instruction at the first target runs as well
                append(ops, code[i].to)
                add(pages, code[i].to >> 10)     // a page anywhere: every write has to look at a list of pages
            return {ops: ops, pages: pages}
        i += 1
```
After:
```text
function plan(code, start):              // code ends with a jump and the instruction behind it
    i = start
    while not code[i].jump:
        i += 1
    if code[i + 1].jump:
        return none                      // not translated: the interpreter runs it
    return {first: start, end: i + 2}    // one range, and so are the pages to watch
// counted: two numbers for each block instead of a list of instructions and a set of pages
// check with real programs that the declined case is rare: there the interpreter does all the work
```

## duckstation-142 — Bake an indirection, not a value, when the value can change

### Generic form
Before:
```text
function emit_time(c, block):
    emit(c, "add constant", block.size * wait_time(block.pc))    // baked in
function on_wait_time_changed(cache, area):
    for b in cache.blocks:
        if b.area == area:
            discard(b)                   // compiled again at the next run
```
After:
```text
function emit_time(c, block):
    if may_change(block.area):
        emit(c, "load", place_of_wait_time(block.area))          // read on every run
        emit(c, "multiply", block.size)
        emit(c, "add result")
    else:
        emit(c, "add constant", block.size * wait_time(block.pc))
function on_wait_time_changed(cache, area):
    pass                                 // the code reads the new value by itself
// simulated, 100 blocks, changed after every 50 runs of each: 1.6x fewer steps; never changed: 0.9x
```

## duckstation-144 — Order struct fields so hot ones stay in short-offset range

### Generic form
Before:
```text
struct Context:
    header_parse_state, parameter_sets[...]   # cold, large
    big_tables[...]
    cur_x, cur_y, quant, neighbour_cache      # hot, at large offsets
```
After:
```text
struct Context:
    cur_x, cur_y, quant, neighbour_cache      # hot, small offsets
    ...
    header_parse_state, parameter_sets[...]   # cold
    big_tables[...]
```

## duckstation-151 — Transpose a matrix so inner products read contiguously, then use multiply-add pairs

### Generic form
Before:
```text
for y in 0..8:
    for x in 0..8:
        s = 0
        for z in 0..8: s += block[8 * y + z] * m[8 * z + x]     // walks down a column of m
        out[8 * y + x] = s
```
After:
```text
// mt: m transposed, prepared once. 16-bit inputs, 32-bit sums
for y in 0..8:
    row = load(block, 8 * y, 8)
    for x in 0..8:
        pairs = multiply_add_pairs(row, load(mt, 8 * x, 8))      // 8 products, 4 sums
        out[8 * y + x] = sum_lanes(pairs)
// 5.3x with 128-bit vectors, 1.4x where the compiler vectorises the column loop
// computing all 8 outputs of a row together avoids the sum across lanes: 1.6-3.5x faster still
```

## duckstation-152 — Vectorize per-pixel color conversion with fixed-point lanes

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
for each block of 8 pixels (16 input bytes):
    Y = even bytes widened to 16-bit lanes - 16
    U, V = odd bytes widened, each duplicated to its 2 pixels, - 128
    R = (pairwise_multiply_add((Y,V), (298,409)) + 128) >> 8   // 32-bit lanes
    B = (pairwise_multiply_add((Y,U), (298,516)) + 128) >> 8
    G = (pairwise_multiply_add((Y,U), (298,-100)) - 208*V + 128) >> 8
    R, G, B = saturating narrow to bytes                       // branch-free clamp
    interleave R, G, B, 255 into 8 RGBA pixels and store
scalar loop for the tail
```

## duckstation-153 — Repack pixel formats with byte shuffles

### Generic form
Before:
```text
for i in 0..n:
    out[3*i] = in[4*i];  out[3*i+1] = in[4*i+1];  out[3*i+2] = in[4*i+2]
```
After:
```text
PACK = [0,1,2, 4,5,6, 8,9,10, 12,13,14, zero,zero,zero,zero]
while 16 pixels remain:
    a, b, c, d = load 4 vectors of 16 bytes;  shuffle each with PACK    // 12 useful bytes each
    store  a or (b moved up 12 bytes)
    store  (b moved down 4 bytes) or (c moved up 8 bytes)
    store  (c moved down 8 bytes) or (d moved up 4 bytes)
finish the last n mod 16 pixels one by one
// a compiler targeting a CPU with byte shuffles may already do this; large gain in a plain x86-64 build
```

## duckstation-154 — Vector main loop plus scalar tail for fills

### Generic form
Before:
```text
function fill_row(row, x, width, value):     // the row wraps at 1024
    for i in 0..width: row[(x + i) % 1024] = value
```
After:
```text
function fill_row(row, x, width, value):
    if x + width > 1024: return fill_wrapped(row, x, width, value)   // rare: the loop above
    v = fill(8, value)
    i = 0
    while i + 8 <= width:
        store(row, x + i, v)
        i += 8
    while i < width:
        row[x + i] = value
        i += 1
// 1.1-1.2x for 4 pixels, 1.4-2.3x for 30
// 1.0x for 1,000 pixels here: with a power-of-two size the compiler split the loop at the wrap by itself
```

## duckstation-155 — Drop known-zero taps and vectorize the FIR

### Generic form
Before:
```text
for x in 0..n:
  sum = 0
  for k in 0..T:
    sum += s[x + k] * weight[k]     # many weights are 0
  out[x] = sum
```
After:
```text
# once per filter
m = 0
for k in 0..T:
  if weight[k] != 0:
    offset[m] = k;  w[m] = weight[k];  m += 1

for x in 0..n:
  sum = 0
  for j in 0..m:
    sum += s[x + offset[j]] * w[j]
  out[x] = sum
# exact for integers; floats need finite samples
# measured on a 39-tap half-band filter with 1,024 outputs and more:
# only 0.7 to 1.05x of the full loop the compiler vectorises
```

## duckstation-156 — Compile hot kernels per ISA and pick one at startup

### Generic form
Before:
```text
sum = 0
for i in 0..64:
    sum += abs(coef[i])                    # scalar, branch or mask per element
```
After:
```text
template SUM_ABS(lanes, ABS):
    acc = 0
    for each vector v of coef: acc = saturating_add(acc, ABS(v))
    return horizontal_sum(acc)
sum_abs_v1 = SUM_ABS(4,  abs_via_max_of_negation)
sum_abs_v2 = SUM_ABS(8,  abs_via_max_of_negation)
sum_abs_v3 = SUM_ABS(8,  native_abs)       # newest set has the instruction
```

### liquid-dsp 2cfdd4490 2026-06-27 · `src/core/src/runtime.c` · `liquid_runtime_supported_x86`
Signal: SIMD code paths selected purely by compile-time macros, with no runtime query of the processor's supported instruction set extensions.
Source: https://github.com/jgaeddert/liquid-dsp/commit/2cfdd4490 (MIT)
Before:
```c
/* no runtime detection: SIMD path chosen only at build time */
#if HAVE_AVX
    /* compiled AVX kernel used unconditionally */
#elif HAVE_SSE
    /* compiled SSE kernel used unconditionally */
#endif
```
After:
```c
int cpuid_x86(uint32_t leaf, uint32_t sub, uint32_t*a, uint32_t*b, uint32_t*c, uint32_t*d) {
    __asm__ volatile("cpuid" : "=a"(*a), "=b"(*b), "=c"(*c), "=d"(*d) : "a"(leaf), "c"(sub));
    return 0;
}
uint64_t xgetbv_x86(uint32_t xcr) {
    uint32_t eax, edx;
    __asm__ volatile("xgetbv" : "=a"(eax), "=d"(edx) : "c"(xcr));
    return ((uint64_t)edx << 32) | eax;
}
int runtime_supported_x86(cpuinfo q) {
    uint32_t a,b,c,d;
    cpuid_x86(1, 0, &a,&b,&c,&d);
    bool has_sse  = (d & (1u << 25)) != 0;
    bool has_avx  = (c & (1u << 28)) != 0;
    bool osxsave  = (c & (1u << 27)) != 0;
    bool avx_ok = false;
    if (has_avx && osxsave)
        avx_ok = ((xgetbv_x86(0) & 0x6) == 0x6);   // XMM and YMM state enabled
    cpuid_x86(7, 0, &a,&b,&c,&d);
    q->sse     = has_sse;
    q->avx     = avx_ok;
    q->avx2    = avx_ok && ((b & (1u << 5)) != 0);
    q->avx512f = (b & (1u << 16)) != 0;
    return 0;
}
```

### liquid-dsp 5ecc05ccf 2026-07-05 · `src/dotprod/src/dotprod.proto.c` · `dotprod_runtime_select`
Signal: a runtime selector that detects a vector extension but still assigns the scalar implementation, while the vector implementation is only usable in a dedicated build.
Source: https://github.com/jgaeddert/liquid-dsp/commit/5ecc05ccf (MIT)
Before:
```c
    case 8: // sse4.2 detected
        _q->execute = &DOTPROD(_execute_port); // FIXME: link to SSE
        return LIQUID_OK;
```
After:
```c
    case 8: // sse4.2 detected
        _q->execute = &DOTPROD(_execute_sse);
        return LIQUID_OK;

// dotprod_rrrf.sse.c
#if BUILD_SSE4
int dotprod_rrrf_execute_sse(dotprod_rrrf _q, float * _x, float * _y)
{
    if (_q->n < 16)
        return dotprod_rrrf_execute_sse1(_q, _x, _y);
    return dotprod_rrrf_execute_sse4(_q, _x, _y);
}
#else
int dotprod_rrrf_execute_sse(dotprod_rrrf _q, float * _x, float * _y)
{ return liquid_error(LIQUID_EICONFIG,"sse extensions not available"); }
#endif
```

### Opus c95c9a04 2014-04-30 · `celt/x86/x86_celt_map.c` · `opus_select_arch`
Signal: a hot kernel compiled with only a portable scalar version (or only one fixed ISA) and called directly, with no runtime CPU feature check.
Source: https://github.com/xiph/opus/commit/c95c9a04 (BSD-3-Clause)
Before:
```c
#define celt_inner_prod(x, y, N, arch) \
    ((void)(arch),celt_inner_prod_c(x, y, N))
```
After:
```c
int opus_select_arch(void)
{
   CPU_Feature cpu_feature = {0};
   int arch = 0;
   opus_cpu_feature_check(&cpu_feature);   /* cpuid leaf 1 */
   if (!cpu_feature.HW_SSE2) return arch;
   arch++;
   if (!cpu_feature.HW_SSE41) return arch;
   arch++;
   return arch;
}
opus_val32 (*const CELT_INNER_PROD_IMPL[OPUS_ARCHMASK + 1])(
      const opus_val16 *x, const opus_val16 *y, int N) = {
   celt_inner_prod_c,                /* non-sse */
   MAY_HAVE_SSE2(celt_inner_prod),
   MAY_HAVE_SSE4_1(celt_inner_prod), /* sse4.1  */
   NULL
};
#define celt_inner_prod(x, y, N, arch) \
    ((*CELT_INNER_PROD_IMPL[(arch) & OPUS_ARCHMASK])(x, y, N))
```

### Opus 7423ce59 2023-11-17 · `celt/x86/pitch_sse.h` · `celt_pitch_xcorr_avx2`
Signal: An optimized SIMD implementation that exists in the tree but is never referenced by the generic call sites even when the target ISA is guaranteed.
Source: https://github.com/xiph/opus/commit/7423ce59 (BSD-3-Clause)
Before:
```c
/* pitch_sse.h: no mapping; celt_pitch_xcorr resolves to celt_pitch_xcorr_c */
void celt_pitch_xcorr_avx(const float *_x, const float *_y, float *xcorr, int len, int max_pitch, int arch);  /* unused */
```
After:
```c
#if defined(OPUS_X86_PRESUME_AVX2)
void celt_pitch_xcorr_avx2(const float *_x, const float *_y, float *xcorr, int len, int max_pitch, int arch);
#define OVERRIDE_PITCH_XCORR
# define celt_pitch_xcorr celt_pitch_xcorr_avx2
#endif
```

## duckstation-157 — Strength-reduce and short-circuit identity operations

### Generic form
Before:
```text
function fade(dst, src, amount, step):
    for i in 0..len(src):
        dst[i] = max(src[i] - amount, 0)
function column(x, width):                   // width: a power of two, known only at run time
    return floor(x / width)
```
After:
```text
function fade(dst, src, amount):
    if amount == 0:
        copy_bytes(dst, src)                 // the identity
        return
    for i in 0..len(src):
        dst[i] = max(src[i] - amount, 0)
function column(x, width_shift):             // width_shift = log2(width), stored next to width
    return x >> width_shift                  // x must not be negative, or rounding differs
// the shift: 14x (native build 34x) over a division by a variable in a loop
// the copy: no gain for bytes, where the compiler vectorises the loop; more for costly arithmetic
```

## duckstation-158 — Write results in place instead of via a temporary copy

### Generic form
Before:
```text
fn set_member(items, index, name, value) {
    let copy = clone(items[index])      // every member
    copy[name] = value
    items[index] = clone(copy)          // every member again
}
```
After:
```text
// nobody holds a reference to items[index] that must keep the old value
fn set_member(items, index, name, value) {
    items[index][name] = value
}
```

## duckstation-160 — Size lookup tables to the reachable domain and drop the bounds check

### Generic form
Before:
```text
function get(table, x, y):           // table covers -2048..2048 on both axes: 4096 x 4096
    if x < -2048 or x >= 2048 or y < -2048 or y >= 2048: return 0
    return table[(y + 2048) * 4096 + (x + 2048)]
```
After:
```text
function get(table, x, y):           // upstream already clamps x and y to -1024..1024: 2048 x 2048
    return table[(y + 1024) * 2048 + (x + 1024)]
// 1.3-1.9x for random positions, 1.5-1.6x along rows
// out-of-range input now reads the wrong cell or outside the table: assert the range in debug builds
```

## duckstation-162 — Bulk-copy ring-buffer ranges with memcpy for trivial types

### Generic form
Before:
```text
for x in out:
    x = ring[read]
    read = (read + 1) mod size
```
After:
```text
// caller checked that length(out) items are available
n = length(out)
first = min(n, size - read)
copy ring[read .. read+first] to out[0 .. first]
copy ring[0 .. n-first] to out[first .. n]
read += n
if read >= size: read -= size
```

## duckstation-164 — Don't restart render passes for clears or unchanged targets

### Generic form
Before:
```text
function clear_target(g, t, color):
    end_pass(g)
    begin_pass(g, t, CLEAR, color)     // a tile based GPU writes everything to memory and reads it back
function set_target(g, t):
    end_pass(g)
    begin_pass(g, t, LOAD, none)
```
After:
```text
function clear_target(g, t, color):
    if g.target == t:
        clear_inside_pass(g, color)      // g.target: none outside of a pass
    else:
        if g.target != none:
            end_pass(g)
        begin_pass(g, t, CLEAR, color)
        g.target = t
function set_target(g, t):
    if g.target == t:
        return
    if g.target != none:
        end_pass(g)
    begin_pass(g, t, LOAD, none)
    g.target = t
// counted, 40% of the calls name the target that is already set: 2.5x fewer passes
// a copy from the target, or a barrier, still has to end the pass: set g.target to none there
```

## duckstation-165 — Track dirty regions finely to avoid unnecessary syncs and copies

### Generic form
Before:
```text
function before_read(g, page):           // page: 256 x 256, the draw reads something in there
    if g.dirty != none and overlaps(g.dirty, page):      // one rectangle for all kinds of writes
        sync(g)
        g.dirty = none
```
After:
```text
function before_read(g, r):              // r: from the smallest to the largest coordinate really used
    if g.drawn != none and overlaps(g.drawn, r):
        sync_drawn(g)
        g.drawn = none
    if g.uploaded != none and overlaps(g.uploaded, r):
        sync_uploaded(g)
        g.uploaded = none
// counted, draws on the left, some uploads on the right, reads of 20 x 20 on the right: 2.2x fewer
// syncs
```

## duckstation-166 — Read the framebuffer in the shader instead of splitting draws

### Generic form
Before:
```text
function draw_batch(gpu, items):         // a blend mode that the fixed unit does not have
    for it in items:
        gpu.copy_target(gpu.copy)        // each item needs the result of the one before
        gpu.bind_texture(gpu.copy)
        gpu.draw([it], pixel)
```
After:
```text
function draw_batch(gpu, items):         // gpu.can_read_target: asked at the start; otherwise as before
    gpu.draw(items, pixel)               // the hardware keeps the order of overlapping items
function pixel(source, target):          // target: what the pixel holds now
    return min(target + (source >> 2), 31)
// counted for 200 items: 1 draw instead of 200 draws and 200 copies
```

## duckstation-167 — Copy within a resource instead of through a shadow copy

### Generic form
Before:
```text
function copy_rect(gpu, t, r):           // from and to lie in the same texture
    gpu.copy(t, r.from_x, r.from_y, gpu.shadow, r.from_x, r.from_y, r.w, r.h)
    gpu.barrier(gpu.shadow)
    gpu.copy(gpu.shadow, r.from_x, r.from_y, t, r.to_x, r.to_y, r.w, r.h)
```
After:
```text
function copy_rect(gpu, t, r):
    apart = abs(r.from_x - r.to_x) >= r.w or abs(r.from_y - r.to_y) >= r.h
    if apart and gpu.can_copy_within:
        gpu.copy(t, r.from_x, r.from_y, t, r.to_x, r.to_y, r.w, r.h)
        return
    gpu.copy(t, r.from_x, r.from_y, gpu.shadow, r.from_x, r.from_y, r.w, r.h)
    gpu.barrier(gpu.shadow)
    gpu.copy(gpu.shadow, r.from_x, r.from_y, t, r.to_x, r.to_y, r.w, r.h)
// counted: 1 copy instead of 2 and no barrier between
```

## duckstation-170 — Compile shaders lazily and persist compiled pipelines

### Generic form
Before:
```text
function start(gpu):
    for v in ALL_VARIANTS:
        gpu.pipelines[v] = compile(source_of(v))
function use(gpu, v):
    bind(gpu, gpu.pipelines[v])
```
After:
```text
function start(gpu):
    gpu.pipelines = {}
    gpu.saved = read_saved(gpu.driver_version)    // empty after an update of the driver
function use(gpu, v):
    p = gpu.pipelines[v]
    if p == none:
        blob = gpu.saved[v]
        if blob != none:
            p = load_compiled(blob)      // none if the driver does not accept it
        if p == none:
            p = compile(source_of(v))    // a pause at the first use in the first run
            gpu.saved[v] = compiled_form(p)    // written to the disk when the program ends
        gpu.pipelines[v] = p
    bind(gpu, p)
// counted, 40 of 300 variants used: 40 instead of 300 compilations in the first run, none before it
// starts, 0 in the second run
// the first use can be seen as a pause: compile on another thread, or prepare the variants that are
// sure to come
```

## duckstation-171 — Prune variant permutations that can never be used

### Generic form
Before:
```text
for key in 0..2^FEATURE_BITS:
    compile(vertex_source, key)
    compile(fragment_source, key)
```
After:
```text
vertex_keys = {};  fragment_keys = {}     // sets
for key in 0..2^FEATURE_BITS:
    if is_impossible(key): continue       // e.g. shadows without lights
    vertex_keys.add(key & VERTEX_BITS)
    fragment_keys.add(key & FRAGMENT_BITS)
for k in vertex_keys:   compile(vertex_source, k)
for k in fragment_keys: compile(fragment_source, k)
// draw: vertex[key & VERTEX_BITS], fragment[key & FRAGMENT_BITS]
```

## duckstation-172 — Track last use to pick the cheap upload path

### Generic form
Before:
```text
staging = allocateStaging(size)
copyMemory(staging, data)
recordCopy(staging -> buffer at offset)
```
After:
```text
if buffer.isMapped and
   buffer.lastUseAge <= lastCompletedAge:
  copyMemory(buffer.mapping + offset, data)
else:
  staging = allocateStaging(size)
  copyMemory(staging, data)
  recordCopy(staging -> buffer at offset)
  buffer.lastUseAge = currentAge
// every recorded command that uses the buffer sets lastUseAge
```

## duckstation-173 — Use integer texel fetches for exact lookups

### Generic form
Before:
```text
function texel(texture, x, y):           // wants exactly this pixel
    u = f32(x / texture.width)
    v = f32(y / texture.height)
    return texture.at(floor(f32(u * texture.width)), floor(f32(v * texture.height)))     // what the sampler does
```
After:
```text
function texel(texture, x, y):
    return texture.at(x, y)              // a fetch with whole numbers: no scaling, no filter, no rounding
// computed for all widths up to 1024: the way over fractions reads the wrong pixel in 19,065 of 524,800 cases
// adding 0.5 to x and y first repairs that but keeps the work; a fetch does not repeat or clamp at the edges
```

## duckstation-174 — Cull primitives on the CPU before they reach the batch

### Generic form
Before:
```text
function add_triangle(q, t, clip):
    append(q.vertices, convert(t.a))
    append(q.vertices, convert(t.b))
    append(q.vertices, convert(t.c))
```
After:
```text
function add_triangle(q, t, clip):       // clip: x0..x1, y0..y1, ends left out
    x0 = max(min(t.a.x, t.b.x, t.c.x), clip.x0)
    x1 = min(max(t.a.x, t.b.x, t.c.x) + 1, clip.x1)
    y0 = max(min(t.a.y, t.b.y, t.c.y), clip.y0)
    y1 = min(max(t.a.y, t.b.y, t.c.y) + 1, clip.y1)
    if x0 >= x1 or y0 >= y1:
        return                           // no pixel of it can be seen
    append(q.vertices, convert(t.a))
    append(q.vertices, convert(t.b))
    append(q.vertices, convert(t.c))
    q.pixels += (x1 - x0) * (y1 - y0)    // the same box serves for the cost estimate
// counted, 71% of the triangles outside of the clip area: 3.4x fewer vertices
```

## duckstation-175 — Import host memory so the GPU reads into it directly

### Generic form
Before:
```text
function read_into(gpu, texture, dest):  // dest: address and size of memory of the program
    gpu.copy_to_buffer(texture, gpu.download, 0)
    gpu.wait()
    copy_memory(dest.address, gpu.download.memory, dest.size)
```
After:
```text
function read_into(gpu, texture, dest):
    from = floor(dest.address / PAGE) * PAGE     // whole pages only
    to = ceil((dest.address + dest.size) / PAGE) * PAGE
    b = none
    if gpu.can_import:
        b = gpu.import(from, to - from)  // keep it for the next call; it must end before the memory is freed
    if b == none:                        // not possible for this memory
        b = gpu.download
        gpu.copy_to_buffer(texture, b, 0)
        gpu.wait()
        copy_memory(dest.address, b.memory, dest.size)
        return
    gpu.copy_to_buffer(texture, b, dest.address - from)
    gpu.wait()
PAGE = 4096
// counted: no copy by the processor instead of one of the full size
```

## duckstation-176 — Don't busy-wait on results that aren't ready

### Generic form
Before:
```text
function get_result(q):
    while not is_ready(q):               // a whole core, for milliseconds
        cpu_relax()
    return read_result(q)
```
After:
```text
function collect_results(p):             // once per frame; p.open: queries in the order of their start
    while len(p.open) > 0 and is_ready(p.open[0]):
        q = pop_front(p.open)
        q.owner.last_result = read_result(q)     // one or two frames old, good enough for statistics
// simulated, results come 3 frames later: no waiting instead of 3 frames, the shown value is 3
// frames old
// if the result is needed now, wait for it with an event, not in a loop
```

## duckstation-179 — Size and share buffers by actual need, not worst case

### Generic form
Before:
```text
struct Decoder:
    film_grain_db : 700 KB table       # in every decoder and every thread copy
    hrd_params    : array[1024]        # 7.9 MB, allocated per parsed header
    remap_units   : array[65536]       # always
    queue         : 8 frames per input
```
After:
```text
film_grain_db : one process-wide table, initialised once
hrd_params    : allocated for the count the header declares
remap_units   : allocated only when remapping is on, sized to pixel count
queue         : smallest depth that measurements show does not starve
```

## duckstation-181 — Pick a compression level for throughput, not maximum ratio

### Generic form
Before:
```text
function save(path, data):
    write_file(path, compress(data, MAX_LEVEL))
```
After:
```text
function save(path, data, use):
    if use == "thrown away soon":        // undo steps, snapshots inside a frame
        write_file(path, data)
    else if use == "often":              // written by a loop or while somebody waits
        write_file(path, compress(data, FAST_LEVEL))
    else:
        write_file(path, compress(data, DEFAULT_LEVEL))
function publish(path, data):            // written once, sent to many: the time is paid once
    write_file(path, compress(data, MAX_LEVEL))
// timed, 1 MB of JSON lines with zstd: level 1 2.1 ms and 4.4x smaller, level 3 2.4 ms and 4.2x,
// level 19 186 ms and 6.0x
```

## duckstation-182 — Tell the scheduler your deadline, and throttle before presenting

### Generic form
Before:
```text
PERIOD = 16.7                            // milliseconds
function frame(d, clock):
    draw(d)
    clock.wait_until(clock.next)
    d.submit()                           // the GPU only starts now
    d.present()
    clock.next += PERIOD
```
After:
```text
function frame(d, clock):                // clock.next: when the picture shall appear
    draw(d)
    d.submit()                           // the GPU works while this thread sleeps
    clock.wait_until(clock.next)
    d.present()
    clock.next += PERIOD
function on_start(system):               // where the system plans by deadlines
    system.set_deadline(PERIOD, BUDGET)  // every so often, for at most so long
PERIOD, BUDGET = 16.7, 7                 // milliseconds
// simulated with 5 ms of work for the GPU: pictures appear at their time instead of 5 ms later
```

## duckstation-183 — Skip presenting frames that didn't change

### Generic form
Before:
```text
function vsync(gpu, source):
    gpu.present(source.frame)
```
After:
```text
function vsync(gpu, source, s):          // s.shown starts as none, s.skipped as 0
    if source.frame == s.shown and s.skipped < 3:
        s.skipped += 1
        return
    gpu.present(source.frame)            // now and then also the same frame, so that nothing looks stuck
    s.shown = source.frame
    s.skipped = 0
// counted for 30 frames on a 60 Hz screen: 30 instead of 60 presents; a source that stands still
// presents 1 frame in 4
```

## duckstation-184 — Turn off unused language runtime features

### Generic form
Before:
```text
cxx_flags = -O2                      # both features on by default
```
After:
```text
cxx_flags = -O2 -fno-exceptions -fno-rtti
# MSVC: leave out /EHsc, add /GR- and define _HAS_EXCEPTIONS=0
# offer both as build options for users who link code that needs them
```

## duckstation-186 — Spin briefly, then sleep, and wake the consumer only once enough work has built up

### Generic form
Before:
```text
function push(q, x):                         // producer
    append(q.items, x)
    sem_post(q.sem)                          // a system call per item
function consume(q):
    loop:
        sem_wait(q.sem)
        if len(q.items) == 0:
            return                           // the stop signal
        handle(pop_front(q.items))
```
After:
```text
function push(q, x):                         // q.items: a single-producer ring
    append(q.items, x)
    if len(q.items) >= BATCH:
        kick(q)
function kick(q):                            // also at sync points: the consumer may sleep on a rest
    if exchange(q.asleep, 0) == 1:           // needs a full barrier after the append
        sem_post(q.sem)
function stop(q):
    store_release(q.stopping, 1)
    kick(q)
function consume(q):
    loop:
        spins = 0
        while len(q.items) == 0 and load_acquire(q.stopping) == 0 and spins < SPINS:
            cpu_pause()
            spins += 1
        if len(q.items) == 0:
            if load_acquire(q.stopping) == 1 and len(q.items) == 0:
                return                       // in this order: the last item came before the flag
            store_ordered(q.asleep, 1)       // full barrier, then look ONCE MORE
            if len(q.items) > 0 or load_ordered(q.stopping) == 1:
                if exchange(q.asleep, 0) == 1:
                    continue                 // nobody posted: no need to sleep
            sem_wait(q.sem)
            continue
        handle(pop_front(q.items))
// 5-9x per item when items come without a pause, 0.6-2.4x when they come 100 ns apart
// fewer than BATCH items stay queued until kick: call it wherever somebody needs the result
```

## duckstation-187 — Carry payloads inline in the queue instead of heap-allocated closures

### Generic form
Before:
```text
function send_add(q, a, b): q.push(new closure(state => state.sum += a ^ b))    // heap block
function drain(q, state):
    while q is not empty: q.pop().call(state)        // an indirect call
```
After:
```text
function send_add(q, a, b): q.push(Message{ADD, a, b})     // a tagged value inside the slot
function drain(q, state):
    while q is not empty:
        m = q.pop()
        if m.tag == ADD: state.sum += m.a ^ m.b
        else if m.tag == NAME: rename(state, m.name)
// 10-11x for 1,000 messages of 16 bytes, two kinds, one thread
// every slot is as large as the largest kind: put rare big payloads behind a pointer
```

## duckstation-189 — Send slow I/O and compression to a shared worker pool

### Generic form
Before:
```text
function save(state, file):              // on the thread that draws the frames
    write_file(file, compress(state))
```
After:
```text
function save(queue, state, file):
    data = copy_of(state)                // the job must not see later changes
    queue.push(() => write_file(file, compress(data)))   // a few workers that already run
function shutdown(queue):
    queue.wait_until_empty()             // or the last files are lost
// timed for jobs of 20 us in frames of 2.5 us: the frame is 9.8 to 11x shorter, with a new thread for each job 1.1 to 1.6x
```

## duckstation-190 — Write SIMD kernels against a width-agnostic vector alias

### Generic form
Before:
```text
function add_all(a, b, out, n):          // written for 4 lanes; a second copy for 8
    for i in 0..n step 4:
        store4(out, i, add4(load4(a, i), load4(b, i)))
```
After:
```text
function add_all(V, a, b, out, n):       // V: {lanes, load, add, store}, chosen by the compiler
    i = 0
    while i + V.lanes <= n:
        V.store(out, i, V.add(V.load(a, i), V.load(b, i)))
        i += V.lanes
    while i < n:                         // the rest that fills no vector
        out[i] = a[i] + b[i]
        i += 1
// timed, complex products from one source, the program compiled for AVX2: 8 lanes take 126
// instead of 206 ns for 1,024 numbers, 1.2x faster in the second-level cache and 1.15x from
// memory
```

## duckstation-192 — Emulate missing SIMD instructions so one code path serves older CPUs

### Generic form
Before:
```text
function least(a, b):                    // 16 signed bytes; SSE2 has no instruction for it
    if HAS_SSE41:
        return min_signed(a, b)
    out = []
    for k in 0..16:                      // older processors take a second path, one byte at a time
        append(out, min(a[k], b[k]))
    return out
```
After:
```text
function least(a, b):
    if HAS_SSE41:
        return min_signed(a, b)
    m = greater(a, b)                    // all ones where a is larger
    return or16(and16(m, b), and_not16(m, a))    // three cheap instructions, same path as above
// timed on SSE2: 8x faster than byte by byte for 16 bytes, more than 40x for longer arrays; 1.4 to 5.6x
// slower than the real instruction once the array is long
// a missing instruction that needs ten others may lose to plain code: measure each one
```

### Opus 4710bdf7 2023-07-21 · `dnn/vec_avx.h` · `mm_dpbusds_epi32`
Signal: A quantized-inference path that is enabled only for newer instruction sets, so baseline builds silently fall back to a slower float or scalar implementation.
Source: https://github.com/xiph/opus/commit/4710bdf7 (BSD-3-Clause)
Before:
```c
#if (defined(__AVX2__) || defined(__SSSE3__)) && !defined(DISABLE_DOT_PROD)
#define DOT_PROD        /* int8 weights path */
#define USE_SU_BIAS
#else
#warning "Only SSE and SSE2 are available..."   /* float path used */
#endif
```
After:
```c
#ifndef DISABLE_DOT_PROD
#define DOT_PROD
#define USE_SU_BIAS
#endif
/* ... */
#elif defined(__SSE2__)
static inline __m128i mm_dpbusds_epi32(__m128i src, __m128i a, __m128i b) {
  __m128i ah, al, bh, bl, tmp;
  ah = _mm_srli_epi16(a, 8);
  bh = _mm_srai_epi16(b, 8);
  al = _mm_srli_epi16(_mm_slli_epi16(a, 8), 8);
  bl = _mm_srai_epi16(_mm_slli_epi16(b, 8), 8);
  tmp = _mm_add_epi32(_mm_madd_epi16(ah, bh), _mm_madd_epi16(al, bl));
  return _mm_add_epi32(src, tmp);
}
```

### Opus 116bcb38 2021-07-10 · `dnn/vec_avx.h`
Signal: a SIMD header selected only for the newest instruction set, so CPUs lacking it compile the generic scalar implementation of the same kernels.
Source: https://github.com/xiph/opus/commit/116bcb38 (BSD-3-Clause)
Before:
```c
#ifdef __AVX__
#include "vec_avx.h"
#elif defined(__ARM_NEON__) || defined(__ARM_NEON)
#include "vec_neon.h"
#else
/* scalar implementations */
#endif
```
After:
```c
#if defined(__AVX__) || defined(__SSE4_1__)
#include "vec_avx.h"
/* ... */

#ifndef __AVX2__
typedef struct {
  __m128i lo;
  __m128i hi;
} mm256i_emu;
#define __m256i mm256i_emu

static inline mm256i_emu mm256_maddubs_epi16(mm256i_emu a, mm256i_emu b) {
  mm256i_emu ret;
  ret.lo = _mm_maddubs_epi16(a.lo, b.lo);
  ret.hi = _mm_maddubs_epi16(a.hi, b.hi);
  return ret;
}
#define _mm256_maddubs_epi16(a,b) mm256_maddubs_epi16(a,b)
/* ... loadu, storeu, set1, add, madd similarly ... */
#endif
```

## duckstation-195 — Skip the read in read-modify-write when nothing will be kept

### Generic form
Before:
```text
function write(dst, src, keep):              // keep: bits of the old value that must survive
    for i in 0..len(src): dst[i] = (dst[i] & keep) | (src[i] & ~keep)
    return dst
```
After:
```text
function write(dst, src, keep):
    if keep == 0:                            // tested once: nothing old is needed
        for i in 0..len(src): dst[i] = src[i]
    else:
        for i in 0..len(src): dst[i] = (dst[i] & keep) | (src[i] & ~keep)
    return dst
// 1.41x, or 1.08x with wide vectors, for 65,536 pixels of 32 bits
```

## duckstation-196 — Pick the cheapest instruction for mask tests and blends on each ISA

### Generic form
Before:
```text
function all_set(mask):                      // each lane is all ones or all zeros
    r = true
    for b in bytes_of(mask): r = r and (b & 128) != 0    // reduce over 16 bytes
    return r
```
After:
```text
function all_set(mask):
    return (word64(mask, 0) & word64(mask, 1)) == ALL_ONES    // two moves, one compare
// 1.2x with plain 128-bit instructions, 3.1x with newer ones, over the byte reduction
// only for masks made by a compare: a lane with mixed bits gives another answer
```

## duckstation-197 — Stop specializing on a flag when code size costs more than the branch

### Generic form
Before:
```text
TABLE[mosaic][shade][blend](dst, src, n)     // each flag doubles the generated code
```
After:
```text
// flags that fold into arithmetic become values, not extra copies
and_mask = 0xF0 if mosaic else 0xFF
add      = 16 if shade else 0
blend_mask = ALL_ONES if blend else 0
for i in 0..n:
    v = (src[i] and and_mask) + add
    b = (v + dst[i]) / 2
    dst[i] = (b and blend_mask) or (v and not blend_mask)
// one copy for all settings; up to 2x slower than the exact copy when most flags are off
```

## duckstation-198 — Make unused template members take zero bytes

### Generic form
Before:
```text
struct Buffer:
    inline: byte[500]
    allocator: DefaultAllocator      // empty type, but takes 8 bytes padded
```
After:
```text
struct Buffer:
    inline: byte[500]
    no_storage_if_empty allocator: DefaultAllocator
```

## duckstation-200 — Store data in the format the consumer can use as-is

### Generic form
Before:
```text
function show(display, pixels):          // 5, 5 and 5 bits and one bit for the mask
    out = zeros(length(pixels))
    for i in 0..length(pixels):
        p = pixels[i]
        r, g, b = p & 31, (p >> 5) & 31, (p >> 10) & 31
        out[i] = u32((r << 19) | (g << 11) | (b << 3) | ((p >> 15) * 0xff000000))
    upload(display, "RGBA8", out)
```
After:
```text
function show(display, pixels):
    for format in ["A1BGR5", "RGBA8"]:   // the source's own order of bits first
        if supports(display, format):
            if format == "RGBA8":
                pixels = expand(pixels)  // only where nothing else works
            upload(display, format, pixels)
            return
// timed: a copy instead of a conversion is 5 to 27x faster, 1.6 to 6.5x against wide lanes
// and the display gets half the bytes; swapping red and blue in place would cost 1 to 5x of the copy
```

## duckstation-201 — Cache derived resources by a hash of their source content

### Generic form
Before:
```text
function get_texture(addr, size, format):
    e = get(by_address, make_key(addr, size, format))
    if e == none or e.stale:                 // a write came near, or the data moved
        e = {stale: false, image: decode(memory[addr..addr + size], format)}
        put(by_address, make_key(addr, size, format), e)
    return e.image
```
After:
```text
function get_texture(addr, size, format):
    key = make_key(addr, size, format)
    e = get(by_address, key)
    if e != none and not e.stale:            // no page of it was written: no hash needed
        return e.image
    data = memory[addr..addr + size]
    h = make_key(hash128(data), size, format)
    image = get(by_content, h)               // the same bytes, perhaps from another address
    if image == none:
        image = decode(data, format)
        put(by_content, h, image)            // needs a memory limit
    put(by_address, key, {stale: false, image: image})
    return image
// 22-27x for 16 KB of source seen before (14 us -> 0.5 us)
// data that changes every frame pays the hash on top of the decoding
```

## duckstation-202 — Bound a cache by count and bytes, and evict by age with one sort

### Generic form
Before:
```text
function trim(cache, budget):
    while cache.bytes > budget:
        victim = entry with the smallest last_use   // a scan of the whole cache
        cache.bytes -= victim.size
        cache.remove(victim)
```
After:
```text
function trim(cache, budget):
    if cache.bytes <= budget: return
    list = [(e.last_use, e.key) for e in cache]
    sort(list)
    for (_, key) in list:
        if cache.bytes <= budget: break
        cache.bytes -= cache.get(key).size
        cache.remove(key)
// 1,000 entries: 5-6x when 8 go, 94-110x when 200 go; 20,000 entries and 2,000 victims: 580-680x
// 0.7-0.8x when a single entry goes: trim below the budget, so that a pass evicts several
```

## duckstation-203 — Evict cache entries as soon as they are known to be dead

### Generic form
Before:
```text
function overwrite(c, range):
    for e in entries_in(c, range):
        e.valid = false                  // stays until it has not been used for 100 frames
```
After:
```text
function overwrite(c, range):
    for e in entries_in(c, range):       // a list of its own: remove changes c
        e.valid = false                  // its source is gone, it can never match again
        if e.users == 0:
            remove(c, e)
function release(c, e):
    e.users -= 1
    if e.users == 0 and not e.valid:
        remove(c, e)
// simulated, 4 of 20 regions rewritten per frame: 21 instead of 394 entries held
```

## duckstation-204 — Keep uploaded results resident on the device, not just on the host

### Generic form
Before:
```text
function show(gpu, cache, name):         // cache: decoded pixels in main memory
    pixels = get(cache.pixels, name)
    if pixels == none:
        pixels = decode(name)
        set(cache.pixels, name, pixels)
    t = gpu.create_with(pixels)          // sent again each time
    gpu.draw(t)
    gpu.destroy(t)
```
After:
```text
function show(gpu, cache, name):         // cache.textures: a map that keeps the order of insertion; cache.bytes: 0
    t = get(cache.textures, name)
    if t == none:
        pixels = decode(name)
        n = length(pixels)
        while cache.bytes + n > cache.limit and length(cache.textures) > 0:
            old = first_key(cache.textures)      // used longest ago
            cache.bytes -= get(cache.textures, old).bytes
            gpu.destroy(get(cache.textures, old))
            remove(cache.textures, old)
        t = gpu.create_with(pixels)
        t.bytes = n
        cache.bytes += n
    else:
        remove(cache.textures, name)
    set(cache.textures, name, t)         // now the most recently used
    gpu.draw(t)
// simulated, 10,000 uses of 200 images, 9 of 10 uses for 20 of them, room for 40: 943 instead of 10,000 uploads
```

## duckstation-207 — Enable expensive optional features only in the programs that use them

### Generic form
Before:
```text
function make_source(gpu, program):
    lines = []
    if gpu.can_read_target:
        append(lines, "enable reading of the target")
    if gpu.can_blend_two_outputs:
        append(lines, "declare second output")
    append(lines, program.body)
    return join(lines)
```
After:
```text
function make_source(gpu, program):
    lines = []
    if gpu.can_read_target and program.reads_target:
        append(lines, "enable reading of the target")
    if gpu.can_blend_two_outputs and program.has_two_outputs:
        append(lines, "declare second output")
    append(lines, program.body)
    return join(lines)
// counted for 200 programs of which 10 need one of the features: 190 instead of none stay on the fast path
```

## duckstation-208 — Choose the copy method that keeps the current render pass alive

### Generic form
Before:
```text
function copy_rect(gpu, from, to):       // two areas of the texture that is drawn to
    gpu.end_pass()                       // on a tiled GPU all tiles go to memory and come back
    gpu.copy(from, to)
    gpu.begin_pass()
```
After:
```text
function copy_rect(gpu, from, to):       // gpu.dirty: areas written since the shader's view was brought up to date
    clean = not overlaps(from, to)       // else the copy would change its own source
    for d in gpu.dirty:
        if overlaps(from, d):
            clean = false
    if clean:
        gpu.draw_copy(from, to)          // a rectangle that reads the texture, inside the pass
    else:
        gpu.end_pass()
        gpu.copy(from, to)
        gpu.dirty = []                   // the end of a pass brings the view up to date
        gpu.begin_pass()
    append(gpu.dirty, to)
// simulated for 1,000 copies in a picture of 32 x 32 areas: 105 instead of 1,000 interruptions of the pass
```

## duckstation-209 — Draw and clear only the pixels that need it

### Generic form
Before:
```text
function show(gpu, screen, image):       // image: x, y, w, h inside the screen
    gpu.clear(0, 0, screen.w, screen.h)
    gpu.draw_image(0, 0, screen.w, screen.h, image)    // the shader tests for pixels outside the image
```
After:
```text
function show(gpu, screen, image):
    right, below = image.x + image.w, image.y + image.h
    gpu.clear(0, 0, screen.w, image.y)   // four strips around the image, some may be empty
    gpu.clear(0, below, screen.w, screen.h)
    gpu.clear(0, image.y, image.x, below)
    gpu.clear(right, image.y, screen.w, below)
    gpu.draw_image(image.x, image.y, right, below, image)
// counted: every pixel is written once instead of twice
// on a GPU that draws in tiles clear everything at the start of the pass instead: that is free there
```

## duckstation-210 — Compare batch-break keys against current state, not derived copies

### Generic form
Before:
```text
function set_window(q, w):
    q.window = w                         // goes to the uniforms with the next draw
function add(q, d):
    if q.uniforms.window != q.window:    // the old value stays there until something is drawn
        flush(q)                         // so a change splits the batch twice
    append(q.items, d)
```
After:
```text
function set_window(q, w):
    q.window = w
function add(q, d):                      // q.key: what the open batch was started with
    if q.key != q.window:
        flush(q)
        q.key = q.window
    append(q.items, d)
// counted, 1,000 items, a change every 50: 20 batches instead of 39
```

## duckstation-212 — Reuse pooled GPU objects whenever the hazard doesn't apply

### Generic form
Before:
```text
function get_texture(p, w, h, will_upload):
    for t in p.free:
        if t.w == w and t.h == h and t.last_frame != p.frame:
            remove(p.free, t)
            return t
    return create_texture(w, h)
```
After:
```text
function get_texture(p, w, h, will_upload):
    for t in p.free:
        if t.w == w and t.h == h and (not will_upload or t.last_frame != p.frame):
            remove(p.free, t)            // drawing keeps its order; only an upload would overtake it
            return t
    return create_texture(w, h)
// counted, 10 temporary targets per frame, 1 of them filled by an upload: 1 instead of 10
// textures
```

## duckstation-213 — Emit conditional-select instead of a branch in generated code

### Generic form
Before:
```text
function emit_pick(out, d, c, a, b):     // d = a if c != 0, else b
    append(out, ["move", 6, b])
    append(out, ["skip_if_zero", c, 1])
    append(out, ["move", 6, a])
    append(out, ["move", d, 6])
```
After:
```text
function emit_pick(out, d, c, a, b):
    append(out, ["move", 6, b])
    append(out, ["move_if_not_zero", 6, c, a])    // nothing to predict
    append(out, ["move", d, 6])
// timed with 1 in 6 instructions a selection: 1.1 to 1.3x faster when the data decide at random,
// 0.82 to 0.86x when the choice is always the same; keep the branch there
```

## duckstation-215 — Use plain jumps, not calls, for tail transfers

### Generic form
Before:
```text
function dispatch(cpu, blocks):          // a block jumps back to the dispatcher, it never returns
    while cpu.left > 0:
        cpu.call(blocks[cpu.at])         // pushes a return address
        cpu.drop_return()                // the block did not use it
```
After:
```text
function dispatch(cpu, blocks):
    while cpu.left > 0:
        cpu.jump(blocks[cpu.at])         // the processor's stack of return addresses stays correct
// timed: 1.6 to 3.2x faster; the gain grows when real calls around the dispatcher return afterwards
```

## duckstation-216 — Reset only the used prefix of a large buffer

### Generic form
Before:
```text
reset():
  for i in 0..capacity: buf[i] = 0
  used = 0
```
After:
```text
# buf is all zero at start; every write goes through here
write(i, v):
  buf[i] = v
  used = max(used, i + 1)         # high-water mark
reset():
  for i in 0..used: buf[i] = 0
  used = 0
# no gain when most of the buffer is filled each time
```

## duckstation-217 — Base JIT space reservations on real code expansion

### Generic form
Before:
```text
function has_room(cache, block):
    return cache.left >= length(block) * 128             // a guess from the first version
```
After:
```text
function has_room(cache, block):         // checked again when the generator changes
    return cache.left >= length(block) * MOST_PER_INSTRUCTION + SMALLEST_RESERVE
MOST_PER_INSTRUCTION = 64
SMALLEST_RESERVE = 512                   // entry and exit of the block
// counted for blocks of 1 to 100 instructions at 16 to 40 bytes each in a cache of 64 KB: 7% fewer flushes
// the gain is large only if the largest block is not small against the cache; assert the bound after each block
```

## duckstation-218 — Map only the hot alias of a mirrored memory region

### Generic form
Before:
```text
function protect_page(m, page, mode):
    for v in m.views:                    // 4 mirrors of the memory: 4 calls to the system
        system_protect(v.base + page * PAGE, mode)
```
After:
```text
function protect_page(m, page, mode):
    system_protect(m.main.base + page * PAGE, mode)
function read(m, a):                     // the other mirrors are not mapped at all
    if in_view(m.main, a):
        return load_direct(m.main.base, a - m.main.first)
    return slow_read(m, a)               // rare; finds the memory behind the mirror
// counted, 4 mirrors: 1 call instead of 4 for each change of protection
// count first which mirror the programs use, and make that one the main view
```

## duckstation-220 — Wait at the point of use, not the point of issue

### Generic form
Before:
```text
frame = device_decode(packet)
wait_until_device_idle()
device_copy(frame, surface)
wait_until_device_idle()
return surface
```
After:
```text
frame = device_decode(packet)
device_copy(frame, surface)          # queued behind the decode
return surface
# only when downloading to host memory:
download(surface, host_buffer); wait_until_device_idle()
```

## duckstation-222 — Defer heavyweight callbacks out of the fast path to a safe point

### Generic form
Before:
```text
function store_word(cpu, address, value):
    if address == CONTROL:
        cpu.must_leave = true            // fast code is left at once, state is written back
        apply_control(cpu, value)
        return
    cpu.memory[address] = value
```
After:
```text
function store_word(cpu, address, value):
    if address == CONTROL:               // allowed only if nobody can see the difference
        append(cpu.pending, value)       // all of them, in order
        cpu.next_event = min(cpu.next_event, cpu.time)    // the next check is soon enough
        return
    cpu.memory[address] = value
function at_boundary(cpu):               // the loop comes here when time >= next_event
    list = cpu.pending
    cpu.pending = []                     // before the calls: they may add new ones
    for value in list:
        apply_control(cpu, value)
// counted: 0 instead of 71 times that fast code is left, the same calls in the same order
// if later instructions depend on the effect, it has to happen at once
```

## duckstation-224 — Make disabled diagnostics nearly free

### Generic form
Before:
```text
log(channel_name, level, args):
    if filter_text does not contain channel_name: return      // string search
    if level > max_level: return
    ...
```
After:
```text
// channels are numbered at compile time; the filter is a bit mask
if ((channel_mask >> CHANNEL) & 1) and LEVEL <= max_level:
    log_enabled(CHANNEL, args)           // out of line
```

## duckstation-225 — Use overflow-checking builtins instead of hand-written sign tricks

### Generic form
Before:
```text
sum = a + b
if ((sum ^ a) & (sum ^ b)) >> 31: trap()
```
After:
```text
(sum, overflow) = add_overflow(a, b)     // compiler builtin: add, then branch on the flag
if overflow: trap()
```

## duckstation-226 — Promise no aliasing with restrict

### Generic form
Before:
```text
function scale(out, src, k, n):          // the compiler must assume that out may overlap src or k
    for i in 0..n:
        out[i] = src[i] * k[0]           // so k[0] is read again after each write
```
After:
```text
function scale(out, src, k, n):          // declared: out overlaps nothing else ("restrict")
    f = k[0]                             // what the compiler may do now
    whole = n - n % 4
    for i in 0..whole step 4:
        a, b, c, d = src[i], src[i + 1], src[i + 2], src[i + 3]
        out[i], out[i + 1], out[i + 2], out[i + 3] = a * f, b * f, c * f, d * f
    for i in whole..n:
        out[i] = src[i] * f
// timed: totals kept in a struct 0.87 to 1.3x with 16 items, 1.1 to 4.5x faster with more; a simple loop 0.95 to 1.3x from 1,000 items on, because the compiler tests
// for an overlap itself, with 16 items anything from 0.19 to 1.3x: measure short loops
// a caller that passes overlapping memory gets wrong results: check that in test builds
```

### Opus 05974935 2008-03-25 · `libcelt/pitch.c` · `find_spectral_pitch`
Signal: two same-typed temporary arrays obtained from an allocator and then read and written together in loops, with no aliasing annotation.
Source: https://github.com/xiph/opus/commit/05974935 (BSD-3-Clause)
Before:
```c
VARDECL(celt_word16_t, X);
VARDECL(celt_word16_t, Y);
ALLOC(X, lag, celt_word16_t);
/* ... */
ALLOC(Y, lag, celt_word16_t);
```
After:
```c
VARDECL(celt_word16_t, _X);
VARDECL(celt_word16_t, _Y);
celt_word16_t * restrict X, * restrict Y;
ALLOC(_X, lag, celt_word16_t);
X = _X;
/* ... */
ALLOC(_Y, lag, celt_word16_t);
Y = _Y;
```

### Opus 5607d5d1 2013-12-10 · `celt/bands.c` · `stereo_split`
Signal: a function taking two or more plain pointers to arrays of the same type that it reads and writes in one loop, with no restrict qualifiers.
Source: https://github.com/xiph/opus/commit/5607d5d1 (BSD-3-Clause)
Before:
```c
static void stereo_split(celt_norm *X, celt_norm *Y, int N)
{
   int j;
   for (j=0;j<N;j++)
   {
      opus_val32 r, l;
      l = MULT16_16(QCONST16(.70710678f, 15), X[j]);
      r = MULT16_16(QCONST16(.70710678f, 15), Y[j]);
      X[j] = EXTRACT16(SHR32(ADD32(l, r), 15));
      Y[j] = EXTRACT16(SHR32(SUB32(r, l), 15));
   }
}
```
After:
```c
static void stereo_split(celt_norm * OPUS_RESTRICT X, celt_norm * OPUS_RESTRICT Y, int N)
{
   int j;
   for (j=0;j<N;j++)
   {
      opus_val32 r, l;
      l = MULT16_16(QCONST16(.70710678f, 15), X[j]);
      r = MULT16_16(QCONST16(.70710678f, 15), Y[j]);
      X[j] = EXTRACT16(SHR32(ADD32(l, r), 15));
      Y[j] = EXTRACT16(SHR32(SUB32(r, l), 15));
   }
}
```

## duckstation-229 — Validate once at the boundary, not again in every consumer

### Generic form
Before:
```text
function front_end(q, t):
    if too_large(t):
        return
    append(q, t)
function draw_all(q):
    n = 0
    for t in q:
        if not too_large(t):             // six comparisons for something that cannot be
            n += area(t)
    return n
```
After:
```text
function front_end(q, t):                // promise: no triangle in q is too large
    if too_large(t):
        return
    append(q, t)
function draw_all(q):
    n = 0
    for t in q:
        n += area(t)                     // a debug build may still assert it here
    return n
// timed: 1.6 to 2x faster set-up; spans that were cut before and not cut again 1.2x
// only while every way into q goes through the test
```

## duckstation-230 — Encode hex by arithmetic into a presized buffer

### Generic form
Before:
```text
function hex(data):
    s = ""
    for b in data: s = s + format("{:02x}", b)      // a formatter call per byte
    return s
```
After:
```text
hex_digits = "0123456789abcdef"
function hex(data):
    out = array(2 * len(data), 0)
    for i in 0..len(data):
        out[2 * i] = hex_digits[data[i] >> 4]
        out[2 * i + 1] = hex_digits[data[i] & 15]
    return text(out)
// 10x for 4,096 bytes, 2.4x for 4 bytes
// digit = x + 48 + 39 * (x > 9) in place of the table lets the compiler use vectors: 15-19x for 4,096 bytes
```

## duckstation-231 — Borrow views into retained data instead of copying strings

### Generic form
Before:
```text
function parse(text):
    entries = []
    for line in lines(text):
        i = index_of(line, "=")
        if i == NONE: continue
        entries.append((copy(line[0..i]), copy(line[i + 1..len(line)])))
    return entries
```
After:
```text
function parse(text):                        // text must stay alive and unchanged with the result
    entries = []
    for line in lines(text):                 // views, no copies
        i = index_of(line, "=")
        if i == NONE: continue
        entries.append((view(line, 0, i), view(line, i + 1, len(line))))
    return entries
// 4.9-5.1x for 100 lines
// a value that is kept for long should be copied, or it keeps the whole text in memory
```

## duckstation-233 — Vectorize horizontal reductions, then finish with a scalar tail

### Generic form
Before:
```text
function range_and_sum(x):
    s = 0.0
    lo = MAX_FLOAT
    hi = -MAX_FLOAT
    for v in x:
        s += v
        lo = min(lo, v)
        hi = max(hi, v)
    return (s, lo, hi)
```
After:
```text
function range_and_sum(x):
    vs = 4 lanes of 0.0
    vlo = 4 lanes of MAX_FLOAT
    vhi = 4 lanes of -MAX_FLOAT
    i = 0
    while i + 4 <= len(x):
        v = load 4 lanes from x at i
        vs += v
        vlo = min(v, vlo)
        vhi = max(v, vhi)
        i += 4
    s, lo, hi = lane sum of vs, lane minimum of vlo, lane maximum of vhi
    fold in x[i..] one value at a time as before
    return (s, lo, hi)
// 2.9-3.3x for 64 floats, 4x for 4,096; loses in one build (0.9x) for 5
// compilers do this alone for integers, not for float sums, because the order of additions changes
```

### liquid-dsp 5e11c7b56 2012-01-17 · `src/dotprod/src/dotprod_rrrf.mmx.c` · `dotprod_rrrf_execute_mmx`
Signal: a SIMD loop that extracts all lanes of each product vector and adds them to a scalar total on every iteration.
Source: https://github.com/jgaeddert/liquid-dsp/commit/5e11c7b56 (MIT)
Before:
```c
union { __m128 v; float w[4]; } s;
float total = 0.0f;
for (i=0; i<t; i+=4) {
    v = _mm_loadu_ps(&_x[i]);
    h = _mm_loadu_ps(&_q->h[i]);
    s.v = _mm_mul_ps(v, h);
    total += s.w[0] + s.w[1] + s.w[2] + s.w[3];
}
```
After:
```c
__m128 s;
union { __m128 v; float w[4]; } sum;
sum.v = _mm_load_ps(zeros);
for (i=0; i<t; i+=4) {
    v = _mm_loadu_ps(&_x[i]);
    h = _mm_loadu_ps(&_q->h[i]);
    s = _mm_mul_ps(v, h);
    sum.v = _mm_hadd_ps( sum.v, s );
}
__m128 z = _mm_load_ps(zeros);
sum.v = _mm_hadd_ps(sum.v, z);
sum.v = _mm_hadd_ps(sum.v, z);
float total = sum.w[0];
```

### liquid-dsp 0c8aa65ca 2022-11-19 · `src/dotprod/src/dotprod_rrrf.avx.c` · `dotprod_rrrf_execute_avx`
Signal: a vectorized reduction loop that calls a horizontal dot-product intrinsic (dpps/_mm_dp_ps/_mm256_dp_ps) on each iteration and adds the result to an accumulator.
Source: https://github.com/jgaeddert/liquid-dsp/commit/0c8aa65ca (MIT)
Before:
```c
__m256 sum = _mm256_setzero_ps();
unsigned int t = (_q->n >> 3) << 3;
for (i=0; i<t; i+=8) {
    v = _mm256_loadu_ps(&_x[i]);
    h = _mm256_load_ps(&_q->h[i]);
    s = _mm256_dp_ps(v, h, 0xff);
    sum = _mm256_add_ps(sum, s);
}
float w[8] __attribute__((aligned(32)));
_mm256_store_ps(w, sum);
float total = w[0] + w[4];
```
After:
```c
__m256 sum = _mm256_setzero_ps();
unsigned int t = (_q->n >> 3) << 3;
for (i=0; i<t; i+=8) {
    v = _mm256_loadu_ps(&_x[i]);
    h = _mm256_load_ps(&_q->h[i]);
    s = _mm256_mul_ps(v, h);
    sum = _mm256_add_ps(sum, s);
}
// fold down into single value
__m256 z = _mm256_setzero_ps();
sum = _mm256_hadd_ps(sum, z);
sum = _mm256_hadd_ps(sum, z);
float w[8] __attribute__((aligned(32)));
_mm256_store_ps(w, sum);
float total = w[0] + w[4];
```

### CMSIS-DSP 4b4d5322 2020-09-16 · `Source/SVMFunctions/arm_svm_linear_predict_f32.c` · `arm_svm_linear_predict_f32`
Signal: several vector accumulators each reduced horizontally to a scalar, then each multiplied by a different scalar weight and added together.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/4b4d5322 (Apache-2.0)
Before:
```c
sum += *pDualCoef++ * vecAddAcrossF32Mve(acc0);
sum += *pDualCoef++ * vecAddAcrossF32Mve(acc1);
sum += *pDualCoef++ * vecAddAcrossF32Mve(acc2);
sum += *pDualCoef++ * vecAddAcrossF32Mve(acc3);
pSrcA += numCols * 4;
```
After:
```c
acc0 = vmulq_n_f32(acc0, *pDualCoef++);
acc0 = vfmaq_n_f32(acc0, acc1, *pDualCoef++);
acc0 = vfmaq_n_f32(acc0, acc2, *pDualCoef++);
acc0 = vfmaq_n_f32(acc0, acc3, *pDualCoef++);
sum += vecAddAcrossF32Mve(acc0);
pSrcA += numCols * 4;
```

### CMSIS-DSP 3d5fb837 2022-08-10 · `Source/BasicMathFunctions/arm_dot_prod_f64.c` · `arm_dot_prod_f64`
Signal: a scalar loop accumulating products of two double arrays into a single sum, one element per iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/3d5fb837 (Apache-2.0)
Before:
```c
float64_t sum = 0.;
blkCnt = blockSize;
while (blkCnt > 0U)
{
    sum += (*pSrcA++) * (*pSrcB++);
    blkCnt--;
}
*result = sum;
```
After:
```c
float64_t sum = 0.;
float64x2_t sumV = vdupq_n_f64(0.0);
blkCnt = blockSize >> 1U;
while (blkCnt > 0U)
{
    float64x2_t a = vld1q_f64(pSrcA);
    float64x2_t b = vld1q_f64(pSrcB);
    sumV = vmlaq_f64(sumV, a, b);
    pSrcA += 2;
    pSrcB += 2;
    blkCnt--;
}
sum = vaddvq_f64(sumV);
blkCnt = blockSize & 1;
while (blkCnt > 0U)
{
    sum += (*pSrcA++) * (*pSrcB++);
    blkCnt--;
}
*result = sum;
```

## duckstation-234 — Guarantee alignment so vector loads can be aligned

### Generic form
Before:
```text
ctx: bytes left[16]; pointer above; bytes skip[8]; ...   # arbitrary packing
row_stride = width * bytes_per_pixel
input buffer: exactly payload size
```
After:
```text
ctx: aligned(16) bytes left[16]; aligned(8) bytes skip[8]; ...; pointers after
row_stride = round_up(width * bytes_per_pixel, VECTOR_BYTES)
input buffer: payload size + PADDING (32 zero bytes)
```

### liquid-dsp d64eab2ca 2012-01-26 · `src/dotprod/src/dotprod_rrrf.mmx.c` · `dotprod_rrrf_create`
Signal: a SIMD loop that uses unaligned load instructions on a buffer it allocated itself with plain malloc.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d64eab2ca (MIT)
Before:
```c
// allocate memory for coefficients
q->h = (float*) malloc( q->n*sizeof(float) );
memmove(q->h, _h, _n*sizeof(float));
/* ... in execute ... */
for (i=0; i<t; i+=4) {
    v = _mm_loadu_ps(&_x[i]);
    h = _mm_loadu_ps(&_q->h[i]);     // unaligned
    s = _mm_mul_ps(v, h);
    sum.v = _mm_add_ps( sum.v, s );
}
/* ... destroy: free(_q->h); */
```
After:
```c
// allocate memory for coefficients, 16-byte aligned
q->h = (float*) _mm_malloc( q->n*sizeof(float), 16);
memmove(q->h, _h, _n*sizeof(float));
/* ... in execute ... */
for (i=0; i<t; i+=4) {
    v = _mm_loadu_ps(&_x[i]);
    h = _mm_load_ps(&_q->h[i]);      // aligned
    s = _mm_mul_ps(v, h);
    sum.v = _mm_add_ps( sum.v, s );
}
/* ... destroy: _mm_free(_q->h); */
```

### liquid-dsp 4899de10c 2022-11-03 · `src/filter/src/fftfilt.proto.c` · `fftfilt_create`
Signal: buffers passed to an external SIMD-optimized FFT or vector library's plan-creation call are allocated with plain malloc instead of the library's aligned allocation routine.
Source: https://github.com/jgaeddert/liquid-dsp/commit/4899de10c (MIT)
Before:
```c
q->time_buf = (float complex *) malloc((2*q->n)* sizeof(float complex));
q->freq_buf = (float complex *) malloc((2*q->n)* sizeof(float complex));
q->fft  = FFT_CREATE_PLAN(2*q->n, q->time_buf, q->freq_buf, FFT_DIR_FORWARD, FFT_METHOD);
/* ... destroy ... */
free(_q->time_buf);
free(_q->freq_buf);
```
After:
```c
// liquid.internal.h (FFTW branch / fallback branch)
#   define FFT_MALLOC  fftwf_malloc
#   define FFT_FREE    fftwf_free
/* ... else ... */
#   define FFT_MALLOC  malloc
#   define FFT_FREE    free

q->time_buf = (float complex *) FFT_MALLOC((2*q->n)* sizeof(float complex));
q->freq_buf = (float complex *) FFT_MALLOC((2*q->n)* sizeof(float complex));
q->fft  = FFT_CREATE_PLAN(2*q->n, q->time_buf, q->freq_buf, FFT_DIR_FORWARD, FFT_METHOD);
/* ... destroy ... */
FFT_FREE(_q->time_buf);
FFT_FREE(_q->freq_buf);
```

## duckstation-235 — Load adjacent scalar fields as one vector

### Generic form
Before:
```text
function size_of(t):
    return pair(load_u16(t, WIDTH), load_u16(t, HEIGHT))    // two loads, two moves, one merge
```
After:
```text
// checked at compile time: HEIGHT == WIDTH + 2
function size_of(t):
    return widen_u16_lanes(load_u32(t, WIDTH))              // one load, one widen
// 1.7x, and 3.95x with newer vector instructions, when the result is used as a vector
// two 16-bit stores just before this load cannot be forwarded to it: a stall if t was only just written
```

## duckstation-239 — Put fields that are used together next to each other

### Generic form
Before:
```text
record Device:                               // declared in the order the features were written
    current_buffer: 8 bytes                  // hot, line 0
    extension_flags: 120 bytes
    dirty_flags: 8 bytes                     // hot, line 2
    debug_names: 120 bytes
    pipeline: 8 bytes                        // hot, line 4
    limits: 120 bytes
    layout: 8 bytes                          // hot, line 6
    settings: 184 bytes
```
After:
```text
record Device, aligned to 64 bytes:
    current_buffer: 8 bytes                  // everything one draw call reads: one line
    dirty_flags: 8 bytes
    pipeline: 8 bytes
    layout: 8 bytes
    extension_flags: 120 bytes               // cold data behind it
    debug_names: 120 bytes
    limits: 120 bytes
    settings: 184 bytes
// 2x for dependent accesses to 40,000 objects, 1.2x for 1,000, 1.0x when all lines are in the first-level cache
// 0.9-1.3x when independent accesses let the CPU fetch the four lines at once
```

## duckstation-242 — Store many small strings in one bump-allocated pool and refer to them by offset

### Generic form
Before:
```text
function load_names(lines):
    names = []
    for s in lines: names.append(copy_string(s))         // one heap string each
    return names
function name(names, i): return names[i]
```
After:
```text
function load_names(lines):
    pool = []; at = []
    for s in lines:
        at.append(len(pool))
        extend(pool, s)
        pool.append(0)               // terminator; or store the length instead
    return {pool: pool, at: at}
function name(t, i): return string_at(t.pool, t.at[i])
// 3.5-5.9x to store; random reads 1.0-2.3x, a tie when everything is in cache
// strings must not contain the terminator; hold offsets, not pointers, while the pool grows
```

## duckstation-243 — Use a sorted flat array instead of a node-based hash map for read-mostly indexes

### Generic form
Before:
```text
m = hash_map or tree with one node per entry
lookup(k): follow node pointers until key == k
```
After:
```text
build: e = array of (key, value); sort(e by key)
lookup(k):
    i = lower_bound(e, k)
    return e[i].value if i < n and e[i].key == k else none
```

## duckstation-244 — Look up string keys by view so no temporary string is built

### Generic form
Before:
```text
find(map, bytes, len):
    key = newString(bytes, len)          # allocate and copy
    r = map.find(key)
    free(key)
    return r
```
After:
```text
find(map, bytes, len):
    view = (bytes, len)
    return map.find(view)                # hash(view) == hash(string)
```

## duckstation-246 — Check for a change before doing the expensive update

### Generic form
Before:
```text
function set_title(v):
    title = v
    layout()                                 // expensive, also when v is what it was
```
After:
```text
function set_title(v):
    if has_title and v == title: return      // has_title: false until the first call
    title = v
    has_title = true
    layout()
// 46-48x when 49 of 50 calls bring the same value: the comparison is almost free
// compare exactly what layout() reads; a changed list behind the same pointer would be missed
```

## duckstation-247 — Run speculative re-execution only when its input actually changed

### Generic form
Before:
```text
function poll(state, input):
    state.input = clone(input)
    state.output = replay(state.saved, input)        // redone on every poll
    return state.output
```
After:
```text
function poll(state, input):
    if state.output != none and same(state.input, input):
        return state.output                  // the prediction made earlier still holds
    state.input = clone(input)
    state.output = replay(state.saved, input)
    return state.output
// saves every replay whose input did not change; one short compare is the whole cost
// set state.output = none whenever state.saved changes
```

## duckstation-249 — Skip render passes that would have no effect

### Generic form
Before:
```text
function finish(gpu, image, effects, w, h):
    for e in effects:
        image = gpu.run(e, image, w, h)
    return image
```
After:
```text
function finish(gpu, image, effects, w, h):
    for e in effects:
        if has_effect(e, image, w, h):
            image = gpu.run(e, image, w, h)
    return image
function has_effect(e, image, w, h):     // ask what the pass would change, not whether some size differs somewhere
    if e.kind == "scale":
        return image.w != w or image.h != h
    if e.kind == "blur":
        return e.radius > 0 and not image.one_colour
    return true
// counted: 1 instead of 3 passes over the screen when the size fits and the background is empty
```

## duckstation-252 — Keep a small dedicated buffer for per-draw constants

### Generic form
Before:
```text
function draw_with(g, c):                // c: 32 bytes for this draw alone
    at = reserve(g.ring, 32, 256)        // the binding must start at a multiple of 256
    copy_into(g.ring, at, c)
    bind_uniforms(at)
    draw(g)
```
After:
```text
function draw_with(g, c):
    if not same(g.pushed, c):            // starts as none; also none after a change of the layout
        push_constants(c)                // goes into the command buffer: at most 128 bytes everywhere
        g.pushed = c
    draw(g)
// counted, 1,000 draws, half of them with the constants of the one before: 16,192 bytes instead of
// 256,000, and no binding to change
```

## duckstation-253 — Do the CPU work before blocking on a fence, when it's safe

### Generic form
Before:
```text
function next_frame(g):
    wait_fence(g.frames[g.at])           // the CPU does nothing meanwhile
    g.at = (g.at + 1) % len(g.frames)
    if not is_done(g.frames[g.at]):
        wait_fence(g.frames[g.at])
    prepare(g.frames[g.at])
```
After:
```text
function next_frame(g):
    sent = g.frames[g.at]                // this one must be done before we go on
    g.at = (g.at + 1) % len(g.frames)
    free = g.frames[g.at]
    if is_done(free):
        prepare(free)                    // while the GPU is still busy with sent
        wait_fence(sent)
    else:
        wait_fence(sent)                 // it comes later in the queue, so free is then done as well
        prepare(free)
// simulated, GPU 10 ms, 2 ms to prepare, 3 ms other work: a frame takes 13 ms instead of 15
```

## duckstation-254 — Choose the fastest equivalent API per driver

### Generic form
Before:
```text
function save_picture(gpu, t):
    return gpu.read_texture(t)           // the way in the textbook
```
After:
```text
WAYS = {vendor_a: "through a buffer", vendor_b: "copy to an image"}      // measured on each; others: standard
function on_start(gpu):
    gpu.way = WAYS[gpu.vendor] ?? "standard"     // once
    if gpu.way == "through a buffer" and not gpu.has_buffers:
        gpu.way = "standard"
function save_picture(gpu, t):
    if gpu.way == "through a buffer":
        return gpu.read_through_buffer(t)
    if gpu.way == "copy to an image":
        return gpu.read_through_image(t)
    return gpu.read_texture(t)
// not timed here: drivers have differed several times over in such calls
// write the version of the driver next to each entry and measure again: the list grows old
```

## duckstation-257 — Keep expensive system handles alive, and update them in place

### Generic form
Before:
```text
function set_volume(app, value):
    app.stream.close()
    app.context.close()
    app.context = open_context()         // slow, and some drivers lose memory each time
    app.stream = app.context.open_stream({volume: value})
```
After:
```text
CONTEXT = {handle: none, users: 0}
function acquire_context():              // under a lock if several threads may call it
    if CONTEXT.users == 0:
        CONTEXT.handle = open_context()
    CONTEXT.users += 1
    return CONTEXT.handle
function release_context():
    CONTEXT.users -= 1
    if CONTEXT.users == 0:
        CONTEXT.handle.close()
        CONTEXT.handle = none
function set_volume(app, value):
    app.stream.set_volume(value)         // the stream goes on
// counted for 100 changes and 3 streams: 1 instead of 103 contexts opened
```

## duckstation-260 — Defer startup work until first use, and make it thread-safe with call_once

### Generic form
Before:
```text
register_all():
  for each component:
    component.build_static_tables()      # runs for all, used or not
```
After:
```text
component.open():
  run_once(component.once_flag, build_static_tables)
  ...
# small tables: emit as constant data at build time
# rare resources: create on first request and keep
```

## duckstation-261 — Prefetch what the user is about to need

### Generic form
Before:
```text
function draw_grid(grid, first, rows):
    for i in first..first + rows:
        if i < grid.count:
            grid.draw(i, grid.pictures.get_or_request(i))        // empty until the picture has arrived
```
After:
```text
function draw_grid(grid, first, rows):
    for i in first..first + rows:
        if i < grid.count:
            grid.draw(i, grid.pictures.get_or_request(i))
    for i in first + rows..min(first + rows + AHEAD, grid.count):
        grid.pictures.request_later(i)   // after everything that is visible; does nothing if known
AHEAD = 20                               // rows; two screens for 10 visible rows
// simulated, 1 row in 50 ms, 200 ms for a picture: no empty picture after the first screen instead of 4 in each frame
// downloads that nobody will look at cost traffic: only one or two screens
```

## duckstation-262 — Persistent download cache with request coalescing

### Generic form
Before:
```text
function get_asset(url, on_ready):
    path = file_name_of(url)             // one small file per asset
    if file_exists(path):
        on_ready(read_whole_file(path))
        return
    download(url, on_ready, path)        // twice if two ask at the same time
```
After:
```text
function get_asset(s, url, on_ready):    // s.index: url -> {at, size}, loaded at the start
    e = get(s.index, url)
    if e != none:
        on_ready(read_file_at(s.blob, e.at, e.size))
        return
    if has(s.waiting, url):
        append(get(s.waiting, url), on_ready)    // the download is on its way
        return
    put(s.waiting, url, [on_ready])
    start_download(url)
function on_downloaded(s, url, data):    // data is none after an error
    if data != none:
        write_file_at(s.blob, s.end, data)
        put(s.index, url, {at: s.end, size: len(data)})
        append_index(s, url, s.end, len(data))   // after the data: a crash loses one asset
        s.end += len(data)
    callbacks = get(s.waiting, url)
    remove(s.waiting, url)               // first: a callback may ask for it again
    for f in callbacks:
        f(data)
// simulated with many repeats: 3.5x fewer downloads
// the blob only grows: write a new one when most of it is unused
```

## duckstation-267 — Invalidate only the parts that changed

### Generic form
Before:
```text
function on_titles_changed(view, rows):
    for r in 0..len(rows):
        for c in 0..COLUMNS:
            view[r][c] = measure(rows[r][c])
```
After:
```text
function on_titles_changed(view, rows):
    for r in 0..len(rows):
        view[r][TITLE] = measure(rows[r][TITLE])     // only the column that changed
// 6x with 6 columns: the work falls to the share that changed
// the event must name everything it touched; use the full reset for changes of unknown extent
```

## duckstation-268 — Poll inputs only when something consumes them

### Generic form
Before:
```text
function each_ms(s):
    v = read_sensor()                    // nobody may be listening
    for l in s.listeners:
        l.handler(v)
```
After:
```text
function add_listener(s, l):
    append(s.listeners, l)
    if len(s.listeners) == 1:
        start_polling(s)
function remove_listener(s, l):
    if contains(s.listeners, l):
        remove(s.listeners, l)
        if len(s.listeners) == 0:
            stop_polling(s)
function each_ms(s):                     // only while the polling runs
    v = read_sensor()
    for l in copy_of(s.listeners):       // a handler may remove itself
        l.handler(v)
// counted, a listener for a tenth of the time: 10x fewer reads
```

## duckstation-269 — Use a plain function pointer and inline payload for queued commands

### Generic form
Before:
```text
queue = locked list of closures
record: queue.push(new Closure(draw, args))
replay: while c = queue.pop(): c.call(); free(c)
```
After:
```text
record: r = buffer.head
        r.run = run_draw;  r.args = args
        buffer.head += aligned_size(r)
flush:  publish(buffer.tail, buffer.head)       // becomes begin, end
        buffer.tail = buffer.head
replay: p = begin
        while p != end: p += p.run(driver, p)   // returns the size
function run_draw(driver, r):
    driver.draw(r.args)
    return aligned_size(r)
```

## duckstation-271 — Write header functions so the linker can deduplicate them

### Generic form
Before:
```text
// limits.h, included by many files
static int limit(int x) { return x < 0 ? 0 : x > 255 ? 255 : x; }        // each file gets a copy of its own
static const int STEPS[256] = { 1, 2, 3 };       // and so does the table
```
After:
```text
// limits.h, C++17
inline int limit(int x) { return x < 0 ? 0 : x > 255 ? 255 : x; }        // the linker keeps one of them
inline constexpr int STEPS[256] = { 1, 2, 3 };   // one table for the whole program
// measured with Visual C++ for 40 files: a program of 13 instead of 53 KB with optimisation, 15 instead of 59 KB without; most of it is the table
// all files must contain the same text: different versions under one name are an error that no tool reports
```

## duckstation-272 — Return one named object so the compiler can elide the copy

### Generic form
Before:
```text
function parse(text):
    if length(text) == 0:
        empty = make_record()            // a second object: the compiler cannot build both in place
        empty.valid = false
        return copy_of(empty)
    r = make_record()
    r.valid = true
    r.words[0] = length(text)
    return copy_of(r)
```
After:
```text
function parse(text, r):                 // r: the caller's place, handed over by the compiler
    r.valid = false                      // the only local object, returned on every path
    r.words = zeros(4)
    if length(text) == 0:
        return r
    r.valid = true
    r.words[0] = length(text)
    return r
// timed: 1.8 to 2.1x faster with 32 bytes, 2.4 to 4.3x with 256, 1.5 to 2.2x with 4 KB
// a forced move of the local ("return move(r)") switches this off again
```

## duckstation-273 — Format numbers with locale-free primitives, not streams

### Generic form
Before:
```text
function label(value):
    s = new_text_stream(user_locale)         // allocates, looks up formatting objects
    s.write(value)
    return s.text()
```
After:
```text
function label(value):
    buf = array(20, 0)                       // on the stack; 20 digits hold any 64-bit value
    at = 20
    repeat:
        at -= 1
        buf[at] = 48 + value % 10
        value = value / 10
        if value == 0: break
    return text_from_codes(buf[at..20])
// 5.5x
// only where the output must not follow the user's locale
```

## duckstation-274 — Don't compress data that is already compressed

### Generic form
Before:
```text
function add_file(a, name, data):
    write_entry(a, name, "compressed", compress(data))
```
After:
```text
function add_file(a, name, data):
    if len(data) < 64 or is_packed_format(data):    // by the first bytes: PNG, JPEG, ZIP, zstd
        write_entry(a, name, "stored", data)
        return
    first = compress(data[0..min(len(data), 65536)])
    if len(first) > 0.95 * min(len(data), 65536):   // a sample shows it for all other formats
        write_entry(a, name, "stored", data)
        return
    write_entry(a, name, "compressed", compress(data))
// timed with deflate, 1 MB of noise and a packed file of 425 KB: 0.7 instead of 18 ms; the archive
// is as large (1.69 and 1.69 MB)
// data can start with a part that does not shrink: then the sample is wrong
```

## duckstation-276 — Keep snapshots in the cheaper memory tier

### Generic form
Before:
```text
function take_snapshot(m):
    t = m.gpu.create(m.width * m.scale, m.height * m.scale)      // scarce memory
    m.gpu.copy(m.picture, t)
    m.ring.push({state: copy_of(m.state), picture: t})
```
After:
```text
function take_snapshot(m):               // m.twin: the picture at its original size, kept in main memory anyway
    m.ring.push({state: copy_of(m.state), picture: copy_of(m.twin)})
function restore(m, s):
    m.state = copy_of(s.state)
    m.twin = copy_of(s.picture)
    m.gpu.enlarge_into(m.picture, m.twin)        // less sharp until everything has been drawn again
// computed for 60 snapshots of 1024 x 512 pixels at scale 4: 63 MB of main memory (2 bytes a pixel)
// instead of 2.0 GB on the GPU (4 bytes)
```

## duckstation-278 — Replace a register-select switch with a table of (pointer, mask) pairs

### Generic form
Before:
```text
function read(regs, sel):            // out-of-line, called once per access
    if sel == 0: return regs[12]
    if sel == 1: return regs[3] & 0xFF
    if sel == 2: return regs[8]
    if sel == 3: return regs[1] & 0xF0F0
    return 0                         // sel is below 8
```
After:
```text
ALL = 0xFFFFFFFF
FIELD = [(12, ALL), (3, 0xFF), (8, ALL), (1, 0xF0F0), (0, 0), (0, 0), (0, 0), (0, 0)]
function read(regs, sel):
    (index, mask) = FIELD[sel]       // one entry for every possible sel
    return regs[index] & mask        // mask 0 makes unused selectors read as 0
// 1-5.5x per call with 10 cases
// slower (0.2-0.9x) if the switch can be inlined in a loop where the registers do not change
```

## duckstation-279 — Put per-opcode metadata next to the handler pointer in a constexpr table

### Generic form
Before:
```text
function on_command(op, have):
    return handlers[op](have)             // each handler starts: if have < its length return false
```
After:
```text
// table entry: the function and the number of words it needs, constant data
function on_command(op, have):
    e = table[op]
    if have < e.words: return false       // no indirect call when input is missing
    e.run(have)
    return true
// 40% of the calls short of input: 1.85-1.9x
```

## duckstation-281 — Bake decode-time flags into specialized handlers when the caller resolves them once

### Generic form
Before:
```text
function decode(word):
    return {word: word, run: shift}
function shift(g, word):                 // decodes amount and kind at every execution
    n = (word >> 4) & 31
    if (word & 1) != 0:
        g[0] = u32(g[0] << n)
    else:
        g[0] = u32(g[0]) >>> n
```
After:
```text
function decode(word):                   // done once for code that runs many times
    n = (word >> 4) & 31
    if (word & 1) != 0:
        return {word: word, run: shift_left_by(n)}
    return {word: word, run: shift_right_by(n)}
function shift_left_by(n):               // compiled code: one instance for each n, no test inside
    return (g, word) => (g[0] = u32(g[0] << n))
function shift_right_by(n):
    return (g, word) => (g[0] = u32(g[0]) >>> n)
// timed for loops over pixels whose variant was stored with the span: 1.2 to 1.5x faster with 4 pixels,
// 1.7 to 6.4x from 32 on, 0.7 to 1.9x of a look-up by mode for each span
```

## duckstation-283 — Store a fixed-capacity container inline instead of behind a heap pointer

### Generic form
Before:
```text
struct Queue {data: pointer, capacity, head, count}
function push(q, x):
    if q.count == q.capacity: return false
    q.data[(q.head + q.count) mod q.capacity] = x
    q.count += 1
    return true
```
After:
```text
struct Queue {data: 16 items inside the struct, head: 32 bits, tail: 32 bits}
function push(q, x):
    if q.tail - q.head == 16: return false   // the counters run free and wrap around
    q.data[q.tail & 15] = x
    q.tail += 1
    return true
function pop(q):
    if q.tail == q.head: return NONE
    q.head += 1
    return q.data[(q.head - 1) & 15]
// 1.4-1.55x for a push and a pop
// every object carries the full capacity: only for small, known maxima
```

## duckstation-285 — Keep optional-value flags in a shared bitmask

### Generic form
Before:
```text
function new_settings():
    s = {}
    for f in 0..24:
        s[f] = {set: false, value: 0}    // the flag takes 4 bytes, because the value is aligned
    return s
function change(s, f, x):
    s[f].set = true
    s[f].value = x
function value_of(s, f, standard):
    if s[f].set:
        return s[f].value
    return standard
```
After:
```text
function new_settings():
    return {set: 0, value: zeros(24)}    // one bit for each field, up to 32 fields
function change(s, f, x):
    s.set = s.set | (1 << f)
    s.value[f] = x
function value_of(s, f, standard):
    if ((s.set >>> f) & 1) != 0:
        return s.value[f]
    return standard
// timed: 100 instead of 192 bytes, one read 0.9 to 1.5x; going through the fields that are set 6x
// faster or more while few are set, 0.5x when all are
// if every field is set anyway, plain values without flags are best
```

## duckstation-291 — Invalidate only the affected cache entries instead of flushing everything

### Generic form
Before:
```text
function on_write(cache, addr, count):       // direct-mapped, 256 lines of 8 words; tag 0 = empty
    for i in 0..256: cache.tag[i] = 0
```
After:
```text
function on_write(cache, addr, count):       // count >= 1
    for line in addr / 8 ..= (addr + count - 1) / 8:
        i = line % 256
        if cache.tag[i] == line + 1: cache.tag[i] = 0      // tags store line + 1
// writes of 16 words: 1.7x with 4 reads per write, 3.7x with 64, 1.9x with 1,024
// a range of more than 256 lines should flush instead
```

## duckstation-292 — Use 16-bit multiply-add when value bounds prove it cannot overflow

### Generic form
Before:
```text
for each output i:
    acc = 0
    for k in 0..taps:
        acc = saturating_add(acc, coeff32[k] * sample[i + k])
    out[i] = acc
```
After:
```text
assert sum(abs(coeff)) * MAX_ABS_SAMPLE < 2^31   # proven once
for each output i:
    acc = zero_vector_i32
    for k in 0..taps step LANES16:
        # 16x16 multiply, adjacent products added into 32-bit lanes
        acc += pairwise_multiply_add(load16(coeff16 + k), load16(sample + i + k))
    out[i] = horizontal_sum(acc)
```

## duckstation-295 — Process packed sub-word items in pairs to halve loop overhead

### Generic form
Before:
```text
function decode(bytes, palette):
    out = []
    for i in 0..2 * len(bytes):
        b = bytes[i >> 1]                    // read twice
        v = if (i & 1) == 0 then b & 15 else b >> 4
        out.append(palette[v])
    return out
```
After:
```text
function decode(bytes, palette):
    out = []
    for b in bytes:                          // one load, two outputs
        out.append(palette[b & 15])
        out.append(palette[b >> 4])
    return out
// 1.43-1.75x for a palette lookup
// 1.1-1.24x where each sample depends on the one before it
```

## duckstation-296 — Special-case inputs where most of the work collapses to zero

### Generic form
Before:
```text
for block in blocks:
    (shift, k0, k1) = header(block)
    for i in 0..28:
        x = sign_extended_nibble(block, i) << 12 >> shift
        y = clamp16(x + ((old * k0 + older * k1 + 32) >> 6))   // waits for the last sample
        out[i] = y;  older = old;  old = y
```
After:
```text
for block in blocks:
    (shift, k0, k1) = header(block)
    if k0 == 0 and k1 == 0:                    // no feedback: samples are independent
        for i in 0..28: out[i] = sign_extended_nibble(block, i) << 12 >> shift
        old = out[27];  older = out[26]        // the next block may use them
        continue
    ... general loop ...
// count how often the case occurs: no gain when no block qualifies
```

## duckstation-297 — Skip computing an output that will be multiplied by zero

### Generic form
Before:
```text
function render(f, input, gain, out):        // out accumulates several voices
    f.history.append(input)
    for i in 0..len(input): out[i] += filter(f.history, i) * gain
```
After:
```text
function render(f, input, gain, out):
    f.history.append(input)                  // always, so the filter resumes exactly
    if gain == 0: return
    for i in 0..len(input): out[i] += filter(f.history, i) * gain
// 32-tap filter, blocks of 128: 1.9x when half of the blocks have zero gain, over 130x when all have
// a tie when none has; a filter with feedback must also keep its own state up to date
```

## duckstation-299 — Factor algebra to cut multiplies

### Generic form
Before:
```text
function area2(x0, y0, x1, y1, x2, y2):
    return x0 * y1 + x1 * y2 + x2 * y0 - x0 * y2 - x1 * y0 - x2 * y1
```
After:
```text
function area2(x0, y0, x1, y1, x2, y2):
    return x0 * (y1 - y2) + x1 * (y2 - y0) + x2 * (y0 - y1)
// 1.5x, but 1.07x with wide-vector code generation
// floating point rounds differently
```

## duckstation-300 — Use invariants to pick a cheaper equivalent operation

### Generic form
Before:
```text
function level(x):
    return max(floor_to_zero(x / 8), 0)  // a signed division needs a correction below zero
```
After:
```text
function level(x):
    return max(x >> 3, 0)                // differs from x / 8 only below zero, and there max()
                                         // makes both 0
// timed, 4,096 numbers in a loop: 1.15-1.2x
```

## duckstation-301 — Go branchless where the outcome is data-dependent and unpredictable

### Generic form
Before:
```text
if v > MAX: v = MAX; flag = 1
elif v < MIN: v = MIN; flag = 1
```
After:
```text
c = min(max(v, MIN), MAX)                // conditional moves, no branch
flag |= (c != v)
v = c
// keep the branchy form where saturation is rare and predictable
```

## duckstation-302 — Vectorize a separable 2D transform across rows and transpose between passes

### Generic form
Before:
```text
for y in 0..8:
    row = load(block, 8 * y, 8)
    for x in 0..8:
        out[8 * y + x] = sum_lanes(mul(row, load(mt, 8 * x, 8)))   // mt: m transposed. One output each
```
After:
```text
// mp[z]: rows 2z and 2z+1 of m, interleaved: m[2z][0], m[2z+1][0], m[2z][1], m[2z+1][1], ...
for y in 0..8:
    sums = fill(8, 0)
    for z in 0..4:
        pair = repeat_pair(block[8 * y + 2 * z], block[8 * y + 2 * z + 1], 8)
        sums = add(sums, multiply_add_pairs(pair, mp[z]))         // adds to all 8 outputs
    store(out, 8 * y, sums)
// 1.6x over one dot product per output with 128-bit vectors, 3.5x with wider ones
// 4.8-8.4x over the scalar triple loop. For the second pass transpose the 8 rows in registers
// 16-bit inputs, 32-bit sums: check the range before narrowing
```

## duckstation-303 — Compute shared terms once per larger unit

### Generic form
Before:
```text
for i in 0..n:                        // stage 1: replicate
    wide[2 * i] = chroma[i]
    wide[(2 * i) + 1] = chroma[i]
for i in 0..(2 * n):                  // stage 2: combine
    out[i] = clamp(luma[i] + ((wide[i] * 91881) >> 16))
```
After:
```text
for i in 0..n:
    add = (chroma[i] * 91881) >> 16   // once per pair
    out[2 * i] = clamp(luma[2 * i] + add)
    out[(2 * i) + 1] = clamp(luma[(2 * i) + 1] + add)
```

## duckstation-304 — Index with the natural element width instead of gathering words and extracting fields

### Generic form
Before:
```text
for g in 0..n step 8:                        // x[i]: byte position of each texel, n a multiple of 8
    x8 = load(x, g, 8)
    words = gather_u16(texture, x8)          // the 16-bit word that holds the byte
    idx = extract_byte(words, x8)            // variable shift per lane, mask
    for k in 0..8: out[g + k] = palette[idx[k]]    // lanes go back to scalar registers
```
After:
```text
for i in 0..n:
    out[i] = palette[texture[x[i]]]          // the byte itself is the index
// 1.65-1.84x over the gather, 1.4-1.5x over a scalar word load with shift and mask
// works only while an index fills whole bytes; for 4-bit indices the word and the shift stay
```

## duckstation-306 — Replace a gather with one contiguous load when the access pattern is sequential

### Generic form
Before:
```text
for g in 0..n step 8:                        // u: texel index of each pixel, n a multiple of 8
    store(out, g, gather(texture, load(u, g, 8)))     // about one load per lane
```
After:
```text
for g in 0..n step 8:
    idx = load(u, g, 8)
    first = u[g]
    if all_true(equal(idx, add(fill(8, first), [0, 1, 2, 3, 4, 5, 6, 7]))):
        store(out, g, load(texture, first, 8))        // consecutive: one load
    else:
        store(out, g, gather(texture, idx))
// step 1: 2.9x. Random indices: 0.87-0.97x, the price of the test
// if the step is known for a whole row, test it once per row
```

## duckstation-308 — Take the slow overlap-safe path only when the regions really overlap

### Generic form
Before:
```text
function copy(mem, src, dst, n):
    if src < dst:                            // too loose: most of these do not overlap
        for i in n - 1 down to 0: mem[dst + i] = mem[src + i]     // one word at a time
    else: bulk_copy(mem, src, dst, n)
    return mem
```
After:
```text
function copy(mem, src, dst, n):
    if src < dst and dst < src + n:          // the destination really lies inside the source
        for i in n - 1 down to 0: mem[dst + i] = mem[src + i]
    else: bulk_copy(mem, src, dst, n)
    return mem
// 2.5-2.9x for 16 words, 10.5x for 1,024 words, when source and destination do not overlap
```

## duckstation-310 — Don't reorder a priority queue for an update that ends where it started

### Generic form
Before:
```text
function run_now(queue, e, ticks):   // queue is sorted by due time
    unlink(queue, e)
    e.due = 0
    insert_sorted(queue, e)          // to the front
    e.run(ticks)
    unlink(queue, e)
    e.due = ticks + e.period
    insert_sorted(queue, e)          // walks back to about where it was
```
After:
```text
function run_now(queue, e, ticks):
    e.run(ticks)                     // e keeps its place in the queue
    e.due = ticks + e.period
    if in_order(e): return           // still between its two neighbours
    unlink(queue, e)
    insert_sorted(queue, e)
// 12-23x with 8 events, 83-156x with 64, when the event returns to the same place
// the callback must not expect e to be at the front, nor reschedule e itself
```

## duckstation-311 — Answer reads by computing a projected value instead of advancing the simulation

### Generic form
Before:
```text
function read(t, now, i):
    elapsed = now - t.last
    for k in 0..len(t.counter):              // brings every counter up to date
        t.counter[k] = (t.counter[k] + elapsed * t.rate[k]) & 0xFFFF
    t.last = now
    return t.counter[i]
```
After:
```text
function read(t, now, i):                    // changes nothing
    return (t.counter[i] + (now - t.last) * t.rate[i]) & 0xFFFF
// 4x with 6 counters, 39-42x with 64
// overflow side effects need their own scheduled update; do that update before changing any rate
```

## duckstation-312 — Early-out when an increment doesn't cross any threshold

### Generic form
Before:
```text
function add(t, ticks):              // t: count, target, raised; count <= 0xFFFF
    old = t.count
    new = old + ticks
    if new >= t.target and old < t.target: t.raised += 1
    if new > 0xFFFF:
        t.raised += 256
        new = new & 0xFFFF
    t.count = new
```
After:
```text
function add(t, ticks):
    old = t.count
    new = old + ticks
    if new <= 0xFFFF and (new < t.target or old >= t.target):  // crosses nothing
        t.count = new
        return
    cross(t, old, new)               // the full checks, out of line
// 2.1-3.1x with small steps, 1.1-1.3x when steps often cross
```

## duckstation-313 — Predict when the next interesting event can happen instead of stepping one unit at a time

### Generic form
Before:
```text
function run(c, end):                        // 1 <= c.rate <= c.limit, c.count < c.limit
    while c.now < end:
        c.now += 1
        c.count += c.rate
        if c.count >= c.limit:
            c.count -= c.limit
            fire(c, c.now)
```
After:
```text
function run(c, end):
    while c.now < end:
        steps = (c.limit - c.count + c.rate - 1) / c.rate          // first step that can fire
        steps = min(steps, end - c.now)
        c.now += steps
        c.count += steps * c.rate
        if c.count >= c.limit:
            c.count -= c.limit
            fire(c, c.now)
// 6-12x with an event every 100 steps, over 100x with one every 2,000
// loses (0.7x) with an event every 4 steps: the division costs more than the steps it saves
```

## duckstation-315 — Place co-accessed fields adjacently and load them as a pair

### Generic form
Before:
```text
function new_state():                    // 800 bytes lie between the two fields
    return {ticks: 0, registers: zeros(200), limit: 0}
function must_stop(s):                   // after every block of code
    return s.ticks >= s.limit
```
After:
```text
function new_state():                    // together, on an address that is a multiple of 8
    return {ticks: 0, limit: 0, registers: zeros(200)}
function must_stop(s):
    return s.ticks >= s.limit            // both come with one line, or as a pair with one load
// timed: 1.25x faster with 100,000 states in random order, no gain for one that stays in the cache
// one load of 8 bytes for both was no faster on x86 than two loads (0.9 to 1.0x)
```

### Opus 8cf872a1 2022-09-13 · `celt/kiss_fft.h`
Signal: a hot lookup table of structs made of two 16-bit fields, declared without explicit alignment, read on a 32-bit target.
Source: https://github.com/xiph/opus/commit/8cf872a1 (BSD-3-Clause)
Before:
```c
#  define kiss_twiddle_scalar opus_int16

typedef struct {
   kiss_twiddle_scalar r;
   kiss_twiddle_scalar i;
}kiss_twiddle_cpx;
```
After:
```c
#  define kiss_twiddle_scalar opus_int16
#  define KISS_TWIDDLE_CPX_ALIGNMENT (sizeof(opus_int32))

#if defined(__GNUC__) && defined(KISS_TWIDDLE_CPX_ALIGNMENT)
#define KISS_TWIDDLE_CPX_ALIGNED __attribute__((aligned(KISS_TWIDDLE_CPX_ALIGNMENT)))
#else
#define KISS_TWIDDLE_CPX_ALIGNED
#endif

typedef struct {
   kiss_twiddle_scalar r;
   kiss_twiddle_scalar i;
} KISS_TWIDDLE_CPX_ALIGNED kiss_twiddle_cpx;
```

## duckstation-316 — Specialize generated validation code on the data's size

### Generic form
Before:
```text
function same(a, b, n):
    for i in 0..n:
        if a[i] != b[i]:
            return false
    return true
```
After:
```text
function same(a, b, n):                  // n >= 16; W = 16 bytes for each compare; n is a constant here
    i = 0
    while i + W <= n:
        if not equal_block(a, b, i):
            return false
        i += W
    if i < n:
        return equal_block(a, b, n - W)  // overlaps the block before: no loop for the rest
    return true
// below 16 bytes: compare whole words with constants in the code, and no second address is needed
// counted, 16 to 256 bytes: 15x fewer compares, 1.7x fewer than blocks and single bytes for the rest
```

## duckstation-318 — Compile independent shaders and pipelines on a worker pool

### Generic form
Before:
```text
function compile_all(list):
    for s in list:
        if not compile(s):
            return false
    return true
```
After:
```text
function compile_all(list, pool):
    job = {next: 0, failed: false, list: list}
    n = min(pool.size, len(list) - 1)
    for i in 0..n:
        start(pool, worker, job)
    worker(job)                          // the caller helps, and is enough if n is 0
    wait_for_workers(pool, n)            // also after a failure: they still use job
    return not job.failed
function worker(job):
    while not load(job.failed):
        i = fetch_add(job.next, 1)       // each number is given out once
        if i >= len(job.list):
            return
        if not compile(job.list[i]):
            store(job.failed, true)
// simulated, 200 shaders of 5 to 15 ms on 8 threads: 7.9x faster; after an error each worker
// finishes only the one it is at
```

## duckstation-320 — Wrap native locks directly instead of using the standard library's heavier types

### Generic form
Before:
```text
function setup(o):
    o.lock = make_library_lock()         // 40 to 80 bytes, counts how often its owner took it
```
After:
```text
function setup(o):
    o.lock = 0                           // one word that lies in the object: SRWLOCK, futex
function with_lock(o, f):
    native_lock(o.lock)
    f()                                  // must not take the same lock again: it would wait for itself
    native_unlock(o.lock)
// timed, SRWLOCK (8 bytes) instead of a critical section (40 bytes): 3.6 instead of 4.8 ns alone,
// 1.4 to 4x faster with 24 to 96 threads, no difference with 4
```

## duckstation-321 — Replace a global lock in a hot handler with an ownership test and an atomic flag

### Generic form
Before:
```text
function on_fault(f):
    lock(guard.mutex)                    // every fault of every thread, also those of others
    handled = is_guarded(f.address) and handle(f)
    unlock(guard.mutex)
    return handled
```
After:
```text
function on_fault(f):
    if current_thread() != load(guard.owner):
        return false                     // not ours: the next handler
    if guard.active:                     // a fault inside the handler: a real error
        return false
    guard.active = true                  // only the owner gets here
    handled = is_guarded(f.address) and handle(f)
    guard.active = false
    return handled
// simulated, 1,500 random schedules of 3 threads: no lock taken; only the owner handles a fault,
// a fault inside the handler is passed on
```

## duckstation-322 — Don't take or retake locks you don't need

### Generic form
Before:
```text
function push(q, item):
    lock(q.mutex)
    append(q.items, item)
    unlock(q.mutex)
    update_state(q)
function update_state(q):
    lock(q.mutex)                            // the second time in one call
    q.busy = len(q.items) > 0
    unlock(q.mutex)
```
After:
```text
function push(q, item):
    lock(q.mutex)
    append(q.items, item)
    update_state_locked(q)
    unlock(q.mutex)
function update_state_locked(q):             // the caller holds q.mutex; the name says so
    q.busy = len(q.items) > 0
// 2x without contention (6 ns -> 3 ns); under contention the thread also queues once, not twice
// better too: nobody sees the item with the old state
// a helper that waits or calls back must not run with the lock held
```

## duckstation-324 — Keep a persistent worker thread instead of starting and stopping it

### Generic form
Before:
```text
each time work appears:
    th = create_thread(job)
    join(th)
```
After:
```text
at start: th = create_thread(worker)
worker:
    loop:
        lock(m)
        while queue empty and not stop: wait(cv, m)
        if queue empty: unlock(m); return    // stopping, all work done
        job = queue.pop();  unlock(m)
        run(job)
each time work appears:
    lock(m); queue.push(job); unlock(m); signal(cv)
```

## duckstation-326 — Produce directly into the shared ring buffer, and move heavy transforms to the consumer thread

### Generic form
Before:
```text
function play(ring, src):                    // producer
    tmp = make_samples(src)                  // staging buffer
    if len(tmp) > ring_free(ring):
        return                               // full: drop
    for x in tmp:                            // second pass over the data
        ring.data[ring.write % len(ring.data)] = x
        ring.write += 1
```
After:
```text
scratch = array(MAX_BLOCK)
function play(ring, src):                    // len(src) <= MAX_BLOCK
    pos = 0
    n = len(src)
    used = ring.write - load_acquire(ring.read)
    if len(ring.data) - used < n:
        make_samples_into(scratch, 0, src, 0, n)     // full: keep the producer's state right, drop
        return
    while pos < n:                           // two rounds when the span wraps
        at = (ring.write + pos) % len(ring.data)
        span = min(n - pos, len(ring.data) - at)
        make_samples_into(ring.data, at, src, pos, span)
        pos += span
    store_release(ring.write, ring.write + n)
// 6x per sample for a cheap conversion, more in a native build; little when making a sample is slow
// the consumer must never see a write position ahead of the data
```

## duckstation-327 — Track a dirty rectangle so clears and copies cover only what changed

### Generic form
Before:
```text
function end_frame(t):
    copy_rect(t, FULL)                   // the whole surface, for a few small changes
    clear_rect(t, FULL)
```
After:
```text
function note_write(t, r):               // t.dirty starts as none
    if t.dirty == none:
        t.dirty = r
    else:
        t.dirty = union(t.dirty, r)
function end_frame(t):
    if t.dirty == none:
        return
    copy_rect(t, t.dirty)
    clear_rect(t, t.dirty)
    t.dirty = none
// counted, 8 small changes in a frame of 1,024 x 512: pixels copied: 61% of the whole when they are
// scattered, 2.4% when close together; a merged list (pcsx2-273) 1.6% and 2.3%, in 6.9 and 1.1 calls
```

## duckstation-328 — Skip redundant graphics-API state updates, and batch the ones you do make

### Generic form
Before:
```text
function draw_all(gpu, draws):
    for d in draws:
        gpu.set_pipeline(d.pipeline)
        gpu.set_texture(d.texture)
        gpu.set_line_width(d.width)
        gpu.draw(d.mesh)
```
After:
```text
function draw_all(gpu, draws):           // starts unknown: other code may have changed the state
    pipeline, texture, width = none, none, none
    for d in draws:
        if d.pipeline != pipeline:
            gpu.set_pipeline(d.pipeline)
            pipeline = d.pipeline
        if d.texture != texture:
            gpu.set_texture(d.texture)
            texture = d.texture
        if d.has_lines and d.width != width:    // only for pipelines that use it
            gpu.set_line_width(d.width)
            width = d.width
        gpu.draw(d.mesh)
// counted for draws in runs of about 10 with equal state: 16 times fewer state calls
// forget the known state when another library has drawn in between
```

## duckstation-329 — Write GPU readback results with a compute shader directly into the destination buffer

### Generic form
Before:
```text
function read_encoded(gpu, source, w, h):
    t = gpu.create(w, h)                 // an image between the two
    gpu.draw_to(t, encode, source)
    gpu.copy_to_buffer(t, gpu.download)  // changes the order of the pixels back to rows
    gpu.wait()
    return gpu.download.memory[0..w * h]
```
After:
```text
function read_encoded(gpu, source, w, h):
    gpu.dispatch(encode_rows, w, h, {source: source, out: gpu.download.memory, w: w})
    gpu.wait()                           // the buffer is visible to the processor
    return gpu.download.memory[0..w * h]
function encode_rows(b, x, y):
    b.out[y * b.w + x] = encode(b.source, x, y)
// counted: 1 pass over the pixels instead of 2, and no image between
```

## duckstation-330 — Change presentation mode per present instead of recreating the swap chain

### Generic form
Before:
```text
function set_vsync(d, on):
    if on != d.on:
        d.wait_until_idle()
        d.destroy_chain()
        d.create_chain(on)               // a visible hitch
        d.on = on
function present(d, image):
    d.present(image)
```
After:
```text
function on_start(d):                    // room for both modes, once
    d.create_chain_for(["wait for the display", "at once"])
    d.on = true
function set_vsync(d, on):
    d.on = on                            // counts from the next picture
function present(d, image):
    if d.on:
        d.present_with(image, "wait for the display")
    else:
        d.present_with(image, "at once")
// counted for 100 changes, as when a key for fast forward is held: 1 instead of 101 chains created
// needs an extension; without it create the chain again as before
```

## duckstation-331 — Coalesce many small scattered writes into a few block writes at load time

### Generic form
Before:
```text
function apply_patch(mem, writes):           // every frame
    for (at, value) in writes: mem[at] = value
    return mem
```
After:
```text
function merge_writes(writes):               // once, when loaded; addresses ascending and distinct
    blocks = []
    for (at, value) in writes:
        if len(blocks) > 0 and at == blocks[len(blocks) - 1].at + len(blocks[len(blocks) - 1].data):
            blocks[len(blocks) - 1].data.append(value)
        else: blocks.append({at: at, data: [value]})
    return blocks
function apply_patch(mem, blocks):
    for b in blocks: copy_block(mem, b.at, b.data)
    return mem
// 3.9-8.0x when the writes form runs of 12
// 0.7-0.8x when no two of them are neighbours
```

## duckstation-333 — Map guest memory into a reserved host address range so loads become one host instruction

### Generic form
Before:
```text
function read8(m, a):                    // table of pages; mirrors point to the same memory
    page = m.pages[(a >> 12) & 1023]
    if page == none:
        return m.device(a)
    return page[a & 4095]
```
After:
```text
function reserve(m):                     // once: a range as large as all addresses, nothing in it yet
    m.range = reserve_range(1024 * 4096)
    for p in 0..1024:                    // the same memory is shown at every mirror
        if m.pages[p] != none:
            show_at(m.range, p * 4096, m.pages[p])
function read8(m, a):                    // one instruction; a page without memory raises a fault
    x = load_or_fault(m.range, a & 4194303)
    if x == none:                        // in the fault handler, not in the generated code
        return m.device(a)
    return x
// timed: 1.6 to 1.7x faster than the table in generated code with 40 blocks, 1.4x with 1000
// a fault takes microseconds: code that meets a device often must be changed to call it directly
```

## duckstation-334 — Speculate the fast path and backpatch it to a slow call on the first fault

### Generic form
Before:
```text
function read(m, addr):
    if m.is_ram_page[addr >> 12]:        // tested at every access
        return m.ram[addr]
    return device_read(m, addr)
```
After:
```text
function read(m, site, addr):            // site: this one instruction in the generated code
    if site.slow:                        // not a test: the jump was written into the code by on_fault
        return device_read(m, addr)
    return load_or_fault(m, site, addr)  // one machine instruction; all else is not mapped
function on_fault(m, site, addr):        // from the signal handler
    if site.known == false:
        crash()                          // not one of ours: a real error
    site.slow = true                     // for good, even if it also meets RAM
    return device_read(m, addr)
// simulated, 3% of the places meet a device: 2.5x fewer steps, a fault counted as 3,000
// device_read must also serve RAM; needs address space for the whole guest and space for the jump
```

## duckstation-335 — Detect self-modifying code with page protection, and fall back to checksums for hot pages

### Generic form
Before:
```text
function on_fault(m, p, a, v):           // a store to a page that is read-only because of code
    discard_blocks_in(m, p)
    protect(p, READ_WRITE)
    store_or_fault(m, a, v)
function enter_block(m, b):
    return b.valid
```
After:
```text
function on_fault(m, p, a, v):
    discard_blocks_in(m, p)
    protect(p, READ_WRITE)
    store_or_fault(m, a, v)
    if m.now - m.first_fault[p] > WINDOW:                // first_fault, faults: 0 at first
        m.first_fault[p] = m.now
        m.faults[p] = 0
    m.faults[p] += 1
    if m.faults[p] > 4:
        m.checked[p] = true              // on_compiled: a checked page is not protected again
function enter_block(m, b):
    if m.checked[b.page] and b.valid:    // decided when the block is compiled
        b.valid = same(m.mem[b.start..b.end], b.copy)
    return b.valid
// simulated, a fault 3,000 steps, a compile 500: data next to code written all the time: 120,268 steps
// instead of 41.0 million, against 5.0 million with a test at every store; no such pages: the same
// as protection alone
// a page that stays quiet for long may be protected again
```

## duckstation-336 — Chain translated blocks with direct jumps, and keep a reverse map to unpatch them

### Generic form
Before:
```text
function end_of_block(m, target):
    m.pc = target
    return                               // to the dispatcher: a lookup and an indirect jump each time
```
After:
```text
function add_exit(cache, site, target):  // site: address of the jump instruction in the code
    if cache.links[target] == none:
        cache.links[target] = []
    append(cache.links[target], site)
    if cache.blocks[target] == none:
        patch_jump(site, COMPILE_STUB)
    else:
        patch_jump(site, cache.blocks[target].code)
function on_compiled(cache, b):
    cache.blocks[b.start] = b
    if cache.links[b.start] != none:
        for site in cache.links[b.start]:
            patch_jump(site, b.code)
function on_discard(cache, b):           // the links stay: they are needed when it is compiled again
    remove(cache.blocks, b.start)
    if cache.links[b.start] != none:
        for site in cache.links[b.start]:
            patch_jump(site, COMPILE_STUB)
// counted, a program of 200 blocks, 100,000 blocks run: 219 visits to the dispatcher instead of
// 100,000;
// 736 jumps patched and none compiled again, where dolphin-120 compiles 197 blocks again
// needs jumps that can be rewritten in place, and a test of the time budget in each block
```

## duckstation-337 — Allocate registers in a single pass, with constant propagation and LRU eviction

### Generic form
Before:
```text
function compile(block):                 // HOST: machine registers that may be used, at least 3
    for ins in block:
        n = 0
        for r in ins.reads:
            emit_load(n, r)              // from the state in memory, every time
            n += 1
        emit_op(ins)
        for r in ins.writes:
            emit_store(0, r)
```
After:
```text
function compile(block, slots):          // slots: HOST entries {n, reg: none, dirty: false, used: -1}
    for i in 0..len(block):
        for r in block[i].reads:
            use_slot(slots, r, i, true)
        for r in block[i].writes:
            use_slot(slots, r, i, false).dirty = true
        emit_op(block[i])
    for s in slots:
        if s.dirty:
            emit_store(s.n, s.reg)       // what follows the block reads the state in memory
            s.dirty = false
function use_slot(slots, r, i, load_it):
    v = slots[0]
    for s in slots:
        if s.reg == r:
            s.used = i
            return s
        if s.used < v.used:              // the one used longest ago; those of this instruction have i
            v = s
    if v.dirty:
        emit_store(v.n, v.reg)
    v.reg = r
    v.dirty = false
    v.used = i
    if load_it:
        emit_load(v.n, r)
    return v
// counted, blocks of 40 instructions, 6 registers for 16 guest registers: 1.7x fewer loads and stores
// an instruction that can fail needs the dirty values stored on its way out
```

## duckstation-338 — Place the JIT code buffer near the executable so calls stay short

### Generic form
Before:
```text
area = map_memory(size)               // anywhere
// calls: load the 64-bit address, then call indirectly
```
After:
```text
hint = align(static_code_address, 65536)
for attempt in 0..MAX_ATTEMPTS:
    area = map_memory_at(hint, size)  // the hint may be ignored
    if area exists and in_jump_range(area, static_code_address):
        return area
    if area exists: unmap(area)
    hint = next_candidate(attempt)    // linear, then random
return FAILURE
```

## duckstation-339 — Two-level page tables of function pointers for address-keyed dispatch

### Generic form
Before:
```text
function handler_at(map, address):
    h = map.get(address >> 2)
    if h == null: return unmapped
    return h
```
After:
```text
function handler_at(top, address):           // top entries without code share one page of "unmapped"
    page = top[(address >> 12) & 1023]
    return page[(address >> 2) & 1023]
// 6.6-7.3x against a hash map with 20,000 entries
// a flat table is faster still (10-12x), where its size is acceptable
```

## duckstation-341 — Pre-instantiate every combination of hot flags into a function-pointer table

### Generic form
Before:
```text
for i in 0..n:
    pixel(i, settings.mosaic, settings.shade, settings.blend)
```
After:
```text
TABLE = [ draw<bit0, bit1, bit2> for each value 0..8 ]     // all copies, built at compile time
key = mosaic | (shade << 1) | (blend << 2)
TABLE[key](dst, src, n)                                    // one indirect call per batch
```

## duckstation-347 — Stack-buffered strings and fixed-capacity containers for hot temporaries

### Generic form
Before:
```text
function draw_counter(fps, ms):
    s = format("FPS {} / {} ms", fps, ms)    // a heap string for 20 characters
    draw(s)
```
After:
```text
function draw_counter(fps, ms):
    buf = stack_bytes(64)                    // lives in the frame of this function
    n = format_into(buf, "FPS {} / {} ms", fps, ms)     // returns the full length needed
    if n <= 64:
        draw(view(buf, 0, n))
    else:
        draw(format("FPS {} / {} ms", fps, ms))         // rare: too long, use the heap
// 1.5x when the text is formatted, 4x or more when bytes are only copied; draw must not keep the view
```
