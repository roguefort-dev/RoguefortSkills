# Before/after examples for pcsx2 cards (174 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## pcsx2-NNN /{p=1;print;next} /^## /{p=0} p' pcsx2.md

## pcsx2-001 — Generate a specialized inner loop per configuration and cache it by key

### Generic form
Before:
```text
function draw(out, span, mode):
    for i in span.from..span.to:
        c = span.color
        if (mode & 1) != 0:              // texture
            c = (c * texel(i)) >> 8
        if (mode & 2) != 0:              // fog
            c = c + 16
        if (mode & 4) != 0:              // blend with what is there
            c = (c + out[i]) >> 1
        out[i] = c
```
After:
```text
LOOPS = new_map()                        // key: the mode bits
function draw(out, span, mode):
    if not has(LOOPS, mode):             // machine code, or loops that the compiler made for all modes
        set(LOOPS, mode, make_loop(mode))
    get(LOOPS, mode)(out, span)          // one indirect call for a span
function make_loop(mode):
    steps = ["c = span.color"]
    if (mode & 1) != 0:
        append(steps, "c = (c * texel(i)) >> 8")
    if (mode & 2) != 0:
        append(steps, "c = c + 16")
    if (mode & 4) != 0:
        append(steps, "c = (c + out[i]) >> 1")
    append(steps, "out[i] = c")
    return compile_loop(steps)           // no test of the mode is left inside
// timed with 64 loops made by the compiler: 1.2 to 1.6x faster with spans of 4 pixels, 1.7 to 6.3x from 32 on
// flags copied to a local variable first already gave 0.9 to 1.2x and 1.0 to 5.6x
```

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

## pcsx2-006 — Fill dispatch tables with a "compile me" stub instead of null

### Generic form
Before:
```text
function dispatch(pc):
    f = table[pc]
    if f == null:                            // tested on each dispatch
        f = compile(pc)
        table[pc] = f
    f()
```
After:
```text
// at the start and after an invalidation: table[pc] = compile_and_run for every pc
function dispatch(pc): table[pc](pc)
function compile_and_run(pc):
    f = compile(pc)
    table[pc] = f                            // replaces itself
    f(pc)
// 1.0x in compiled code, where the test is always predicted right
// the gain is one instruction and one branch less in a dispatcher written in machine code
```

## pcsx2-010 — Group hot lookup tables into one cache-aligned block

### Generic form
Before:
```text
const MULTIPLIERS = [...]            // wherever the linker puts them
const MASKS = [...]
const POWERS = [...]                 // large table in between
const ZEROS = [...]
```
After:
```text
align(64) const HOT = {
    multipliers: [...],              // used by every call: first line
    masks: [...],
    zeros: [...],
    align(64) powers: [...],         // large table starts on its own line
}
base = address_of(HOT)               // one base for all accesses
```

## pcsx2-011 — Inline the fast path and share out-of-line slow-path stubs

### Generic form
Before:
```text
function emit_read(out, stubs, a):       // address in register a, the result goes there as well
    append(out, ["save_registers"])
    append(out, ["call_read", a])        // tests for memory or device inside
    append(out, ["restore_registers"])
```
After:
```text
function emit_read(out, stubs, a):
    append(out, ["page_of", 7, a])       // register 7 = table[address >> 12], 0 for a device
    if not has(stubs, a):                // one slow way for each register and size, for all places
        set(stubs, a, [["save_registers"], ["call_read", a], ["restore_registers"], ["return"]])
    append(out, ["if_zero_call", 7, a])  // rare: goes to the stub and comes back behind the read
    append(out, ["read_page", a, 7, a])  // skipped after the stub
// timed: 4.1 to 4.4x faster than the call with 40 blocks, 5.7 to 6.1x with 1000; the slow way repeated at
// each place was 1.1 to 1.2x and 1.8 to 2.7x slower than the shared one; with 5% devices 3.4 to 3.6x
```

## pcsx2-013 — Remove arbitrary capacity caps that force full flushes

### Generic form
Before:
```text
index = map()
function block(pc):
    b = get(index, pc)
    if b == none:
        if len(index) >= MAX_BLOCKS:
            clear(index)                     // everything is compiled again
            reset_code_buffer()
        b = compile(pc)
        put(index, pc, b)
    return b
```
After:
```text
index = map()                                // grows as needed
function block(pc):
    b = get(index, pc)
    if b == none:
        if code_buffer_left() < MAX_BLOCK_SIZE:      // the resource that really runs out
            clear(index)
            reset_code_buffer()
        b = compile(pc)
        put(index, pc, b)
    return b
// 30x with 6,000 live blocks and a limit of 4,096; nothing gained when the limit is never reached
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

## pcsx2-015 — Skip computing outputs that no consumer ever reads

### Generic form
Before:
```text
function translate(program):                 // operations: "add" or "add_flags", the default
    return program
```
After:
```text
function translate(program):
    for x in program:
        if x.reads_flags:                    // includes an exit to code that is not known
            return program
    for x in program:
        if x.op == "add_flags":
            x.op = "add"                     // four flags less per addition
    return program
// 1.2-1.4x for 4 additions per loop round
// a shorter analysis, "flags are overwritten before they are read", catches more programs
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

## pcsx2-018 — Compare fixed-size keys with aligned SIMD and order fields for early exit

### Generic form
Before:
```text
function same_key(a, b):                     // 160 bytes = 40 words
    for i in 0..40:
        if a[i] != b[i]: return false        // a branch per word
    return true
```
After:
```text
// layout: aligned to 32 bytes, the fields that differ most often come first
function same_key(a, b):
    if not all_true(equal(load(a, 0, 8), load(b, 0, 8))): return false    // decides most cases
    m = fill(8, true)
    for i in 8..40 step 8:
        m = both(m, equal(load(a, i, 8), load(b, i, 8)))
    return all_true(m)                       // one test for the rest
// 256-bit: 5.3-6.6x when keys differ early, 2.5-5.3x when they differ at the end
// 128-bit: 3.7-4.8x and 1.4-2.6x. A library compare of 160 bytes: 1.2-1.5x
// padding bytes must be zeroed
```

## pcsx2-020 — Propagate constants to turn indirect jumps into direct branches

### Generic form
Before:
```text
function emit_jump_register(c, r):
    emit(c, "find block by address in", r)               // a lookup and an indirect jump
```
After:
```text
function emit_jump_register(c, r):
    if c.known[r] != none:               // set by constant operations before, in this block
        link_exit(c, c.known[r])         // a direct jump, like a normal branch
    else:
        emit(c, "find block by address in", r)
function note_write(c, ins):
    if ins.op == LOAD_CONSTANT:
        c.known[ins.dst] = ins.value
    else if ins.op == ADD_CONSTANT and c.known[ins.src] != none:
        c.known[ins.dst] = (c.known[ins.src] + ins.value) & 0xffffffff
    else:
        c.known[ins.dst] = none
// counted, 60% of the targets are put together in the same block: 2.2x fewer lookups
```

## pcsx2-021 — Use one shared arena instead of fixed per-tenant partitions

### Generic form
Before:
```text
function allocate(gpu, slot, n):             // slot: one of 8, each with 1/8 of the buffer
    if gpu.used[slot] + n > gpu.part:
        flush_all(gpu)                       // although other parts are empty
    at = (slot * gpu.part) + gpu.used[slot]
    gpu.used[slot] += n
    return at
```
After:
```text
function allocate(gpu, slot, n):             // n <= gpu.size; gpu.top starts at 0
    if gpu.top + n > gpu.size:
        flush_all(gpu)                       // waits, and sets gpu.top to 0
    at = gpu.top
    gpu.top += n
    return at
// simulated, 80% of the data in one of 8 slots: 94 flushes instead of 682
// no gain if all slots fill at the same rate
```

## pcsx2-022 — Deduplicate constants in a pool using a small hash

### Generic form
Before:
```text
function slot_for(x):
    pool.append(x)                           // a new copy each time; the pool fills up
    return len(pool) - 1
```
After:
```text
hint = [0] * 256                             // 16-bit positions in the pool
function slot_for(x):
    h = (x * 0x9E3779B1 mod 2^32) >> 24
    i = hint[h]
    if i < len(pool) and pool[i] == x: return i      // a stale hint fails this test
    pool.append(x)
    hint[h] = len(pool) - 1
    return len(pool) - 1
// 4,000 requests for 60 constants: 60 slots instead of 4,000; for 1,000 constants 3,076 slots
// slower than appending (0.4-0.5x), but 2.2-2.4x over a scan of the pool with 10 constants, 8-9x with 60
```

## pcsx2-023 — On reset, clear only what is actually stale

### Generic form
Before:
```text
function reset(cache):
    fill(cache.data, 0)                      // 1 MB that is never read before it is written
    fill(cache.valid, 0)
```
After:
```text
function reset(cache):
    fill(cache.valid, 0)                     // an entry without this flag is never read
    if DEBUG_BUILD:
        fill(cache.data, 0xCD)               // makes a wrong read visible
// 7 us -> 3 ns for 1 MB of data with 256 flags
// not for data that must not leak, such as keys
```

## pcsx2-025 — Merge partial writes in a vector register cache instead of writing back

### Generic form
Before:
```text
function write_lanes(e, cache, v, reg, lanes):    // reg holds new values for some lanes of variable v
    e.store_lanes(v, reg, lanes)
    cache.where[v] = none
function read(e, cache, v, reg):
    if cache.where[v] == none:
        e.load(reg, v)                   // waits until all the narrow stores have reached the cache
        cache.where[v] = reg
    return cache.where[v]
```
After:
```text
function write_lanes(e, cache, v, reg, lanes):
    old = cache.where[v]
    if old != none:
        e.blend_lanes(old, reg, lanes)   // the whole variable stays in a register
        e.store_lanes(v, reg, lanes)     // or later, when the register is given up
    else:
        e.store_lanes(v, reg, lanes)
function read(e, cache, v, reg):
    if cache.where[v] == none:
        e.load(reg, v)
        cache.where[v] = reg
    return cache.where[v]
// timed: 6.1 to 16x faster for a lane that is changed and then used, without the store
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

## pcsx2-035 — Size producer–consumer queues for bursty workloads

### Generic form
Before:
```text
function simulate(put, work, places):    // times at which the producer offers items, time to work on each
    return pipeline(put, work, 4)        // the 5th item of a burst makes the producer wait
```
After:
```text
function places_for(bursts):             // bursts: largest number of items seen in each period
    n = 1
    for b in bursts:
        n = max(n, b)
    return 1 << (32 - leading_zeros(n))  // room for the largest burst and some more
function simulate(put, work, places):
    return pipeline(put, work, places)
// timed with bursts of 200 items: 1024 places 1.88 to 1.91x faster than one thread, 32 places 1.05 to 1.07x,
// 3 places 0.97 to 1.02x; a steady flow needs only 3 (1.8 to 1.9x)
```

## pcsx2-038 — Leave thread placement to the OS after a pinned measurement

### Generic form
Before:
```text
function measure_clock():
    set_affinity(1)                      // one core, so that both readings come from the same counter
    a = read_cycles()
    sleep(100)
    return (read_cycles() - a) / 100
```
After:
```text
function measure_clock():
    old = get_affinity()
    set_affinity(1)
    a = read_cycles()
    sleep(100)
    b = read_cycles()
    set_affinity(old)                    // or this thread, and all that it starts, stay on one core
    return (b - a) / 100
// counted for 4 threads started afterwards on 8 cores: they share 8 instead of 1
```

## pcsx2-039 — Use compiler-native thread-local variables instead of TLS API calls

### Generic form
Before:
```text
KEY = none
function start():
    KEY = tls_new()
function add_one():
    p = tls_get(KEY)                     // a call into the system library, a test, a load
    tls_set(KEY, p + 1)
function value():
    return tls_get(KEY)
```
After:
```text
COUNT = 0                                // declared as a variable of the thread: one load by its register
function start():
    return
function add_one():
    COUNT += 1
function value():
    return COUNT
// timed on Windows: 3.0 to 3.4x faster, 2.1 to 3.1 ns less for each use
// a start value that must be computed brings a test at each use back
```

## pcsx2-041 — Don't shrink short-lived buffers after use

### Generic form
Before:
```text
function build(n):
    list = []
    for i in 0..n: list.append(item(i))
    list.shrink_to_fit()                     // may allocate again and copy
    return list                              // freed soon after
```
After:
```text
function build(n):
    list = []
    for i in 0..n: list.append(item(i))
    return list                              // the slack goes away with the list
// 0.98-1.12x for 100 to 1,000,000 numbers, with an allocator that shrinks a block in place
// shrink a list that stays for long: its slack can be as large as its content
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

## pcsx2-043 — Pad a handler table to the full index range to drop the range check

### Generic form
Before:
```text
out = []
for d in dist:                           // d in 0..=MAXD
    k = d >> S
    out.push(k < len(short) ? short[k] : 0)      // test for every element
```
After:
```text
full = zeros((MAXD >> S) + 1)            // zeros behind the useful part
for k in 0..min(len(short), len(full)): full[k] = short[k]
out = []
for d in dist: out.push(full[d >> S])    // every index is valid
```

## pcsx2-044 — Skip a whole run of no-op iterations arithmetically

