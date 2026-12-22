# Before/after examples for dolphin cards (203 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## dolphin-NNN /{p=1;print;next} /^## /{p=0} p' dolphin.md

## dolphin-002 — Store the cache index in the source slot itself

### Generic form
Before:
```text
function find(map, memory, address):
    i = map.get(address)                     // hash, probe, compare
    return if i == null then -1 else i
```
After:
```text
function find(memory, address):              // 32-bit words; the word at the address was replaced
    w = memory[address]
    return if (w & 0x80000000) != 0 then w & 0x7fffffff else -1
function register(memory, saved, address, i):
    saved[i] = memory[address]               // needed to put the original back
    memory[address] = 0x80000000 | i
// 10.6-10.9x against a hash map, for 20,000 entries spread over 4 MB
// real contents must never look like a tag, and other readers must see through it
```

## dolphin-005 — Fuse a compare with the branch that consumes it

### Generic form
Before:
```text
function translate(program):                 // {op, a, b, target}; "branch" uses the flag of "compare"
    out = []
    for x in program:
        append(out, x)                       // compare stores a flag, branch dispatches and loads it
    return out
```
After:
```text
function translate(program, is_target):      // is_target[i]: some jump leads to instruction i
    out = []
    place = array(len(program))              // old index -> new index, to patch the targets
    i = 0
    while i < len(program):
        x = program[i]
        place[i] = len(out)
        i += 1
        if x.op == "compare" and i < len(program) and program[i].op == "branch" and not is_target[i]:
            append(out, {op: "compare_branch", a: x.a, b: x.b, target: program[i].target})
            i += 1                           // still sets the flag if someone else reads it later
        else:
            append(out, x)
    for x in out:
        if x.target >= 0:                    // -1: not a jump
            x.target = place[x.target]
    return out
// 1.3x for a loop of 5 instructions in an interpreter
```

## dolphin-006 — Unpack bitfields into one byte per field

### Generic form
Before:
```text
function set_field(r, i, v):         // eight 4-bit fields in one 32-bit word
    s = 4 * i
    r.word = (r.word & ~(15 << s)) | (v << s)
function top_bit(r, i):
    return ((r.word >> (4 * i)) & 8) != 0
function whole(r): return r.word
```
After:
```text
function set_field(r, i, v):         // one byte per field
    r.f[i] = v
function top_bit(r, i):
    return (r.f[i] & 8) != 0
function whole(r):                   // only the rare whole-register access packs
    w = 0
    for i in 0..8: w = w | (r.f[i] << (4 * i))
    return w
// 1.3-1.7x for a field write followed by a test
// loses when the whole word is read after every write: 10-17x slower
```

## dolphin-007 — Lower to a compact IR, then drop dead values

### Generic form
Before:
```text
function translate(block):                   // {op, out, in1, in2}, straight line; -1 = no register
    code = []
    for x in block:
        append(code, x)
    return code
```
After:
```text
function translate(block):
    live = array(REGISTERS, true)            // everything may be read after the block
    keep = array(len(block), true)
    for i in reverse(0..len(block)):
        x = block[i]
        if x.out >= 0 and not live[x.out] and not has_side_effect(x):
            keep[i] = false                  // overwritten before anyone reads it
        else:
            if x.out >= 0:
                live[x.out] = false
            if x.in1 >= 0:
                live[x.in1] = true
            if x.in2 >= 0:
                live[x.in2] = true
    code = []
    for i in 0..len(block):
        if keep[i]:
            append(code, block[i])
    return code
// 3.7-3.9x where 8 of 11 instructions computed values that nobody read
// instructions that can fault count as side effects, or the state at the fault is wrong
```

## dolphin-008 — Instrument once, then recompile with what you observed

### Generic form
Before:
```text
function compile(b):
    for ins in b.code:
        if ins.is_access:
            emit_access_any(ins)         // tests which kind of memory it is, on every run
        else:
            emit_op(ins)
```
After:
```text
function compile(b):                     // b.seen: kinds of memory for each instruction, 0 at first
    for i in 0..len(b.code):
        ins = b.code[i]
        if not ins.is_access:
            emit_op(ins)
        else if b.runs < TRIAL:          // first version: also records what it meets
            emit_access_any_and_record(ins, i)
        else if b.seen[i] == RAM:
            emit_access_ram_or_fail(ins) // one compare in front; on failure: on_miss
        else:
            emit_access_any(ins)
function on_enter(b):                    // only the first version calls this
    b.runs += 1
    if b.runs == TRIAL:
        compile(b)
function on_miss(b, i, kind):
    b.seen[i] = b.seen[i] | kind         // not only RAM any more
    compile(b)
// simulated, 95% of the instructions only ever meet RAM, 10,000 runs of each block: 2.2x fewer steps
// code that runs a few times only pays for being compiled twice
```

## dolphin-011 — Peephole away moves and saves the code doesn't need

### Generic form
Before:
```text
function emit_op(out, op, d, a, b):      // two-operand processor: x = x op y, register 7 is free
    append(out, ["move", 7, a])
    append(out, [op, 7, b])
    append(out, ["move", d, 7])
```
After:
```text
function emit_op(out, op, d, a, b):      // op: add, xor or sub
    if d == a:
        append(out, [op, d, b])
    else if d == b and op != "sub":      // order does not matter
        append(out, [op, d, a])
    else if d == b:
        append(out, ["move", 7, a])
        append(out, [op, 7, b])
        append(out, ["move", d, 7])
    else:
        append(out, ["move", d, a])
        append(out, [op, d, b])
// timed: 1.3x faster in long blocks, 1.1 to 1.2x with 400 blocks, 1.2 to 1.3x in short ones
```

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

## dolphin-017 — Snapshot the data, then do slow I/O on a background thread

### Generic form
Before:
```text
function save_image(state, path):        // on the thread that draws 60 pictures per second
    write_file(path, compress(state.pixels))
```
After:
```text
function save_image(state, w, path):
    if len(w.jobs) >= 4:                 // the disk is behind: do not collect copies without end
        return false
    append(w.jobs, {path: path, data: copy(state.pixels)})  // the picture changes from now on
    signal(w.wake)
    return true
function worker(w):
    repeat:
        job = wait_for_job(w)            // none after the end, when the list is empty
        if job == none:
            return
        write_file(job.path, compress(job.data))
// timed, 1 MB: the drawing thread is held up for 0.12 instead of 2.4 ms, without the time for the
// disk
```

## dolphin-018 — Skip the flush when nothing changed

### Generic form
Before:
```text
function set(r, i, v): r.values[i] = v
function flush(r, file):                     // called on a timer and at shutdown
    file.write(serialize(r.values))
```
After:
```text
function set(r, i, v):
    r.values[i] = v
    r.dirty = true
function flush(r, file):
    if not r.dirty: return
    file.write(serialize(r.values))
    r.dirty = false                          // clear only after the write succeeded
// 5-11x when 10% of the flushes follow a change, 11-180x when none does (serialising to memory; a disk adds more)
// a tie when every flush follows a change
```

## dolphin-022 — Reuse resources instead of destroying and recreating them

### Generic form
Before:
```text
function set_image(gpu, slot, image):
    if slot.texture != none:
        gpu.destroy(slot.texture)
    slot.texture = gpu.create(image.width, image.height, image.format)
    gpu.write(slot.texture, image.pixels)
```
After:
```text
function set_image(gpu, slot, image):    // slot.texture: none at the start
    t = slot.texture
    if t == none or t.width != image.width or t.height != image.height or t.format != image.format:
        if t != none:
            gpu.destroy(t)
        t = gpu.create(image.width, image.height, image.format)
        slot.texture = t
    gpu.write(t, image.pixels)           // same shape: only the contents change
// counted for 600 pictures with one change of size: 2 instead of 600 creations
// a write may wait for the GPU if it still reads the old contents: then take turns between a few textures
```

## dolphin-023 — Cache failures too

### Generic form
Before:
```text
function get(cache, key):
    v = cache.get(key)
    if v is present: return v
    v = build(key)                           // nothing when the key cannot be built
    if v is not nothing: cache.put(key, v)
    return v
```
After:
```text
function get(cache, key):
    e = cache.get(key)
    if e is present: return e.value          // value may be "nothing"
    v = build(key)
    cache.put(key, {value: v})
    return v
// 2.6x when 10% of the requests are for failing keys that repeat, 26x when all are
// loses (0.88x, and memory grows) when failing keys never repeat; expire failures that can heal
```

### curl df2b4ccc22 2025-08-04 · `lib/hostip.c` · `Curl_resolv`
Signal: a lookup cache stores only successful results, so repeated requests for a key that fails to resolve each repeat the full slow lookup.
Source: https://github.com/curl/curl/commit/df2b4ccc22 (curl)
Before:
```c
/* staleness check */
timediff_t age = curlx_timediff(prune->now, dns->timestamp);
if(age >= prune->max_age_ms)
  return TRUE;

/* Curl_resolv() */
out:
  if(dns) {
    *entry = dns;
    return CURLE_OK;
  }
  /* ... */
error:
  *entry = NULL;
  Curl_async_shutdown(data);
  return CURLE_COULDNT_RESOLVE_HOST;
```
After:
```c
/* staleness check */
timediff_t age = curlx_timediff(prune->now, dns->timestamp);
if(!dns->addr)
  age *= 2; /* negative entries age twice as fast */
if(age >= prune->max_age_ms)
  return TRUE;

static CURLcode store_negative_resolve(struct Curl_easy *data,
                                       const char *host, int port)
{
  dns = dnscache_add_addr(data, dnscache, NULL /* no addr */, host, 0,
                          port, FALSE);
  if(dns)
    dns->refcount--;
}

/* Curl_resolv() */
out:
  if(dns) {
    if(!dns->addr) {
      dns->refcount--;
      return CURLE_COULDNT_RESOLVE_HOST;   /* cached failure */
    }
    *entry = dns;
    return CURLE_OK;
  }
  /* ... */
error:
  *entry = NULL;
  Curl_async_shutdown(data);
  store_negative_resolve(data, hostname, port);
  return CURLE_COULDNT_RESOLVE_HOST;
```

## dolphin-024 — Specialize generated code and leave out identity operations

### Generic form
Before:
```text
function emit_stage(s):                  // colours a and b mixed by c, plus d; all are names or numbers in a text
    x = "mix(" + s.a + ", " + s.b + ", " + s.c + ")"
    x = "((" + x + " + " + s.d + ") * " + s.scale + ")"
    return "clamp(" + x + ")"            // to 0..1
```
After:
```text
function emit_stage(s):                  // inputs lie between 0 and 1
    sum = false
    if s.c == "0.0" or s.a == s.b:
        x = s.a
    else if s.c == "1.0":
        x = s.b
    else if s.a == "0.0":
        x = "(" + s.b + " * " + s.c + ")"
    else:
        x = "mix(" + s.a + ", " + s.b + ", " + s.c + ")"
    if x == "0.0":
        x = s.d
    else if s.d != "0.0":
        x = "(" + x + " + " + s.d + ")"
        sum = true
    if s.scale != "1.0":
        x = "(" + x + " * " + s.scale + ")"
    if sum or s.scale != "1.0":          // only these can leave the range
        x = "clamp(" + x + ")"
    return x
// counted over all stages with 0, 1 or a variable in each place and scale 1 or 2: 2 instead of 4 operations
```

## dolphin-025 — Upload in the narrowest format and let the GPU build mipmaps

### Generic form
Before:
```text
function load_grey(gpu, grey, w, h):     // one byte per pixel
    size = max(w, h)
    pixels = zeros(w * h * 4)
    for i in 0..w * h:
        pixels[i * 4..i * 4 + 4] = [grey[i], grey[i], grey[i], 255]
    t = gpu.create(w, h, "four channels")
    level = 0
    repeat:
        gpu.write_level(t, level, pixels)
        if size == 1:
            return t
        pixels = halve(pixels)           // on the processor
        size = floor(size / 2)
        level += 1
```
After:
```text
function load_grey(gpu, grey, w, h):
    t = gpu.create(w, h, "one channel")
    t.read_as = ["first", "first", "first", "one"]     // what the shader sees in its four channels
    gpu.write_level(t, 0, grey)
    gpu.make_levels(t)                   // the GPU computes the smaller ones
    return t
// computed for 1024 x 1024: 1.0 instead of 5.6 MB over the bus
// build the levels yourself if they need a better filter than the average of four pixels
```

## dolphin-027 — Decode pixels 16 bytes at a time, with runtime CPU dispatch

### Generic form
Before:
```text
function expand(src, dst):                   // two 4-bit values per byte -> two bytes
    for i in 0..len(src):
        hi = src[i] >> 4
        lo = src[i] & 15
        dst[2 * i] = (hi << 4) | hi
        dst[2 * i + 1] = (lo << 4) | lo
```
After:
```text
function expand(src, dst):
    i = 0
    while i + 16 <= len(src):
        v = load16(src, i)                   // 16 lanes of one byte
        hi = lanes(v, "x >> 4")              // shift, then mask: there is no shift per byte
        lo = lanes(v, "x & 15")
        hi = lanes(hi, "(x << 4) | x")
        lo = lanes(lo, "(x << 4) | x")
        store32(dst, 2 * i, interleave(hi, lo))
        i += 16
    while i < len(src):                      // the last 0 to 15 bytes
        dst[2 * i] = (src[i] >> 4) * 17
        dst[2 * i + 1] = (src[i] & 15) * 17
        i += 1
// 21-31x for 64 KB (1 ns -> 0.04 ns per byte); the compiler did not vectorise the simple loop
// two instructions of the baseline set are enough here: no detection needed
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

## dolphin-029 — Fold constant offsets into the lookup table

### Generic form
Before:
```text
function luma(pixels, table):
    out = []
    for p in pixels:
        out.append(table[p] - 16 * 1192 + 512)        // the same two constants every time
    return out
```
After:
```text
function make_table(table):                  // once
    return [v - 16 * 1192 + 512 for v in table]
function luma(pixels, folded):
    out = []
    for p in pixels: out.append(folded[p])
    return out
// 1.23-1.39x for one lookup per output
// 1.0-1.05x where three lookups are added up per output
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

## dolphin-034 — Move per-item branches to setup time

### Generic form
Before:
```text
for i in 0..n:
    switch format:                     # same answer every time
        case INT16: out[i] = read_i16(in, i) / 32767
        case FLOAT: out[i] = read_f32(in, i)
        ...
```
After:
```text
function convert<T>(out, in, n):
    scale = is_integer(T) ? 1 / max_value(T) : 1
    for i in 0..n: out[i] = read<T>(in, i) * scale

switch format:
    case INT16: convert<int16>(out, in, n)
    case FLOAT: convert<float>(out, in, n)
    ...
```

## dolphin-035 — Memoize expensive objects by a key of their inputs

### Generic form
Before:
```text
function convolve(a, b):
    plan = build_plan(size)          # tables every call
    return run(plan, a, b)
```
After:
```text
function get_plan(size):
    with lock:
        for p in plans:
            if p.size == size: return shared(p)
        p = build_plan(size)
        append(plans, p)
        return shared(p)
function convolve(a, b):
    return run(get_plan(size), a, b)
```

## dolphin-036 — Translate an address once, then walk a raw pointer

### Generic form
Before:
```text
function sum_record(bus, a):         // 12 bytes; read_byte decodes the whole address every time
    s = 0
    for k in 0..12: s += read_byte(bus, a + k)
    return s
```
After:
```text
function sum_record(bus, a):
    region = find_region(bus, a)     // decode once; none for device registers
    if region != none:
        at = a - region.start
        if at + 12 <= len(region.bytes):       // the record must not leave the region
            s = 0
            for k in 0..12: s += region.bytes[at + k]
            return s
    s = 0
    for k in 0..12: s += read_byte(bus, a + k)
    return s
// 5-5.6x with four regions
// only valid while the mapping cannot change during the walk
```

## dolphin-037 — Hoist expensive lookups out of hot paths

### Generic form
Before:
```text
fn write_time(out, time, locale):
    if locale != platform_neutral_locale():     // library call each time
        convert_encoding(...)
```
After:
```text
fn neutral_locale():
    static handle = platform_neutral_locale()   // first call only
    return handle
fn write_time(out, time, locale):
    if locale != neutral_locale():
        convert_encoding(...)
```

## dolphin-038 — Replace a virtual stream reader with an inline pointer bump

### Generic form
Before:
```text
function run(reader, handler):           // reader: any class with these functions
    while reader.left() > 0:
        op = reader.u8()                 // a call through a table for each field
        if op == 1:
            r = reader.u8()
            handler.set_reg(r, reader.u32())
        else:
            handler.other(op)
```
After:
```text
function u32_at(b, p):
    return u32((b[p] << 24) | (b[p + 1] << 16) | (b[p + 2] << 8) | b[p + 3])
function run(b, handler):                // the only kind in use: bytes in memory
    p, end = 0, length(b)
    while p < end:
        op = b[p]
        if op == 1:
            if end - p < 6:              // one test for the whole command
                fail("command is cut off")
            handler.set_reg(b[p + 1], u32_at(b, p + 2))
            p += 6
        else:
            handler.other(op)
            p += 1
// timed: 3.0 to 4.1x faster, with a known handler as well 5.7 to 9.1x
```

## dolphin-040 — Store values contiguously and skip temporary strings

### Generic form
Before:
```text
points = []
for i in 0..n: points.append(new Point(i))   // one heap block per element
s = 0
for p in points: s += p.z                    // follow a pointer each time
```
After:
```text
points = []
for i in 0..n: points.append(Point(i))       // stored by value, side by side
s = 0
for i in 0..n: s += points[i].z
// building: 7.6-15x; scanning 1,000,000 of 16 bytes: 3.9x, 15x with wide vectors
// scanning up to 10,000 in cache: 1.0x in a baseline build. Growth moves the elements, so keep indices, not pointers
```

## dolphin-041 — Use a fixed-capacity ring buffer for streaming queues