### Generic form
Before:
```text
function run(pos, count, steps, active, size):       // active: marks the rare items
    done = []
    for i in 0..steps:
        if active[pos]: done.append([pos, count])
        pos += 1
        if pos == size: pos = 0
        count += 1
    return pos, count, done
```
After:
```text
function run(pos, count, steps, active, size, any_active):   // any_active: kept up to date by the setter
    if not any_active: return (pos + steps) % size, count + steps, []
    done = []
    for i in 0..steps:
        if active[pos]: done.append([pos, count])
        pos += 1
        if pos == size: pos = 0
        count += 1
    return pos, count, done
// 28-32x when nothing is active
// 1.4x when 2% of the calls do have an active item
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

## pcsx2-046 — Evaluate transcendentals with SIMD polynomials instead of x87

### Generic form
Before:
```text
for i in 0..n:
    out[i] = legacy_sine(x[i])               // microcoded instruction in the old stack unit
```
After:
```text
// |x| <= pi / 2; C3..C9: coefficients of a fitted odd polynomial
i = 0
while i + 4 <= n:
    v = load(x, i, 4)
    z = mul(v, v)
    p = mul_add(fill(4, C9), z, fill(4, C7))
    p = mul_add(p, z, fill(4, C5))
    p = mul_add(p, z, fill(4, C3))
    store(out, i, mul_add(mul(p, z), v, v))
    i += 4
while i < n:
    out[i] = legacy_sine(x[i])
    i += 1
// 72-102x over the legacy instruction, 12x over a scalar library sine
// differs: an error of about 1e-6 here. Larger arguments need a range reduction first
```

## pcsx2-050 — Wake a blocked producer only after a useful amount of room frees up

### Generic form
Before:
```text
function on_consumed(ring):                  // called under the lock after each item
    if ring.producer_waits:
        ring.producer_waits = false
        wake(ring.producer)                  // it writes one item and sleeps again
```
After:
```text
function on_consumed(ring):                  // ring.used is already updated
    if ring.producer_waits and ring.capacity - ring.used >= ring.wanted:
        ring.producer_waits = false          // wanted: half of the ring, but at least the next item
        wake(ring.producer)
// 46 instead of 376-488 sleeps for 20,000 items through 256 places, time 1.07x
// the consumer must never sleep on an empty ring while wanted is more than the capacity
```

## pcsx2-051 — Tune how far a pipelined producer may run ahead

### Generic form
Before:
```text
function choose_depth(measure):
    return 1                             // the producer waits for each item
```
After:
```text
function choose_depth(measure):          // measure(d): time for the same work with d items in between
    best, d = 1, 1
    time = measure(1)
    while d < 256:
        d = d * 2
        t = measure(d)
        if t > time * 0.97:              // no real gain any more: a longer queue only adds delay
            break
        best, time = d, t
    return best
// timed: even stages of 2 us 1.8 to 1.9x faster than one thread with any depth; uneven stages 0.8 to 1.0x with
// 1 place, 1.27 to 1.36x with 3, 1.69 to 1.89x from 32 on. With 256 KB in each item 1.3 to 1.7x at any depth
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

## pcsx2-053 — Copy while you parse, in one pass

### Generic form
Before:
```text
function take(src, dst):
    if any byte of src >= 128: return false  // first pass
    copy(src, dst[0..len(src)])              // second pass
    return true
```
After:
```text
function take(src, dst):
    seen = 0
    for i in 0..len(src):
        seen = seen | src[i]
        dst[i] = src[i]
    return seen < 128                        // on failure dst holds bytes that must be ignored
// 0.92-1.05x from 30 bytes to 16 MB: both passes are vectorised, and the block copy is very fast
// worth it only when the parse step is a byte-by-byte loop anyway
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

## pcsx2-055 — Prefer inlinable intrinsics over opaque asm or generated routines

### Generic form
Before:
```text
function find(entries, key):
    for i in 0..length(entries):
        if compare_routine(entries[i], key):     // generated code behind a pointer
            return i
    return -1
```
After:
```text
function find(entries, key):             // keys of 4 words
    for i in 0..length(entries):
        k = entries[i]                   // one vector compare and one mask test, inlined here
        if k[0] == key[0] and k[1] == key[1] and k[2] == key[2] and k[3] == key[3]:
            return i
    return -1
// timed: 3.4 to 4.5x faster for keys of 16 bytes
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

## pcsx2-058 — Emit trivial operations inline instead of calling a generic handler

### Generic form
Before:
```text
function emit(out, i):                   // every guest instruction becomes a call of its handler
    append(out, ["write_back"])          // the handler works on the values in memory
    append(out, ["call", i])
    append(out, ["forget_registers"])
```
After:
```text
function emit(out, i):
    if i.op == "add" or i.op == "xor":   // a few loads and one operation: written in place
        append(out, ["load", 0, i.a])
        append(out, ["load", 1, i.b])
        append(out, [i.op, 0, 0, 1])
        append(out, ["store", i.d, 0])
        return
    append(out, ["write_back"])          // rare and long ones stay calls
    append(out, ["call", i])
    append(out, ["forget_registers"])
// timed: 5 to 17x faster than a call for each instruction
```

## pcsx2-059 — Generate nothing for operations that do nothing

### Generic form
Before:
```text
function translate(block):
    out = []
    for x in block:
        append(out, x)                       // a no-op still costs a dispatch
    return {code: out, cycles: len(block)}
```
After:
```text
function translate(block):
    out = []
    for x in block:
        if x.op != "nop" and x.op != "cache_hint":
            append(out, x)
    return {code: out, cycles: len(block)}   // the time still passes
// 1.3-1.4x when half of the instructions do nothing
// keep the mapping from old to new positions if jumps can lead into the block
```

## pcsx2-064 — Size a translation cache to the working set, and let it grow

### Generic form
Before:
```text
function room_for(c, size):
    if c.used + size > c.size:
        discard_all(c)
        c.used = 0
    c.used += size
```
After:
```text
function room_for(c, size):
    if c.used + size > c.size:
        if c.size * 2 <= MAX_SIZE and grow(c, c.size * 2):       // in place, in reserved addresses
            c.size *= 2
        else:
            discard_all(c)
            c.used = 0
    c.used += size
// counted, working set 1.5 times the first size, 50 rounds: 1,500 blocks compiled instead of 75,000
// too large also costs: more pages and instruction cache misses, so start with a usual size
```

## pcsx2-065 — Bucket a cache by its lookup key and keep a last-hit shortcut

### Generic form
Before:
```text
function find(entries, key, params):         // one pool for every key
    for e in entries:
        if e.key == key and e.params == params: return e
    return null
```
After:
```text
function find(buckets, last, key, params):
    e = last[0]
    if e != null and e.key == key and e.params == params: return e
    for e in buckets[key & (len(buckets) - 1)]:
        if e.key == key and e.params == params:
            last[0] = e
            return e
    return null
// 29-30x from the buckets; 44-45x with the last hit when 90% of the lookups repeat
// for random lookups the last-hit test costs a little: 24x. Clear it when an entry is removed
```

## pcsx2-067 — Compare fixed-layout keys as a few wide words

### Generic form
Before:
```text
function same_key(a, b):
    if a.kind != b.kind: return false        // up to five loads and branches
    if a.mode != b.mode: return false
    if a.size != b.size: return false
    if a.mask != b.mask: return false
    return a.extra == b.extra
```
After:
```text
// the key is laid out as 16 bytes, aligned, unused bytes always zero
function same_key(a, b):
    return all_true(equal(load(a.bytes, 0, 16), load(b.bytes, 0, 16)))    // or two 64-bit compares
// 1.14-1.37x with small fields that differ at an unpredictable place
// 1.0x for a key of 8 bytes, where the compiler merged the field tests itself
// not for fields with several encodings of one value (floating-point zero, padding)
```

## pcsx2-069 — Emit tighter instruction sequences in generated code

### Generic form
Before:
```text
function emit_add_saturate(e, d, a, b):  // 32-bit lanes, limits at both ends
    e.add(d, a, b)
    e.greater(1, 0, a)                   // register 1: a < 0; register 0 always holds zeros
    e.greater(2, 0, b)
    e.greater(3, 0, d)
    e.equal(2, 2, 1)                     // same signs
    e.equal(3, 3, 1)                     // sign kept
    e.and_not(3, 3, 2)                   // same signs, but the sum has the other one
    e.shift_right_logic(1, 1, 31)
    e.add_constant(1, 1, 0x7fffffff)     // the limit on the side of a
    e.blend(d, d, 1, 3)
```
After:
```text
function emit_add_saturate(e, d, a, b):  // d is not a or b
    e.add(d, a, b)
    e.xor(1, a, d)
    e.xor(2, b, d)
    e.bit_and(2, 2, 1)                       // sign bit set: the sum differs from both in sign
    e.shift_right_signed(2, 2, 31)
    e.shift_right_signed(1, a, 31)
    e.xor_constant(1, 1, 0x7fffffff)     // the limit on the side of a
    e.blend(d, d, 1, 2)
// timed: 1.0 to 1.5x faster
```

## pcsx2-070 — Use newer ISA instructions when the CPU has them, with fallbacks

### Generic form
Before:
```text
function deposit_all(words, mask):       // puts the low bits of each word on the places of the mask
    out = []
    for w in words:
        x, m, i = 0, mask, 0
        while m != 0:
            if (w >>> i) & 1:
                x = x | (m & -m)
            m = m & (m - 1)
            i += 1
        append(out, u32(x))
    return out
```
After:
```text
function deposit_plain(words, mask):
    out = []
    for w in words:
        x, m, i = 0, mask, 0
        while m != 0:
            if (w >>> i) & 1:
                x = x | (m & -m)
            m = m & (m - 1)
            i += 1
        append(out, u32(x))
    return out
function deposit_fast(words, mask):      // compiled with the newer instruction (PDEP)
    out = []
    for w in words:
        append(out, deposit_bits(w, mask))
    return out
BEST = deposit_plain
if processor_has("BMI2"):                // asked once, when the program starts
    BEST = deposit_fast
function deposit_all(words, mask):
    return BEST(words, mask)
// timed: 1.6 to 2.1x faster with 2 bits in the mask, 8 to 9x with 32
// choose for whole arrays: a call for each word made it 2x slower with 2 bits
```

## pcsx2-072 — Skip preserving state that is almost never read again

### Generic form
Before:
```text
function end_block(out, jump, pending):  // pending: flags that have been computed but not stored
    for f in pending:
        append(out, "store " + f)        // someone could read them
    append(out, "jump " + jump.target)
```
After:
```text
function end_block(out, jump, pending, options):
    if jump.known:
        for f in pending:
            if has(jump.reads, f):       // the block behind it is known: exactly what it reads
                append(out, "store " + f)
    else if not options.assume_unread:   // a switch, off by default: wrong for a few programs
        for f in pending:
            append(out, "store " + f)
    append(out, "jump " + jump.target)
// counted for 4 flags and a target that is not known: 1 instead of 5 instructions, with the switch
```

## pcsx2-073 — Stop compiling at an invalid instruction to avoid recompile loops

### Generic form
Before:
```text
function get_block(cache, pc):
    if cache.blocks[pc] == none:
        b = translate(pc)                // none if an instruction in it is not valid
        if b == none:
            return none                  // and the same work again at the next visit
        cache.blocks[pc] = b
    return cache.blocks[pc]
```
After:
```text
function get_block(cache, pc):
    if cache.blocks[pc] == none:
        cache.blocks[pc] = translate_up_to_error(pc)
    return cache.blocks[pc]
function translate_up_to_error(pc):
    ops = []
    while true:
        i = decode(pc)
        if not i.valid:
            append(ops, {op: REPORT_ERROR, at: pc})      // only if it is ever reached
            return ops
        append(ops, i)
        if i.is_jump:
            return ops
        pc += 1
// counted, a block that is visited 1,000 times and always left before the error: 1 translation, not
// 1,000
```

## pcsx2-075 — Bulk-load records into preallocated blocks with a pre-sized index, off the startup path

### Generic form
Before:
```text
function load(records):
    items = []; index = hash_map()
    for r in records:                        // both grow and move many times
        index.insert(r.key, len(items))
        items.append(r.body)
    return (items, index)
```
After:
```text
function load(records):
    n = len(records)                         // or the count from the file header, checked against its size
    items = list with room for n
    index = hash_map with room for n
    for r in records:
        index.insert(r.key, len(items))
        items.append(r.body)
    return (items, index)
// 2.2-2.4x for 100 records of 48 bytes, 2.2-2.7x for 10,000, 1.8x for 1,000,000
```

## pcsx2-079 — Place fixed-size memory at static addresses the compiler can see

### Generic form
Before:
```text
function start():
    m = {ram: allocate(65536)}           // the address is known only at run time
    return m
function add_page(m, from):
    s = 0
    for i in 0..256:
        if from + i < length(m.ram):     // so are the size and whether other data overlaps
            s += m.ram[from + i]
    return s
```
After:
```text
RAM = zeros(65536)                       // part of the program: address and size are constants
function add_page(from):                 // from: at most 65,280
    s = 0
    for i in 0..256:
        s += RAM[from + i]
    return s
// timed: 2.5x faster for a sum over a page; single reads mixed with writes were equal (0.9 to 1.0x)
// only one such machine for each process, and the size is fixed when the program is built
```

## pcsx2-082 — Age out idle pooled resources

### Generic form
Before:
```text
function give_back(p, t):
    append(p.idle, t)                    // kept for ever: a peak in use is never given back
```
After:
```text
function give_back(p, t):
    t.last_used = p.tick
    append(p.idle, t)                    // so the oldest are in front; take from the end
    p.bytes += t.size
function each_frame(p):
    p.tick += 1
    while len(p.idle) > 0 and p.bytes > SOFT_LIMIT:
        t = p.idle[0]
        if p.tick - t.last_used < MIN_AGE:
            return                       // all others are younger
        remove(p.idle, t)
        p.bytes -= t.size
        destroy(t)
function take(p):
    t = pop(p.idle)                      // the caller has checked that there is one
    p.bytes -= t.size
    return t
// simulated, a peak of 400 MB, later 40 MB in use, SOFT_LIMIT 64 MB: 64 MB kept instead of 400
```

## pcsx2-086 — Derive repeated outputs by copying, not recomputing

### Generic form
Before:
```text
function corners(x0, y0, x1, y1, z, w, colour):
    return [vertex(x0, y0, z, w, colour), vertex(x1, y0, z, w, colour), vertex(x0, y1, z, w, colour), vertex(x1, y1, z, w, colour)]
```
After:
```text
function corners(x0, y0, x1, y1, z, w, colour):
    a = vertex(x0, y0, z, w, colour)         // depth, colour and the division: once
    right = screen_x(x1, a.q)                // a.q = 1 / w
    low = screen_y(y1, a.q)
    b, c, d = copy(a), copy(a), copy(a)
    b.x, c.y = right, low
    d.x, d.y = right, low
    return [a, b, c, d]
// 1.9-2.2x for four corners that share depth and colour
```

## pcsx2-087 — Move 128-bit data with 128-bit loads and stores

### Generic form
Before:
```text
for i in 0..n:
    for k in 0..4: dst[4 * i + k] = src[4 * i + k]    // four 32-bit moves per 16-byte record
```
After:
```text
for i in 0..n:
    store(dst, 4 * i, load(src, 4 * i, 4))            // one 128-bit move
// 3-3.9x over four 32-bit moves, 1.5-2x over two 64-bit moves
// a compiler merges a plain loop by itself; it does not for volatile or device memory
// device registers may demand a fixed access width: check that first
```

## pcsx2-088 — Fold a scalar fix-up pass into the SIMD pass

### Generic form
Before:
```text
for i in 0..n step 4:
    store(out, i, convert(load(px, i, 4)))   // leaves the alpha byte undefined
for i in 0..n: set_alpha(out, i, 128)        // walks all pixels again, one byte each
```
After:
```text
alpha = fill(4, 0x80 << 24)
for i in 0..n step 4:
    v = bit_and(convert(load(px, i, 4)), fill(4, 0xffffff))
    store(out, i, bit_or(v, alpha))          // set in the register, before the only store
// 2.7-3.5x for 1,024 pixels
// a scalar pass stays right for rare exceptions, if it visits only those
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

## pcsx2-090 — Drop redundant masking when the address width already bounds it

### Generic form
Before:
```text
function read_tag(cache, addr, big):
    mask = 0x3fff
    if big:
        mask = 0xffff
    return cache.tags[((addr & mask) >> 6) & (len(cache.tags) - 1)]
```
After:
```text
function read_tag(cache, addr):              // len(cache.tags): power of two, at most 256
    return cache.tags[(addr >> 6) & (len(cache.tags) - 1)]
// 256 tags of 64 bytes cover 14 bits: both masks keep those bits, so they change nothing
// 2-2.2x per load (0.9 ns -> 0.5 ns); state the bound in an assertion where the table is made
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

## pcsx2-097 — Compare floats as integers when the ordering matches

### Generic form
Before:
```text
for i in 0..n step 4:
    x = load(a, i, 4); y = load(b, i, 4)
    low = lane_min(to_double(low_half(x)), to_double(low_half(y)))      // widened: two lanes each
    high = lane_min(to_double(high_half(x)), to_double(high_half(y)))
    store(out, i, to_single(low, high))
```
After:
```text
// no NaN. key: flips the magnitude bits of negative values, so that integer order = numeric order
for i in 0..n step 4:
    x = load_bits(a, i, 4); y = load_bits(b, i, 4)
    greater = compare_greater(key(x), key(y))           // 32-bit integer lanes
    store_bits(out, i, select(greater, y, x))
// 1.0-1.24x over widening to doubles; the plain floating-point minimum is 3x faster than both
// use it only where that instruction treats a value differently from what you need (denormals, exponent 255)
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

## pcsx2-103 — Detect invariants early and pick the cheaper variant

### Generic form
Before:
```text
function draw_span(texture, w, max_level, out):      // w grows along the span
    for x in 0..len(out):
        level = min(level_of(w[x]), max_level)       // a logarithm per pixel
        out[x] = sample(texture, level, x)
```
After:
```text
function draw_span(texture, w, max_level, out):
    if len(out) == 0:
        return
    if level_of(w[0]) >= max_level:                  // smallest w: every pixel clamps to max_level
        for x in 0..len(out):
            out[x] = sample(texture, max_level, x)
        return
    for x in 0..len(out):
        level = min(level_of(w[x]), max_level)
        out[x] = sample(texture, level, x)
// 8-9x for a 512-pixel span whose level is always clamped; otherwise one extra test per span
// w must be sorted, or its minimum known, and level_of must not decrease
```

## pcsx2-105 — Dedicated handler for the most frequent input shape

### Generic form
Before:
```text
function read_all(records, fields):
    out = []
    for q in records:
        v = array(6, 0)
        for f in fields:                     // generic: kind and position looked up per field
            for i in 0..f.words: v[f.to + i] = q[f.from + i]
        out.append(v)
    return out
```
After:
```text
function read_all(records, fields):
    if same_layout(fields, COMMON):          // tested once per batch
        return [q[0..6] for q in records]    // the whole record in one copy
    out = []
    for q in records:
        v = array(6, 0)
        for f in fields:
            for i in 0..f.words: v[f.to + i] = q[f.from + i]
        out.append(v)
    return out
// 6.5-6.7x for the common layout of three fields in 24 bytes
```

## pcsx2-106 — Memoise expensive derived maps by a packed key

### Generic form
Before:
```text
function block_map(w, h, bpp): return build_map(w, h, bpp)   // the same few shapes again and again
```
After:
```text
maps = hash_map()
function block_map(w, h, bpp):               // w, h < 4096, bpp < 256
    key = w | (h << 12) | (bpp << 24)
    m = maps.get(key)
    if m == NONE:
        m = build_map(w, h, bpp)
        maps.insert(key, m)
    return m                                 // shared: callers must not change it
// 290x for 200 requests over 36 shapes of 256 to 4,096 entries
// needs a cap when the shapes come from outside
```

## pcsx2-107 — Drop a cache that grows faster than it saves

### Generic form
Before:
```text
cache = {}                                   // rectangle -> page list, never shrinks
function pages_of(r, out):
    k = make_key(r)
    if not has(cache, k):
        cache[k] = compute_pages(r)
    return cache[k]
```
After:
```text
function pages_of(r, out):                   // out: a buffer the caller reuses
    truncate(out, 0)
    for y in floor(r.top / 32)..=floor((r.bottom - 1) / 32):
        for x in floor(r.left / 64)..=floor((r.right - 1) / 64):
            append(out, y * ROW + x)
    return out
// 31-38x for 2,000 distinct rectangles, 4.5-4.7x for 16 repeated ones: a map probe
// costs more than writing 4 page numbers. Keep a cache when the computation is long
```

## pcsx2-108 — Caller-provided scratch buffers instead of per-call heap allocation

### Generic form
Before:
```text
function invalidate(rectangle):
    pages = pages_of(rectangle)              // returns a new array of up to 512 entries
    for p in pages:
        drop(p)
    free(pages)
```
After:
```text
function invalidate(rectangle):
    buffer = stack_array(MAX_PAGES)          // caller's memory, sized for the worst case
    n = pages_into(rectangle, buffer)
    for i in 0..n:
        drop(buffer[i])
// 6.5-8.9x for a list of 6 pages
// do not zero the stack array: that would cost more than the short list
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

## pcsx2-112 — Send only the fields the consumer reads

### Generic form
Before:
```text
function submit(queue, state):               // state: 2 KB of registers
    push(queue, copy(state))
function consume(queue):
    s = pop_front(queue)
    draw(s.x, s.y, s.color)
```
After:
```text
function submit(queue, state):               // the message holds what draw reads, nothing else
    push(queue, {x: state.x, y: state.y, color: state.color})
function consume(queue):
    s = pop_front(queue)
    draw(s.x, s.y, s.color)
// 20x per message for 12 to 16 bytes instead of 2 KB, and the queue holds 100 times as many
// little gain once drawing costs far more than the copy of 30 ns
```

## pcsx2-113 — Self-contained jobs, synchronised only on real hazards

### Generic form
Before:
```text
function draw(d):
    wait_for_all_workers()               // they read the palette that is about to change
    set_palette(shared, d)
    push(work, d)
```
After:
```text
function submit(d, users):               // users[p]: {read, write}: jobs that touch page p
    for p in d.reads:
        while load(users[p].write) > 0:
            wait_for_one_job()
    for p in d.writes:
        while load(users[p].write) > 0 or load(users[p].read) > 0:
            wait_for_one_job()
    j = {palette: copy(d.palette), points: copy(d.points), reads: d.reads, writes: d.writes}
    for p in j.reads:
        fetch_add(users[p].read, 1)
    for p in j.writes:
        fetch_add(users[p].write, 1)
    push(work, j)                        // only this thread submits, so nothing got in between
function finish(j, users):               // called by the worker when the job is done
    for p in j.reads:
        fetch_sub(users[p].read, 1)
    for p in j.writes:
        fetch_sub(users[p].write, 1)
// simulated, 3,000 random schedules: no page is read and written at the same time; 0.7 turns of
// waiting for each job instead of an empty queue before each
// jobs that both write a page may run side by side only if they are split by screen area
```

## pcsx2-114 — Bin work to the workers whose region it touches

### Generic form
Before:
```text
push(job) to every worker

worker me:
    for job in jobs:
        for band in bands(job): if band mod T == me: draw(job, band)
```
After:
```text
// producer
seen = 0                                     // bit per worker, T <= 64
for band in bands(job):
    w = band mod T
    if ((seen >> w) & 1) == 0:
        seen |= 1 << w
        push(job) to worker w
// the workers alone get 1.6-3.5x faster, but the binning is serial:
// 0.7-1.1x in total with rejection this cheap; pays when a worker's rejection costs more
// or when the producer has time to spare
```

## pcsx2-117 — Flush batched work only when someone needs the result

### Generic form
Before:
```text
function add_job(batch, job):
    append(batch.jobs, job)
function end_of_frame(batch):                // also at each state change
    run_jobs(batch.jobs)
    clear(batch.jobs)
    wait_worker()                            // even if nobody looks at the result
```
After:
```text
function add_job(batch, job):
    append(batch.jobs, job)
    if len(batch.jobs) == MAX_JOBS:
        send(batch)
function send(batch):
    if len(batch.jobs) > 0:
        run_jobs(copy(batch.jobs))           // in order, on the worker
        clear(batch.jobs)
function read_back(batch, at):               // the one place that needs the result
    send(batch)
    wait_worker()
    return load_result(at)
// fewer waits: only read_back needs one, and jobs collect to batches of MAX_JOBS
// differs: results appear later; everybody who looks at them has to go through read_back
```

## pcsx2-118 — Have the blocker wake the waiter instead of polling

### Generic form
Before:
```text
function on_copy_event(ch, now):
    if ch.source_busy:
        schedule(ch, now + 8)            // looks again every 8 cycles, thousands of times
        return
    copy_next(ch, now)
```
After:
```text
function on_copy_event(ch, now):         // ch.waiting starts as false
    if ch.source_busy:
        ch.waiting = true                // nothing is scheduled any more
        return
    copy_next(ch, now)
function set_source_busy(ch, busy, now): // everything that changes it goes through here
    ch.source_busy = busy
    if not busy and ch.waiting:
        ch.waiting = false
        schedule(ch, now)
// simulated, busy for 1,000-20,000 cycles: 2 events instead of 1,377, and the copy starts at once
// a reset must clear waiting, and a saved state has to contain it
```

## pcsx2-120 — Bind context-global resources once

### Generic form
Before:
```text
function draw(gpu, item):
    gpu.bind_samplers(gpu.samplers)      // belong to the context, not to the item
    gpu.bind_uniform_buffer(0, gpu.frame_constants)
    gpu.bind_vertices(item.vertices)
    gpu.draw(item.count)
```
After:
```text
function on_new_context(gpu):            // also after the device was lost
    gpu.bind_samplers(gpu.samplers)
    gpu.bind_uniform_buffer(0, gpu.frame_constants)
function draw(gpu, item):
    gpu.bind_vertices(item.vertices)
    gpu.draw(item.count)
// counted for 1,000 draws: 2,002 instead of 4,000 calls
// code of others in the same context (a menu, a video player) must put these bindings back
```

## pcsx2-124 — Index shared vertices instead of duplicating them