### Generic form
Before:
```text
function push(q, x):                 // one allocated node per item
    node = {value: x, next: none}
    if q.last == none: q.first = node
    else: q.last.next = node
    q.last = node
function pop(q):                     // the queue is not empty
    x = q.first.value
    q.first = q.first.next
    if q.first == none: q.last = none
    return x
```
After:
```text
SIZE = 8                             // a power of two, at least the largest depth
function push(q, x):                 // q starts as {slot: array(SIZE, 0), head: 0, tail: 0}
    assert(q.tail - q.head < SIZE)
    q.slot[q.tail & (SIZE - 1)] = x
    q.tail += 1
function pop(q):                     // not empty: head != tail
    x = q.slot[q.head & (SIZE - 1)]
    q.head += 1
    return x
// 34-39x against linked nodes, 2.2-3x against a growable double-ended queue
// needs a known maximum depth; decide what a full ring does: refuse, wait or overwrite
```

## dolphin-043 — Check rare conditions once per slice, not every step

### Generic form
Before:
```text
function run(m, steps):
    for i in 0..steps:
        if m.stop_requested: return i        // read again for every step
        step(m)
    return steps
```
After:
```text
function run(m, steps):
    done = 0
    while done < steps:
        if m.stop_requested: return done     // up to 255 steps late
        n = min(256, steps - done)
        for i in 0..n: step(m)
        done += n
    return done
// 2.0-6.6x for a step of one operation; the dearer the step, the smaller the gain
```

## dolphin-044 — Compile out debug checks in release builds

### Generic form
Before:
```text
function finish_picture(pic):
    verify_checksum(pic)                 # always
function read_symbol():
    assert(state_is_consistent())        # in every call
```
After:
```text
function finish_picture(pic):
    if options.verify_checksums: verify_checksum(pic)
function read_symbol():
    debug_assert(state_is_consistent())  # compiled out at default level
```

## dolphin-045 — Stop a scan at a sentinel instead of checking every slot

### Generic form
Before:
```text
function total(slots, key):                  // 64 slots, few in use
    s = 0
    for i in 0..64:
        if slots[i].used: s += slots[i].value ^ key
    return s
```
After:
```text
function total(slots, key):                  // used slots first, then one unused; 65 slots
    s = 0
    i = 0
    while slots[i].used:
        s += slots[i].value ^ key
        i += 1
    return s
function remove(slots, i, count):            // move the last one into the gap
    slots[i] = slots[count - 1]
    slots[count - 1] = {used: false, value: 0}
// 6.2-16.6x with 2 of 64 slots used
// 0.22-0.94x with all used: a loop of known length vectorises, this one does not
```

## dolphin-046 — Skip output you won't show, but still parse the stream

### Generic form
Before:
```text
function run(stream, regs, show):
    i = 0
    while i < len(stream):
        c = stream[i]                        // {op, reg, value} or {op, payload}
        if c.op == "set":
            regs[c.reg] = c.value
        else:
            pixels = draw(decode(c.payload), regs)
            if show:
                present(pixels)
        i += 1
```
After:
```text
function run(stream, regs, show):
    i = 0
    while i < len(stream):
        c = stream[i]
        if c.op == "set":
            regs[c.reg] = c.value            // state must stay correct for the next shown frame
        else if show:
            present(draw(decode(c.payload), regs))
        i += 1                               // hidden frame: step over the payload by its length
// 8x (16-byte payloads) to 21x (256 bytes) for a hidden frame; shown frames cost the same
// commands whose results the program can read back must still run
```

## dolphin-047 — Test the common case first and let rare cases fall through

### Generic form
Before:
```text
function compare(a, b):
    if a != a or b != b: return 1            // not a number: tested first, almost never true
    if a < b: return 8
    if a > b: return 4
    return 2
```
After:
```text
function compare(a, b):
    if a < b: return 8                       // each of these is false when a value is not a number
    if a > b: return 4
    if a == b: return 2
    return 1
// 1.0-1.33x when one outcome dominates, 0.94-1.2x for random values
// no loss for input that is always not-a-number (1.0-1.2x)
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

## dolphin-053 — Parse a container's index only when someone asks for a file

### Generic form
Before:
```text
function open_archive(data):
    return {header: parse_header(data), files: parse_index(data)}
function find_file(ar, name):
    return get(ar.files, name)
```
After:
```text
function open_archive(data):
    return {header: parse_header(data), data: data, files: none}
function find_file(ar, name):
    if ar.files == none:                     // every function that needs the index does this
        ar.files = parse_index(ar.data)
    return get(ar.files, name)
// listing an archive with 500 files inside: 5 us -> 1 ns, plus the reads saved on disk
// a damaged index is found later: report the error from find_file
// with several threads, guard the first parse
```

## dolphin-055 — Hash the key once and switch the ordered map to a hash map

### Generic form
Before:
```text
function find(tree, key):            // ordered map: a multi-word compare at every level
    n = tree.root
    while n != none:
        c = compare(key, n.key)
        if c == 0: return n.value
        if c < 0: n = n.left
        else: n = n.right
    return none
```
After:
```text
function make_key(fields): return {fields: fields, hash: hash(fields)}       // hashed once
function find(t, key):               // open addressing, at least one slot empty
    i = key.hash & t.mask
    while t.slot[i] != none:
        if t.slot[i].hash == key.hash and same(t.slot[i].fields, key.fields): return t.slot[i].value
        i = (i + 1) & t.mask
    return none
// 20-byte keys: 1.3-1.4x with 8 entries, 2.3-2.5x with 64, 4.5-5x with 2,000, 13x with 200,000
// iteration is no longer in key order
```

## dolphin-058 — Filter redundant state uploads with a shadow copy and one memcmp

### Generic form
Before:
```text
on sync():
    transfer(src[0..n])
```
After:
```text
on sync():
    for each block b:
        if src[b] != shadow[b]:    // wide compare
            shadow[b] = src[b]
            transfer(src[b])
// for cheap in-memory copies the compare costs as much as the copy;
// use it when the transfer is expensive or writes cannot be intercepted
```

## dolphin-060 — Trigger a transfer once, when its final parameter is written

### Generic form
Before:
```text
function write_register(d, r, value):
    d.regs[r] = value
    d.written = d.written | (1 << r)
    if d.written == ALL:                 // asked after every write
        d.written = 0
        start_transfer(d)
```
After:
```text
function write_register(d, r, value):
    d.regs[r] = value
    if r == LAST:                        // the hardware rules say that this one comes last
        start_transfer(d)                // moves the whole block in one go
// one test of a constant instead of a flag per register
// wrong as soon as a program may write the registers in another order
```

## dolphin-064 — Shrink lock scope to the work that actually shares data

### Generic form
Before:
```text
function log_line(log, thread, item):
    lock(log.mutex)
    s = format_line(thread, item)            // private work inside the lock
    append(log.lines, s)
    unlock(log.mutex)
```
After:
```text
function log_line(log, thread, item):
    s = format_line(thread, item)            // into a buffer of this thread, used again each time
    lock(log.mutex)
    append(log.lines, s)
    unlock(log.mutex)
// 1.2-1.6x with 8 threads and with one, for lines that take 60 ns to format
// the threads still meet at the lock: collect several lines per thread to gain more
// time stamps taken outside the lock can end up slightly out of order
```

## dolphin-065 — Replace per-call reciprocal math with a constant table

### Generic form
Before:
```text
function f(xs, shifts):
    out = []
    for i in 0..length(xs):
        out.append(xs[i] * (1.0 / (1 << shifts[i])))           // convert and divide
    return out
```
After:
```text
SCALE = [1.0 / (1 << n) for n in 0..32]        // compile-time constants, 128 bytes
function f(xs, shifts):
    out = []
    for i in 0..length(xs):
        out.append(xs[i] * SCALE[shifts[i]])
    return out
// 1.3x in a baseline x86-64 build
// slower (0.2-0.25x) where AVX-512 vectorises the division and the table needs a gather
```

## dolphin-066 — Evict the register whose value is needed furthest in the future

### Generic form
Before:
```text
function choose_victim(registers, uses, now):
    turn = (turn + 1) % len(registers)       // may hold the value needed next
    return turn
```
After:
```text
// uses[v]: the positions in this block where v is read, ascending
function choose_victim(registers, uses, now):
    best = 0
    far = -1
    for r in 0..len(registers):
        next = first_after(uses[registers[r]], now)      // infinity when it is not used again
        if next > far:
            far = next
            best = r
    return best
// 610 loads instead of 1,137 for 2,000 uses of 24 values in 8 registers
// choosing takes 3-3.5x longer with a plain search: for code that runs often enough to repay it
// exact for straight-line code only; values still needed after the block count as used at its end
```

## dolphin-069 — Inline short shared helpers into generated code

### Generic form
Before:
```text
function make_helper():                  // clamps the value in register 0 to 0..=255
    return [["min_const", 0, 255], ["max_const", 0, 0]]
function emit_clamp(out, r):
    append(out, ["move", 0, r])
    append(out, ["call_code", "clamp"])
    append(out, ["move", r, 0])
```
After:
```text
function emit_clamp(out, r):             // short enough to repeat: works on any register
    append(out, ["min_const", r, 255])
    append(out, ["max_const", r, 0])
// timed for a helper used by 1 in 12 instructions: 1.2x faster than a call that spares all other
// registers, 3.5 to 4x faster than an ordinary call; long helpers should stay calls
```

## dolphin-070 — Write back only dirty cached values

### Generic form
Before:
```text
function evict(line):
    store(line.address, line.data)           // also when nothing was changed
    line.valid = false
```
After:
```text
function write(line, i, value):
    line.data[i] = value
    line.dirty = true
function evict(line):
    if line.dirty: store(line.address, line.data)
    line.valid = false
    line.dirty = false
// 1.4x for lines of 64 bytes, 10% of them written, 1.0x when all are written; more when a store is slow
// every way to change the data must set dirty, or the change is lost
```

## dolphin-071 — Snapshot and restore cached state around a side exit

### Generic form
Before:
```text
function emit_side_exit(c, cond):        // c.slots: which guest register each machine register holds
    flush_all(c)                         // stores the dirty ones, forgets all of them
    emit_jump_if(cond, EXIT)
```
After:
```text
function emit_side_exit(c, cond):
    skip = emit_jump_if_not(cond)
    saved = copy_state(c.slots)          // a copy of each entry, not of the references
    flush_all(c)                         // only on the way out
    emit_jump(EXIT)
    c.slots = saved                      // the main path still has everything in registers
    patch_target(skip)
// counted, a block with 4 side exits, none taken: 11.1 instead of 27.5 loads and stores
```

## dolphin-073 — Specialize generated code to the configuration at generation time

### Generic form
Before:
```text
function translate(block, options):
    out = []
    append(out, ["if_flag_call", "trace"])    // tested at every execution
    for i in block:
        append(out, ["op", i])
    return out
function set_trace(cache, options, on):
    options.trace = on
```
After:
```text
function translate(block, options):
    out = []
    if options.trace:                    // tested once, while the code is made
        append(out, ["call", "trace"])
    for i in block:
        append(out, ["op", i])
    return out
function set_trace(cache, options, on):
    if options.trace != on:
        options.trace = on
        clear_all(cache)                 // all code is made again when it is needed
// timed in blocks of 4 instructions: 1.2x faster while tracing is off
```

## dolphin-075 — Move per-execution decisions from the dispatcher to compile time

### Generic form
Before:
```text
function run(cpu, blocks, flags):
    while cpu.cycles > 0:
        b = blocks[cpu.pc]
        cost = b.cost
        if (flags[cpu.pc] & IDLE) != 0:      // looked up at each dispatch, though it never changes
            cost = IDLE_COST
        execute(cpu, b)
        cpu.cycles -= cost
```
After:
```text
function compile(b, flags, pc):              // once per block; again if its flags change
    if (flags[pc] & IDLE) != 0:
        b.cost = IDLE_COST
    return b
function run(cpu, blocks):
    while cpu.cycles > 0:
        b = blocks[cpu.pc]
        execute(cpu, b)
        cpu.cycles -= b.cost
// 1.03-1.04x with blocks of 3 instructions: one predictable load and branch less
```

## dolphin-077 — Materialize derived state only for consumers that read it

### Generic form
Before:
```text
for op in block:
    cpu.pc += 4                              // stored in every step, read by few
    execute(op)
```
After:
```text
for i in 0..len(block):
    if needs_pc(block[i]): cpu.pc = block.start + 4 * i      // materialise it for this one
    execute(block[i])
cpu.pc = block.start + 4 * len(block)
// 1.3-1.45x for 1,000 cheap operations of which none read it
// the needs_pc() test belongs to translation time; every way to leave the block early must set pc too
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

## dolphin-079 — Make sure one-time initialization really runs only once

### Generic form
Before:
```text
function checksum(t, data):
    if t.entries[0] == 0:                // but entry 0 of this table is 0 when it is ready, too
        fill(t.entries)
    return compute(t.entries, data)
```
After:
```text
function checksum(t, data):
    if not t.ready:                      // several threads: fill it before they start
        fill(t.entries)
        t.ready = true
    return compute(t.entries, data)
// counted, 100 calls: the table is filled once instead of 100 times; timed with a filling that
// costs 20-40 ns: 1.6-1.9x for 16 bytes, nothing at 4 KB
// a table that the compiler fills needs no test at all
```

## dolphin-080 — Precompute per-address analysis flags and test them in the hot loop

### Generic form
Before:
```text
for i in 0..n:
    if breakpoints.has(i): stop(i)        // a hash lookup for each step
    if is_idle_loop(code[i]): skip(i)
    execute(code[i])
```
After:
```text
function analyse(code, breakpoints):      // once per piece of code, again when either changes
    for i in 0..len(code):
        flags[i] = 0
        if breakpoints.has(i): flags[i] = flags[i] | 1
        if is_idle_loop(code[i]): flags[i] = flags[i] | 2
function run(code):
    for i in 0..len(code):
        if flags[i] != 0:                 // one byte and one branch for all questions
            if flags[i] & 1: stop(i)
            if flags[i] & 2: skip(i)
        execute(code[i])
// 39x, 153x in a native build, against a hash lookup and a decode per step
// stale flags are wrong answers: every write to the code has to clear them
```

## dolphin-081 — Detect changes with a sampled, cheap hash

### Generic form
Before:
```text
function f(words):                   // has the buffer changed? compare hashes
    h = length(words)
    for w in words: h = mix(h xor w)       // reads all of it
    return h
```
After:
```text
function f(words, SAMPLES):
    step = max(1, length(words) div SAMPLES)
    h = length(words)
    for i in range(0, length(words), step): h = mix(h xor words[i])
    return h
// reads SAMPLES to 2 * SAMPLES words, whatever the size: 70x at 64 KB, no gain at 512 bytes
// misses any change that falls between the samples: hash small, critical data in full
```

## dolphin-083 — Record a command stream once, replay the compiled result

### Generic form
Before:
```text
function call_list(addr, size):
    for c in decode(memory[addr..addr + size]):      // the same list, frame after frame
        emit(c)
```
After:
```text
recorded = map()                             // needs a size limit
function call_list(addr, size):
    data = memory[addr..addr + size]
    h = hash(data)
    key = make_key(addr, size)
    r = get(recorded, key)
    if r == none or r.hash != h:             // new, or the program changed the list
        r = {hash: h, output: decode(data)}
        put(recorded, key, r)
    emit_all(r.output)                       // one bulk copy, nothing is parsed
// 1.8-1.9x for 300 small vertices, hashing included; more when decoding costs more than hashing
// lists that depend on registers set outside must include those registers in the key
```

## dolphin-084 — Match the upload mechanism to how often data is reused

### Generic form
Before:
```text
function draw(gpu, mesh):
    b = gpu.create_buffer(mesh.vertices)
    gpu.draw(b, 0, length(mesh.vertices))
    gpu.destroy(b)
```
After:
```text
function draw(gpu, ring, mesh):          // ring: one buffer, larger than every mesh; ring.used starts at 0
    n = length(mesh.vertices)
    if mesh.changes_rarely:
        if mesh.buffer == none:          // set to none again when the mesh changes
            mesh.buffer = gpu.create_buffer(mesh.vertices)
        gpu.draw(mesh.buffer, 0, n)
        return
    if ring.used + n > ring.size:
        gpu.discard(ring.buffer)         // new memory under the same name; the GPU keeps reading the old one
        ring.used = 0
    gpu.write_without_waiting(ring.buffer, ring.used, mesh.vertices)     // never over data still in use
    gpu.draw(ring.buffer, ring.used, n)
    ring.used += n
// counted, 100 frames of 20 fixed and 20 changing meshes: 20 buffers created and 7 discards instead of 4,000 buffers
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

## dolphin-091 — Decode directly into the format the consumer wants

### Generic form
Before:
```text
for p in src: tmp.append(to_rgba_bytes(p))   // 5-6-5 bits to four bytes
for i in 0..len(tmp): dst[i] = pack_bgra(tmp[i])     // and then to what the display wants
```
After:
```text
for i in 0..len(src):
    r = src[i] & 31; g = (src[i] >> 5) & 63; b = src[i] >> 11
    r = (r << 3) | (r >> 2); g = (g << 2) | (g >> 4); b = (b << 3) | (b >> 2)
    dst[i] = 0xFF000000 | (r << 16) | (g << 8) | b
// 5.7-5.8x, 11-13x with wide vectors, for 256 and for 1,000,000 pixels
// one decoder per output format: worth it for the one or two formats in real use
```

## dolphin-093 — Small set-associative cache in front of a slow translation

### Generic form
Before:
```text
function translate(page): return table.lookup(page)      // a hash table, on every access
```
After:
```text
// 64 sets of 2 entries; tag starts as NO_PAGE, a value that is never asked for
function translate(page):
    s = page & 63
    for w in 0..2:
        if tag[s][w] == page:
            oldest[s] = 1 - w
            return value[s][w]
    v = table.lookup(page)
    w = oldest[s]
    tag[s][w] = page; value[s][w] = v
    oldest[s] = 1 - w
    return v
// in front of a lookup of 8 ns: 6.5x for 40 live pages, 5x for 100, 1.2x for 400, 0.87x for 5,000
// clear all tags whenever the table changes
```

## dolphin-094 — Put costly accuracy behind per-workload switches

### Generic form
Before:
```text
items = gather_from_threads()     // order depends on timing
items.sort(by = stable_key)
process(items)
```
After:
```text
items = gather_from_threads()
if settings.deterministic:        // default: on
    items.sort(by = stable_key)
process(items)
// with the setting off, results may differ from run to run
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

## dolphin-099 — Dispatch on CPU features once, outside the loop

### Generic form
Before:
```text
function filter(block):
    if cpu_has(WIDE): return filter_wide(block)
    if cpu_has(NARROW): return filter_narrow(block)
    return filter_plain(block)
```
After:
```text
function make_filter():              # once per object
    if cpu_has(WIDE): return filter_wide
    if cpu_has(NARROW): return filter_narrow
    return filter_plain
filter = make_filter()               # then: filter(block)
```

## dolphin-101 — Revalidate a cache only after events that could change its source

### Generic form
Before:
```text
function converted(tex):
    h = hash(tex.source)                     // on every use
    if h != tex.hash:
        tex.result = convert(tex.source)
        tex.hash = h
    return tex.result
```
After:
```text
generation = 1                               // += 1 wherever the source memory can change
function converted(tex):
    if tex.seen != generation:
        h = hash(tex.source)
        if h != tex.hash:
            tex.result = convert(tex.source)
            tex.hash = h
        tex.seen = generation
    return tex.result
// an unchanged source costs one comparison instead of a hash: 0.3 us for 1 KB, 19 us for 64 KB
// a writer that forgets to raise the generation leaves a stale result: find all of them
```

## dolphin-102 — Block on an event instead of spinning, and choose yields by measurement

### Generic form
Before:
```text
function worker(w):
    while not load(w.stop):
        if swap(w.work, false):          // spins for hours, on a core that others need
            do_work(w)
```
After:
```text
function submit(w):
    store(w.work, true)
    lock(w.mutex)                        // so that the signal cannot fall between test and wait
    unlock(w.mutex)
    signal(w.wake)                       // stop: set w.stop, then the same three lines
function worker(w):
    repeat:
        for k in 0..SPINS:               // short: only for a wait that is nearly always tiny
            if load(w.work) or load(w.stop):
                break
            cpu_relax()
        lock(w.mutex)
        while not w.work and not w.stop:
            wait(w.wake, w.mutex)
        unlock(w.mutex)
        if load(w.stop):
            return
        store(w.work, false)             // before the work: a submit during it causes one more pass
        do_work(w)
// timed, the peer works for 50 us: waking up costs 10 to 15 us more than spinning, 0.5 us if the
// answer comes at once; the waiting core is free meanwhile. Sleeping for 1 ns in the loop took
// 0.7 ms
```

## dolphin-104 — Use the processor's native number type in hot shader math

### Generic form
Before:
```text
function index_of(t):                    // t: a colour channel from 0.0 to 1.0, as the texture unit returns it
    c = to_int(t * 255.0 + 0.5)
    return c >> 3                        // 0 to 31, then turned into a float again for the next read
```
After:
```text
function index_of(t):
    return floor(t * 31.875 + 0.03)      // 255 / 8; stays a float
// computed for all 256 values in 32-bit floats: the same index without two conversions
// for GPUs with few integer units; with 16-bit floats check all values again
```

## dolphin-105 — Let the consumer read straight into its own buffer

### Generic form
Before:
```text
function load_all(f, on_record):
    for r in read_index(f):
        tmp = read_file_at(f, r.at, r.size)
        on_record(r.key, tmp)            // which copies it to where it belongs
```
After:
```text
function load_all(f, on_record):
    for r in read_index(f):
        on_record(r.key, r.size, {f: f, at: r.at, size: r.size})
function get_data(src, dst):             // the consumer calls it with its own buffer
    read_file_into(src.f, src.at, dst, src.size)     // or never, if it does not want the record
// records of 64 KB: 8x; 1 MB: 2x; 1 KB: 1.1x
```

## dolphin-106 — Key a compile cache on exactly the inputs that change the output

### Generic form
Before:
```text
cache = {}
function get_program(state):
    k = make_key([state.stages, state.alpha_mode, state.fog_mode, state.scale])
    if not has(cache, k):
        cache[k] = compile(state)
    return cache[k]
```
After:
```text
cache = {}
function get_program(state):
    alpha = 0
    fog = 0
    if state.stages > 1:
        alpha = state.alpha_mode             // the compiler reads this field only here
    if state.stages > 2:
        fog = state.fog_mode
    k = make_key([state.stages, alpha, fog])         // scale is a run-time constant of the program
    if not has(cache, k):
        cache[k] = compile(state)
    return cache[k]
// 29-32x over 1,000 draws in which an unused field took 50 values, with a 0.8 us compile
// a field that compile reads but the key lacks gives wrong programs: derive both from one description
```

## dolphin-107 — Skip output-only work when a generator runs just to compute a key

### Generic form
Before:
```text
function find_program(cache, state):
    text = generate(state)               // formats the whole text, only to get its key
    key = hash(text)
    if cache[key] == none:
        cache[key] = compile(text)
    return cache[key]
```
After:
```text
function find_program(cache, state):
    key = generate(state, none)
    if cache[key] == none:
        out = []
        generate(state, out)
        cache[key] = compile(join(out))
    return cache[key]
function generate(state, out):           // one routine for both, so that they cannot differ
    key = 0
    for s in state.steps:
        key = mix(key, s)                // everything that changes the text must go in here
        if out != none:
            append(out, text_of(s))
    return key
// counted, 500 look-ups of 10 programs: 30 instead of 1500 pieces of text; timed, 32 steps: the key
// alone takes 18-27 ns, with the text 1,200-1,600
// use a key of 64 bits or more, or compare the states as well
```

## dolphin-109 — Turn many tiny readbacks into one block read plus a cache

### Generic form
Before:
```text
function peek(dev, x, y):
    return read_device(dev, x, y, 1, 1)[0]   // a full round trip for one pixel
```
After:
```text
function peek(dev, cache, x, y):             // cache.tiles: a map, cleared by every draw call
    tx = floor(x / 64)
    ty = floor(y / 64)
    t = get(cache.tiles, make_key(tx, ty))
    if t == none:
        t = read_device(dev, tx * 64, ty * 64, 64, 64)               // about the same time
        put(cache.tiles, make_key(tx, ty), t)
    return t[((y % 64) * 64) + (x % 64)]
// counted, 500 random reads in 130 x 130 pixels: 8 trips to the device instead of 500
// no gain for single reads far apart; a write or draw that does not clear the cache gives old data
```

## dolphin-110 — Pick the buffer-upload path per driver, and say what you will overwrite

### Generic form
Before:
```text
function upload(d, data):                // d.at: 0 at the start
    n = length(data)
    if d.at + n > d.size:
        d.at = 0
    p = d.map(d.at, n, [])               // the driver keeps the old bytes and waits while the GPU reads any of them
    p[0..n] = data
    d.unmap()
    at = d.at
    d.at += n
    return at
```
After:
```text
function reserve(d, n):                  // n is at most d.size
    if d.at + n > d.size:
        d.new_memory()                   // the GPU goes on reading the old one; the driver frees it later
        d.at = 0
    at = d.at
    d.at += n
    return at
function upload(d, data):                // d.way: chosen for each driver by a measurement
    n = length(data)
    at = reserve(d, n)
    if d.way == "map":
        p = d.map(at, n, ["old bytes not needed", "do not wait"])        // nobody reads this range any more
        p[0..n] = data
        d.unmap()
    else:
        d.copy_into(at, data)            // on some drivers only a copy into their own memory
    return at
// simulated for 1,000 uploads and a GPU that is always one behind: 0 instead of 999 waits
// "do not wait" is wrong for a range that the GPU may still read
```

## dolphin-113 — Strength-reduce arithmetic on known constants and use addressing modes

### Generic form
Before:
```text
function emit_mul(out, d, a, k):         // d = a * k, k known, 0 <= k < 2^31
    append(out, ["mul_const", d, a, k])
```
After:
```text
function emit_mul(out, d, a, k):
    if k == 0:
        append(out, ["set", d, 0])
    else if (k & (k - 1)) == 0:
        append(out, ["shift_left", d, a, trailing_zeros(k)])
    else if k == 3 or k == 5 or k == 9:  // address arithmetic: a + a * 2, 4 or 8
        append(out, ["scaled_add", d, a, a, k - 1])
    else:
        append(out, ["mul_const", d, a, k])
// timed: 1.03 to 1.13x faster in long blocks, 0.81 to 0.9x in blocks of 4, where a longer chain or
// other positions in the code cost more; one multiplication takes only 3 cycles
```

## dolphin-114 — Use wider operations: to absorb edge cases, and to merge narrow stores

### Generic form
Before:
```text
function emit_shift_right(e, d, s, count):    // the guest's count has 6 bits: 32 and more give 0
    done = e.new_label()
    zero = e.new_label()
    e.test(count, 32)
    e.jump_if_not_zero(zero)
    e.shift_right32(d, s, count)         // the host uses only the low 5 bits of the count
    e.jump(done)
    e.place(zero)
    e.set(d, 0)
    e.place(done)
```
After:
```text
function emit_shift_right(e, d, s, count):
    e.zero_extend(d, s)                  // upper half 0; d must not be the register of the count
    e.shift_right64(d, d, count)         // the host uses 6 bits here, so 32..63 give 0 by themselves
// timed: 1.1 to 1.9x faster with random counts 0..63, 0.92 to 1.1x when all are below 32
```

## dolphin-115 — Invalidate the smallest region, and only for writes that can matter

### Generic form
Before:
```text
function flush(m, from, to):             // the program says: this range changed
    from = from & ~31                    // whole lines of 32 bytes
    to = (to + 31) & ~31
    for b in copy_of(m.blocks):
        if b.from < to and b.to > from:
            remove_block(m, b)
```
After:
```text
function flush(m, from, to):
    if not differs(m.ram, m.seen, from, to):    // m.seen: the bytes from which code was made
        return
    for b in copy_of(m.blocks):
        if b.from < to and b.to > from and differs(m.ram, m.seen, max(from, b.from), min(to, b.to)):
            remove_block(m, b)           // only blocks that contain a changed byte
    put(m.seen, from, slice(m.ram, from, to))
// timed with a block run per 10 writes: 1.8 to 2.1x faster than dropping every block of the page;
// the comparison gives 1.3 to 1.7x of it where 9 of 10 writes change nothing. With a block run per 1,000
// writes the exact search costs more than it saves: 0.5 to 0.9x
```

## dolphin-116 — Put a bitset in front of an ordered-map range query

### Generic form
Before:
```text
function f(tree, s, e):              // any key in [s, e)?
    x = tree.first_at_least(s)             // O(log n) pointer chasing
    return x is not none and x < e
```
After:
```text
function build(tree):
    bits = array(DOMAIN div 4096 + 1)      // one bit per 64 key values
    for x in tree: bits[x >> 12] |= 1 << ((x >> 6) & 63)
    return bits
function f(bits, tree, s, e):          // s < e
    for c in (s >> 6)..((e - 1) >> 6) + 1:       // usually one chunk
        if (bits[c >> 6] >> (c & 63)) & 1:
            x = tree.first_at_least(s)     // something is near: ask the tree
            return x is not none and x < e
    return false
// set the bit on insert; clear it only when the last key of the chunk goes
// 14x (100 keys) to 60x (100k) when 1% of queries are near a key; no gain if all are
```

## dolphin-117 — Emit checks only where analysis shows they're needed

### Generic form
Before:
```text
function compile(block):
    for ins in block:
        emit_op(ins)
        emit_check()                     // load a flag, compare, jump: after every instruction
```
After:
```text
function compile(block):
    for ins in block:
        emit_op(ins)
        if ins.can_raise:                // set by a pass over the block before
            emit_check()
function raise_from_outside(m, flag):    // interrupts do not come from an instruction here
    m.pending = m.pending | flag
    m.budget = 0                         // the test at the end of the block now takes the slow way
// counted, 1 in 12 instructions can raise something: 11x fewer checks
// an interrupt is seen at the next end of a block, not at the next instruction
```

## dolphin-119 — Jump between generated blocks instead of calling them

### Generic form
Before:
```text
function run(cpu, blocks, budget):
    while cpu.used < budget:
        block = blocks[cpu.pc]
        save_registers(cpu)              // every block is a function with entry and exit code
        block(cpu)                       // sets cpu.pc and adds to cpu.used
        restore_registers(cpu)
```
After:
```text
function run(cpu, blocks, budget):       // generated as machine code too
    save_registers(cpu)                  // once for the whole run
    while cpu.used < budget:             // the end of each block jumps to this test
        blocks[cpu.pc](cpu)              // a jump: the block has no entry or exit code
    restore_registers(cpu)
// timed: 1.5x faster with 4 blocks, 1.8 to 2.3x with 400, 2.2 to 2.7x with blocks of 4 instructions
// blocks may use the saved registers freely, but must keep the stack as they found it
```

## dolphin-120 — Track what each unlinked jump waits for, and relink precisely

### Generic form
Before:
```text
function on_compiled(cache, b):          // exits to code that did not exist yet go to the dispatcher
    cache.blocks[b.start] = b
    cache.since += 1
    if cache.since == 10 and cache.unlinked > 0:
        discard_all(cache)               // so that new blocks can link: compiles everything again
        cache.since = 0
```
After:
```text
function on_compiled(cache, b):          // cache.waiting[a]: blocks that have an exit to address a
    cache.blocks[b.start] = b
    for a in b.exits:
        if cache.blocks[a] == none:      // the block itself is in there already
            if cache.waiting[a] == none:
                cache.waiting[a] = []
            append(cache.waiting[a], b.start)
    list = cache.waiting[b.start]
    remove(cache.waiting, b.start)       // first: compiling them may come back to here
    if list != none:
        for w in list:
            if cache.blocks[w] != none:  // it may have been discarded meanwhile
                recompile_with_links(cache, w)
// counted, a program of 200 blocks: 186 blocks compiled again instead of 1,530
// where a jump can be patched in place nothing needs to be compiled again (duckstation-336)
```

## dolphin-122 — Pay for debugging hooks only when they're used

### Generic form
Before:
```text
function translate(code, at, debug):
    limit = 100
    if debug.enabled:
        limit = 1                        // so that each address can stop: everything runs at a tenth of the speed
    return emit(code, at, limit, [])
```
After:
```text
function translate(code, at, debug):
    limit = 100
    if debug.stepping:
        limit = 1
    return emit(code, at, limit, debug.breakpoints)   // a test only in front of these addresses
function set_breakpoint(cache, debug, address):
    add(debug.breakpoints, address)
    cache.forget_blocks_with(address)    // the same when it is taken away
function emit(code, at, limit, stops):
    out = []
    for i in at..min(at + limit, length(code)):
        if has(stops, i):
            append(out, "stop if wanted")
        append(out, code[i])
    return out
// counted for 1,000 instructions with one breakpoint: 10 instead of 1,000 blocks, 1 test
```

## dolphin-123 — Shadow the state you set and drop no-op updates

### Generic form
Before:
```text
function draw_all(draws):
    for d in draws:
        set_pipeline(d.pipeline)
        set_texture(d.texture)
        draw(d.first, d.count)
```
After:
```text
function draw_all(s, draws):             // s.pipeline and s.texture start as none
    for d in draws:
        if s.pipeline != d.pipeline:
            set_pipeline(d.pipeline)
            s.pipeline = d.pipeline      // some interfaces drop the texture here: then s.texture = none
        if s.texture != d.texture:
            set_texture(d.texture)
            s.texture = d.texture
        draw(d.first, d.count)
// anything else that sets state behind its back must set s back to none
// counted, 1,000 draws, a key repeats 60% of the time: 1,491 calls instead of 3,000; also joining
// equal neighbours (ppsspp-003) 608; several open batches (pcsx2-269) 534; sorted (melonds-109) 12
```

## dolphin-124 — Cache small immutable GPU objects keyed by their parameters

### Generic form
Before:
```text
function bind_sampler(gpu, p):
    gpu.bind(gpu.make_sampler(p))        // a new object for each draw
```
After:
```text
function bind_sampler(gpu, cache, p):    // p: small numbers, packed into one key
    key = p.filter | (p.wrap_x << 2) | (p.wrap_y << 4) | (p.levels << 6)
    s = get(cache, key)
    if s == none:
        s = gpu.make_sampler(p)
        set(cache, key, s)
    gpu.bind(s)
// counted: at most as many objects as there are different settings, here 64 instead of 2,000
// the objects must never be changed after they were made
```

## dolphin-125 — Pack composite keys into one integer and use a hash map

### Generic form
Before:
```text
function f(entries, a, b):
    m = ordered_map()                      // tree, two-field comparisons
    for ((x, y), v) in entries: m[(x, y)] = v
    return m.get((a, b))
```
After:
```text
function f(entries, a, b):             // a, b: unsigned 32-bit
    m = hash_map()                         // with an inlined integer hash
    for ((x, y), v) in entries: m[x << 32 | y] = v
    return m.get(a << 32 | b)
// 2-3.7x at 16 entries, 13x at 1000, 20x+ at 1M
// gives up ordered iteration and range queries on the first field
```

## dolphin-126 — Diff settings and invalidate only what each change affects

### Generic form
Before:
```text
function on_settings_changed(app, wanted):
    app.settings = clone(wanted)
    app.textures = {}                        // everything is rebuilt, whatever the change was
    app.copies = {}
```
After:
```text
function on_settings_changed(app, wanted):
    old = app.settings
    if wanted.color_depth != old.color_depth or wanted.hi_res != old.hi_res:
        app.textures = {}
    if wanted.copy_scale != old.copy_scale:
        app.copies = {}
    app.settings = clone(wanted)
// saves the whole rebuild (8 us per 64 KB texture) when an unrelated setting changes
// each cache needs the full list of settings it depends on; a missing one leaves stale entries
```