### Generic form
Before:
```text
function add_fan(out, v):                // triangles that all share v[0]
    for i in 2..len(v):
        append(out.vertices, v[0])
        append(out.vertices, v[i - 1])   // each corner is converted and copied up to 3 times
        append(out.vertices, v[i])
```
After:
```text
function add_fan(out, v):
    if len(v) < 3:
        return
    base = len(out.vertices)
    extend(out.vertices, v)              // each corner once
    for i in 2..len(v):
        append(out.index, base)
        append(out.index, base + i - 1)
        append(out.index, base + i)
// counted, fans of 4 to 12 corners, 32 bytes for a vertex and 4 for an index: 1.8x fewer bytes
// 16 bit indices are enough up to 65,536 vertices in one draw call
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

## pcsx2-131 — Replace a counting loop with arithmetic

### Generic form
Before:
```text
function consume(left, chunk):               // whole chunks that fit, and what remains
    n = 0
    while left >= chunk:
        left -= chunk
        n += 1
    return n, left
```
After:
```text
function consume(left, chunk):
    n = left / chunk
    return n, left - n * chunk
// 28x when the loop ran for many rounds
// 0.33-0.39x when it runs 0 or 1 times: a compare is cheaper than a division
```

## pcsx2-132 — Drop checks that rarely pay off

### Generic form
Before:
```text
if data != previous:                         // reads both blocks to the end
    copy(data, previous)
```
After:
```text
copy(data, previous)                         // always
// blocks that nearly always differ, at the very end: 1.7-5.5x for 256 bytes, 1.7-2.0x for 64 KB
// 9 of 10 equal: 1.1-1.5x for 256 bytes, but 0.7-0.9x for 64 KB
// keep the test when a difference triggers more than the copy, such as an upload
```

## pcsx2-133 — Wider vectors and non-destructive SIMD encodings

### Generic form
Before:
```text
function dot(x, y, n):
    s = [0, 0, 0, 0]                     // four lanes; each addition waits for the one before
    for i in 0..n - n % 4 step 4:
        s = add_lanes(s, mul_lanes(x[i..i + 4], y[i..i + 4]))
    r = s[0] + s[1] + s[2] + s[3]
    for i in n - n % 4..n:
        r += x[i] * y[i]
    return r
```
After:
```text
function dot(x, y, n):                   // a second version for processors with 8 lanes
    s = []
    for u in 0..4:
        append(s, zeros(8))
    whole = n - n % 32
    for i in 0..whole step 32:
        for u in 0..4:                   // four independent sums keep the units busy
            at = i + 8 * u
            s[u] = add_lanes(s[u], mul_lanes(x[at..at + 8], y[at..at + 8]))
    r = sum(add_lanes(add_lanes(s[0], s[1]), add_lanes(s[2], s[3])))
    for i in whole..n:
        r += x[i] * y[i]
    return r
// timed: 8 lanes alone 2x, with four sums 3.3 to 4.2x faster at 1,024 numbers; 2x at 4 million, where
// memory is the limit; no reliable gain at 32
// sums in another order round differently: compare with a tolerance
```

## pcsx2-137 — Prefer the platform memcpy over hand-rolled copy loops

### Generic form
Before:
```text
function copy(to, from, n):              // written long ago for another processor
    i = 0
    while i + 8 <= n:
        for k in 0..8:
            to[i + k] = from[i + k]
        i += 8
    while i < n:
        to[i] = from[i]
        i += 1
```
After:
```text
function copy(to, from, n):              // the two do not overlap
    copy_of_library(to, from, n)         // chosen for this processor; a constant n becomes a load and a store
// timed against 8 bytes at a time: 0.8 to 1.2x with 1 to 40 bytes, 2.4 to 3.0x from 100 bytes to 64 KB,
// 1.2 to 1.3x at 16 MB; a constant 16 bytes 5.5 to 6.3x. The one for overlapping blocks was equal here
```

## pcsx2-138 — Shrink records to the fields actually consumed

### Generic form
Before:
```text
function write_vertices(out, src):           // 32 bytes each
    for i in 0..len(src):
        v = src[i]
        out[i] = {x: v.x, y: v.y, z: v.z, w: 1.0, color: v.color, u: 0.0, v: 0.0, q: 1.0}
```
After:
```text
function write_vertices(out, src):           // 16 bytes each: what this drawing mode really reads
    for i in 0..len(src):
        v = src[i]
        out[i] = {x: v.x, y: v.y, z: v.z, color: v.color}
// w = 1, u = v = 0 and q = 1 are constants on the receiving side
// 2.4x for writing 65,536 vertices, and half the traffic for the reader
// check the size of the struct: padding can take back what a removed field saved
```

## pcsx2-141 — Keep state objects alive across calls so unchanged fields stay unchanged

### Generic form
Before:
```text
function draw(g, d):
    s = {blend: 0, depth: 0, scissor: 0, texture: 0}
    s.blend = d.blend
    if d.has_texture:
        s.texture = d.texture            // without one it seems to change to 0, and back again
    if not same(s, g.applied):
        upload(g, s)
        g.applied = s
```
After:
```text
function draw(g, d):                     // g.state lives as long as g
    changed = g.state.blend != d.blend
    g.state.blend = d.blend
    if d.has_texture and g.state.texture != d.texture:
        g.state.texture = d.texture      // otherwise it is not looked at and may stay as it was
        changed = true
    if changed or not g.uploaded:
        upload(g, g.state)
        g.uploaded = true
// counted, half of the draws without a texture: 222 instead of 2,581 uploads
// a field that is not used by a draw must really not be used, also not by a debug view; clear the
// state after a device reset
```

## pcsx2-142 — Cache decompressed chunks with a size-bounded LRU

### Generic form
Before:
```text
for id in requests
    block = decode(find_block(id))              // decompresses for each record
    append(out, block[id % 8])
```
After:
```text
for id in requests
    b = find_block(id)
    block = cache.get(b)                        // also marks it as recently used
    if block == NONE
        block = decode(b)
        cache.put(b, block)                     // evicts the least recently used one
    append(out, block[id % 8])
```

## pcsx2-143 — Save decoder state at each visited span to resume sequential reads

### Generic form
Before:
```text
function read_at(z, at, n):              // z.points: decoder states every 4 MB of output
    p = last_point_at_or_before(z.points, at)
    d = copy_state(p.state)
    skip_output(d, at - p.at)            // decodes again what the last read has decoded
    return decode(d, n)
```
After:
```text
function read_at(z, at, n):              // z.saved: output position -> state, with a limit
    d = get(z.saved, at)
    if d != none:
        remove(z.saved, at)              // moves on with this read
    else:
        p = last_point_at_or_before(z.points, at)
        d = copy_state(p.state)
        skip_output(d, at - p.at)
    out = decode(d, n)
    if len(z.saved) == LIMIT:
        remove(z.saved, keys(z.saved)[0])    // the oldest
    put(z.saved, at + len(out), d)       // where a read in order will go on
    return out
// counted, 90% of the reads go on where one ended: 4.6x less decoding
// each saved state holds a window, e.g. 32 KB
```

## pcsx2-144 — Warm the OS cache with a throwaway async read

### Generic form
Before:
```text
function read_next(file, i):
    return file.read(i * CHUNK, CHUNK)   // waits for the disk
CHUNK = 1024 * 1024
```
After:
```text
function read_next(file, i):
    data = file.read(i * CHUNK, CHUNK)   // by now in the cache of the system
    if (i + 1) * CHUNK < file.size:
        file.advise_soon((i + 1) * CHUNK, CHUNK)         // or start a read whose result is thrown away
    return data
CHUNK = 1024 * 1024
// simulated for 10 ms to read and 15 ms to work on a chunk: waits for 10 instead of 1,000 ms in 100 chunks
// systems already read ahead when a file is read in order: this helps when only the program knows the next place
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

## pcsx2-146 — Keep the last file handle open and skip redundant seeks

### Generic form
Before:
```text
function read_piece(path, at, n):
    f = open_file(path)
    seek(f, at)
    b = read_file(f, n)
    close(f)
    return b
```
After:
```text
last = {path: "", f: none, at: 0}        // one owner: not for several threads
function read_piece(path, at, n):
    if last.f == none or last.path != path:
        forget()
        last.f = open_file(path)
        last.path = path
        last.at = 0
    if last.at != at:
        seek(last.f, at)
    b = read_file(last.f, n)
    last.at = at + len(b)
    return b
function forget():                       // also before the file is deleted or replaced
    if last.f != none:
        close(last.f)
        last.f = none
// 17x for 100 reads of 2 KB in a row
// an open handle can keep others from deleting the file: close it when it has been idle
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

## pcsx2-148 — Flush only data that actually changed

### Generic form
Before:
```text
for out in outputs:
    write_file(out.path, out.data)
```
After:
```text
new_hashes = empty map
for out in outputs:
    h = hash(out.data)
    new_hashes[out.path] = h
    if old_hashes[out.path] == h and file on disk still equals out.data:
        skip to next out
    write_file(out.path, out.data)
old_hashes = new_hashes                // empty before the first run
```

## pcsx2-150 — Don't run a cheap pre-pass under an expensive exact pass

### Generic form
Before:
```text
function draw(gpu, batch):
    if batch.tests_target_alpha:
        gpu.mark_pixels_in_stencil(batch)        // rough: does not see changes made by the batch itself
    if batch.tests_target_alpha and gpu.has_ordered_writes:
        gpu.draw_exact(batch)            // decides for each pixel in the shader
    else:
        gpu.draw(batch)
```
After:
```text
function draw(gpu, batch):
    if not batch.tests_target_alpha:
        gpu.draw(batch)
    else if gpu.has_ordered_writes:
        gpu.draw_exact(batch)            // needs no help
    else:
        gpu.mark_pixels_in_stencil(batch)
        gpu.draw(batch)
// counted: 1 instead of 2 passes over the area of the batch; keep a first pass only if it removes much of the work
```

## pcsx2-151 — Check a precondition that unlocks a single-pass path

### Generic form
Before:
```text
function blend_all(rects):                   // each reads the canvas that the ones before have written
    for q in rects:
        saved = copy_area(canvas, q)
        blend(canvas, saved, q)              // reads saved, writes canvas
```
After:
```text
function blend_all(rects):
    if len(rects) <= MAX_TESTED and disjoint(rects):
        for q in rects: blend(canvas, canvas, q)         // nobody reads what another one wrote
    else:
        for q in rects: blend(canvas, copy_area(canvas, q), q)
function disjoint(rects):                    // on a grid of 16 x 16 cells; may say no wrongly, never yes
    used = array(GRID_W * GRID_H, false)
    for q in rects:
        for cy in floor(q.y / 16)..=floor((q.y + q.h - 1) / 16):
            for cx in floor(q.x / 16)..=floor((q.x + q.w - 1) / 16):
                if used[cy * GRID_W + cx]: return false
                used[cy * GRID_W + cx] = true
    return true
// 1.23x for 64 areas of 16 x 16 side by side, 0.98x when they overlap (the test stops early)
// blend() must allow source and target to be the same pixels; empty rectangles must be dropped before
```

## pcsx2-154 — Use value-range analysis to narrow the slow path

### Generic form
Before:
```text
function texels(u, size):                    // u: one group of coordinates
    out = []
    for x in u: out.append(floor_mod(floor(clamp(x, -65536, 65535)), size))
    return out
```
After:
```text
function texels(u, size):
    lo, hi = infinity, -infinity
    for x in u: lo, hi = min(lo, x), max(hi, x)
    out = []
    if lo >= 0 and hi < size and size <= 65535:       // cannot leave the picture: no clamp, no wrap
        for x in u: out.append(truncate(x))
        return out
    for x in u: out.append(floor_mod(floor(clamp(x, -65536, 65535)), size))
    return out
// 2.1x for groups of 512 inside the range, but 0.91x where wide vectors already do the slow form well
// 0.90-0.92x when every group leaves the range
```

## pcsx2-158 — Copy only payload bytes, not the source stride

### Generic form
Before:
```text
copy(src[0..pitch * rows], dst)              // the padding of every row comes along
```
After:
```text
for y in 0..rows:
    copy(src[y * pitch..y * pitch + width], dst[y * width..y * width + width])
// rows are now `width` apart in dst
// pitch 4,096: 26-30x for a width of 64, 4.4-7.4x for 1,024, 1.0x for 3,840
// 0.18x for rows of 60 in a pitch of 64: many tiny copies lose against a big one
```

## pcsx2-160 — Move work from a stage that needs a barrier into one that doesn't

### Generic form
Before:
```text
function draw_all(gpu, items):           // the real machine adds colours and lets them wrap around at 256
    for it in items:
        gpu.barrier()                    // the shader reads what the item before has written
        gpu.draw(it, add_and_wrap)
function add_and_wrap(source, factor, target):
    return (target + floor(source * factor / 128)) & 255
```
After:
```text
function draw_all(gpu, items):
    gpu.begin(gpu.wide)                  // a target with room for the largest sum, filled from the real one
    for it in items:
        gpu.draw_added(it, multiply)     // the fixed unit only adds whole numbers: exact, and no barrier
    gpu.end_with(wrap, items)            // one pass over the area of all items
function multiply(source, factor):
    return floor(source * factor / 128)
function wrap(sum):
    return sum & 255
// counted for 100 overlapping items: 1 pass at the end instead of 100 barriers
// only while nothing in between needs the wrapped value; 16-bit floats are exact only up to 2,048
```

## pcsx2-163 — Declare only the bindings each program uses

### Generic form
Before:
```text
function make_source(program):
    lines = []
    for b in BINDINGS:                   // one header for all programs
        append(lines, b.declaration)
    append(lines, program.body)
    return join(lines)