## dolphin-127 — Reuse a cached resource that is a superset of the request

### Generic form
Before:
```text
function get(cache, key, levels):
    if has(cache, key):
        e = cache[key]
        if len(e.levels) == levels:
            return {entry: e, use: levels}
    cache[key] = build(key, levels)
    return {entry: cache[key], use: levels}
```
After:
```text
function get(cache, key, levels):
    if has(cache, key):
        e = cache[key]
        if len(e.levels) >= levels:          // a longer chain serves a shorter request
            return {entry: e, use: levels}   // the user clamps to the levels it asked for
    cache[key] = build(key, levels)
    return {entry: cache[key], use: levels}
// requests alternating between 3 and 5 levels: 16 us per pair before, 2 ns after
// only for attributes that can be restricted at use time
```

## dolphin-128 — Rotate through several streaming buffers to avoid CPU–GPU stalls

### Generic form
Before:
```text
function fill(g, data):
    wait_for_gpu(g.buffer)               // it still reads what the last frame wrote
    copy_into(g.buffer, 0, data)
    draw_from(g.buffer)
```
After:
```text
function fill(g, data):                  // g.buffers: 3 of them; g.next starts as 0
    b = g.buffers[g.next]
    g.next = (g.next + 1) % len(g.buffers)
    wait_for_gpu(b)                      // done long ago, as a rule
    copy_into(b, 0, data)
    draw_from(b)
// simulated, the GPU takes as long as the CPU for each frame: 2.0x more frames in the same time
// one frame more memory for each buffer; many small pieces: one ring (duckstation-007)
```

## dolphin-130 — Back shared memory mappings with a RAM filesystem

### Generic form
Before:
```text
function share_memory(system, size):     // for two processes, or two views in one
    file = system.create("/tmp/shared-memory")   // on a disk: the system writes changed pages back
    file.set_size(size)
    return system.map(file, size)
```
After:
```text
function share_memory(system, size):
    file = system.memory_file(size)      // has no name and never reaches a disk by itself
    if file == none:
        name = "/dev/shm/" + system.unique_name()
        file = system.create(name)       // a file system in memory
        file.set_size(size)
        system.unlink(name)              // disappears with the last process, also after a crash
    return system.map(file, size)
// counted: no page has a place on a disk to be written to, instead of all of them
// measured on Windows, no clear gain in time: 1.0 to 1.2x for 4 MB and 0.79 to 0.90x for 64 MB, against a file that is deleted before it is written back
```

## dolphin-132 — Keep JIT tables within reach of short addressing

### Generic form
Before:
```text
function make_tables(memory, code, size):
    return memory.allocate(size)         // anywhere: each use loads a 64-bit address first
function emit_load(e, d, table, index):
    e.set64(SCRATCH, table)
    e.load(d, SCRATCH, index, 0)
SCRATCH = 15
```
After:
```text
function make_tables(memory, code, size):
    return memory.allocate_near(code, size)      // or below 2 GB, or inside the code area
function emit_load(e, d, table, index):
    if table >= -(2 ** 31) and table < 2 ** 31:
        e.load(d, none, index, table)    // the address is part of the instruction
    else:
        e.set64(SCRATCH, table)
        e.load(d, SCRATCH, index, 0)
SCRATCH = 15
// timed: 0.99 to 1.1x with up to 500 blocks, 0.96 to 1.4x with 8,000 (mostly 1.1 to 1.2x),
// where the shorter code fits the caches better
// an address relative to the code gave 0.81 to 1.1x, but frees the register as well
```

## dolphin-133 — Move a self-contained job onto its own thread

### Generic form
Before:
```text
function on_command_list(audio, list):
    mix(audio, list)                     // the processor thread waits for the whole mix
    audio.interrupts += 1
```
After:
```text
function on_command_list(audio, list):
    lock(audio)
    append(audio.todo, copy_of(list))
    unlock(audio)
    signal(audio)
function worker(audio):                  // one thread: lists keep their order
    repeat:
        lock(audio)
        while length(audio.todo) == 0 and not audio.stop:
            wait(audio)                  // gives the lock back while it waits
        if length(audio.todo) == 0:
            unlock(audio)
            return
        list = take_first(audio.todo)
        unlock(audio)
        mix(audio, list)
        audio.interrupts += 1            // reported when the work is really done
// timed for jobs of 20 us in frames of 2.5 us: the frame of the caller is 9.8 to 11x shorter
```

## dolphin-134 — Switch a pipeline to float so library SIMD paths turn on

### Generic form
Before:
```text
function mix(samples, voice):            // samples: whole numbers of 16 bits
    for i in 0..length(samples):
        samples[i] = to_16(samples[i] / 32768 * voice.gain * 32768)
    for i in 0..length(samples):         // each stage converts, multiplies and converts back
        voice.last += (samples[i] / 32768 - voice.last) * voice.cutoff
        samples[i] = to_16(voice.last * 32768)
    return samples
```
After:
```text
function mix(samples, voice):
    f = zeros(length(samples))
    for i in 0..length(samples):
        f[i] = samples[i] / 32768        // once, at the start
    for i in 0..length(f):
        f[i] = f[i] * voice.gain
    for i in 0..length(f):
        voice.last += (f[i] - voice.last) * voice.cutoff
        f[i] = voice.last
    for i in 0..length(f):
        samples[i] = to_16(f[i] * 32768)    // once, at the end; clamps only here
    return samples
// timed with three stages: 1.3 to 1.6x faster, 1.9 to 2.1x with wide lanes
// differs on purpose: by 1 in the last place, and loud parts between two stages are no longer cut off
```

## dolphin-137 — Give the driver everything it would otherwise compute or infer

### Generic form
Before:
```text
function flush(gpu, batch):
    gpu.draw_indexed(batch.indices)      // the driver may read all indices to find the lowest and the highest
```
After:
```text
function add(batch, vertices, indices):  // batch.count: vertices so far, 0 at the start
    for i in indices:
        append(batch.indices, batch.count + i)
    append_all(batch.vertices, vertices)
    batch.count += length(vertices)
function flush(gpu, batch):
    if batch.count > 0:
        gpu.draw_range(0, batch.count - 1, batch.indices)        // the limits are known anyway
// counted for a batch of 30,000 indices: none instead of all read by the driver
// only drivers that copy or check vertices look for the limits; wrong limits give wrong pictures
```

## dolphin-139 — Collapse a two-pass effect into one pass, and don't write what isn't tested

### Generic form
Before:
```text
function draw(gpu, batch, alpha):        // colours are blended by their alpha, but the target keeps a fixed alpha
    gpu.write_channels("rgb")
    gpu.draw(batch, colour_shader)
    gpu.write_channels("a")
    gpu.draw(batch, alpha_shader)        // all vertices and pixels again
```
After:
```text
function draw(gpu, batch, alpha):
    gpu.write_channels("rgba")
    gpu.blend("second alpha", "one minus second alpha", "one", "zero")       // colour, then alpha
    gpu.draw(batch, both)
function both(c, alpha):                 // in the shader: two outputs for one target
    return {first: [c[0], c[1], c[2], alpha], second: c[3]}
// counted: half the vertices and pixels; needs blending with two sources
// if triangles of a batch overlap and the blending reads the alpha of the target, the order of the passes matters
```

## dolphin-140 — Move containers through queues instead of copying them

### Generic form
Before:
```text
function push(q, v): q.append(copy(v))
function pop(q):
    v = copy(q.front())
    q.drop_front()
    return v
```
After:
```text
function push(q, v): q.append(move(v))       // the caller gives up its buffer
function pop(q): return move(q.take_front()) // only pointer, length and capacity change hands
// 2.9x for 64 bytes, 3x for 4 KB, 8.7-13x for 256 KB (the producer's own allocation included)
// not possible when the producer still needs the buffer: share it by reference count then
```

## dolphin-143 — Record bookkeeping in a side table, materialize it only on the slow path

### Generic form
Before:
```text
for i in 0..len(ops):
    cpu.pc = ops[i].address                  // needed only if this store faults
    memory[ops[i].target] = ops[i].value
```
After:
```text
// built once, when the block is translated
side_table[code_offset(i)] = ops[i].address

for i in 0..len(ops):
    memory[ops[i].target] = ops[i].value

on_fault(code_position):                     // rare
    cpu.pc = side_table[code_position - block.code_start]
// 1.4-1.5x for a loop of plain stores
// every instruction that can fault needs an entry; code that is moved or patched needs its table updated
```

## dolphin-144 — Move cold paths out of line, away from hot code

### Generic form
Before:
```text
function add(a, b):
    if both_small_int(a, b):
        r = a + b
        if overflowed(r):
            r = to_float(a) + to_float(b)   // rare, in the middle
        return r
    find_overload(a, b); convert(a, b)      // rare, long
    return call_overload(a, b)
```
After:
```text
function add(a, b):
    if not both_small_int(a, b): return add_generic(a, b)
    r = a + b
    if overflowed(r): return add_as_float(a, b)
    return r
// add_generic and add_as_float: marked cold, never inlined,
// placed in another section
```

## dolphin-145 — Pair calls with returns so the CPU's return predictor works

### Generic form
Before:
```text
function emit_call(out, target, back):
    emit(out, "store guest return address", back)
    emit(out, "jump", target)
function emit_return(out):
    emit(out, "find block of guest return address")
    emit(out, "jump to register")        // the processor guesses where to: often wrong
```
After:
```text
function emit_call(out, target, back):
    emit(out, "store guest return address", back)
    emit(out, "push", back)              // for the test in emit_return
    emit(out, "CALL", target)            // the matching RET will come back to the next line
    emit(out, "drop pushed")
    emit(out, "jump", back)
function emit_return(out):
    emit(out, "compare guest return address with pushed one")
    emit(out, "if equal: RET")
    emit(out, "reset stack")             // the guest changed its stack: forget all pairs,
    emit(out, "find block of guest return address")    // and limit their number
    emit(out, "jump to register")
// timed: 1.38x faster with 64 places that call one function in random order, 1.09x with 4, 0.86x
// with a single one, without the cost of the test
// the pairs use the stack of the host: check its depth, and restore it at every exit from generated
// code
```

## dolphin-148 — Store the result itself, not the flags derived from it

### Generic form
Before:
```text
function set_flags(x):
    if x < 0: flags = 8
    else if x > 0: flags = 4
    else: flags = 2
function is_negative(): return (flags & 8) != 0
```
After:
```text
function set_flags(x): last = x           // one store, no branch
function is_negative(): return last < 0
function is_zero(): return last == 0
function is_positive(): return last > 0
// one test for each four results: 1.28x
// flags that do not follow from the value (overflow, carry) need a wider last or their own field
```

## dolphin-150 — Fuse common instruction pairs into one host operation

### Generic form
Before:
```text
function translate(code):
    out = []
    for i in 0..len(code):
        append(out, op_for(code[i]))     // each guest instruction by itself
    return out
```
After:
```text
function translate(code):                // is_target: some jump leads to this instruction
    out = []
    i = 0
    while i < len(code):
        f = none
        if i + 1 < len(code) and not code[i + 1].is_target:
            f = fused(code[i], code[i + 1])              // none if there is no such form
        if f != none:
            append(out, f)
            i += 2
        else:
            append(out, op_for(code[i]))
            i += 1
    return out
function fused(a, b):
    if a.op == LOAD_HIGH and b.op == OR_LOW and b.src == a.dst and b.dst == a.dst:
        return {op: CONSTANT, dst: a.dst, value: (a.value << 16) | b.value}
    return none
// counted, code with such a pair in 1 of 8 places: 1.1x fewer operations
// the first result must be needed by the second only, or be overwritten by it as here
```

## dolphin-154 — Avoid false dependencies and domain-crossing penalties

### Generic form
Before:
```text
for i in 0..n:
    r = merge_low_lane(r, y)                 // copies one lane, keeps the rest of the old r
    r = work(r)                              // so this waits for the previous iteration
```
After:
```text
for i in 0..n:
    r = copy_register(y)                     // whole register: no link to the old r
    r = work(r)
// chain of 4 multiplies: 1.8x in one run, 1.0x in another. Integer-to-float conversion plus square root: 1.0x
// a CPU or compiler can break the dependency already (some compilers zero the register first): measure it
```

## dolphin-156 — Track value properties so you can skip normalization

### Generic form
Before:
```text
function emit_multiply(e, d, a, b):
    e.round_to_25_bits(1, b)             // what the real unit does with the second factor
    e.multiply(d, a, 1)
function emit_load_single(e, d, at):
    e.load_single(d, at)
```
After:
```text
function emit_multiply(e, facts, d, a, b):       // facts.single: registers known to hold a rounded value
    if facts.single[b]:
        e.multiply(d, a, b)              // 24 bits already: rounding to 25 changes nothing
    else:
        e.round_to_25_bits(1, b)
        e.multiply(d, a, 1)
    facts.single[d] = false
function emit_load_single(e, facts, d, at):
    e.load_single(d, at)
    facts.single[d] = true               // all facts are false at the start of a block
// counted: one instead of two instructions if the factor was loaded as a single
```

## dolphin-157 — Speculate on observed state, guard it, recompile on failure

### Generic form
Before:
```text
function compile(b):
    emit_read_mode()
    for ins in b.code:
        emit_general(ins)                // handles every mode, on every run
```
After:
```text
function compile(b, mode):               // mode: its value right now; b.failed starts as false
    if b.failed or mode != USUAL:
        emit_read_mode()
        for ins in b.code:
            emit_general(ins)
        return
    emit_leave_if_mode_is_not(USUAL, b)  // one test at the start of the block
    for ins in b.code:
        emit_for(USUAL, ins)
function on_guard_failed(b, mode):       // before anything of the block has run
    b.failed = true                      // never guess here again
    discard(b)
    compile(b, mode)
// simulated, 200 blocks, 5% of them see another mode at times: 3.5x fewer steps
```

## dolphin-158 — Narrow the slow path to exactly the inputs that need it

### Generic form
Before:
```text
function to_int(x): return exact_convert(x)  // slow, correct also for the extremes
```
After:
```text
function to_int(x):
    if abs(x) < 2147483648: return truncate(x)        // the plain instruction is right here
    return exact_convert(x)                  // very large values and not-a-number only
// 1.9x when all values are in range
// the test must be exact: compare once over the borders with the slow routine
```

## dolphin-161 — Generate a decoder specialized to each input format

### Generic form
Before:
```text
function decode_all(fmt, data, n, out):  // fmt: list of {kind, scale}
    p = 0
    for i in 0..n:
        for f in fmt:
            if f.kind == U8:
                append(out, data[p] * f.scale)
                p += 1
            else if f.kind == U16:
                append(out, (data[p] | (data[p + 1] << 8)) * f.scale)
                p += 2
            else:
                p += f.skip
```
After:
```text
function decode_all(cache, fmt, data, n, out):
    k = key_of(fmt)                      // every field that has an influence on the code
    if cache[k] == none:
        cache[k] = compile_text(generate(fmt))
    cache[k](data, n, out)
function generate(fmt):                  // straight code: every offset and scale is a constant
    code = ["p = 0; repeat(n) {"]
    at = 0
    for f in fmt:
        if f.kind == U8:
            append(code, text("push(out, data[p + $] * $);", at, f.scale))
            at += 1
        else if f.kind == U16:
            append(code, text("push(out, (data[p + $] | (data[p + $] << 8)) * $);", at, at + 1, f.scale))
            at += 2
        else:
            at += f.skip                 // costs nothing
    append(code, text("p += $; }", at))
    return code
// counted: no test per field, 6,000 -> 0 for 1,000 records of 6 fields
// pays from some thousand records per format; keep the plain loop for the rest and as a check
```

## dolphin-162 — Table-driven byte shuffles for byte-swap and widening in one step

### Generic form
Before:
```text
function decode(src, out):                   // big-endian signed 16-bit to float
    for i in 0..len(out):
        out[i] = float(int16((src[2 * i] << 8) | src[2 * i + 1]))
```
After:
```text
MASK = [-, -, 1, 0, -, -, 3, 2, -, -, 5, 4, -, -, 7, 6]    // "-" writes a zero byte
function decode(src, out):
    i = 0
    while i + 4 <= len(out):
        b = load 8 bytes from src at 2 * i
        w = pick bytes of b by MASK          // each value lands in the high half of a 32-bit lane
        store 4 lanes at out[i]: to_float(w >> 16)         // arithmetic shift extends the sign
        i += 4
    finish i..len(out) one value at a time as before
// 4.8-5.9x for 64 values, 1.3-1.7x for 7; 5.6x for 4,096 in a baseline build
// loses (0.44x) for 4,096 values where the compiler vectorises the plain loop with 512-bit registers
// one mask per format (8 or 16 bits, 1 to 4 components) replaces one loop per format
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

### Opus c8ce2ef3 2012-10-25 · `celt/celt.c` · `deemphasis`
Signal: a hot loop that stores through one pointer and reads constants through another pointer parameter on every iteration.
Source: https://github.com/xiph/opus/commit/c8ce2ef3 (BSD-3-Clause)
Before:
```c
static void deemphasis(celt_sig *in[], opus_val16 *pcm, int N, int C,
      int downsample, const opus_val16 *coef, celt_sig *mem, celt_sig *scratch)
{
   /* ... */
   for (j=0;j<N;j++)
   {
      celt_sig tmp = x[j] + m;
      m = MULT16_32_Q15(coef[0], tmp)
        - MULT16_32_Q15(coef[1], x[j]);
      tmp = SHL32(MULT16_32_Q15(coef[3], tmp), 2);
      scratch[j] = tmp;
   }
}
```
After:
```c
static void deemphasis(celt_sig *in[], opus_val16 *pcm, int N, int C,
      int downsample, const opus_val16 *coef, celt_sig *mem, celt_sig *scratch)
{
   opus_val16 coef0 = coef[0], coef1 = coef[1];
   /* ... */
   opus_val16 coef3 = coef[3];
   for (j=0;j<N;j++)
   {
      celt_sig tmp = x[j] + m;
      m = MULT16_32_Q15(coef0, tmp)
        - MULT16_32_Q15(coef1, x[j]);
      tmp = SHL32(MULT16_32_Q15(coef3, tmp), 2);
      scratch[j] = tmp;
   }
}
```

### Opus 86da2c8b 2011-03-11 · `libcelt/rate.c` · `compute_allocation`
Signal: A loop body that does several read-modify-write steps on a[j] through a pointer while also reading other arrays through pointers that the compiler cannot prove are distinct.
Source: https://github.com/xiph/opus/commit/86da2c8b (BSD-3-Clause)
Before:
```c
for (j=end;j-->start;)
{
   int N = m->eBands[j+1]-m->eBands[j];
   bits1[j] = C*N*m->allocVectors[mid*len+j]<<LM>>2;
   if (bits1[j] > 0)
      bits1[j] = IMAX(0, bits1[j] + trim_offset[j]);
   bits1[j] += offsets[j];
   if (bits1[j] >= thresh[j] || done)
   {
      done = 1;
      psum += IMIN(bits1[j], cap[j]);
   } else {
      if (bits1[j] >= C<<BITRES)
         psum += C<<BITRES;
   }
}
```
After:
```c
for (j=end;j-->start;)
{
   int bitsj;
   int N = m->eBands[j+1]-m->eBands[j];
   bitsj = C*N*m->allocVectors[mid*len+j]<<LM>>2;
   if (bitsj > 0)
      bitsj = IMAX(0, bitsj + trim_offset[j]);
   bitsj += offsets[j];
   if (bitsj >= thresh[j] || done)
   {
      done = 1;
      psum += IMIN(bitsj, cap[j]);
   } else {
      if (bitsj >= C<<BITRES)
         psum += C<<BITRES;
   }
}
```

## dolphin-164 — Force inlining, or turn runtime flags into template parameters

### Generic form
Before:
```text
shader main(settings):
    for t in taps:
        if settings.quality >= HIGH: detail(t)
        if settings.scaling: resample(t)