```
After:
```text
function make_source(program):           // program.reads: names of the buffers and images that it uses
    lines = []
    for b in BINDINGS:
        if b.name in program.reads:
            append(lines, b.declaration)
    append(lines, program.body)
    return join(lines)
// counted, 12 bindings of which a program reads 3: a change of one binding makes the driver check 3 instead of 12
// only some drivers check everything that is declared; the places of the bindings must stay the same in all programs
```

## pcsx2-164 — Emit one strip instead of separate primitives

### Generic form
Before:
```text
function emit_quad(out, a, b, c, d):     // corners: a b above, c d below
    append(out.vertices, a, b, c)
    append(out.ends, length(out.vertices))
    append(out.vertices, c, b, d)
    append(out.ends, length(out.vertices))
```
After:
```text
function emit_quad(out, a, b, c, d):     // one strip: a b c, then c b d (each second one turns round)
    append(out.vertices, a, b, c, d)
    append(out.ends, length(out.vertices))
// counted: 4 instead of 6 vertices and 1 instead of 2 ends for each quad
```

## pcsx2-171 — Tune work-unit granularity for parallel workers

### Generic form
Before:
```text
loop:                                        // each worker
    i = next.fetch_add(1, relaxed)
    if i >= n: break
    process(i)
```
After:
```text
chunk = max(1, n / (threads * 8))
loop:
    a = next.fetch_add(chunk, relaxed)
    if a >= n: break
    for i in a .. min(a + chunk, n): process(i)
// items of about 1 ns: chunks of 64 gave 15-22x on 4 threads and 19-28x on 12, of 4,096 63-180x
// with items of very different cost large chunks leave threads idle at the end
// n + threads * chunk must not overflow the counter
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

## pcsx2-175 — Pack lookup keys and cache derived values in the entry

### Generic form
Before:
```text
struct Key {address, width_log, height, format, mode}        // five 32-bit fields
function find(key):
    for e in entries:
        if e.address == key.address and e.width_log == key.width_log and e.height == key.height
           and e.format == key.format and e.mode == key.mode: return e
    return NONE
```
After:
```text
// real ranges: 32 + 11 + 11 + 5 + 5 bits
function pack(k): return k.address | (k.width_log << 32) | (k.height << 43) | (k.format << 54) | (k.mode << 59)
function find(key):
    p = pack(key)
    for e in entries:
        if e.packed == p: return e
    return NONE
// scan of 256 entries 1.25-1.3x; of 32 entries 0.7-1.0x, of 4 entries 0.94x
// assert the ranges when packing: a height of 2,048 would run into the format bits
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

## pcsx2-178 — Inline small helpers so duplicate checks merge

### Generic form
Before:
```text
function find_or_none(t, key):
    for i in 0..len(t.keys):
        if t.keys[i] == key:
            return i
    return none
function get(t, key):
    if find_or_none(t, key) == none:
        add(t, key)
    return t.values[find_or_none(t, key)]    // searched twice, tested twice
```
After:
```text
function get(t, key):                    // the search stands in the caller, or is inlined
    for i in 0..len(t.keys):
        if t.keys[i] == key:
            return t.values[i]
    return t.values[add(t, key)]         // add returns the place of the new entry
// counted: 46,235 instead of 92,500 comparisons
// a small helper that is inlined gives the same without writing the search twice
```

## pcsx2-180 — Store scanned collections contiguously, not as node lists

### Generic form
Before:
```text
fn collect(items, keep, heap) {
  let head = null, tail = null
  for x in items {
    if keep(x) {
      let node = heap.alloc({ value: x, next: null })     // one per item
      if tail == null { head = node } else { tail.next = node }
      tail = node
    }
  }
  return head
}
```
After:
```text
fn collect(items, keep, heap) {
  let buf = { data: [], cap: 32, on_heap: false }         // first part on the stack
  for x in items {
    if keep(x) {
      if buf.data.length == buf.cap {
        buf.cap *= 2
        buf = heap.alloc({ data: buf.data.slice(), cap: buf.cap, on_heap: true })
      }
      buf.data.push(x)
    }
  }
  return buf
}
```

## pcsx2-181 — Memoize expensive derived bitmaps by their input key

### Generic form
Before:
```text
function shade(edges):
    n = 0
    for e in edges: n += popcount(coverage(e.a, e.b, e.c))  // 8 x 8 half-plane tests each time
    return n
```
After:
```text
function shade(edges):
    n = 0
    for e in edges:
        k = (e.a << 10) | (e.b << 6) | e.c   // a, b: 0..16, c: 0..64; the fields must not overlap
        m = masks.get(k)
        if m == null:
            m = coverage(e.a, e.b, e.c)
            masks.set(k, m)
        n += popcount(m)
    return n
// 1.4-1.8x with 64 distinct keys and a general hash map; 0.38-0.42x when most keys are new
// the computation takes only 17 ns here: a slower one gains more. Bound the map if the key space is large
```

## pcsx2-182 — Give proxy objects a lightweight constructor

### Generic form
Before:
```text
function new_source(texture):
    return {texture: texture, palette: array(256), valid: array(512)}
function new_alias(source):                  // only forwards to source.texture
    return new_source(source.texture)        // allocates and clears 3 KB that nobody reads
```
After:
```text
function new_source(texture, is_alias = false):
    if is_alias:
        return {texture: texture, palette: none, valid: none}
    return {texture: texture, palette: array(256), valid: array(512)}
function new_alias(source):
    return new_source(source.texture, true)
// 85 ns -> 2 ns per alias; an alias must never reach code that uses the buffers
```

## pcsx2-184 — Pick instruction sets at code-generation time, not build time

### Generic form
Before:
```text
function emit_floor(e, d, s):            // chosen when the program was built, for the oldest processor
    e.to_int(d, s)                       // cuts off towards zero
    e.to_float(d, d)
    e.greater(1, d, s)                   // too large for negative fractions: all bits set
    e.and_constant(1, 1, 1.0)
    e.sub(d, d, 1)
```
After:
```text
function emit_floor(e, d, s):
    if e.has_round:                      // asked for once at start-up, SSE4.1 on x86
        e.round_down(d, s)
    else:
        e.to_int(d, s)
        e.to_float(d, d)
        e.greater(1, d, s)
        e.and_constant(1, 1, 1.0)
        e.sub(d, d, 1)
// timed: 1.8 to 3.0x faster on a processor with the instruction; the test runs once, when code is made
// for values that fit in 32 bits; the short form also keeps -0
```

## pcsx2-185 — Specialize generated prologues and prefer 32-bit operations

### Generic form
Before:
```text
function emit_index(e, d, s):            // ((s & 0xff) << 2) + 16 of a 32-bit value
    e.and64(d, s, 0xff)
    e.shift_left64(d, 2)
    e.add64(d, 16)
```
After:
```text
function emit_index(e, d, s):            // a 32-bit result clears the upper half of the register
    e.and32(d, s, 0xff)
    e.shift_left32(d, 2)
    e.add32(d, 16)
// timed: 1.0 to 1.5x faster, each instruction is a byte shorter unless it uses the registers 8 to 15
// only for values that are not negative: a 32-bit result is never sign-extended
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

## pcsx2-187 — Pass helper arguments in registers from generated code

### Generic form
Before:
```text
function emit_helper(e, helper, args):
    for i in 0..length(args):
        e.push(args[length(args) - 1 - i])
    e.call_stack(helper, length(args))
    e.drop(length(args))
```
After:
```text
function emit_helper(e, helper, args):   // the only place that knows the convention
    for i in 0..length(args):
        if i < length(ARGUMENTS):
            e.move(ARGUMENTS[i], args[i])
    for i in 0..length(args) - length(ARGUMENTS):
        e.push(args[length(args) - 1 - i])
    e.call_registers(helper, length(args))
    e.drop(max(length(args) - length(ARGUMENTS), 0))
ARGUMENTS = ["c", "d", "r8", "r9"]       // args are values in memory or constants, not these registers
// timed with 3 arguments: 1.1 to 1.5x faster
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

## pcsx2-194 — Choose against hardware gather on CPUs where it is microcoded

### Generic form
Before:
```text
function expand(index, palette, out, n):     // n a multiple of 8
    for i in 0..n step 8:
        store(out, i, gather(palette, load(index, i, 8)))
```
After:
```text
expand = null                                // set at start-up
if cpu_gather_is_slow(): expand = expand_scalar
else: expand = expand_gather                 // the loop above
function expand_scalar(index, palette, out, n):
    for i in 0..n: out[i] = palette[index[i]]
// on a CPU with a fast gather the scalar loop runs at 0.56-0.92x, so the choice must come from a measurement
// or a model list; on the CPUs that the source names, gather is split into dozens of steps
```

## pcsx2-196 — Vectorize short loops that decode fields one at a time

### Generic form
Before:
```text
function has_field(regs, count, wanted):     // 16 fields of 4 bits
    found = false
    for i in 0..count:
        if nibble(regs, i) == wanted: found = true
    return found
```
After:
```text
function has_field(regs, count, wanted):
    v = unpack_nibbles(regs)                 // 16 byte lanes: mask, shift, interleave
    hits = lane_mask(equal(v, fill(16, wanted)))         // one bit per lane
    return (hits & ((1 << count) - 1)) != 0              // ignore the fields past count
// 2-2.5x for 1 or 2 fields, 5.8-6.1x for up to 16
// a word-wide test without vectors works too: xor with the repeated value, then look for a zero nibble
```

## pcsx2-197 — Don't vectorize scalar work

### Generic form
Before:
```text
function edge_setup(v0, v1):
    d = [null, sub(v1, v0), null]            // array of vectors, indexed: goes through memory
    e = fill(4, 0)
    e = insert_lane(e, 1, extract_lane(d[1], 0))     // one useful lane per instruction
    e = insert_lane(e, 0, extract_lane(d[1], 1))
    return e
```
After:
```text
function edge_setup(v0, v1):
    dx = v1[0] - v0[0]                       // named scalars stay in registers
    dy = v1[1] - v0[1]
    return [dy, dx, 0, 0]
// 1.9x, and 4.2x with newer CPU features
// vector lanes pay when several of them get the same operation
```

## pcsx2-198 — Pack several divisions into one vector divide

### Generic form
Before:
```text
function project(x, y, z, u, w, h, d, q):
    a = x / w
    b = y / h
    c = z / d
    e = u / q
    return a, b, c, e
```
After:
```text
function project(x, y, z, u, w, h, d, q):
    // one vector division, about the time of a single scalar one
    return vector_divide([x, y, z, u], [w, h, d, q])
// 2.1-2.3x for four quotients per call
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

## pcsx2-204 — Don't switch contexts for slices too small to do useful work

### Generic form
Before:
```text
function sync_to(p, now):                // p: the second processor
    if p.time < now:
        enter(p)                         // saves and loads registers: a fixed cost
        run_until(p, now)
        leave(p)
```
After:
```text
function sync_to(p, now, must):          // must: the caller looks at p's state
    need = p.next_cost                 // what the next block takes, written when p was left; 0 at first
    if now - p.time < max(need, SLICE) and not must:
        return                           // it stays behind for a moment
    if p.time < now:
        enter(p)
        run_until(p, now)
        leave(p)
// counted, called every 3 cycles, SLICE is 16: 3.0x fewer entries, never more than 15 cycles behind
```

## pcsx2-205 — Key compiled-code caches by the entry the code was compiled from

### Generic form
Before:
```text
function find_program(cache, unit):
    p = get(cache, unit.at)              // a program that was interrupted goes on at another address
    if p == none:
        p = compile(unit.memory, unit.at)
        set(cache, unit.at, p)
    return p
```
After:
```text
function start(unit, at):
    unit.at = at
    unit.started_at = at                 // stays the same when the program is interrupted
function find_program(cache, unit):
    p = get(cache, unit.started_at)
    if p == none:
        p = compile(unit.memory, unit.started_at)
        set(cache, unit.started_at, p)
    return p                             // the caller goes on at p.blocks[unit.at]
// counted: one compilation for each start address, however often a program stops and goes on
```

## pcsx2-206 — A minimal setjmp/longjmp that saves only callee-saved registers

### Generic form
Before:
```text
function run(code, state):
    where = {}
    if save_context(where) == 0:         // the library also stores vector registers and more
        code(state, where)               // leaves with unwind_to(where, 1): walks over every frame
```
After:
```text
function run(code, state):               // save and restore written in a few lines of machine code
    where = {}
    if save_registers(where) == 0:       // stack pointer, return address, registers the callee must keep
        code(state, where)               // leaves with load_registers(where, 1)
// timed on Windows: 58 to 70x faster than the library with unwinding, 1.8 to 2.5x faster than without it
// nothing between the two points is cleaned up: only for generated code that owns no resources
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

## pcsx2-208 — Try the wait before releasing a lock to sleep

### Generic form
Before:
```text
function wait_event(ev, m):                  // called with m held
    unlock(m)
    sem_wait(ev)
    lock(m)                                  // may queue behind others
```
After:
```text
function wait_event(ev, m):
    if sem_try(ev):                          // already there: keep m
        return false
    unlock(m)
    sem_wait(ev)
    lock(m)
    return true                              // m was released: check again what it protects