```
After:
```text
function body(const quality, const scaling):
    for t in taps:
        if quality >= HIGH: detail(t)
        if scaling: resample(t)
entry fast(): body(LOW, false)           # branches removed
entry best(): body(HIGH, true)
```

## dolphin-165 — Make always-constant parameters actual constants

### Generic form
Before:
```text
function smooth(st, x):
    for i in 0..st.order:             # loaded, unknown, always 10
        st.old[i] += (x[i] - st.old[i]) / st.div
    return st.old
```
After:
```text
ORDER = 10
DIV = 4
function smooth(st, x):               # unrolls; / DIV may be a shift
    for i in 0..ORDER:
        st.old[i] += (x[i] - st.old[i]) / DIV
    return st.old
```

## dolphin-169 — Pool expensive resources and expire them by age

### Generic form
Before:
```text
function get_texture(gpu, w, h, format):
    return gpu.create(w, h, format)          // a trip into the driver, every frame again
function release_texture(gpu, t):
    gpu.destroy(t)
```
After:
```text
function get_texture(gpu, pool, w, h, format):
    for i in 0..len(pool.items):
        t = pool.items[i]
        if t.w == w and t.h == h and t.format == format:
            remove_at(pool.items, i)
            return t                         // holds old pixels: clear or overwrite them
    return gpu.create(w, h, format)
function release_texture(pool, t, now):      // when the GPU no longer reads it
    t.freed = now
    append(pool.items, t)
function on_frame(gpu, pool, now):
    while len(pool.items) > 0 and now - pool.items[0].freed > 60:    // oldest first
        gpu.destroy(pop_front(pool.items))
// counted, 3 textures per frame for 200 frames: 3 creations instead of 600
// a search in the list is fine for some dozens; use a map from the key to a list for more
```

## dolphin-170 — Cache derived objects next to the cache entry that produces them

### Generic form
Before:
```text
function use(objects, derived, key):
    id = objects.get(key)
    return combine(id, derived.get(id))      // a second map lookup on every hit
```
After:
```text
function use(objects, key):
    e = objects.get(key)                     // {id, derived}, filled together
    return combine(e.id, e.derived)
// 1.7-1.9x with 64 or 4,096 entries, 2.5x with 262,144
// a tie (0.95-1.04x) when callers do not need the derived object
```

## dolphin-171 — Set-associative indexing instead of scanning a history

### Generic form
Before:
```text
history = array(128, -1)             // the last 128 pages; at holds the next position to replace
at = [0]
function known(page):                // scans from the newest, all 128 on a miss
    for k in 1..129:
        if history[(at[0] + 128 - k) & 127] == page: return true
    history[at[0]] = page
    at[0] = (at[0] + 1) & 127
    return false
```
After:
```text
way = array(128, -1)                 // 64 sets of 2; -1 is never a page
older = array(64, 0)                 // which way of the set to replace next
function known(page):
    s = page & 63
    for w in 0..2:
        if way[2 * s + w] == page:
            older[s] = 1 - w
            return true
    way[2 * s + older[s]] = page
    older[s] = 1 - older[s]
    return false
// 7.8-17x with 40 pages in use, 21-27x with 1,000 pages, 1.2x with 2
// pages that share a set evict each other earlier: a miss must only cost time, never correctness
```

## dolphin-172 — Transform the search key once, not every element

### Generic form
Before:
```text
function find(words, key):           // the data is stored in the other byte order
    for i in 0..len(words):
        if swap32(words[i]) == key: return i
    return -1
```
After:
```text
function find(words, key):
    k = swap32(key)                  // once
    for i in 0..len(words):
        if words[i] == k: return i
    return -1
// 1.2-1.6x with an early exit; 2.2x with SSE2 when counting every match, 1.2x with AVX-512
// only for equality and bit masks: order comparisons still need the decoded value
```

## dolphin-173 — Bitsets with popcount and count-trailing-zeros iteration

### Generic form
Before:
```text
flags = array of N bytes
for i in 0..N:
  if flags[i] != 0:
    handle(i)
```
After:
```text
words = array of ceil(N / 64) 64-bit words, all 0
set(i): words[i >> 6] |= 1 << (i & 63)      # 64-bit shift

for w in 0..word_count:
  bits = words[w]
  while bits != 0:
    handle(w * 64 + trailing_zeros(bits))
    bits = bits & (bits - 1)                # clear the lowest
# same ascending order; bits that handle() sets in the word
# being visited are missed, because `bits` is a copy
# no gain when nearly every bit is set
```

## dolphin-174 — Upload shader constants as one buffer, only when dirty

### Generic form
Before:
```text
function set_constant(g, i, v):
    set_uniform(i, v)                    // one call for each value
```
After:
```text
function set_constant(g, i, v):          // g.values: copy of all constants
    if g.values[i] != v:
        g.values[i] = v
        g.dirty = true
function before_draw(g):                 // g.dirty starts as true
    if g.dirty:
        at = push_to_ring(g.values)      // the whole block; what earlier draws use stays as it is
        bind_uniforms(at, len(g.values))
        g.dirty = false
// counted, 1,000 draws, 6 of 32 constants set for each, 1 in 10 is a new value: 398 calls instead
// of 6,000
// a very large block: split it by how often its parts change
```

## dolphin-176 — Choose cheaper shader primitives and integer arithmetic

### Generic form
Before:
```text
function mix_bytes(a, b, c):             // in the shader; three whole numbers from 0 to 255
    return floor((a / 255.0 + (b / 255.0 - a / 255.0) * (c / 255.0)) * 255.0 + 0.5)
```
After:
```text
function mix_bytes(a, b, c):
    w = c + (c >> 7)                     // 0 to 256, so that 255 means all of b
    return (a * 256 + (b - a) * w) >> 8
// computed for all inputs: one multiplication and no division; at most 1 off, exact for c = 0 and c = 255
// in the same spirit exp2(x) for pow(2.0, x): not every driver replaces it by itself
```

## dolphin-178 — Track "already clear" to skip redundant resets, and use memset when you do clear

### Generic form
Before:
```text
function put(c, i, v): c.slot[i] = v
function invalidate(c):              // called far more often than put
    for i in 0..len(c.slot): c.slot[i] = 0
```
After:
```text
function put(c, i, v): c.slot[i] = v; c.clear = false
function invalidate(c):              // c.clear starts true with every slot 0
    if c.clear: return
    for i in 0..len(c.slot): c.slot[i] = 0
    c.clear = true
// 16 KB table: 260-410x when nothing was stored since the last call, a tie when something always was
// every path that fills a slot must reset the flag
```

## dolphin-179 — Don't zero buffers you will overwrite, and reset reusable state objects

### Generic form
Before:
```text
buf = zeroed(n)
got = read(source, buf, n)
```
After:
```text
got = read(source, buf, n)                   // buf is reused and holds old data
fill_zero(buf[got .. n])                     // only what the read did not cover
// 1.9x for 4 KB, 1.5x for 1 MB, with a source in memory
// on an error clear everything (got = 0), or old data leaks to the caller
```

## dolphin-180 — Cache the last decoded block and decrypt in place

### Generic form
Before:
```text
function read(pos, out, len):                // len stays within one block
    decode(blocks[pos / BLOCK], tmp)
    copy(tmp[pos mod BLOCK ..], out, len)
```
After:
```text
cached = none
function read(pos, out, len):
    b = pos / BLOCK
    if cached != b:
        cached = none                        // in case decode fails half way
        decode(blocks[b], tmp)
        cached = b
    copy(tmp[pos mod BLOCK ..], out, len)
// 4 KB blocks: 36-44x for steps of about 100 bytes, 1.2-1.4x for steps of about 5,000
// one per reader: threads must not share tmp; clear cached when the source changes
```

## dolphin-182 — Single-producer/single-consumer lock-free queue for cross-thread events

### Generic form
Before:
```text
function post(q, x):
    lock(q.mutex)
    append(q.items, x)
    unlock(q.mutex)
function take(q):
    lock(q.mutex)
    x = none
    if len(q.items) > 0:
        x = pop_front(q.items)
    unlock(q.mutex)
    return x
```
After:
```text
function make_queue():
    dummy = {value: none, next: none}
    return {tail: dummy, head: dummy}        // on two cache lines; no size counter
function post(q, x):                         // one producer thread
    node = {value: x, next: none}
    store_release(q.tail.next, node)         // the consumer sees the value before the link
    q.tail = node
function take(q):                            // one consumer thread
    node = load_acquire(q.head.next)
    if node == none:
        return none
    q.head = node                            // node is the new dummy; the old one can be freed
    x = node.value
    node.value = none
    return x
// 0.6-1.1x against a mutex when both threads run flat out, 1.5-3x when the consumer is slower
// a ring of fixed size was 2-30x faster still: use this only if the queue must be unbounded
```

## dolphin-183 — Atomics with a lock-free fast path instead of mutexes for simple shared state

### Generic form
Before:
```text
lock(m)
count += 1
unlock(m)
```
After:
```text
count.fetch_add(1, relaxed)                  // relaxed: only the number matters
// 2.2x on 1 thread, 8.5-9x on 4, 6.5x on 12
// use acquire/release when the value tells another thread that other data is ready
// still one shared cache line: a slot per thread is far cheaper under load
```

## dolphin-185 — Answer "which thread am I?" with a thread-local flag

### Generic form
Before:
```text
function on_worker_thread():
    return current_thread_id() == worker_id
```
After:
```text
thread_local is_worker = false

function worker_main():
    is_worker = true                         // first thing the thread does
    ...
function on_worker_thread():
    return is_worker
// 6-8x per check
// with several objects of this kind keep the owner's address in the variable, not a flag
```

## dolphin-187 — One request queue instead of per-feature polled flags

### Generic form
Before:
```text
function poll(flags, handlers):              // every pass of the main loop
    for i in 0..len(flags):                  // grows with every feature
        if load_acquire(flags[i]) == 1:
            store_release(flags[i], 0)
            handlers[i]()
```
After:
```text
function request(q, kind):                   // from any thread
    lock(q.mutex)
    append(q.items, kind)
    store_release(q.any, 1)
    unlock(q.mutex)
function poll(q, handlers):                  // every pass of the main loop
    if load_acquire(q.any) == 0:
        return
    lock(q.mutex)
    batch = q.items
    q.items = []
    store_release(q.any, 0)                  // under the lock: no request can be missed
    unlock(q.mutex)
    for kind in batch:                       // in the order of the requests, repeats included
        handlers[kind]()
// an idle pass: 4x for 4 flags, 18x for 32
// differs: a flag merges repeated requests, the queue keeps each of them
```

## dolphin-188 — Schedule events instead of polling every time slice

### Generic form
Before:
```text
function run_slice(devices, events, now):
    for d in devices:                        // asks every device on every slice
        if d.changed:
            d.changed = false
            update(d)
    run_events(events, now)
```
After:
```text
function on_change(d, events, now):          // called by the code that changes the device
    if not d.changed:
        d.changed = true
        schedule(events, now, d)
function on_event(d):                        // run_events calls this
    d.changed = false
    update(d)
function run_slice(events, now):
    run_events(events, now)
// 18-23x per slice for 8 idle devices (10 ns -> 0.5 ns)
// every place that changes the state must call on_change
```

## dolphin-189 — Hoist per-iteration setup and teardown out of the loop

### Generic form
Before:
```text
function process_all(q, items):
    for x in items:
        lock(q.mutex)
        old = save_state(q)
        set_mode(q)                      // the same for each item
        process(q, x)
        restore_state(q, old)
        unlock(q.mutex)
```
After:
```text
function process_all(q, items):
    if len(items) == 0:
        return
    lock(q.mutex)
    old = save_state(q)
    set_mode(q)
    for x in items:
        process(q, x)                    // must not depend on the restored state; after an error
    restore_state(q, old)                // the state must be restored as well
    unlock(q.mutex)
// timed, a lock and 64 bytes of state around a small item: 0.4 instead of 8 ns for each item
// others wait for the lock longer now: release it every few hundred items if they are in a hurry
```

## dolphin-190 — Retire hand-tuned routines once the platform library is better

### Generic form
Before:
```text
s = polynomial_sin(reduce(x))         // range reduction and branches
block = custom_pool.allocate(size)
```
After:
```text
s = sin(x)                            // native instruction
block = heap_allocate(size)
// results may differ by the error of the old approximation
```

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

## dolphin-193 — Fall through to adjacent code instead of jumping to it

### Generic form
Before:
```text
function link(code, at, target):         // at: a jump of 5 bytes at the end of a block
    write_jump(code, at, target)
```
After:
```text
function link(code, at, target):
    if target == at + 5:                 // the next block starts right behind
        write_nop5(code, at)             // one operation of 5 bytes; can become a jump again later
    else:
        write_jump(code, at, target)
// timed with 8 small blocks in a row: 2.7 to 5.0x faster; leaving the jump out gives the same (2.7 to 4.9x)
```

## dolphin-195 — Keep a frequently re-read flag in a host flag register

### Generic form
Before:
```text
function emit_compare_branch(out, a, b, flag, target, read_later):
    append(out, ["compare", a, b])
    append(out, ["set_if_less", 5])
    append(out, ["store", flag, 5])      // a guest register of its own
    append(out, ["load", 5, flag])
    append(out, ["test", 5])
    append(out, ["jump_if_not_zero", target])
```
After:
```text
function emit_compare_branch(out, a, b, flag, target, read_later):
    append(out, ["compare", a, b])
    if read_later:                       // someone else reads the flag before it is written again
        append(out, ["set_if_less", 5])
        append(out, ["store", flag, 5])  // neither changes the flags of the processor
    append(out, ["jump_if_less", target])
// timed: 1.0 to 1.04x with few blocks, 1.2 to 1.4x with 400, 0.82 to 0.89x in blocks of 4
```

## dolphin-197 — Track a value's current representation and convert only on demand

### Generic form
Before:
```text
function read_as(c, r, want, tmp):       // values are always kept in the wide form
    if want == SINGLE:
        emit("narrow", tmp, r)
        return tmp
    return r
function write_as(c, r, form):
    if form == SINGLE:
        emit("widen", r, r)
```
After:
```text
function read_as(c, r, want, tmp):       // c.form[r]: the form r has now; one tmp for each operand
    if c.form[r] == want:
        return r
    if want == SINGLE:
        emit("narrow", tmp, r)
        return tmp                       // r keeps its value: narrowing may lose digits
    emit("widen", r, r)                  // exact, so r can stay in this form
    c.form[r] = WIDE
    return r
function write_as(c, r, form):
    c.form[r] = form                     // nothing to emit
// counted, chains of single precision operations with 1 wide one in 10: 5.3x fewer conversions
// where two paths meet, and at exits, everything must be in the form that is expected there
```

## dolphin-200 — Merge adjacent loads and stores into wide or paired ones

### Generic form
Before:
```text
function is_riff(p): return p[0] == "R" and p[1] == "I" and p[2] == "F" and p[3] == "F"
```
After:
```text
const RIFF = the bytes "RIFF" read as one 32-bit word     // in the byte order of the machine
function is_riff(p): return load32(p) == RIFF             // 4 bytes must be readable
// 4.9-8.4x over 1,024 records, for rare matches and for frequent ones
// use a load that allows unaligned addresses
```

## dolphin-201 — Pick the shortest encoding for constants and idioms

### Generic form
Before:
```text
function emit_constant(r, v):            // v: 0 to 2^64 - 1, x86-64
    emit("move 64", r, v, 10)
```
After:
```text
function emit_constant(r, v):
    if v == 0:
        emit("xor", r, 0, 2)             // also sets the flags: not between a compare and its jump
    else if v < 0x100000000:
        emit("move 32", r, v, 5)         // clears the upper half
    else if v >= 0xffffffff80000000:
        emit("move signed 32", r, v, 7)
    else:
        emit("move 64", r, v, 10)