// saves an unlock, a lock and the turn in the queue when the event is already there
// no gain when it is not: then it is one more test
```

## pcsx2-211 — Pin the main pipeline threads to separate cores

### Generic form
Before:
```text
function start_pipeline(threads):
    for t in threads:
        start(t)                         // the system may move them, also onto one core
```
After:
```text
function start_pipeline(threads, cores): // cores: {id, cache, half} as the system describes them
    if len(threads) < 2 or shares_machine():
        return start_all(threads)        // pinned threads would wait for others on their core
    groups = group_by_cache(cores)       // only the first half of each core
    best = groups[0]
    for g in groups:
        if len(g) > len(best):
            best = g
    for i in 0..len(threads):
        start(threads[i])
        if i < len(best):
            pin(threads[i], best[i].id)  // a core of its own, all of them on one shared cache
// timed, Ryzen 9 with two L3 caches: a round trip between two threads 70 ns inside one cache, 225
// across; an item through a ring 1.3-1.7 instead of 6.2 ns
// two halves of one core exchange data fastest, but lose up to a third if both compute
```

## pcsx2-213 — Ring-buffer heap for producer/consumer data that dies in FIFO order

### Generic form
Before:
```text
function allocate(heap, size):
    return malloc(size)
function release_oldest(heap, block):
    free(block)
```
After:
```text
function allocate(heap, size):               // {capacity, head: 0, used: 0, sizes: []}; size > 0
    if heap.used == 0:
        heap.head = 0                        // empty: a large block must not fail on the skipped end
    skip = 0
    if heap.head + size > heap.capacity:     // a block must be contiguous: leave the end unused
        skip = heap.capacity - heap.head
    if heap.used + skip + size > heap.capacity:
        return none                          // the caller waits for the consumer
    at = (heap.head + skip) % heap.capacity
    heap.head = at + size
    heap.used += skip + size
    append(heap.sizes, skip + size)
    return at
function release_oldest(heap):               // blocks die in the order of allocation
    heap.used -= pop_front(heap.sizes)
// 68-70x for blocks of up to 4 KB, 100 alive
// one block that lives long holds up everything allocated after it
```

## pcsx2-215 — Use small fixed buffers on the stack and stream large inputs

### Generic form
Before:
```text
function convert(source, sink):
    all = read_bytes(source, source.size)    // as large as the file
    for i in 0..len(all):
        all[i] = all[i] xor 0x5a
    write(sink, all)
```
After:
```text
function convert(source, sink):
    left = source.size
    while left > 0:
        chunk = read_bytes(source, min(left, 4096))  // into one fixed buffer that stays in cache
        for i in 0..len(chunk):
            chunk[i] = chunk[i] xor 0x5a
        write(sink, chunk)
        left -= len(chunk)
// 3.8-5.3x for 8 MB from memory to memory, most of it page faults of the big buffer
// real files: use chunks large enough that system calls do not dominate
```

## pcsx2-220 — Read from the original instead of copying when nothing differs

### Generic form
Before:
```text
function show_part(gpu, source, r):
    t = gpu.create(r.w, r.h, source.format)
    gpu.copy(source, r, t)
    gpu.show(t, {x: 0, y: 0, w: r.w, h: r.h})
```
After:
```text
function show_part(gpu, source, r):
    if source.format in gpu.shown_formats and source != gpu.target:      // cannot be read while it is drawn to
        source.shared = true             // whoever wants to change it now waits or makes a copy first
        gpu.show(source, r)              // the reader takes a part of the original
        return
    t = gpu.create(r.w, r.h, source.format)
    gpu.copy(source, r, t)
    gpu.show(t, {x: 0, y: 0, w: r.w, h: r.h})
// computed for 1920 x 1080 pixels of 4 bytes: no copy of 8.3 MB and no second texture
// a picture that is upside down needs no copy either: give the rectangle a negative height
```

## pcsx2-221 — Do transfers where the data already is

### Generic form
Before:
```text
function copy_rect(gpu, from, to, w, h): // both are textures
    pixels = gpu.read_back(from, w, h)   // waits until the GPU has finished everything before
    gpu.write(to, pixels, w, h)
```
After:
```text
function copy_rect(gpu, from, to, w, h):
    if from.format == to.format:
        gpu.copy(from, to, w, h)         // one command in the queue
    else:
        gpu.draw_copy(from, to, w, h)    // a rectangle whose shader converts
// computed for 1920 x 1080 pixels of 4 bytes: nothing over the bus instead of 16.6 MB, and no wait
// the same for snapshots that are only restored: keep them in a second texture and use that texture again
```

## pcsx2-222 — Simplify blend math using known value ranges

### Generic form
Before:
```text
function factor(sign, base, low, high):  // the blend is (a - b) * c + d; for one input: sign * c + base
    if sign == 0:
        return ["0", "1"][base]
    if sign == 1 and base == 0:
        return "c"
    if sign == -1 and base == 1:
        return "1-c"
    return "in the shader"               // the fixed unit cannot do it: slow path
```
After:
```text
function factor(sign, base, low, high):  // low..=high: values of c in this batch
    if high == 0:                        // c does not matter
        sign = 0
    else if low == 1:                    // c is always 1
        base += sign
        sign = 0
    if sign == 0 and base >= 0 and base <= 1:
        return ["0", "1"][base]
    if sign == 1 and base == 0:
        return "c"
    if sign == -1 and base == 1:
        return "1-c"
    return "in the shader"
// counted over all 27 choices of a, b and d: 10 need the shader, none of them if c is 0
// c always 1 saves the factor but not the shader: those 10 need twice a colour or a negative one
```

## pcsx2-223 — Issue barriers only when a shader reads what it writes

### Generic form
Before:
```text
function draw(g, d):
    barrier(g)                           // the shader might read what was just drawn
    submit_draw(d)
```
After:
```text
function draw(g, d):
    reads = d.blend == IN_SHADER or d.tests_target_alpha or d.texture == g.target
    if reads and g.drawn_since_barrier:
        barrier(g)
        g.drawn_since_barrier = false
    submit_draw(d)
    g.drawn_since_barrier = true
// counted, 1 in 10 draws reads the target: 91 barriers for 1,000 draws instead of 1,000
// primitives of one draw that overlap each other still need a barrier in between, or framebuffer fetch
```

## pcsx2-224 — Use hardware modes when the emulated one is equivalent

### Generic form
Before:
```text
function wrap_mode(m, size):             // m: a mode of the old machine that new hardware does not have
    return {hardware: "none", shader: m.kind}
function place(m, u):                    // in the shader, for each pixel
    if m.kind == "part clamp":
        return min(max(u, m.low), m.high)
    return (u & m.mask) | m.fix          // part repeat
```
After:
```text
function wrap_mode(m, size):             // size: a power of two
    if m.kind == "part clamp" and m.low == 0 and m.high == size - 1:
        return {hardware: "clamp", shader: "none"}
    if m.kind == "part repeat" and m.mask == size - 1 and m.fix == 0:
        return {hardware: "repeat", shader: "none"}
    return {hardware: "none", shader: m.kind}
// counted: 1 read filtered by the hardware instead of 4 reads and 2 to 4 operations for each pixel, where it applies
```

## pcsx2-225 — Pack scalar uniforms into vec4 padding

### Generic form
Before:
```text
function layout(fields):                 // field: name and size, 1 to 4 numbers
    at = 0
    for f in fields:
        f.at = at                        // a slot of 4 numbers for each
        at += 4
    return at
```
After:
```text
function layout(fields):                 // a field must not cross the border of a slot
    used = []                            // numbers used in each slot
    for size in [4, 3, 2, 1]:            // large ones first, small ones fill the gaps
        for f in fields:
            if f.size == size:
                slot = 0
                while slot < length(used) and used[slot] + size > 4:
                    slot += 1
                if slot == length(used):
                    append(used, 0)
                f.at = slot * 4 + used[slot]
                used[slot] += size
    return length(used) * 4
// computed for two fields of 3 numbers, one of 2 and four of 1: 48 instead of 112 bytes to compare and send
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

## pcsx2-227 — Pick memory types by access direction

### Generic form
Before:
```text
function make_buffer(gpu, size, use):
    return gpu.allocate(size, "visible to the processor")
```
After:
```text
function make_buffer(gpu, size, use):    // size: at most BLOCK
    kind = "on the GPU"                  // textures, render targets, data that stays
    if use == "upload":
        kind = "visible, coherent, not cached"   // write in order, never read it
    else if use == "read back":
        kind = "visible, cached"         // reading memory that is not cached is very slow
    b = gpu.blocks[kind]
    size = (size + 255) & ~255           // what the hardware wants as alignment
    if b == none or b.used + size > BLOCK:
        b = {memory: gpu.allocate(BLOCK, kind), used: 0}
        gpu.blocks[kind] = b             // older blocks live as long as their buffers
    at = b.used
    b.used += size
    return {memory: b.memory, at: at}
BLOCK = 65536 * 1024
// counted for 3,000 buffers of up to 64 KB: 3 instead of 3,000 allocations; drivers may allow only 4,096
```

## pcsx2-228 — Treat a full overwrite as invalidation, not a draw

### Generic form
Before:
```text
function fill_all(target, color):
    for i in 0..len(target.pixels):
        target.pixels[i] = blend_and_write(target, i, color)       // the general draw path
function read(target, i):
    return target.pixels[i]
function write(target, i, value):
    target.pixels[i] = value
```
After:
```text
function fill_all(target, color):            // opaque, unmasked and covering everything
    target.clear_color = color               // no pixel is touched
    target.stale = true
function read(target, i):
    if target.stale:
        return target.clear_color
    return target.pixels[i]
function write(target, i, value):
    if target.stale:
        fill(target.pixels, target.clear_color)        // first real use: one block fill
        target.stale = false
    target.pixels[i] = value
// 65x or more when the next pass overwrites what is read; the block fill alone is 8-13x faster than the loop
// cached copies of the old content have to be dropped as well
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

## pcsx2-233 — Allow the compiler to fuse multiply-add

### Generic form
Before:
```text
flags = -O2 -mfma -ffp-contract=off
```
After:
```text
flags = -O2 -mfma -ffp-contract=fast
# builds that must give identical results everywhere:
if CROSS_PLATFORM_DETERMINISTIC:
    flags = -O2 -ffp-contract=off
# results differ in the last bits between the two settings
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

## pcsx2-240 — Pass and return wide values in registers

### Generic form
Before:
```text
function read_wide(bus, at, out):        // the result goes through memory
    out[0..4] = bus.page(at)
function copy_wide(bus, to, from):
    t = zeros(4)
    read_wide(bus, from, t)
    bus.write(to, t)
```
After:
```text
function read_wide(bus, at):             // returned in one vector register (__vectorcall, System V)
    return bus.page(at)
function copy_wide(bus, to, from):
    bus.write(to, read_wide(bus, from))
// timed: 1.9 to 2.1x faster for 16 bytes
```

## pcsx2-241 — Reschedule a periodic event only while something consumes it

### Generic form
Before:
```text
function on_event(m, channel):
    if channel.active:
        move_block(channel)
    schedule(m, on_event, channel, m.time + SHORT)    // nobody listens, and it still comes back
```
After:
```text
function on_event(m, channel):
    channel.armed = false
    if channel.active:
        move_block(channel)
    if channel.active:                   // may have ended with this block
        arm(m, channel)
function set_active(m, channel, active):
    channel.active = active
    if active:
        arm(m, channel)
function arm(m, channel):
    if not channel.armed:                // off and on again must not make two chains of events
        channel.armed = true
        schedule(m, on_event, channel, m.time + SHORT)
// counted, active for 4% of the time: 200 instead of 4,999 events for the same 200 blocks
// if the first block has to come at a fixed beat, compute that time in arm
```

## pcsx2-243 — Measure at thread granularity, not per operation

### Generic form
Before:
```text
function do_item(t, item):
    start = cycle_counter()
    process(item)
    t.busy += cycle_counter() - start
function usage(t, now):                  // share of the time since the last report
    r = t.busy / (now - t.last)
    t.busy, t.last = 0, now
    return r
```
After:
```text
function do_item(t, item):
    process(item)
function usage(t, now):                  // once for each report, for the whole thread
    used = thread_time(t)                // the system counts it anyway
    r = (used - t.busy) / (now - t.last)
    t.busy, t.last = used, now
    return r
// timed: 3.2 to 3.3x faster with items of 5 ns, no difference from 60 ns on
// it cannot say which items took the time, and time that others took away is not counted
```

## pcsx2-245 — Preload a block's operands into free registers at entry

### Generic form
Before:
```text
function compile(block, slots):
    for i in 0..len(block):
        for r in block[i].reads:
            ensure_loaded(slots, r)      // the load lands right before its first use
        emit_op(block[i])
```
After:
```text
function compile(block, slots):
    preload(block, slots)
    for i in 0..len(block):
        for r in block[i].reads:
            ensure_loaded(slots, r)
        emit_op(block[i])
function preload(block, slots):
    left = count_free(slots)             // only free ones: nothing is evicted for a guess
    written = []
    for i in 0..len(block):
        for r in block[i].reads:
            if left == 0:
                return
            if not contains(written, r) and not is_loaded(slots, r):
                ensure_loaded(slots, r)
                left -= 1
        extend(written, block[i].writes) // later reads get the new value: nothing to load
// counted, the same number of loads; simulated with 4 cycles for a load and one instruction per cycle:
// 16.4 instead of 25.9 cycles for a block of 12 instructions
// a block that is often left early loads values that it does not need
```

## pcsx2-246 — Replace emitted store sequences with one shared wide-copy routine

### Generic form
Before:
```text
function emit_set_state(e, words):
    for i in 0..length(words):
        e.store_constant(i, words[i])    // 10 bytes of code for each word
```
After:
```text
function emit_set_state(e, words):       // number of words: a multiple of 4
    at = e.data(words)                   // the values lie beside the code
    e.call_with(copy_state, at)
function copy_state(state, table, at):   // one routine for all blocks, 16 bytes at a time
    for i in 0..length(state) step 4:
        state[i..i + 4] = table[at + i..at + i + 4]
// timed for 160 bytes: 0.99 to 1.1x with 8 blocks, 1.3 to 1.5x with 500, 1.4 to 1.8x with 8,000
// a block has 192 instead of 319 bytes
```

## pcsx2-247 — Specialize instructions whose source is a hardwired zero register

### Generic form
Before:
```text
function emit_add(d, a, b):              // register 0 of the guest always reads as 0
    emit("load", T0, a)
    emit("load", T1, b)
    emit("add", T0, T1)
    emit("store", d, T0)
```
After:
```text
function emit_add(d, a, b):
    if d == 0:
        return                           // writes to it are lost
    if a == 0 and b == 0:
        emit("store constant", d, 0)
    else if a == 0 or b == 0:
        emit("load", T0, a + b)          // the other one: a plain copy
        emit("store", d, T0)
    else:
        emit("load", T0, a)
        emit("load", T1, b)
        emit("add", T0, T1)
        emit("store", d, T0)
// counted, 1 in 3 operands is register 0: 2.2x fewer instructions
// not for forms that can raise an overflow, or loads: a load to register 0 still touches the address
```

## pcsx2-248 — Forward a value straight into its consumer's register

### Generic form
Before:
```text
function emit_send(e, cache, slot, reg): // a value for the vector unit, which reads all lanes of it
    e.store(slot, reg)
    cache.vector[slot] = none
function emit_use(e, cache, slot, v):
    if cache.vector[slot] == none:
        e.load_all_lanes(v, slot)
        cache.vector[slot] = v
    return cache.vector[slot]
```
After:
```text
function emit_send(e, cache, slot, reg):
    v = cache.home[slot]                 // vector register kept for this slot
    e.move_to_vector(v, reg)
    cache.vector[slot] = v
    cache.stale[slot] = true             // memory is written when somebody else needs it
function emit_use(e, cache, slot, v):
    if cache.vector[slot] == none:
        e.load_all_lanes(v, slot)
        cache.vector[slot] = v
    return cache.vector[slot]
function flush(e, cache, slot):
    if cache.stale[slot]:
        e.store_lane(slot, cache.vector[slot])
        cache.stale[slot] = false
// timed: 1.3 to 1.5x faster when the next step waits for the value, 0.79 to 1.1x when it does not
```

## pcsx2-249 — Skip a mode-register reload when the mode is unchanged

### Generic form
Before:
```text
function emit_with_mode(c, mode, op):
    emit(c, "set mode", mode)            // tens of cycles
    emit(c, op)
    emit(c, "set mode", USUAL)
```
After:
```text
function emit_with_mode(c, mode, op):    // c.mode: the mode at this place in the code
    if c.mode != mode:
        emit(c, "set mode", mode)
        c.mode = mode
    emit(c, op)
function end_block(c):                   // also before calls and side exits
    if c.mode != USUAL:
        emit(c, "set mode", USUAL)
        c.mode = USUAL                   // the next block starts with it
// counted, 1 in 3 operations needs another mode, often several in a row: 3.1x fewer switches
```

## pcsx2-251 — Fast-forward idle countdown loops to the next event

### Generic form
Before:
```text
function run_countdown(m, until):        // the guest's loop: n = n - 1; jump back if n is not 0
    while m.time < until:
        m.n = (m.n - 1) & 0xffffffff
        m.time += LOOP_TIME
        if m.n == 0:
            m.pc += LOOP_SIZE
            return
```
After:
```text
function run_countdown(m, until):        // the loop has no other effect: checked when it is compiled
    if m.time >= until:
        return
    left = m.n
    if left == 0:
        left = 0x100000000               // 0 wraps round first
    k = min(left, ceil((until - m.time) / LOOP_TIME))
    m.n = (m.n - k) & 0xffffffff
    m.time += k * LOOP_TIME
    if k == left:
        m.pc += LOOP_SIZE
// counted: 1 step instead of up to 900 for each time slice, the same end state
```

## pcsx2-252 — Inline a rare-case check as a branchless compare

### Generic form
Before:
```text
if is_magic_pair(a, b): handle_magic()    // a call each time, to compare two constants
```
After:
```text
if ((a ^ K1) | (b ^ K2)) == 0:            // unsigned words; two XOR, one OR, one branch
    handle_magic()
// 47-81x over the call; 2.2-7.8x over two compares with their own branches
// the same test takes any number of words: OR all the differences together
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

## pcsx2-255 — Let the hardware's saturation value handle half the edge cases

### Generic form
Before:
```text
function to_int32(x):                        // x is not NaN
    if x >= 2147483648.0: return MAX_INT32
    if x < -2147483648.0: return MIN_INT32
    return convert(x)
```
After:
```text
// this processor's convert() returns MIN_INT32 for everything out of range: right for the low side
function to_int32(x):                        // x is not NaN
    too_big = as_integer(x >= 2147483648.0)  // 0 or 1
    return convert(x) xor (0 - too_big)      // flips all bits of MIN_INT32: MAX_INT32
// 1.23-1.4x for values out of range half of the time
// true for x86; other processors clamp both sides already, and some languages leave the case undefined
```

## pcsx2-258 — Skip work at compile time when masks make it dead

### Generic form
Before:
```text
function emit_blend(dst, src, write, fill):              // one bit for each of 4 lanes
    emit("load", T0, src)
    emit("blend constant", T0, fill)
    emit("blend into", dst, T0, write)
```
After:
```text
function emit_blend(dst, src, write, fill):              // both masks are known here
    if write == 0:
        return                           // nothing is changed
    if (write & ~fill & 15) != 0:        // some lane that is written comes from src
        emit("load", T0, src)
    if (write & fill) != 0:
        emit("blend constant", T0, fill)
    if write == 15:
        emit("store", dst, T0)
    else:
        emit("blend into", dst, T0, write)
// counted, all pairs of masks: 1.3x fewer instructions; where src can fault the load must stay
```

## pcsx2-259 — Replace a memory mask constant with a register blend

### Generic form
Before:
```text
for i in 0..n:
    v = load(src, 4 * i, 4)
    store(dst, 4 * i, bit_and(v, volatile_load(KEEP_XYZ)))    // reads the mask from memory
```
After:
```text
zero = fill(4, 0)                            // made in a register, without a load
for i in 0..n:
    v = load(src, 4 * i, 4)
    store(dst, 4 * i, blend(v, zero, 8))     // bit 3 of the constant: take lane 3 from zero
// 2.1x for generated code that loads the mask each time
// a compiler hoists the mask into a register: then both forms cost one instruction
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

## pcsx2-263 — Make a thread return early from work it doesn't own

### Generic form
Before:
```text
for job in jobs:                             // every worker sees every job
    s = setup(job)
    for y in job.top .. job.bottom:
        if owner(y) == me: draw_row(s, y)
```
After:
```text
for job in jobs:
    first = job.top >> BAND_SHIFT            // owner(y) = (y >> BAND_SHIFT) mod T; skip empty jobs before
    last = (job.bottom - 1) >> BAND_SHIFT
    if last - first < T - 1 and no band b in first..=last has b mod T == me: continue
    s = setup(job)
    for y in job.top .. job.bottom:
        if owner(y) == me: draw_row(s, y)
// setup of 165 ns, jobs up to 40 rows, bands of 32: 2.2x on 4 workers, 5.4x on 12
// no gain when most jobs cover all workers
```

## pcsx2-264 — Do per-vertex coordinate math in vector lanes

### Generic form
Before:
```text
for p in points:                             // x and y: neighbouring 16-bit fields
    x = (p.x - offset_x) >> 4
    y = (p.y - offset_y) >> 4
    left = min(left, x); right = max(right, x)
    top = min(top, y); bottom = max(bottom, y)
```
After:
```text
// start: low = [left, top], high = [right, bottom], offset = [offset_x, offset_y]
for p in points:
    xy = shift_right(sub(widen(load_pair(p)), offset), 4)    // one load, both coordinates
    low = lane_min(low, xy)
    high = lane_max(high, xy)
// 2x for the 6 vertices of a primitive, 1.5x for 1,000 with 128-bit vectors
// 0.3x for 1,000 when the compiler vectorises the scalar loop across points with wide vectors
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

## pcsx2-267 — Memoize the result of a brute-force geometric search

### Generic form
Before:
```text
function find_offset(surface, target):       // where inside surface does target start?
    for y in 0..surface.h:
        for x in 0..surface.w:               // up to 286,720 address computations
            if address(surface, x, y) == target.base:
                return {x: x, y: y}
    return none
```
After:
```text
offsets = map()                              // cap its size, or clear it with the surfaces
function find_offset(surface, target):
    key = make_key(surface.base, surface.w, surface.h, surface.format, target.base)
    if has(offsets, key):
        return get(offsets, key)             // may be none: a failed search is worth keeping
    found = none
    y = 0
    while y < surface.h and found == none:
        x = 0
        while x < surface.w and found == none:
            if address(surface, x, y) == target.base:
                found = {x: x, y: y}
            x += 1
        y += 1
    put(offsets, key, found)
    return found
// 14 us -> 7 ns for a repeated pair on a grid of 640 x 448; a new pair costs the same as before
```

## pcsx2-268 — Carry a computed result over to the next loop iteration

### Generic form
Before:
```text
function parse(text):
    i = 0
    while i < len(text):
        here = longest_match(text, i)
        there = longest_match(text, i + 1)   // 0 at the end of the text
        if here >= 3 and here >= there:
            emit_match(i, here)
            i += here
        else:
            emit_literal(i)
            i += 1                           // and searches at i + 1 again
```
After:
```text
function parse(text):
    i = 0
    here = null
    while i < len(text):
        if here == null: here = longest_match(text, i)
        there = longest_match(text, i + 1)
        if here >= 3 and here >= there:
            emit_match(i, here)
            i += here
            here = null                      // the kept value belongs to another position
        else:
            emit_literal(i)
            i += 1
            here = there
// 1.35-1.4x with three letters at random; nearer to 2x the fewer matches are taken
// if longest_match also updates tables, a skipped call must still make that update
```

## pcsx2-269 — Keep several batches open and resume the one that matches

### Generic form
Before:
```text
function add_draw(q, d):                 // one open batch
    if q.key != d.key:
        flush(q)
        q.key = d.key
    extend(q.vertices, d.vertices)
```
After:
```text
function add_draw(q, d):                 // q.open: up to 4 batches {key, vertices, box}, oldest first
    hit = none
    for b in q.open:
        if b.key == d.key:
            hit = b
        else if hit != none and overlaps(b.box, d.box):
            hit = none                   // a later batch touches the same pixels: the order counts
    if hit == none:
        for b in q.open:
            if b.key == d.key:           // two with one key would be mixed up
                flush_all(q)
                break
        if len(q.open) == 4:
            flush_all(q)
        hit = {key: d.key, vertices: [], box: EMPTY_BOX}
        append(q.open, hit)
    extend(hit.vertices, d.vertices)
    hit.box = union(hit.box, d.box)
function flush_all(q):
    for b in q.open:
        set_state(b.key)
        draw(b.vertices)
    clear(q.open)
// counted, 1,000 small draws with 6 keys in random order: 560 batches instead of 839
// sorting everything (melonds-109) gives 6, but only where the order does not matter at all
```

## pcsx2-271 — Push descriptors inline instead of allocating sets per frame

### Generic form
Before:
```text
function draw_all(gpu, frame, items):    // frame.pool: reset when the GPU is done with that frame
    for it in items:
        set = gpu.allocate_set(frame.pool)       // fails when the pool is used up
        gpu.write_set(set, it.textures)
        gpu.bind_set(set)
        gpu.draw(it)
```
After:
```text
function draw_all(gpu, frame, items):
    bound = none                         // unknown at the start of a list of commands
    for it in items:
        if it.textures != bound:         // the same list object: nothing to change
            gpu.push_bindings(it.textures)       // written straight into the list of commands
            bound = it.textures
        gpu.draw(it)
// counted for 1,000 draws with 100 changes of textures: 1,100 instead of 4,000 calls, and no pools
// needs an extension of the API; keep the sets as the fallback
```

## pcsx2-272 — Pipeline GPU readback and encoding across frames and threads

### Generic form
Before:
```text
function capture(g, frame):
    start_copy(frame.image, g.staging)
    wait_for_gpu(g.staging)              // everything stops until the GPU has caught up
    encode(map_memory(g.staging), frame.id)