// counted, constants as they occur in code (half are small, some addresses): 6.4 instead of 10.0 bytes;
// from a register that already has a value close by (ppsspp-054): 6.5; both together: 5.1
```

## dolphin-202 — Use bitfield and combined-logic instructions

### Generic form
Before:
```text
function emit_and_not(e, d, a, b):       // a & ~b
    e.copy(SCRATCH, b)
    e.invert(SCRATCH)
    e.copy(d, a)
    e.bit_and(d, SCRATCH)
SCRATCH = 15
```
After:
```text
function emit_and_not(e, d, a, b):
    if e.has_and_not:                    // asked once at start-up, BMI1 on x86
        e.and_not(d, a, b)
    else:
        e.copy(SCRATCH, b)
        e.invert(SCRATCH)
        e.copy(d, a)
        e.bit_and(d, SCRATCH)
SCRATCH = 15
// timed: 1.3 to 1.6x faster with andn; spreading 4 fields with pdep 2.1 to 2.3x over shifts and masks
// pdep is very slow on AMD processors before Zen 3 (known, not measured here)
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

## dolphin-205 — Test for rare inputs only when the result is rare

### Generic form
Before:
```text
if !is_finite(r) || !is_finite(g) || !is_finite(b) {
    out = 0
} else {
    out = 0.25 * r + 0.625 * g + 0.125 * b
}
```
After:
```text
let y = 0.25 * r + 0.625 * g + 0.125 * b   // weights must not be zero
out = is_finite(y) ? y : 0
```

## dolphin-207 — Detect spin loops and jump time forward

### Generic form
Before:
```text
function run(m, until):
    while m.time < until:
        m.time += run_block(m, m.pc)     // a jump to itself: every round changes nothing
```
After:
```text
function run(m, until):                  // until: time of the next event
    while m.time < until:
        if waits_for_ever(m.pc):
            m.time = until               // only an event can change anything
        else:
            m.time += run_block(m, m.pc)
function waits_for_ever(pc):             // decided once, when the block is compiled
    ins = decode(pc)
    return ins.is_plain_jump and ins.target == pc
// counted, half of the time spent waiting: 6x fewer blocks run
// time then ends at the event, not up to one round later: differs by design
```

## dolphin-208 — Follow unconditional branches to build longer traces

### Generic form
Before:
```text
function translate(code, pc):                // a block ends at every jump
    out = []
    while true:
        x = code[pc]
        pc += 1
        if x.op == "jump":
            append(out, {op: "exit", to: x.to})      // back to the dispatcher
            return out
        append(out, x)
        if x.op == "exit":
            return out
```
After:
```text
function translate(code, pc):
    out = []
    followed = 0
    while true:
        x = code[pc]
        pc += 1
        if x.op == "jump":
            followed += 1
            if followed > MAX_FOLLOW:        // bounds the code growth, and ends loops
                append(out, {op: "exit", to: x.to})
                return out
            pc = x.to                        // the target is known: go on there
        else:
            append(out, x)
            if x.op == "exit":
                return out
// 1.4-1.5x for blocks of 3 instructions joined by jumps
// the block now covers several address ranges: writes to any of them must invalidate it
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

## dolphin-211 — Walk a hierarchy by path components instead of flattening it

### Generic form
Before:
```text
function find(nodes, path):                  // every node, whatever its depth
    for n in nodes:
        if full_path(n) == path: return n.id         // builds a string per node
    return -1
```
After:
```text
function find(root, path):
    n = root
    for part in split(path, "/"):
        n = n.children.get(part)             // one directory per path component
        if n == null: return -1
    return n.id
// about 190x in a tree of 144 entries, when the full path is built for each node
```

## dolphin-213 — Defer construction until first use

### Generic form
Before:
```text
function open_editor(tools):
    all = []
    for t in tools:
        append(all, build(t))            // most are never used in a session
    return all
function use(e, tools, k):
    return e[k]
```
After:
```text
function open_editor(tools):
    return filled(length(tools), none)
function use(e, tools, k):               // first use from several threads: build it under a lock
    if e[k] == none:
        e[k] = build(tools[k])
    return e[k]
// timed: 16 to 25x faster when 2% are used, equal (0.99 to 1.06x) when all are
// the first use takes longer now: keep what must react at once out of this
```

## dolphin-214 — Keep handles open and query results resident

### Generic form
Before:
```text
function read_block(d, n):
    f = open(d.fs, d.name)
    h = parse_header(read_at(f, 0, 16))
    b = read_at(f, h.start + n * h.size, h.size)
    close(d.fs, f)
    return b
```
After:
```text
function open_disc(fs, name):            // once
    f = open(fs, name)
    return {file: f, header: parse_header(read_at(f, 0, 16))}
function read_block(d, n):
    return read_at(d.file, d.header.start + n * d.header.size, d.header.size)
function close_disc(fs, d):
    close(fs, d.file)
// timed on Windows: the handle kept 14 to 17x faster for a read of 16 bytes, the header kept needs no call
// if others may change the file, look at its time now and then
```

## dolphin-217 — Compile specialized code in the background and use a generic fallback meanwhile

### Generic form
Before:
```text
function get_program(c, key):
    if c.ready[key] == none:
        c.ready[key] = compile(key)      // the frame waits for it: visible as a hitch
    return c.ready[key]
```
After:
```text
function get_program(c, key):
    if c.ready[key] != none:
        return c.ready[key]
    if not contains(c.asked, key):
        c.asked[key] = true
        push_front(c.jobs, key)          // needed now: in front of what is compiled ahead
    return c.general                     // one large program that tests everything while it runs
function worker(c):                      // on other threads
    while true:
        key = wait_for_job(c.jobs)
        p = compile(key)
        store_ready(c, key, p)           // under a lock, or taken over at the start of a frame
// simulated, 40 programs of 50 ms, frames of 10 ms, general one 14 ms: the longest frame 14 ms, not 60
// needs the general program compiled at the start, and tested as well as the others
```

## dolphin-220 — Binary-search a dynamic index instead of switching on it

### Generic form
Before:
```text
function select(a, i):                   // some shader compilers test the cases one after another
    if i == 0: return a[0]
    if i == 1: return a[1]
    if i == 2: return a[2]
    if i == 3: return a[3]
    if i == 4: return a[4]
    if i == 5: return a[5]
    if i == 6: return a[6]
    return a[7]
```
After:
```text
function select(a, i):                   // where an index that is computed is slow or not allowed
    if i < 4:
        if i < 2:
            if i < 1: return a[0]
            return a[1]
        if i < 3: return a[2]
        return a[3]
    if i < 6:
        if i < 5: return a[4]
        return a[5]
    if i < 7: return a[6]
    return a[7]
// counted: 3 tests, not 4.4 on average and 7 at most; write it with a generator
// where the compiler makes a jump table or a real index of it, the plain form is as good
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

## dolphin-222 — Dirty flags to skip rescans; periodic instead of per-frame checks

### Generic form
Before:
```text
function per_frame(s, event):
    if event is present: s.position = event.position
    s.hits = 0
    for r in s.ranges:                       // search on every frame
        if s.position >= r.start and s.position < r.end: s.hits += 1
    return s.hits
```
After:
```text
function per_frame(s, event):                // s.stale starts true
    if event is present:
        s.position = event.position
        s.stale = true
    if s.stale:
        s.hits = 0
        for r in s.ranges:
            if s.position >= r.start and s.position < r.end: s.hits += 1
        s.stale = false
    return s.hits
// events on 1% of the frames: 5x with 8 ranges, 44-56x with 256; on half the frames 1.9-2x
// a tie (0.93-1.0x) when every frame has an event; changes to the ranges must set the flag too
```

## dolphin-223 — Reuse partial results and skip repeated work by identity

### Generic form
Before:
```text
function variant_key(base, extra):
    return combine(hash(base), extra)        // hashes the large part again for each variant
```
After:
```text
function add_base(base):
    return {data: base, base_hash: hash(base)}   // the partial result is kept
function variant_key(b, extra):
    return combine(b.base_hash, extra)
// 16 variants of one base: 4x for 64 bytes, 13x for 1 KB, 16x for 16 KB (the bound is the number of variants)
// recompute base_hash whenever the base changes. One variant per base gains nothing
```

## dolphin-224 — Tune object pools so steady-state work doesn't churn

### Generic form
Before:
```text
function take(pool, shape, frame):
    for t in pool.free:
        if t.shape == shape and t.freed_in < frame:      // the GPU may still use what was freed in this frame
            pool.free.splice(pool.free.indexOf(t), 1)
            return t
    return create(shape)
```
After:
```text
function take(pool, shape, frame):
    for t in pool.free:
        if t.shape == shape and (t.drawn_by_gpu or t.freed_in < frame):  // only the processor's writes need the wait
            pool.free.splice(pool.free.indexOf(t), 1)
            return t
    return create(shape)
// counted for 100 frames that each take and free 5 targets twice: 5 instead of 10 created
// if textures die after some frames without use, the second five came back again and again
```

## dolphin-227 — Derive counters from timestamps instead of ticking them

### Generic form
Before:
```text
function on_tick(c, now):                    // every tick, for each of 8 counters
    if now == c.next:
        c.count += 1
        c.next += c.period
function read(c, now): return c.count
```
After:
```text
function start(c, now): c.start = now        // no work per tick
function read(c, now): return (now - c.start) / c.period
// 4-8x when counters are read rarely or never, 1.3-1.6x when one of 8 is read on every tick
// changing the period or stopping the counter must fold the count so far into a base value
```

## dolphin-228 — Let the GPU consume formats it supports natively

### Generic form
Before:
```text
function load_image(gpu, file):
    pixels = decompress(file.blocks, file.format, file.width, file.height)
    t = gpu.create(file.width, file.height, "rgba8")
    gpu.write(t, pixels)
    return t
```
After:
```text
function load_image(gpu, file):          // gpu.formats: a set, asked from the driver once
    if file.format in gpu.formats:
        t = gpu.create(file.width, file.height, file.format)
        gpu.write(t, file.blocks)        // the texture unit decodes what it reads
        return t
    pixels = decompress(file.blocks, file.format, file.width, file.height)
    t = gpu.create(file.width, file.height, "rgba8")
    gpu.write(t, pixels)
    return t
// computed for blocks of 4 x 4 pixels in 8 bytes: an eighth of the bytes to send and to keep, no decoding
```

## dolphin-230 — Recognize operations that are no-ops and emit nothing

### Generic form
Before:
```text
function emit_or(code, d, a, bits):      // d = a | bits, for registers kept in memory
    append(code, ["load", a])
    append(code, ["or", bits])
    append(code, ["store", d])
function blend(taps, rows, x):           // whole numbers
    sum = 0
    for k in 0..length(taps):
        sum += taps[k] * rows[k].read(x)
    return sum
```
After:
```text
function emit_or(code, d, a, bits):
    if bits == 0 and a == d:
        return                           // nothing changes: often used as "no operation"
    append(code, ["load", a])
    if bits != 0:
        append(code, ["or", bits])
    append(code, ["store", d])
function blend(taps, rows, x):           // whole numbers: 0 * x is always 0, not so for NaN and infinity
    sum = 0
    for k in 0..length(taps):
        if taps[k] != 0:                 // known when the shader is made, so test it there
            sum += taps[k] * rows[k].read(x)
    return sum
// counted: 0 instead of 3 operations for "or 0" into the same register, 1 instead of 3 reads for the weights 0, 64, 0
// operations that also set flags or can fail are not empty, even if the result stays the same
```

## dolphin-232 — Restrict slow paths to the pages that need them

### Generic form
Before:
```text
function read(m, a):
    if m.watches > 0:                    // one watched address slows down every access
        return slow_read(m, a)
    return m.page[a >> 12][a & 4095]
```
After:
```text
function watch(m, a):                    // m.data[p]: the page itself
    m.count[a >> 12] += 1
    m.page[a >> 12] = none               // only this page leaves the fast path
function unwatch(m, a):
    m.count[a >> 12] -= 1
    if m.count[a >> 12] == 0:
        m.page[a >> 12] = m.data[a >> 12]
function read(m, a):
    p = m.page[a >> 12]
    if p == none:                        // the test that is needed for unmapped pages anyway
        return slow_read(m, a)
    return p[a & 4095]
// counted, one watched address in 16 pages: 6% of the accesses on the slow path instead of 100%
```

## dolphin-235 — Avoid incidental copies and heap allocations of static data

### Generic form
Before:
```text
for (key, value) in copy_of_each(settings):  // a by-value loop variable copies two strings
    total += len(key) + len(value)
```
After:
```text
for (key, value) in references_into(settings):
    total += len(key) + len(value)
// 73-82x for 200 entries of about 25 bytes each: 400 allocations fewer
// the references end when the map changes: copy only the entries that must outlive the loop
```

## dolphin-236 — Defer device-to-host readbacks until a synchronization point

### Generic form
Before:
```text
function on_copy_command(g, c):
    start_copy(c)
    wait_for_gpu(g)                      // the guest might look at the memory
    write_guest_memory(c)
```
After:
```text
function on_copy_command(g, c):
    start_copy(c)                        // into a staging buffer
    append(g.pending, c)
function on_sync(g):                     // the guest waits for the GPU here, so it cannot look earlier
    if len(g.pending) == 0:
        return
    wait_for_gpu(g)                      // once for all of them
    for c in g.pending:                  // in this order: later ones may overwrite earlier ones
        write_guest_memory(c)
    clear(g.pending)
// counted, 1 to 12 copies between two syncs: 6.6x fewer waits
// a program that reads without a sync sees old data: keep the old way as an option
```

## dolphin-237 — Submit work to the device only once a batch is big enough

### Generic form
Before:
```text
function on_event(g):                    // e.g. the guest sets a marker: work may be sent off early
    submit(g)
```
After:
```text
function on_event(g):
    if g.draws >= MIN_DRAWS:             // draws since the last submit
        submit(g)                        // sets g.draws to 0
function on_must(g):                     // end of the frame, or somebody waits for a result
    if g.draws > 0:
        submit(g)
// counted, frames of 2,000 draws with 300 events, MIN_DRAWS is 100: 20 submits instead of 301 in each
```

## dolphin-239 — Cache remote data in tiles and fetch only the tile that was asked for

### Generic form
Before:
```text
function peek(x, y):
    if cache == NONE: cache = fetch(0, 0, width, height)     // the whole surface
    return cache[y * width + x]
```
After:
```text
function peek(x, y):
    t = (y >> 6) * tiles_per_row + (x >> 6)
    if tile[t] == NONE:                      // 64 x 64; parts outside the surface stay unused
        tile[t] = fetch(x & ~63, y & ~63, 64, 64)
    return tile[t][(y & 63) * 64 + (x & 63)]
// 1920 x 1080 words, a plain copy as fetch: 165x for one read, 99-121x for 50
// 0.8-0.9x for 3,000 scattered reads, which touch every tile; a slow bus moves that limit up
```

## dolphin-243 — Parse the query once, then scan with a prebuilt predicate

### Generic form
Before:
```text
for line in lines:
  if find(line, pattern) != none:  // re-analyses the pattern
    report(line)
```
After:
```text
searcher = build_searcher(pattern)
for line in lines:
  if searcher.find(line) != none:
    report(line)
```

## dolphin-244 — Match the container's exact element type when iterating by reference

### Generic form
Before:
```text
for (key, value) entry in map:          # type differs: copy per element
    write(entry.key, entry.value)
```
After:
```text
for reference to (constant key, value) entry in map:   # no copy
    write(entry.key, entry.value)
```

## dolphin-245 — Simplify operations whose operands are the same

### Generic form
Before:
```text
function emit_xor(c, d, a, b):
    load_register(c, T0, a)
    load_register(c, T1, b)
    emit(c, "xor", T0, T1)
    store_register(c, d, T0)
```
After:
```text
function emit_xor(c, d, a, b):
    if a == b:                           // the usual way to write "d = 0"
        c.known[d] = 0                   // no code; what follows can use the constant
        return
    load_register(c, T0, a)              // writes known constants as such
    load_register(c, T1, b)
    emit(c, "xor", T0, T1)
    c.known[d] = none
    store_register(c, d, T0)
// counted, random code in which about half of the operations have equal operands: 56% fewer
// instructions, the same registers
// the same for and, or (a copy), subtract (0), compare; not for floating point: x - x can be NaN
```

## dolphin-248 — Replace division by a constant with multiply and shift

### Generic form
Before:
```text
function emit_divide(d):                     // a code generator; d is a constant of the compiled program
    return [["divide", d]]
```
After:
```text
function emit_divide(d):                     // unsigned 32-bit
    if d == 0: return [["divide", d]]        // keep the trap
    if (d & (d - 1)) == 0: return [["shift_right", trailing_zeros(d)]]
    k = bit_length(d)
    m = ((1 << (32 + k)) + d - 1) / d        // rounded up: 33 bits
    return [["multiply_shift", m, 32 + k]]   // x * m >> (32 + k), in 65-bit or carry-aware arithmetic
// 6x per division by a constant, 18x with wide vectors, 32-bit; 4.5-7.4x for 64-bit
// ahead-of-time compilers do this themselves: it is for generated code and for divisors known at setup
```

## dolphin-249 — Choose code paths by measured speed, not only by whether a feature exists

### Generic form
Before:
```text
if flags & AVX2:
  apply = apply_avx2             // uses gathers
elif flags & SSSE3:
  apply = apply_ssse3
```
After:
```text
if flags & SSSE3:
  apply = apply_ssse3
if flags & AVX2 and not (flags & SLOW_GATHER):
  apply = apply_avx2
// both variants give bit-identical output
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

## dolphin-251 — Use non-destructive three-operand SIMD forms to drop register copies

### Generic form
Before:
```text
function emit_mul(e, d, a, b):           // a and b stay in use; the two-operand form overwrites its first
    if d == b:
        e.mul(d, a)
    else:
        if d != a:
            e.copy(d, a)
        e.mul(d, b)
```
After:
```text
function emit_mul(e, d, a, b):
    if e.has_three_operands:             // AVX
        e.mul3(d, a, b)
    else if d == b:
        e.mul(d, a)
    else:
        if d != a:
            e.copy(d, a)
        e.mul(d, b)
// timed: 1.0 to 1.4x faster where every operation needed a copy before
```

## dolphin-253 — Read settings once when they change, not on every hot-path call

### Generic form
Before:
```text
function tick(settings, cycles):
    return cycles * parse_number(settings["core.speed"])       // lock, map lookup, parse
function set(settings, key, text):
    settings[key] = text
```
After:
```text
speed = 1                                    // set by calling refresh(settings) once at startup
function tick(settings, cycles):
    return cycles * speed
function set(settings, key, text):
    settings[key] = text
    refresh(settings)                        // the change callback updates the plain variable
function refresh(settings):
    speed = parse_number(settings["core.speed"])
// 40x per call against a locked map lookup plus parse (21 ns to 0.5 ns)
// every way of changing the setting must run the callback
```

## dolphin-254 — Turn a byte- or halfword-aligned bit insert into a narrow store

### Generic form
Before:
```text
function emit_insert(dst, src, mask):    // dst = (dst & ~mask) | (src & mask)
    emit("move", TMP, src)
    emit("and", TMP, mask)
    emit("and", dst, ~mask & 0xffffffff)
    emit("or", dst, TMP)
```
After:
```text
function emit_insert(dst, src, mask):
    if mask == 0xff:
        emit("move low 8", dst, src)     // the other bits of dst stay
    else if mask == 0xffff:
        emit("move low 16", dst, src)
    else:
        emit("move", TMP, src)
        emit("and", TMP, mask)
        emit("and", dst, ~mask & 0xffffffff)
        emit("or", dst, TMP)
// counted: 1 instruction instead of 4; some processors take an extra cycle to join the parts later
```

## dolphin-255 — Use liveness to skip computing results nobody reads

### Generic form
Before:
```text
for (d, s) in ops:
    r = reg[d] + reg[s]
    flags = compute_flags(reg[d], reg[s], r) // zero, sign, carry, overflow
    reg[d] = r
```
After:
```text
// once per block, backwards: is the result of this operation's flags ever read?
wanted = true                                // whatever follows the block may read them
for i in len(ops)-1 down to 0:
    live[i] = wanted
    wanted = reads_flags(ops[i])             // each operation here overwrites all flags
// at run time
for i in 0..len(ops):
    (d, s) = ops[i]
    r = reg[d] + reg[s]
    if live[i]: flags = compute_flags(reg[d], reg[s], r)
    reg[d] = r
// 1.8-1.9x with one reader in 25 operations
// an operation that sets only some flags needs one wanted bit per flag; so does an exit in mid-block
```

## dolphin-258 — Use the target's fused operand forms and break false dependencies

### Generic form
Before:
```text
function emit_to_double(e, d, s):
    e.convert_low(d, s)                  // writes only the low half: waits for the old value of d
```
After:
```text
function emit_to_double(e, d, s):
    e.clear(d)                           // known to the processor as independent of the old value
    e.convert_low(d, s)
// timed: 3.7 to 3.8x faster when d was written by a full vector operation before
// 0.96 to 1.1x otherwise; the upper half is 0 now, keep the first form if it must survive
```

## dolphin-260 — Write straight into the output buffer, and skip buffers for data you'll reuse

### Generic form
Before:
```text
function write_block(out, records):
    tmp = []
    for r in records:
        tmp.extend(bytes16(r.id))
        tmp.extend(bytes32(r.value))
    out.extend(bytes32(len(tmp)))
    out.extend(tmp)
```
After:
```text
function write_block(out, records):
    n = 6 * len(records)                     // the size is known before the first byte
    at = len(out)
    out.resize(at + 4 + n)
    store32(out, at, n)
    at += 4
    for r in records:
        store16(out, at, r.id)
        store32(out, at + 2, r.value)
        at += 6
// 4.3x for 4 records, 6.7-7.4x for 100, 2.7x for 10,000
// needs a size that is cheap to compute; else write a placeholder and patch it afterwards
```

## dolphin-261 — Use a hash map of sets for a reverse index with frequent deletes

### Generic form
Before:
```text
function add(index, k, v): index.append({k: k, v: v})    // tree or list with repeated keys
function drop(index, k, v):          // walks all entries of k to find this v
    for i in 0..len(index):
        if index[i].k == k and index[i].v == v:
            remove_at(index, i)
            return
```
After:
```text
function add(index, k, v):           // hash map from key to a hash set of values
    if not index.has(k): index.put(k, set())
    index.get(k).add(v)
function drop(index, k, v):
    if not index.has(k): return
    index.get(k).remove(v)
    if index.get(k).size == 0: index.remove(k)
// 3.7-3.8x with 2,000 values per key
// loses with few values per key: 0.6x with 2 or 20; keep a small array there
```

## dolphin-262 — Call hot helpers through a custom, minimal calling convention

### Generic form
Before:
```text
function emit_call(out, slots, helper):  // ordinary rule: registers 0..6 are lost in a call
    for s in 0..6:
        if slots[s] != none:
            append(out, ["store", slots[s], s])
    append(out, ["call", helper])
    for s in 0..6:
        if slots[s] != none:
            append(out, ["load", s, slots[s]])
```
After:
```text
CHANGES = [0, 1]                         // written by hand: this helper touches only these two
function emit_call(out, slots, helper):  // a direct call, the target is near the generated code
    for s in CHANGES:
        if slots[s] != none:
            append(out, ["store", slots[s], s])
    append(out, ["call", helper])
    for s in CHANGES:
        if slots[s] != none:
            append(out, ["load", s, slots[s]])
// timed with a call in 1 of 12 instructions: 3.0 to 3.4x faster than saving what the ordinary rule asks
// its slow path must save the rest itself before it calls ordinary functions
```

## dolphin-263 — Recognize a whole loop idiom and run it in bulk

### Generic form
Before:
```text
function run_loop(s):                        // store s.v at s.p; s.p += 1; s.n -= 1; repeat until 0
    loop:
        memory[s.p] = s.v                    // interpreted: a dispatch per instruction
        s.p += 1
        s.n -= 1
        s.time += 3
        if s.n == 0 or s.time >= s.limit: return
```
After:
```text
function run_loop(s):                        // chosen when this pattern is recognised; s.n > 0
    k = min(s.n, max(1, ceil_div(s.limit - s.time, 3)))  // the rounds that the time budget allows
    fill(memory, s.p, k, s.v)
    s.p += k
    s.n -= k
    s.time += 3 * k
// 37x for 1,000 rounds, 1.0x for 4
// only for plain memory: device registers, a range that wraps or that holds the loop itself go the slow way
```

## dolphin-264 — Limit spill and flush sets to registers the instruction actually touches

### Generic form
Before:
```text
function after_instruction(slots, op):   // op.live: guest registers that are read later in the block
    for s in slots:
        if s.reg != none and not contains(op.live, s.reg):
            flush(s)                     // also tries those that this instruction never touched
```
After:
```text
function after_instruction(slot_of, op): // slot_of[r]: the slot that holds r, or none
    for r in op.touched:                 // its inputs and outputs, without repeats: at most 3 or 4
        if slot_of[r] != none and not contains(op.live, r):
            flush(slot_of[r])
            slot_of[r] = none
// only a register that was just used can have died here; all others were dealt with before
// counted, 16 slots: 9.9x fewer slots looked at, the same flushes
// a value that is loaded ahead of its use must be live, or it stays until the end of the block
```

## dolphin-267 — Replace per-field conditionals with bit arithmetic

### Generic form
Before:
```text
function size(flags):                // one more field for each of bits 0..=8
    n = 0
    if (flags & 1) != 0: n += 1
    if (flags & 2) != 0: n += 1
    if (flags & 4) != 0: n += 1
    if (flags & 8) != 0: n += 1
    if (flags & 16) != 0: n += 1
    if (flags & 32) != 0: n += 1
    if (flags & 64) != 0: n += 1
    if (flags & 128) != 0: n += 1
    if (flags & 256) != 0: n += 1
    return n
```
After:
```text
function size(flags):
    return popcount(flags & 0x1FF)
// 1.8x without a population-count instruction, 4.6x with one
```

## dolphin-268 — Wait on all sources at once with one readiness call

### Generic form
Before:
```text
function serve(sockets):
    for s in sockets:
        if wait_readable(s, 10):         // up to 10 ms for each quiet one
            handle(s, receive(s))
```
After:
```text
function serve(sockets):
    for s in wait_any(sockets, 10):      // sleeps until one has something, at most 10 ms
        handle(s, receive(s))
// 3 quiet sockets before a busy one: 30 ms of waiting -> 0
```

## dolphin-269 — Write persistent state once per batch, and only when it changed

### Generic form
Before:
```text
function set_entry(s, k, v):
    put(s.entries, k, v)
    save_file(s)                         // the whole file, for each of 1,000 entries
```
After:
```text
function set_entry(s, k, v):             // s.changed starts as false, s.batches at 0
    if get(s.entries, k) == v:
        return
    put(s.entries, k, v)
    s.changed = true
    if s.batches == 0:
        save_if_changed(s)
function begin_batch(s):
    s.batches += 1
function end_batch(s):                   // also when the bulk work fails halfway
    s.batches -= 1
    if s.batches == 0:
        save_if_changed(s)
function save_if_changed(s):
    if s.changed:
        save_file(s)
        s.changed = false
// counted, 5 batches of 20, 3 of which change something new: 101 saves -> 4
// a crash in the middle of a batch loses all of it
```

## dolphin-270 — Batch per-item network exchanges, and make the common message tiny

### Generic form
Before:
```text
function send_states(net, states):
    for s in states:
        send_and_wait(net, concat([s.id], s.fields))     // a round trip for each
```
After:
```text
function send_states(net, states):       // default for each field: 0; up to 8 fields
    out = []
    for s in states:
        append(out, s.id)
        at = len(out)
        append(out, 0)
        for i in 0..len(s.fields):
            if s.fields[i] != 0:
                out[at] = out[at] | (1 << i)     // which fields follow
                append(out, s.fields[i])
    send_and_wait(net, out)              // one message: an idle state takes 2 bytes
// one round trip instead of one per state
// both sides have to agree on the order of the fields and on the defaults
```

## dolphin-273 — Remove dimensions from the specialization key to cut variant count

### Generic form
Before:
```text
function program_key(s):
    return s.blend | (s.fog << 3) | (s.alpha_ref << 5)   // 8 bits of alpha_ref: 256 times the programs
```
After:
```text
function program_key(s):
    k = s.blend
    if s.blend != OPAQUE_NO_FOG:         // fog has no influence there: always the same value
        k = k | (s.fog << 3)
    return k
function before_draw(s):
    set_uniform(ALPHA_REF, s.alpha_ref)  // the program reads it: one load more
// counted, 2,000 states of a program that changes all three: 29 programs instead of 1,764
// keep in the key what decides about loops or texture reads, not what is only a number
```

## dolphin-274 — Overlap reading the next chunk with processing the current one

### Generic form
Before:
```text
function hash_all(file):
    while read(file, block) > 0:
        for h in hashes:
            update(h, block)             // one after the other, and the disk idles
```
After:
```text
function hash_all(file, a, b):           // two buffers
    n = read(file, a)
    while n > 0:
        for h in hashes:
            start(h, a, n)               // each on a worker, all of them only read a
        m = read(file, b)                // at the same time
        wait_all(hashes)                 // before a is filled again
        a, b = b, a
        n = m
// counted, reading takes 3, four checksums 1, 2, 3 and 4 units per block: 4 instead of 13 units
// for each block
```

## dolphin-275 — Build dispatch and size tables at compile time, and inline the lookups

### Generic form
Before:
```text
if type_a == CIRCLE and type_b == CIRCLE: circle_circle(a, b)
else if type_a == POLYGON and type_b == CIRCLE: polygon_circle(a, b)
else if type_a == CIRCLE and type_b == POLYGON: polygon_circle(b, a)
...
```
After:
```text
constant TABLE[TYPE_COUNT][TYPE_COUNT] = {
    [CIRCLE][CIRCLE]   = (circle_circle, swap = false),
    [POLYGON][CIRCLE]  = (polygon_circle, swap = false),
    [CIRCLE][POLYGON]  = (polygon_circle, swap = true),
    ...
}
entry = TABLE[type_a][type_b]
if entry.swap: swap(a, b)
entry.run(a, b)
```

## dolphin-277 — Delegate checksums to a SIMD-tuned library

### Generic form
Before:
```text
function adler32(data):
    a = 1
    b = 0
    for x in data:
        a = (a + x) % 65521                  // two divisions per byte
        b = (b + a) % 65521
    return a + b * 65536
```
After:
```text
function adler32(data):
    return checksum_library.adler32(1, data)         // already linked for its compression code
// what such a library does inside:
function adler32_blocks(data):
    a = 1
    b = 0
    for from in 0..len(data) step 5552:      // the most bytes before 32 bits overflow
        for x in data[from..min(from + 5552, len(data))]:    // vectorised, 16 bytes at a time
            a += x
            b += a
        a = a % 65521
        b = b % 65521
    return a + b * 65536
// 6.5-7.6x, native build 15-16x, measured with the inner loop done 16 bytes at a time
// check that the library uses the same start value and byte order
```

## dolphin-278 — Clear coverage bits for fully handled ranges so later calls return early

### Generic form
Before:
```text
function invalidate(c, start, count):        // count >= 1; one bit per 64-byte line
    first = start / 64
    last = (start + count - 1) / 64
    if no bit of first..=last is set in c.maybe_cached: return
    for e in c.entries:
        if e.live and e.start < start + count and e.end > start: e.live = false
    if start % 64 == 0 and count >= 64: clear_bit(c.maybe_cached, first)       // the first line only
```
After:
```text
function invalidate(c, start, count):
    first = start / 64
    last = (start + count - 1) / 64
    if no bit of first..=last is set in c.maybe_cached: return
    for e in c.entries:
        if e.live and e.start < start + count and e.end > start: e.live = false
    for i in round_up(start, 64) / 64 .. (start + count) / 64:                 // fully covered lines
        clear_bit(c.maybe_cached, i)
// 64-line ranges: 2.6-3.7x when a range is invalidated 16 to 64 times
// loses (0.7-0.9x) when each range is invalidated once
// a partly covered line keeps its bit: an entry in its other part can still be alive
```

## dolphin-279 — Compare strings in place instead of building converted copies

### Generic form
Before:
```text
decoded = decode(token)                       # allocates for long tokens
for key in keys:
    if key == decoded: return key
```
After:
```text
# escapes: number of 2-byte escapes in token, counted while finding its end
decoded_length = length(token) - escapes
for key in keys:
    if length(key) != decoded_length: continue
    if escapes == 0:
        if equal_bytes(key, token): return key
    else if equal_while_decoding(key, token): return key
```

## dolphin-280 — Use the lightweight UI component for append-only text, and bound it

### Generic form
Before:
```text
function on_timer(log, view):
    for line in log.take_all():
        view.document = view.document + format(line)
        view.layout_again()              // everything, for each line
```
After:
```text
function on_timer(log, view):            // a view for plain lines, all of the same height
    lines = log.take(200)                // the rest at the next tick: the window stays usable
    for line in lines:
        view.lines.push(line)            // a ring: the oldest line falls out
    if length(lines) > 0:
        view.draw_visible()
LIMIT = 5000                             // size of the ring
// counted for 10,000 lines, 100 in each tick: 0.004 instead of 50 million lines laid out
```

## dolphin-281 — Coalesce duplicate cross-thread notifications and shared work

### Generic form
Before:
```text
function on_change(new_state):               // any thread
    state.store(new_state, relaxed)
    queue.push(refresh_task)                 // one task per change
```
After:
```text
function on_change(new_state):
    state.store(new_state, relaxed)
    if not pending.exchange(true, acq_rel):  // always the exchange, never a plain load first
        queue.push(refresh_task)

refresh_task():
    pending.exchange(false, acq_rel)         // clear BEFORE reading the state
    refresh(state.load(relaxed))
// receiver drains after every 100 changes: 50x on 1 thread, 6-9x on 4, 9-10x on 12
// clearing after the read loses the last change; only for tasks that read the current state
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

## dolphin-285 — Reserve big, commit on touch, and reset by remapping

### Generic form
Before:
```text
function reset(m):
    fill(m.memory, 0)                    // touches 128 MB, also what was never used
```
After:
```text
function touch(m, page):                 // at each first write to a page
    if not m.used[page]:
        m.used[page] = true
        append(m.list, page)
function reset(m):
    if len(m.list) * 4 < m.pages:
        for page in m.list:
            fill(part_of(m.memory, page), 0)
    else:
        fill(m.memory, 0)
    for page in m.list:
        m.used[page] = false
    m.list = []
// timed, 128 MB of which 1% was used: 0.013 instead of 1.7 ms, 10% used: 0.2 to 0.3 ms. To give
// the memory back to the system and take new takes 0.55 ms at 1%, but 3 ms at 10% and 33 ms if
// all was used
```

## dolphin-286 — Replace hash sets of addresses with a flat bitmap and word-wide range ops

### Generic form
Before:
```text
function mark(set, s, e):            // hash set of addresses
    for x in range(s, e): set.add(x)
function has(set, x):
    return x in set
```
After:
```text
function mark(word, s, e):             // one bit per address, 64 per word; [s, e)
    if s >= e: return
    a = s div 64;  z = (e-1) div 64
    first = (ALL << (s mod 64)) & ALL;  last = ALL >> (63 - (e-1) mod 64)
    if a == z: word[a] |= first & last
    else:
        word[a] |= first
        for j in a+1..z: word[j] = ALL     // whole words: a memset
        word[z] |= last
function has(word, x):
    return ((word[x div 64] >> (x mod 64)) & 1) == 1
// lookups 3-5x; ranges 10x for 4 addresses, 2000x for 4096
// needs a dense, bounded key space: memory is domain / 8 bytes, whatever the set holds
```

## dolphin-288 — After a local change, re-check locally instead of rescanning from the start