```
After:
```text
function capture(g, frame):              // g.ring: N entries {buffer, id: none}; g.at starts as 0
    e = g.ring[g.at % N]
    if e.id != none:                     // N frames old: done by now, so the wait is short
        wait_for_gpu(e.buffer)
        encode(map_memory(e.buffer), e.id)               // or copy it out for another thread
    start_copy(frame.image, e.buffer)
    e.id = frame.id
    g.at += 1
function finish(g):                      // the last N frames are still under way
    for k in 0..N:
        e = g.ring[(g.at + k) % N]       // oldest first
        if e.id != none:
            wait_for_gpu(e.buffer)
            encode(map_memory(e.buffer), e.id)
            e.id = none
// simulated, the GPU works one frame behind, N = 3: 2.0x more frames in the same time
// the picture comes N frames later: not for a value that is needed at once
```

## pcsx2-273 — Merge dirty rectangles into fewer uploads

### Generic form
Before:
```text
function upload_changes(t):              // t.dirty: rectangles in the order of the writes
    for r in t.dirty:
        copy_rect(t, r)                  // many calls, and pixels that several of them cover
    clear(t.dirty)
```
After:
```text
function upload_changes(t):
    out = []
    for r in t.dirty:
        n = r
        k = 0
        while k < len(out):
            u = union(n, out[k])
            if area(u) <= area(n) + area(out[k]) + CALL_COST:    // in pixels, e.g. 4,096
                n = u
                remove(out, out[k])
                k = 0                    // the larger one may now meet others
            else:
                k += 1
        append(out, n)
    for r in out:
        copy_rect(t, r)                  // reads the newest pixels, so the order does not matter
    clear(t.dirty)
// counted, 8 small changes, scattered / close together: 6.9 / 1.1 calls instead of 8,
// 1.6% / 2.3% of the pixels; one rectangle around all (duckstation-327): 1 call, 61% / 2.4%
```

## pcsx2-274 — Prove no overlap before paying for a hazard copy or barrier

### Generic form
Before:
```text
function draw_with_feedback(g, d):       // d reads from the image that it draws into
    copy_image(g.target, g.temp)
    d.source = g.temp
    submit_draw(d)
```
After:
```text
function draw_with_feedback(g, d):       // reads: every pixel that filtering can touch, so 1 more
    r = grow(d.read_box, 1)
    if overlaps(r, d.write_box):
        c = intersect(r, FULL)
        copy_rect(g.target, g.temp, c)   // only what is read
        d.source = g.temp
    submit_draw(d)                       // no overlap: nothing that it reads can change
// counted, random boxes, 18% of them overlap: 104x fewer pixels copied
// needs an interface that allows this when the areas do not meet; some always want a barrier
```

## pcsx2-276 — Stage constant data into device-local memory

### Generic form
Before:
```text
function draw_batch(gpu, draws):
    p = gpu.upload                       // memory of the processor that the GPU can read
    for d in draws:
        d.at = p.used
        p.memory[p.used..p.used + length(d.constants)] = d.constants
        p.used += length(d.constants)
        gpu.draw(d, p.memory, d.at)      // every read of a constant crosses the bus
```
After:
```text
function draw_batch(gpu, draws):         // gpu.local: memory of the GPU, as large as the upload memory
    p = gpu.upload
    from = p.used
    for d in draws:                      // write all constants first
        d.at = p.used
        p.memory[p.used..p.used + length(d.constants)] = d.constants
        p.used += length(d.constants)
    if p.used > from:
        gpu.copy(p.memory, from, gpu.local, from, p.used - from)         // one copy, then a barrier
    for d in draws:
        gpu.draw(d, gpu.local, d.at)
// computed for 200 draws whose 256 bytes are fetched 30 times each: 51 KB instead of 1.5 MB over the bus
// constants that are read once gain nothing
```

## pcsx2-277 — Build tables at compile time and size buffers statically

### Generic form
Before:
```text
TABLE = none
function crc(bytes):
    if TABLE == none:                    // a test, and an address that must be loaded
        TABLE = make_table()
    c = 0
    for x in bytes:
        c = TABLE[(c ^ x) & 255]
    return c
```
After:
```text
TABLE = make_table()                     // computed by the compiler, a part of the program file
function crc(bytes):
    c = 0
    for x in bytes:
        c = TABLE[(c ^ x) & 255]
    return c
// timed: 1.16 to 1.18x faster with 4 bytes, no difference from 64 bytes on; a test at each byte 0.82 to 1.0x
// saves the work at the start; a table of megabytes makes the file larger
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

## pcsx2-279 — Sync coprocessors at their next event, not on a fixed time slice

### Generic form
Before:
```text
function run(main, other, end):
    while main.time < end:
        main.run_until(min(main.time + 32, end))
        other.run_until(main.time)
```
After:
```text
function run(main, other, end):
    while main.time < end:
        stop = min(main.time + CAP, end)
        if other.next_event > main.time:
            stop = min(stop, other.next_event)   // nothing visible happens before it
        main.run_until(stop)
        other.run_until(main.time)
CAP = 384
// timed for switches at events only: 6.2 to 9.4x faster than at every tick; at most as many as with a slice of 64
// events that start in between must lower next_event
```

## pcsx2-281 — Re-check flush conditions only when an input actually changed

### Generic form
Before:
```text
function run(commands, s, out):
    for c in commands:
        if c.op == "state":
            s.mode = c.value
        else:
            if must_flush(s):                // compares pending work with the state, per vertex
                append(out, "flush")
            append(out, c.value)
```
After:
```text
function run(commands, s, out):
    changed = true                           // unknown at the start
    flush = false
    for c in commands:
        if c.op == "state":
            changed = changed or s.mode != c.value
            s.mode = c.value
        else:
            if changed:
                flush = must_flush(s)
                changed = false
            if flush:
                append(out, "flush")
            append(out, c.value)
// 2x with a 16-compare test and a state command every 50 vertices
// every input of must_flush has to set "changed", also the pending work if it grows
```

## pcsx2-282 — Bound content-addressed caches by entry count

### Generic form
Before:
```text
function on_frame(cache, now):
    for e in copy(cache.items):              // thousands of new entries within 300 frames
        if now - e.used > 300:
            drop(cache, e)
```
After:
```text
function on_frame(cache, now):
    for e in copy(cache.items):
        if now - e.used > 300:
            drop(cache, e)
    if len(cache.items) > MAX_ENTRIES:       // checked once per frame, not per insert
        order = sorted_by_used(cache.items)  // oldest first
        for i in 0..len(order) - KEEP:       // KEEP: 3/4 of MAX_ENTRIES, so it runs rarely
            drop(cache, order[i])
// simulated with bursts of new entries: at most 100 instead of 840
// too small a cap throws out entries that the next frame needs
```

## pcsx2-283 — Use the pointer's sign bit to mark entries that need a handler

### Generic form
Before:
```text
function read(table, a):                     // entry: {is_handler, value}
    e = table[a >> 12]
    if e.is_handler:
        return HANDLERS[e.value](a)
    return memory(e.value + a)               // value = host base - guest page base
```
After:
```text
function read(table, a):                     // entry: signed 64-bit word
    p = table[a >> 12] + a                   // handlers: top bit set, id in bits 32..40
    if p >= 0:                               // one addition gives the pointer and the test
        return memory(p)
    return HANDLERS[handler_id(p)](a)
// 1.1-1.3x and half the table size; host pointers must have the top bit clear, a has at most 32 bits
```

## pcsx2-288 — Look up compiled variants by a packed key, falling back to a move-to-front list

### Generic form
Before:
```text
function find(variants, s):
    for i in 0..len(variants):
        v = variants[i]
        if v.shader == s.shader and v.format == s.format and v.blend == s.blend: return i
    return -1
```
After:
```text
function find(keys, s):                      // keys: one word per variant, side by side
    k = (s.shader << 32) | (s.format << 16) | s.blend
    for i in 0..len(keys):
        if keys[i] == k: return i
    return -1
// 1.7-2.2x among 256 variants
// 0.9-1.16x among 8. The fields must fit the bits they are given
```

## pcsx2-289 — Store hash chains as contiguous arrays ended by a sentinel

### Generic form
Before:
```text
function find(heads, nodes, key):
    i = heads[key & (len(heads) - 1)]
    while i >= 0:                            // a jump through memory per step
        if nodes[i].key == key: return nodes[i].value
        i = nodes[i].next
    return -1
```
After:
```text
function find(buckets, key):                 // each bucket: entries side by side, then one with key 0
    b = buckets[key & (len(buckets) - 1)]
    i = 0
    while b[i].key != 0:
        if b[i].key == key: return b[i].value
        i += 1
    return -1
// 1.15-1.3x for 4,096 entries, 1.5-1.6x for 1,048,576, with 4 per bucket
// key 0 must be impossible; growing a bucket means moving it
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

## pcsx2-291 — Build a spin-then-sleep work semaphore on one atomic state word

### Generic form
Before:
```text
function notify(w):
    lock(w.mutex)
    w.work += 1
    signal(w.changed)
    unlock(w.mutex)
function wait_for_work(w):
    lock(w.mutex)
    while w.work == 0:
        wait(w.changed, w.mutex)
    w.work = 0                               // the worker then drains its queue
    unlock(w.mutex)
```
After:
```text
function notify(w):                          // after the item is in the queue
    if atomic_add(w.state, 1) < 0:           // state: ASLEEP (far below 0), else pending work
        sem_post(w.sem)                      // several posts are possible: harmless
function wait_for_work(w):
    for i in 0..SPINS:
        if load(w.state) > 0:
            store_ordered(w.state, 0)        // the worker drains its queue after this line
            return
        cpu_pause()
    if compare_exchange(w.state, 0, ASLEEP):             // fails if work came in
        sem_wait(w.sem)
    exchange(w.state, 0)
// 3.3-4.5x per notify in a steady stream (18-25 ns -> 6 ns)
// spinning needs a free core; with SPINS = 0 it still saves the lock
```

## pcsx2-293 — Split rasterization by interleaved scanline bands, fed from a ring-buffer heap

### Generic form
Before:
```text
function draw_band(tris, image, me, threads):
    first = floor(me * image.height / threads)
    last = floor((me + 1) * image.height / threads)
    for t in tris:                           // all the detail may be in one band
        for y in max(t.top, first)..min(t.bottom, last):
            fill_span(image, t, y)
```
After:
```text
function draw_bands(tris, image, me, threads):
    for t in tris:
        b = floor(t.top / BAND)              // BAND: 8 rows; band b belongs to b % threads
        b += (me + threads - (b % threads)) % threads
        while b * BAND < t.bottom:
            for y in max(t.top, b * BAND)..min(t.bottom, (b + 1) * BAND):
                fill_span(image, t, y)
            b += threads
// 4 threads: 1.7-2.5x over whole bands when 90% of the triangles lie in the top fifth
// 0.6x when they are spread evenly
```

## pcsx2-295 — Select vector operations from template-constant masks

### Generic form
Before:
```text
function write_pixels(d, s, mask):       // mask: the bits that may change
    for i in 0..length(d):
        d[i] = u32((s[i] & mask) | (d[i] & ~mask))    // reads d even if nothing of it stays
```
After:
```text
function write_pixels(d, s, mask):       // one compiled version for each kind of mask
    if u32(mask) == 0:
        return
    if u32(mask) == 0xffffffff:
        d[0..length(d)] = s[0..length(d)]
        return
    for i in 0..length(d):
        d[i] = u32((s[i] & mask) | (d[i] & ~mask))
// timed: nothing is left to do for an empty mask (2x faster for 16 pixels, all of it for more)
// full masks 0.8 to 1.2x and masks of whole bytes 0.8 to 1.15x: the plain blend costs hardly more
```

## pcsx2-296 — Index cached surfaces by memory page

### Generic form
Before:
```text
function touched(surfaces, at, size):        // which cached ranges does this write hit?
    out = []
    for i in 0..len(surfaces):
        s = surfaces[i]
        if s.at < at + size and at < s.at + s.size: out.append(i)
    return out
```
After:
```text
function touched(surfaces, by_page, at, size):        // by_page[p]: ranges that lie on page p
    out = []
    for p in (at >> 12)..=((at + size - 1) >> 12):
        for i in by_page[p]:
            s = surfaces[i]
            hit = s.at < at + size and at < s.at + s.size
            if hit and p == (max(at, s.at) >> 12): out.append(i)       // reported on one page only
    return out
// 23-76x for writes of 64 bytes among 2,000 ranges in 4 MB
// 0.03-0.09x for one write that covers everything
```

## pcsx2-298 — Cache pipeline objects under a packed state selector

### Generic form
Before:
```text
function get_pipeline(c, s):
    for p in c.list:
        if p.shader == s.shader and p.blend == s.blend and p.depth == s.depth and p.format == s.format:
            return p.object
    o = create_pipeline(s)
    append(c.list, {shader: s.shader, blend: s.blend, depth: s.depth, format: s.format, object: o})
    return o
```
After:
```text
function get_pipeline(c, s):             // c.last_key starts as none
    k = s.shader | (s.blend << 12) | (s.depth << 18) | (s.format << 22)          // each fits its field
    if k == c.last_key:
        return c.last
    o = c.map[k]
    if o == none:
        o = create_pipeline(s)           // with the cache on disk that the interface offers
        c.map[k] = o
    c.last_key = k
    c.last = o
    return o
// counted, 300 pipelines: 1 lookup instead of 149 comparisons of a whole state on average
```