### Generic form
Before:
```text
function settle(ops):                // whole passes until nothing changes
    changed = true
    while changed:
        changed = false
        for i in 0..len(ops) - 1:
            if should_swap(ops[i], ops[i + 1]):
                t = ops[i]; ops[i] = ops[i + 1]; ops[i + 1] = t
                changed = true
```
After:
```text
function settle(ops):
    i = 0
    while i + 1 < len(ops):
        if should_swap(ops[i], ops[i + 1]):
            t = ops[i]; ops[i] = ops[i + 1]; ops[i + 1] = t
            i = max(0, i - 1)        // only the pair before can have become swappable
        else: i += 1
// 1.1-1.35x with 32 or 1,000 entries and few swaps
// should_swap must depend only on the two neighbours and must never undo a swap
```

## dolphin-290 — Put only genuinely rare paths in the cold section

### Generic form
Before:
```text
function emit_check(e, reg, slow):       // slow: {size, often, emit}
    far = e.far.new_label()
    back = e.new_label()
    e.jump_if_set(reg, far)
    e.place(back)
    e.far.place(far)
    slow.emit(e.far)
    e.far.jump(back)
```
After:
```text
function emit_check(e, reg, slow):
    if slow.size > 3 and not slow.often:
        far = e.far.new_label()
        back = e.new_label()
        e.jump_if_set(reg, far)
        e.place(back)
        e.far.place(far)
        slow.emit(e.far)
        e.far.jump(back)
    else:                                // short or common: stay here and jump over it
        over = e.new_label()
        e.jump_if_clear(reg, over)
        slow.emit(e)
        e.place(over)
// timed for 3 instructions: 0.99 to 1.7x if never needed, 1.1 to 3.9x at 10%, 1.5 to 8.2x at 50%,
// 2.3 to 18x at 90%; long and rare paths were not timed
```

## dolphin-294 — Encode small constants in the instruction instead of materialising them

### Generic form
Before:
```text
c = vector filled with 0
s = less_than(x, c)
d = vector filled with 0x80
r = s | d
```
After:
```text
s = less_than_immediate(x, 0)
r = or_immediate(s, 0x80)
```

## dolphin-296 — Pick the codec for the direction that is latency-critical

### Generic form
Before:
```text
function pack_asset(data):
    return best_ratio_codec(data)        // unpacked at each start, while the user waits
```
After:
```text
function pack_asset(data, codecs, reads, link):     // measured once for each kind of data
    best = none
    for c in codecs:
        p = c.pack(data)
        t = reads * (len(p) / link + c.unpack_time(p))       // packing is not counted: it happens
        if best == none or t < best_time:                    // once, on another machine
            best = {codec: c.name, data: p}
            best_time = t
    return best
// timed, 1 MB of JSON lines: zstd 19 unpacks in 0.9 ms, brotli 11 in 1.7; brotli is 6% smaller, so
// zstd 19 wins at 1 MB per ms and brotli on slow links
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

## dolphin-299 — Track known constants separately from where values live

### Generic form
Before:
```text
function set_const(c, g, value):         // one place for each guest register
    c.at[g] = {kind: "const", value: value}
function to_register(out, c, g):
    s = c.free
    c.free += 1
    if c.at[g].kind == "const":
        append(out, ["set", s, c.at[g].value])
    else:
        append(out, ["load", s, g])
    c.at[g] = {kind: "register", slot: s}    // from here on the value is no longer known
    return s
function known_value(c, g):
    if c.at[g].kind == "const":
        return c.at[g].value
    return none
```
After:
```text
function set_const(c, g, value):
    c.at[g] = {kind: "memory"}
    c.value[g] = value                   // a fact of its own; every other write sets it to none
function to_register(out, c, g):
    s = c.free
    c.free += 1
    if c.value[g] != none:
        append(out, ["set", s, c.value[g]])
    else:
        append(out, ["load", s, g])
    c.at[g] = {kind: "register", slot: s}
    return s
function known_value(c, g):              // may answer where the version before had forgotten
    return c.value[g]
// timed with constant folding as a whole: 1.1 to 1.2x faster, 0.98 to 1.05x with 400 blocks
```

## dolphin-300 — Coalesce adjacent OS mappings into one call

### Generic form
Before:
```text
function map_pages(table):               // table[i]: page of the file that belongs at place i, or none
    for i in 0..len(table):
        if table[i] != none:
            map_view(i, table[i], 1)     // a system call for each page
```
After:
```text
function map_pages(table):
    i = 0
    while i < len(table):
        if table[i] == none:
            i += 1
            continue
        n = 1
        while i + n < len(table) and table[i + n] == table[i] + n:
            n += 1                       // follows directly in the file as well
        map_view(i, table[i], n)
        i += n
// counted, tables with runs of 1 to 64 pages: 32x fewer calls
// some systems can only remove a view as a whole: keep the list of runs for that
```

## dolphin-302 — Iterate the small collection and probe the large one

### Generic form
Before:
```text
function f(container, keys):         // remove N keys from an ordered container of M
    for x in [x for x in container]:       // visits all M entries
        if x in keys: container.remove(x)
```
After:
```text
function f(container, keys):
    for x in keys:                         // N lookups of O(log M)
        if container.has(x): container.remove(x)
// 50x with 1000 keys against 100k entries
// slower once N is about half of M (0.5-0.9x): then walk the large side
```

## dolphin-303 — Store contiguous runs as intervals, not individual elements

### Generic form
Before:
```text
function f(runs, queries):           // set of integers added as runs [s, e)
    members = ordered_tree()
    for (s, e) in runs:
        for x in s..e: members.insert(x)
    return [members.has(x) for x in queries]
```
After:
```text
function f(runs, queries):
    end = ordered_map()                    // start -> end of disjoint runs
    for (s, e) in runs:
        a = end.last_at_most(e)
        while a is not none and end[a] >= s:     // overlaps or touches: merge
            s = min(s, a);  e = max(e, end[a]);  end.pop(a)
            a = end.last_at_most(e)
        end[s] = e
    return [covered(end, x) for x in queries]
function covered(end, x):
    a = end.last_at_most(x)
    return a is not none and x < end[a]
// 3-5x with runs of 64, 1.5x with runs of 4, slower (0.5-0.6x) with isolated values
// at 100k values in runs of 4 a plain hash set was 3x faster still
```

## dolphin-304 — Null object instead of null checks

### Generic form
Before:
```text
for o in objects:
    if o.listener != null: o.listener.notify(o)
```
After:
```text
class Nothing: function notify(o): return
NOTHING = new Nothing                     // shared, stateless
// every place that would store null stores NOTHING
for o in objects:
    o.listener.notify(o)                  // always valid
// slower where null is common: 0.2x with no listener set, 0.3x at random halves
// all listeners set: 0.75-1.1x. It is for simpler code and safety, not for speed
```

## dolphin-306 — Bit-pack cache keys

### Generic form
Before:
```text
function same_key(a, b):             // ten small fields, 4 bytes each: 40 bytes hashed and compared
    for i in 0..10:
        if a[i] != b[i]: return false
    return true
```
After:
```text
function pack(fields):               // every field fits in 6 bits: 60 bits in one 64-bit word
    k = 0
    for i in 0..10: k = k | (fields[i] << (6 * i))
    return k
function same_key(a, b):             // a and b are packed; hash the word the same way
    return a == b
// hash lookup: 3-5x with packed keys, 1.6-2.5x when each lookup packs its key first
// a field that outgrows its 6 bits silently aliases other keys: check the range when packing
```

## dolphin-307 — Process several packed fields with one masked operation (SWAR)

### Generic form
Before:
```text
function to_rgb888(c):                       // c: 5-6-5 bits, stored big-endian
    c = swap_bytes(c)
    r = c >> 11; g = (c >> 5) & 63; b = c & 31
    r = (r << 3) | (r >> 2)
    g = (g << 2) | (g >> 4)
    b = (b << 3) | (b >> 2)
    return r | (g << 8) | (b << 16)
```
After:
```text
function to_rgb888(c):                       // no swap: red is already in place
    rb = (c & 0xf8) | ((c & 0x1f00) << 11)   // red at bit 3, blue at bit 19
    rb = (rb | (rb >> 5)) & 0xff00ff         // both widened at once
    g = ((c & 7) << 5) | ((c & 0xe000) >> 11)
    return rb | ((g | (g >> 6)) << 8)
// 1.4x per pixel in a loop with 128-bit vectors, 0.92x with wider ones
// it pays where one pixel is converted at a time, inside code that cannot be vectorised
```

## dolphin-309 — Narrow an over-broad invalidation heuristic

### Generic form
Before:
```text
function on_event(c, kind, from, to):    // drop all, to be safe
    c.map = {}
```
After:
```text
function on_event(c, kind, from, to):
    if kind != CODE_CHANGED and kind != MAPPING_CHANGED:
        return                           // these cannot make an entry wrong
    for b in floor(from / BLOCK)..=floor((to - 1) / BLOCK):    // from < to
        for key in take_all(c.by_block, b):
            remove_key(c.map, key)
// simulated, a third of the events concern the code: 5,405 instead of 19,209 entries built again,
// none of them out of date
// an event that is left out wrongly gives old results: keep a switch for the old way and compare
```

## dolphin-310 — Zero memory with the widest store the CPU has

### Generic form
Before:
```text
function clear_line(p):                      // 32 bytes, aligned
    store_16_bytes(p, 0, zero)
    store_16_bytes(p, 16, zero)
```
After:
```text
function clear_line(p):
    store_32_bytes(p, 0, zero)
    leave_wide_vector_mode()                 // only if older 128-bit code can follow
// 0.92-1.0x for one line that is in the cache: the gain is code size
// test for the CPU feature once, when the code is generated or the variant is chosen
```

## dolphin-311 — One container entry per owner, not one per item

### Generic form
Before:
```text
tree = ordered_map()                         // key: (owner, index)
function add(owner, i, rec): tree.insert((owner, i), rec)
function drop_owner(owner):
    for key in tree.keys_between((owner, 0), (owner + 1, 0)): tree.remove(key)
```
After:
```text
tree = ordered_map()                         // key: owner, value: list of records
function add(owner, rec): tree.get_or_insert(owner, []).append(rec)
function drop_owner(owner): tree.remove(owner)
// 2.5-2.9x with 4 records per owner, 6.2x with 20, 1.0-1.1x with one
// finding one record inside an owner is a scan of its list
```

## dolphin-312 — Pass the cheap handle, build the expensive object only on the slow path

### Generic form
Before:
```text
function load(regs, slot, bound):
    d = describe(regs[slot])                 // decodes sizes, formats and mip levels
    if bound[slot] != none:
        return bound[slot]
    bound[slot] = lookup(d)
    return bound[slot]
```
After:
```text
function load(regs, slot, bound):
    if bound[slot] != none:
        return bound[slot]
    bound[slot] = lookup(describe(regs[slot]))
    return bound[slot]
// 4-5x per call when the slot is already bound; same cost when it is not
```

## dolphin-315 — Process whole blocks straight from the input buffer

### Generic form
Before:
```text
for byte in input:
    block[fill] = byte
    fill += 1
    if fill == 64:
        process(block)
        fill = 0
```
After:
```text
if fill > 0:
    top up block with a block copy; advance pos and fill
    if fill < 64: return                # input used up, keep the partial block
    process(block)
while remaining >= 64:
    process(input[pos .. pos + 64])     # in place, no copy
    pos += 64
copy the tail into block; fill = tail length
```

## dolphin-316 — Reuse values already in registers instead of rematerialising or allocating temporaries

### Generic form
Before:
```text
function emit_reverse_subtract(e, d, a, constant):       // d = constant - a
    t = e.temp()
    e.set(t, constant)
    e.subtract(t, t, a)
    e.copy(d, t)
    e.free(t)
```
After:
```text
function emit_reverse_subtract(e, d, a, constant):
    if d != a:
        e.set(d, constant)               // the target itself is the scratch register
        e.subtract(d, d, a)
        return
    t = e.temp()
    e.set(t, constant)
    e.subtract(d, t, a)
    e.free(t)
// counted: 2 instead of 3 instructions, and a temporary register only if d is a
```

## dolphin-318 — Build off-lock, then swap under the lock

### Generic form
Before:
```text
lock(rw)
table.clear()
for s in sources: table.insert(s.key, build(s))              // readers wait for all of it
unlock(rw)
```
After:
```text
fresh = new table
for s in sources: fresh.insert(s.key, build(s))              // no lock held
lock(rw)
swap(table, fresh)
unlock(rw)
destroy(fresh)                               // the old contents, also outside the lock
// longest wait of a reader, 20,000 entries: 8-9 us instead of 4,100-4,600 us
// the rebuild itself is no faster, and both tables exist for a while
// updates made to table during the build are lost: let one thread rebuild, or replay them
```

## dolphin-323 — Classify by decoded fields, not by comparing names

### Generic form
Before:
```text
load_names = ["lwz", "lwzu", "lwzx", "lfs", "lfd", "psq_l"]
function count_loads(ops, name_of):
    n = 0
    for op in ops:
        for name in load_names:
            if name_of[op] == name:          // a string compare per candidate
                n += 1
                break
    return n
```
After:
```text
LOAD = 1
function count_loads(ops, class_of):         // class_of[op] is a field of the decoded entry
    n = 0
    for op in ops:
        if class_of[op] == LOAD: n += 1
    return n
// 13-14x for a class of six names
// 1.6x at best without wide vectors when one compare against a name of another length decides it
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

## dolphin-326 — Let other threads post to a single-threaded structure through a side queue

### Generic form
Before:
```text
function schedule(events, time, what):       // from any thread
    lock(events.mutex)
    heap_push(events.heap, time, what)
    unlock(events.mutex)
function next_event(events, now):            // owner, in its hot loop
    lock(events.mutex)
    e = heap_pop_due(events.heap, now)
    unlock(events.mutex)
    return e
```
After:
```text
function schedule_from_other(events, time, what):
    lock(events.mutex)
    append(events.inbox, {time: time, what: what})
    store_release(events.has_inbox, 1)
    unlock(events.mutex)
function next_event(events, now):            // owner: the only thread that touches the heap
    if load_acquire(events.has_inbox) == 1:
        lock(events.mutex)
        batch = events.inbox
        events.inbox = []
        store_release(events.has_inbox, 0)
        unlock(events.mutex)
        for e in batch:
            heap_push(events.heap, e.time, e.what)
    return heap_pop_due(events.heap, now)    // none if nothing is due; the owner pushes directly
// 8x per check when nothing is due (3 ns -> 0.4 ns)
// an event from another thread is seen at the owner's next check, not at once
```

## dolphin-330 — Spill choice by a cheap cost score with bounded lookahead

### Generic form
Before:
```text
function pick_victim(slots, block, i):   // no slot is free; skips those of instruction i
    v = none
    for s in slots:
        if s.used != i and (v == none or s.used < v.used):
            v = s
    return v
```
After:
```text
function pick_victim(slots, block, i):
    v = none
    best = INFINITY
    for s in slots:
        if s.used != i:
            c = cost(s, block, i)
            if c < best:
                best = c
                v = s
    return v
function cost(s, block, i):
    c = 0
    if s.dirty:
        c = STORE_COST                   // must be written back; e.g. 8
    for k in 1..=LOOK:                   // LOOK: e.g. 16; the time stays linear in long blocks
        if i + k >= len(block):
            return c
        if contains(block[i + k].reads, s.reg):
            return c + LOOK + 1 - k      // read soon: it would have to be loaded again
        if contains(block[i + k].writes, s.reg):
            return 0                     // the old value is dead: neither store nor load
    return c
// counted, blocks of 40 instructions, 6 registers for 16 guest registers: 26.5 loads and stores,
// against 36.6 for "used longest ago" and 29.2 for "fewest uses left" (melonds-058)
// all three drop a dead value without a store (ppsspp-130)
```

## dolphin-334 — Describe handlers as data so a code generator can inline the simple ones

### Generic form
Before:
```text
function read_register(dev, addr):       // called by the generated code, also for a plain field
    return dev.handlers[addr](addr)
```
After:
```text
function emit_read(c, dev, addr):        // addr is known when the code is generated
    h = dev.handlers[addr]               // described as data, not only as a function
    if h.kind == CONSTANT:
        emit("load constant", h.value)
    else if h.kind == FIELD:
        emit("load field", h.place)
        if h.mask != ALL_ONES:
            emit("and", h.mask)
    else:
        emit("call", h.function, addr)
// counted, a device where 7 of 10 registers are constants or fields: 3.3x fewer calls
```

## dolphin-335 — Self-replacing function pointer for runtime CPU dispatch, plus a sampled hash

### Generic form
Before:
```text
function hash(data):
    if cpu_has("crc"): return hash_crc(data)     // asks the CPU at each call
    return hash_portable(data)
```
After:
```text
hash_impl = resolve_hash                     // a function pointer, atomic
function resolve_hash(data):                 // runs on the first call only
    if cpu_has("crc"): hash_impl = hash_crc
    else: hash_impl = hash_portable
    return hash_impl(data)
function hash(data):
    return hash_impl(data)                   // one load, one indirect call
// 66-92x when each call runs the CPU identification instruction (150-450 ns here) before 7 ns of work
// a detection result kept in a global flag is nearly as fast as the pointer
// two threads may both resolve: harmless, they store the same value
```

## dolphin-339 — Template the decoder on its callback so handlers inline

### Generic form
Before:
```text
function run(b, handler):
    for i in 0..length(b) step 2:
        if b[i] == 0:
            handler.reg(b[i + 1])        // a call through a table of functions
        else:
            handler.draw(b[i + 1])
```
After:
```text
function make_run(H):                    // done by the compiler, once for each handler type
    return (b, h) => run_with(H, b, h)   // both bodies stand inside the loop
function run_with(H, b, h):
    for i in 0..length(b) step 2:
        if b[i] == 0:
            H.reg(h, b[i + 1])
        else:
            H.draw(h, b[i + 1])
// timed: alone 1.02 to 1.26x faster, because each field was still read by a call through a table; together
// with a reader that is a plain pointer 1.6 to 2.6x on top of that reader's gain
```
