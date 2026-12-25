# Before/after examples for h2o cards (76 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## h2o-NNN /{p=1;print;next} /^## /{p=0} p' h2o.md

## h2o-002 — Intern well-known strings once, then compare by identity

### Generic form
Before:
```text
function route(headers, tests):              // tests: the names the handlers ask for
    n = 0
    for h in headers:
        for t in tests:
            if h == t: n += 1                // a string compare
    return n
```
After:
```text
id_of = new_map()                            // every known name, filled once at startup
function intern(name):                       // at the input boundary; -1 when unknown
    id = id_of.get(name)
    return if id == null then -1 else id
function route(header_ids, test_ids):
    n = 0
    for h in header_ids:
        for t in test_ids:
            if h == t: n += 1
    return n
// 4.5x (26x with wide vectors) for 5 tests per header once the ids exist
// 0.1x at 1 test per header, 0.3x at 5 and 0.8-1.1x at 20 when a hash map makes the id first
// so intern only where the parser finds the id anyway or the name is tested often
```

## h2o-005 — Replace expensive arithmetic with cheaper exact or approximate forms

### Generic form
Before:
```text
function level(size, max_level):             // size of at least 1
    n = 0
    while size > 1:
        size = size >> 1
        n += 1
    return min(n, max_level)
```
After:
```text
function level(size, max_level):
    return min(bit_length(size) - 1, max_level)     // one instruction, no loop
// 19x, and 119x where the compiler turned the bit scan into vector code
// integer threshold in place of a floating-point probability test: 1.2-1.4x
```

## h2o-006 — Pick the timer structure from the timeout distribution

### Generic form
Before:
```text
function set_timeout(l, c):              // every connection waits the same DURATION
    c.due = l.now + DURATION
function expire_due(l):                  // once per tick
    for c in l.connections:              // looks at all of them
        if c.due <= l.now:
            c.due = NEVER
            expire(c)
```
After:
```text
// one DURATION >= 1 for all; other durations need a list of their own or a timer wheel
// l.waiting is linked through the connections, so remove takes constant time
function set_timeout(l, c):
    if c.linked: remove(l.waiting, c)
    c.due = l.now + DURATION
    append(l.waiting, c)                 // the latest is last: always sorted
    c.linked = true
function expire_due(l):                  // the order of expiry may differ within a tick
    while l.waiting is not empty and first(l.waiting).due <= l.now:
        c = remove_first(l.waiting)      // detached before the callback
        c.linked = false
        expire(c)
```

## h2o-008 — Dictionary-code repetitive keys, with a bounded table and selective admission

### Generic form
Before:
```text
function encode(fields, out):
    for f in fields: out.append({name: f.name, value: f.value})          // all the text, every time
```
After:
```text
// table: 32 places at first null, next = 0; the decoder fills the same table in the same order
function encode(fields, out):
    for f in fields:
        i = 0
        while i < 32 and not equals(table[i], f): i += 1
        if i < 32: out.append({i: i})        // one byte
        else if likely_to_repeat(f):
            out.append({name: f.name, value: f.value, at: next})
            table[next] = f
            next = (next + 1) % 32
        else: out.append({name: f.name, value: f.value})
// 12 fields per message: 32 times fewer bytes when all values repeat, 1.2 times when only 2 of 12 do
// encoding takes 2.6x the time of a plain copy, 7-11x when the search finds nothing: keep changing values out
// both ends must agree on the table size; a lost message breaks the decoder
```

## h2o-009 — Decode bit streams with precomputed state tables, and fold validation into the lookup

### Generic form
Before:
```text
node = root
while output not full:
    node = child[node][read_one_bit()]
    if node is leaf:
        emit(symbol[node]); node = root
```
After:
```text
# built once: entry = simulate 4 bits from each tree node
state = root
while output not full:
    byte = next_byte()
    for nibble in [byte >> 4, byte & 15]:
        e = table[state][nibble]
        store e.symbols at out             # fixed-size store
        out += e.count
        state = e.next_state
```

## h2o-011 — Summarize a large set as a compact probabilistic digest

### Generic form
Before:
```text
function digest(keys):
    return copy(keys)                        // 40 bytes each
function has(d, key):
    return binary_search(d, key)
```
After:
```text
// answers "maybe" for 1 in 128 keys that are not in the set; n: number of keys
function digest(keys):
    h = []
    for k in keys: h.append(hash(k) % (n * 128))
    sort(h)
    before = 0
    for x in h:                              // n values in increasing order: small differences
        d = x - before
        write_ones(d >> 7)
        write_bits(0, 1)
        write_bits(d & 127, 7)
        before = x
function has(values, key):                   // values: decoded once into a sorted array
    return binary_search(values, hash(key) % (n * 128))
// 1,000 keys: 1,067 bytes against 4,000 for 32-bit hashes and 40,000 for the names; 0.79% false positives
// n goes along with it. Use it only where a wrong "yes" is harmless
```

## h2o-013 — Keep interval sets in a B+-tree with an inline first leaf and an append fast path

### Generic form
Before:
```text
function add(ranges, a, b):                  // a sorted array; [a, b) does not overlap what is there
    i = first_from(ranges, a)
    joins_right = i < len(ranges) and ranges[i][0] == b
    if i > 0 and ranges[i - 1][1] == a:
        ranges[i - 1][1] = if joins_right then ranges[i][1] else b
        if joins_right: remove_at(ranges, i)
    else if joins_right: ranges[i][0] = a
    else: insert_at(ranges, i, [a, b])       // late data shifts everything behind it
```
After:
```text
function add(s, a, b):                       // s.last: the highest range, kept beside the tree
    if a == s.last[1]: s.last[1] = b         // data in order ends here
    else if a > s.last[1]:
        if s.last[1] > s.last[0]: s.tree.set(s.last[0], s.last[1])
        s.last = [a, b]
    else:
        p = s.tree.last_before(a)            // [start, end] or nothing
        if p != null and p[1] == a: a = p[0]
        if b == s.last[0]:
            s.tree.remove(a)
            s.last[0] = a
        else:
            e = s.tree.take(b)               // end of the range that starts at b, removed
            s.tree.set(a, if e == null then b else e)
// 1.8x for 2,000 pieces in order, 1.4-1.5x with every second one late
// a tree without the kept last range: 0.35x in order, 0.9-1.0x otherwise. Start with last = [0, 0]
```

## h2o-016 — Generate output only when the consumer can take it

### Generic form
Before:
```text
function send_file(conn, file):
    while true:
        block = read_block(file)
        if len(block) == 0:
            break
        append(conn.out, pack(block))    // a slow receiver: the whole file waits in memory
    flush_some(conn)
```
After:
```text
function on_writable(conn, file):        // called when the socket takes data, also at the start
    while true:
        if conn.block == none:
            block = read_block(file)
            if len(block) == 0:
                close_when_sent(conn)
                return
            conn.block = pack(block)     // at most one block is ready ahead
        n = write_some(conn, conn.block)
        if n < len(conn.block):
            conn.block = slice(conn.block, n, len(conn.block))
            return                       // full: the next call goes on from here
        conn.block = none
// counted: never more than 8 bytes held for a slow receiver, instead of the whole file (95 here);
// nothing is packed for one that leaves
// a receiver that is always ready may see gaps while the next block is read: keep a few blocks
// ahead for it
```

## h2o-017 — Bypass layers that would pass data through unchanged

### Generic form
Before:
```text
function send(stages, data):
    for s in stages:
        data = s.run(data)                   // an idle stage still copies every byte
    return data
```
After:
```text
function prepare(stages, request):           // once per request
    active = []
    for s in stages:
        if s.would_change(request):          // in doubt, the answer is yes
            append(active, s)
    return active
function send(active, data):
    for s in active:
        data = s.run(data)
    return data                              // no active stage: the producer's own buffer
// 100 bytes through 3 idle stages: 13 ns -> 1 ns; 64 KB: 3 us -> 1 ns
// a wrong "no" silently drops compression or a security header
```

## h2o-020 — Do not rediscover what the code already knows

### Generic form
Before:
```text
write_format(out, "HTTP/1.1 {} OK\r\nContent-Length: {}\r\n\r\n", status, length)
```
After:
```text
out.append("HTTP/1.1 ")                      // a copy of known length
append_decimal(out, status)
out.append(" OK\r\nContent-Length: ")
append_decimal(out, length)
out.append("\r\n\r\n")
// 2.1-2.2x for a head of about 40 bytes, against a formatter that was parsed at compile time
// a formatter that reads its pattern at run time loses more
```

## h2o-021 — Make repeatable actions idempotent with a cheap membership check

### Generic form
Before:
```text
function request(s, id):                     // the action has the same effect every time
    s.result[id] = perform(id)
```
After:
```text
function request(s, id):                     // ids are small integers
    if s.done[id]: return                    // one bit per id
    s.done[id] = true
    s.result[id] = perform(id)
// 512 requests for an action of about 200 ns: 95x with 4 distinct ids, 8x with 64
// a tie when every id is new; clear the bit when the result expires, and bound the set
```

## h2o-022 — Coalesce small writes into one flush per loop turn, but flush at once when idle

### Generic form
Before:
```text
for packet in packets:
    write(buffer, packet)
    flush(buffer)                        # one syscall per packet
log: write(color_code); write(text); write(reset_code)
```
After:
```text
for packet in packets:
    write(buffer, packet)                # flushes itself when full
flush(buffer) at end or when the caller requests low latency
log: if text is empty: return; write(color_code + text + reset_code)
```

## h2o-023 — Accumulate control-plane changes and reconcile them once

### Generic form
Before:
```text
function set_interest(l, fd, events):
    kernel_set(l, fd, events)            // on for a write that is done a moment later, then off
```
After:
```text
function set_interest(l, fd, events):
    l.wanted[fd] = events
    l.changed[fd] = true
function wait_for_events(l):
    for fd in take_keys(l.changed):
        if l.wanted[fd] != l.set[fd]:
            kernel_set(l, fd, l.wanted[fd])
            l.set[fd] = l.wanted[fd]
    return kernel_wait(l)
function on_close(l, fd):                // the number may be given out again at once
    remove_key(l.wanted, fd)
    remove_key(l.changed, fd)
    remove_key(l.set, fd)
// counted: 3,748 instead of 30,555 system calls, with the same state before each wait
// do on_close before the descriptor is really closed
```

## h2o-024 — Make each call into a per-call-cost API do as much work as possible

### Generic form
Before:
```text
function send_body(conn, body):
    for at in 0..len(body) step 4096:
        write(conn, slice(body, at, min(at + 4096, len(body))))
```
After:
```text
function send_body(conn, parts):         // parts: head, body, end, wherever they lie
    i = 0
    skip = 0                             // bytes of parts[i] that are sent already
    while i < len(parts):
        n = write_many(conn, parts, i, skip)    // one call for all; may take only a part
        while i < len(parts) and n >= len(parts[i]) - skip:
            n -= len(parts[i]) - skip
            skip = 0
            i += 1
        skip += n
// timed, 64 KB behind a call that costs 1.4 us: 4 KB pieces take 16 calls instead of one; small
// records in one buffer 83x (200 bytes) and 300x (20 bytes) faster than a call for each
// with 9,000 bytes per call the gain is down to 3x: beyond 64 KB it does not matter
```

## h2o-025 — Switch strategies at a measured break-even size

### Generic form
Before:
```text
checksum(p, n): return wide_parallel(p, n)     # set-up + merge every time
```
After:
```text
checksum(p, n):
    if n < 256:  return simple_loop(p, n)      # inline, no dispatch
    if n < 1024: return three_streams(p, n)
    return wide_parallel(p, n)
```

## h2o-027 — Group a received batch by destination before dispatching

### Generic form
Before:
```text
function dispatch(table, batch):             // batch of (connection id, item)
    for (id, item) in batch:
        c = table.get(id)
        c.receive(item)
```
After:
```text
function dispatch(table, batch):
    i = 0
    while i < len(batch):
        id = batch[i].id
        c = table.get(id)
        while i < len(batch) and batch[i].id == id:
            c.receive(batch[i].item)
            i += 1
// 2.4-2.9x with runs of 8 items per connection, 4.3-4.8x with runs of 64
// loses (0.65x) when neighbours never share a connection and the lookup is a cheap in-memory hash
```

## h2o-035 — Track in-flight items in an append-only chain of fixed-size blocks of tagged records

### Generic form
Before:
```text
function on_send(sent, packet, frames):
    list = []
    for f in frames:
        append(list, new_object(f))          // one allocation per frame
    sent[packet] = list                      // map: packet number -> its frames
function on_acked(sent, packet, on_frame):
    for f in sent[packet]:
        on_frame(f)
    remove(sent, packet)
```
After:
```text
function on_send(sent, packet, frames):      // sent: {blocks, position}; packets arrive in order
    for f in frames:
        n = len(sent.blocks)
        if n == 0 or len(sent.blocks[n - 1]) == BLOCK:
            append(sent.blocks, [])          // memory for BLOCK records at once
            n += 1
        append(sent.blocks[n - 1], {packet: packet, frame: f})
function on_acked(sent, packet, on_frame):   // here: acknowledged in the order of sending
    while len(sent.blocks) > 0 and sent.position < len(sent.blocks[0]):
        r = sent.blocks[0][sent.position]
        if r.packet != packet:
            return
        on_frame(r.frame)
        sent.position += 1
        if sent.position == BLOCK:
            pop_front(sent.blocks)           // the complete block is free
            sent.position = 0
// 5.6x for 1,000 packets of 3 records; finding a packet in the middle is a linear walk
```

## h2o-036 — Size each record to its variant, not to the largest member of the union

### Generic form
Before:
```text
function submit(ring, cmd):                  // cmd: a union as large as its largest member
    store_bytes(ring, ring.tail, cmd.bytes, 0, 256)
    ring.tail += 256
```
After:
```text
SIZE_OF = [16, 24, 256]                      // bytes used by each kind, tag included
function submit(ring, cmd):
    n = SIZE_OF[cmd.kind]
    store_bytes(ring, ring.tail, cmd.bytes, 0, n)
    ring.tail += (n + 7) & ~7                // the reader finds the next record the same way
// 3.5-4x for commands of 16 bytes in a union of 256
// the reader must check the kind before it uses the size; the ring wraps as before
```

## h2o-039 — Borrow instead of copying: pass slices and shared references, and copy only when the source is about to change

### Generic form
Before:
```text
for c in input:                        // byte by byte into a buffer
  if is_space(c):
    if token.length > 0: out.push(copy(token)); token.clear()
  else: token.append(c)
if token.length > 0: out.push(copy(token))
```
After:
```text
i = 0
while i < input.length:
  if is_space(input[i]): i += 1; continue
  start = i
  while i < input.length and not is_space(input[i]):
    i += 1
  out.push(view(input, start, i))      // bytes start..i, no copy
// tokens with quotes or escapes take a separate path that copies
```

## h2o-041 — Keep payload bytes out of userspace (sendfile, splice, MSG_ZEROCOPY), but only above a measured size threshold

### Generic form
Before:
```text
function send_file(s, f, n):
    kernel_send(s, f, 0, n)              // also for a file of 300 bytes
```
After:
```text
function send_file(s, f, n):
    if n < LIMIT:                        // measure it: 16 MB on this machine
        pos = 0
        while pos < n:
            b = read_at(f, pos, min(n - pos, 1 << 18))
            if len(b) == 0:
                return false             // the file got shorter: the length was promised already
            write(s, b)                  // the data is in the cache of the processor now
            pos += len(b)
        return true
    return kernel_send(s, f, 0, n) == n
// timed, cached file to a local socket on Windows: the call in the kernel is as fast up to 64 KB,
// 1.4-2.2x slower at 256 KB to 4 MB, 1.4-1.8x faster at 64 MB
```

## h2o-042 — Have producers write straight into the consumer's buffer, at the moment it is needed

### Generic form
Before:
```text
function send_frame(conn, producer):
    data = producer.read(MAX_FRAME)          // the producer fills a buffer of its own
    n = min(len(data), conn.window, len(conn.out) - conn.pos - 9)
    write_header(conn.out, conn.pos, n)
    copy_bytes(conn.out, conn.pos + 9, data, 0, n)
    producer.unread(len(data) - n)
    conn.pos += 9 + n
    conn.window -= n
```
After:
```text
function send_frame(conn, producer):
    room = min(MAX_FRAME, conn.window, len(conn.out) - conn.pos - 9)
    n = 0
    if room > 0:
        n = producer.read_into(conn.out, conn.pos + 9, room)     // decrypts or reads in place
    write_header(conn.out, conn.pos, n)
    conn.pos += 9 + n
    conn.window -= n
// 1.6-1.9x when producing costs about as much as a copy (16-256 KB), 1.0-1.3x for 1 KB
// callers make sure there is room for the 9-byte header
```

## h2o-043 — Reserve header space and fill in the length after the payload is written

### Generic form
Before:
```text
n = encode(payload, temp)
write_varint(out, n)
copy temp[0 .. n] to out                      // second pass over the payload
```
After:
```text
guess = varint_size(likely length)
n = encode(payload, out + guess)              // encode in place
if varint_size(n) != guess:
    move the payload to out + varint_size(n)  // rare
write_varint(out, n)
```

## h2o-046 — Size buffers from what you already know: per-use defaults, declared lengths, last capacity

### Generic form
Before:
```text
function read_body(conn):
    buf = buffer(64)                         // doubles again and again, copying each time
    while conn.has_data():
        append_bytes(buf, conn.next())
    return buf
```
After:
```text
function read_body(conn):
    want = 64
    if conn.declared_length != none:
        want = max(64, min(conn.declared_length, 1 << 20))   // the peer sent it: clamp
    buf = buffer(want)
    while conn.has_data():
        append_bytes(buf, conn.next())       // still grows if the declaration was wrong
    return buf
// 3x for 2 KB, about even for 60 KB, 4.5x for 1 MB
```

## h2o-047 — Recycle growable buffers through power-of-two size-class bins

### Generic form
Before:
```text
function acquire(size): return allocate(size)
function release(buf): free(buf)
```
After:
```text
free_list = lists(40)                // one per thread; class k holds buffers of 2^k bytes
function acquire(size):              // size is at least 1
    k = max(6, log2_ceil(size))      // at least 64 bytes; log2_ceil from count-leading-zeros
    if len(free_list[k]) > 0: return pop_last(free_list[k])
    return allocate(1 << k)
function release(buf):               // the capacity 2^k gives the class
    free_list[log2_ceil(len(buf))].append(buf)
// 95-126x when only the header is touched, 6.4-10x when the whole buffer is written
// up to twice the memory for each buffer, and the lists keep their peak: trim them when idle
```

## h2o-049 — Pool kernel-backed resources per thread, and prefill the pool at startup

### Generic form
Before:
```text
function open_pipe():
    return create_pipe()                 // system calls, and a lock on the table of files
function close_pipe(p):
    destroy_pipe(p)
```
After:
```text
function start(t):
    for i in 0..PREFILL:
        append(t.pipes, create_pipe())
function open_pipe(t):                   // t: this thread
    if len(t.pipes) > 0:
        return pop(t.pipes)
    return create_pipe()
function close_pipe(t, p):
    if p.bytes_inside == 0 and len(t.pipes) < KEEP:
        append(t.pipes, p)               // only an empty one: the next user would get the rest
    else:
        destroy_pipe(p)
// counted, up to 12 pipes in use, 2% closed with data inside: 46x fewer calls to create or
// destroy one
```

## h2o-050 — Represent unallocated buffers by a shared prototype and allocate on first use

### Generic form
Before:
```text
create():
    c.capacity = DEFAULT_CAPACITY
    c.data = allocate(DEFAULT_CAPACITY)
    c.count = 0
```
After:
```text
create():
    c.capacity = 0
    c.data = NULL
    c.count = 0
append(c, v):
    if c.count == c.capacity: grow(c, c.count + 1)
    c.data[c.count] = v
    c.count += 1
```

## h2o-053 — Grow a consume-from-front buffer by compacting first, and double only when it is genuinely full

### Generic form
Before:
```text
function reserve(b, n):              // always slides the live bytes to the front
    live = b.tail - b.head
    if live + n > b.cap: grow(b, max(b.cap * 2, live + n))
    else: copy(b.data, 0, b.data, b.head, live)
    b.head = 0; b.tail = live
```
After:
```text
function reserve(b, n):
    live = b.tail - b.head
    if b.cap - b.tail >= n: return             // it already fits after the tail
    if live * 2 <= b.cap and live + n <= b.cap:
        copy(b.data, 0, b.data, b.head, live)  // cheap: at most half full
    else: grow(b, max(b.cap * 2, live + n))    // copies the live bytes only
    b.head = 0; b.tail = live
// 1.2x with 100 live bytes, 18x with 60 KB live
// pointers into the buffer are invalid after either move
```

## h2o-054 — Touch each byte once: fuse copy with transform and pass large structs by reference

### Generic form
Before:
```text
copy(dst, src, n)
state = hash_update(state, src, n)     // reads the source again
```
After:
```text
for i in 0..n step B                   // tail handled byte by byte
    v = load_once(src + i)
    store(dst + i, v)
    state = absorb(state, v)
```

### Opus ee2506b2 2013-06-16 · `celt/bands.c` · `denormalise_bands`
Signal: a function that fills a temporary per-item array from another array, followed immediately by a single loop that only reads that temporary array.
Source: https://github.com/xiph/opus/commit/ee2506b2 (BSD-3-Clause)
Before:
```c
ALLOC(bandE, nbEBands*C, celt_ener);
log2Amp(mode, st->start, st->end, bandE, oldBandE, C);
/* inside log2Amp: */
for (;i<end;i++)
{
   opus_val16 lg = ADD16(oldEBands[i+c*m->nbEBands], SHL16((opus_val16)eMeans[i],6));
   eBands[i+c*m->nbEBands] = PSHR32(celt_exp2(lg),4);
}
denormalise_bands(mode, X, freq, bandE, st->start, effEnd, C, M);
/* inside denormalise_bands: */
opus_val32 g = SHR32(bandE[i+c*m->nbEBands],1);
```
After:
```c
denormalise_bands(mode, X, freq, oldBandE, st->start, effEnd, C, M);
/* inside denormalise_bands: */
lg = ADD16(bandLogE[i+c*m->nbEBands], SHL16((opus_val16)eMeans[i],6));
bandE = PSHR32(celt_exp2(lg),4);
g = SHR32(bandE,1);
```

### Opus a1079c2c 2021-07-08 · `dnn/vec_neon.h` · `sgemv_accum8x4`
Signal: a kernel that copies a float output array into a scaled integer temporary with a scalar loop, works on the temporary, then copies it back with another scalar loop.
Source: https://github.com/xiph/opus/commit/a1079c2c (BSD-3-Clause)
Before:
```c
int out[MAX_OUTPUTS];
for (i=0;i<rows;i++) out[i] = (int)floor(.5+SCALE*_out[i]);
for (i=0;i<rows;i+=8)
{
   int32x4_t acc0 = vld1q_s32(&out[i]);
   int32x4_t acc1 = vld1q_s32(&out[i+4]);
   /* ... dot-product loop ... */
   vst1q_s32(&out[i], acc0);
   vst1q_s32(&out[i+4], acc1);
}
for (i=0;i<rows;i++) _out[i] = SCALE_1*out[i];
```
After:
```c
const float32x4_t scale = vdupq_n_f32(SCALE);
const float32x4_t scale_1 = vdupq_n_f32(SCALE_1);
for (i=0;i<rows;i+=8)
{
   int32x4_t acc0 = vcvtnq_s32_f32(vmulq_f32(scale, vld1q_f32(&_out[i])));
   int32x4_t acc1 = vcvtnq_s32_f32(vmulq_f32(scale, vld1q_f32(&_out[i+4])));
   /* ... dot-product loop ... */
   vst1q_f32(&_out[i], vmulq_f32(scale_1, vcvtq_f32_s32(acc0)));
   vst1q_f32(&_out[i+4], vmulq_f32(scale_1, vcvtq_f32_s32(acc1)));
}
```

## h2o-055 — Let callers, the stack or static storage own objects the framework would otherwise allocate

### Generic form
Before:
```text
function read_async(file, n, done):
    r = allocate(REQUEST_SIZE)           // for each call
    r.file = file
    r.n = n
    r.done = done
    submit(r)
function on_complete(r):
    r.done(r)
    release(r)
```
After:
```text
function read_async(r, file, n, done):   // r: memory of the caller, for example a field of its
    r.file = file                        // connection; it must live and stay in place until done
    r.n = n
    r.done = done
    submit(r)
function on_complete(r):
    r.done(r)                            // may reuse or release r: do not touch it afterwards
// timed: 1.0-1.4 ns with memory of the caller, 22-24 ns with the Windows allocator, 1.4-1.6 ns with
// a list of free objects in each thread
```

## h2o-056 — Use a double buffer only when filling and sending overlap; collapse to one buffer when production is paced by completion

### Generic form
Before:
```text
function produced(piece):
    append(filling, piece)
    if is_empty(inflight):
        swap(filling, inflight)
        start_write(inflight)
function write_completed():
    clear(inflight)
    if not is_empty(filling):            // never true: nothing arrives during a write
        swap(filling, inflight)
        start_write(inflight)
    ask_for_more()
```
After:
```text
// the producer delivers only after ask_for_more(), one piece (not empty) for each call
function produced(piece):
    assert(not writing)                  // fails if the protocol ever lets the producer run ahead
    append(body, piece)
    writing = true
    start_write(body)
function write_completed():
    writing = false
    clear(body)
    ask_for_more()
```

## h2o-061 — Cache open file descriptors, metadata and failures for one event-loop iteration

### Generic form
Before:
```text
function serve(path):
    f = open_file(path)                  // also for a file that is missing, every time
    if f.error != none:
        return f.error
    r = answer(f, format_tag(status_of(f)))
    close_file(f)
    return r
```
After:
```text
function serve(c, path):                 // c.files: path -> entry, empty at the start of each round
    e = c.files[path]
    if e == none:
        e = {file: open_file(path), tag: none}    // failures are kept as well
        c.files[path] = e
    if e.file.error != none:
        return e.file.error
    if e.tag == none:
        e.tag = format_tag(status_of(e.file))
    return answer(e.file, e.tag)
function end_of_round(c):                // so no answer is older than the round
    for e in values(c.files):
        if e.file.error == none:
            release(e.file)              // closed when the last reader is done too
    c.files = {}
// timed, 200 files: 1.1x with 8 requests in a round, 1.5x with 64, 3.3x with 512; no gain with one
// keeping files longer and checking them now and then gains more (nginx-075 in the same test: 6x),
// but may answer with old content
```

## h2o-062 — Use one cache primitive for LRU, TTL, refcounted sharing and early refresh

### Generic form
Before:
```text
function get(c, key):
    e = c.map[key]
    if e == none or e.expires <= now():
        return none                      // at this moment for all callers at once
    return e.value
```
After:
```text
function get(c, key):                    // none: the caller fetches and calls set()
    e = c.map[key]
    if e == none or e.expires <= now():
        return none
    if e.expires - now() < EARLY and not e.asked:
        e.asked = true                   // one caller is sent for a new value, the others go on
        return none
    return e.value
function set(c, key, value):
    c.map[key] = {value: value, expires: now() + TTL, asked: false}
// timed, 8 threads, value good for 20 ms, a fetch takes 2 ms: 48 instead of 240 waits; simulated:
// 36 instead of 250 fetches
// if the one that was sent never comes back with a value, all miss when it expires; handing out the
// old value (nginx-073) leaves nobody waiting
```

## h2o-070 — Hoist bounds checks out of fixed-width fields and unroll the parse

### Generic form
Before:
```text
function seconds(s):                 // "HH:MM:SS"
    part = [0, 0, 0];  k = 0
    for i in 0..length(s):
        if s[i] == 58: k += 1        // ':'
        else if is_digit(s[i]): part[k] = part[k] * 10 + (s[i] - 48)
        else: return none
    return part[0] * 3600 + part[1] * 60 + part[2]
```
After:
```text
function seconds(s):
    if length(s) < 8: return none    // one length test for the whole field
    if s[2] != 58 or s[5] != 58: return none
    for i in [0, 1, 3, 4, 6, 7]:     // written out: six compares
        if not is_digit(s[i]): return none
    h = (s[0] - 48) * 10 + (s[1] - 48)
    m = (s[3] - 48) * 10 + (s[4] - 48)
    return h * 3600 + m * 60 + (s[6] - 48) * 10 + (s[7] - 48)
// 1.9-2.3x; accepts only two-digit fields
// a streaming caller must report "need more input", not "bad", when the text is short
```

## h2o-073 — Choose primitives that map onto hardware-accelerated instructions

### Generic form
Before:
```text
function shard(key, connection_id):          // keyed hash made of many add, rotate and xor steps
    return siphash(key, connection_id) % shard_count
```
After:
```text
function shard(key, connection_id):          // 16-byte id = one cipher block
    return low64(encrypt_block(key, connection_id)) % shard_count
// one AES block with hardware support: 3.5-4.4x over SipHash (2.6-4.2 ns)
// differs: other shard numbers. Keep a portable fallback, and keep the key secret
```

## h2o-074 — Fuse two independent passes so they run on different execution units at once

### Generic form
Before:
```text
function seal(key, data, out, n):            // n is a multiple of 64
    for i in 0..n step 64:
        encrypt_blocks(key, i, data, out)    // 4 cipher blocks: cipher unit
    h = 0
    for i in 0..n step 64:
        h = hash_blocks(h, out, i)           // second pass: another unit
    return h
```
After:
```text
function seal(key, data, out, n):            // n is a multiple of 64
    h = 0
    for i in 0..n step 64:
        encrypt_blocks(key, i, data, out)
        if i > 0: h = hash_blocks(h, out, i - 64)   // hash the previous group meanwhile
    if n > 0: h = hash_blocks(h, out, n - 64)
    return h
// AES counter mode plus CRC32C: 1.5-1.6x at 1 KB, 1.6-2x from 64 KB on; 1.03-1.09x for 64 bytes
// both steps must be inlined into one loop, and they must use different execution units
```

## h2o-075 — Defer modular reduction: accumulate unreduced products, reduce once per batch

### Generic form
Before:
```text
function dot_mod(a, b, p):           // values below p, p < 2^31
    s = 0
    for i in 0..length(a):
        s = (s + a[i] * b[i]) mod p  // one division per element
    return s
```
After:
```text
function dot_mod(a, b, p):
    lo = 0;  hi = 0                  // unsigned 64-bit
    for i in 0..length(a):
        q = a[i] * b[i]              // unsigned 64-bit product
        lo += q & 0xFFFFFFFF
        hi += q >> 32
    return ((hi << 32) + lo) mod p   // one reduction, in 128 bits
// lo and hi each hold 2^32 terms before they can overflow
// 5-20x; one 128-bit accumulator gave 6-14x
```

## h2o-076 — Use non-temporal stores for output the CPU will not read again, and pick the copy strategy by cache state

### Generic form
Before:
```text
// mem.store reads the 64-byte line first; mem.stream writes a full line of 16 values
for i in 0..len(v): mem.store(i, v[i] * 2)
```
After:
```text
i = 0
if len(v) >= LIMIT:                      // e.g. larger than the last cache level
    while i + 16 <= len(v):              // the target must be aligned to 64 bytes
        line = v.slice(i, i + 16).map(x => x * 2)
        mem.stream(i, line)
        i += 16
    mem.fence()                          // before other threads may see the data
while i < len(v):
    mem.store(i, v[i] * 2)
    i += 1
```

## h2o-077 — Over-read vector tails safely by checking the page boundary

### Generic form
Before:
```text
function load_tail(memory, at, n):           // the last n bytes, 0 <= n < 16, rest zero
    v = array(16, 0)
    for i in 0..n: v[i] = memory[at + i]
    return v
```
After:
```text
function load_tail(memory, at, n):
    if n > 0 and (at & 4095) <= 4080:        // 16 bytes from here stay on this page
        return and_bytes(load16(memory, at), first_bytes_mask(n))
    v = array(16, 0)
    for i in 0..n: v[i] = memory[at + i]
    return v
// 3.4-5.1x for tails of 0 to 15 bytes; a library copy of n bytes was slower than the loop (0.3-0.6x)
// memory checkers report the over-read: switch it off in such builds
```

## h2o-078 — Let a general library do setup, then move the bulk phase to a lean specialized engine

### Generic form
Before:
```text
function send(c, data):
    c.library.write(c.socket, data)      // complete, but copies each record and knows no fast paths
```
After:
```text
function on_handshake_done(c):           // the library has done the rare and difficult part; c.engine: none so far
    s = c.library.export_state()         // the keys and the number of the next record
    if s == none or not has(FAST_CIPHERS, s.cipher):
        return                           // the library goes on
    c.engine = make_engine(s)
    c.library.free()
    c.library = none
function send(c, data):
    if c.engine != none:
        c.engine.write(c.socket, data)   // encrypts straight into the buffer to be sent
    else:
        c.library.write(c.socket, data)
// counted: 1 instead of 2 passes over the data in a model with AES-GCM; the records are equal byte for byte
// one wrong field of the state breaks the connection: hand over only between two records
```

## h2o-080 — Replace a slow libm call on a hot path with a bounded-error polynomial

### Generic form
Before:
```text
function root(x):                     # Newton steps with divides
    r = max(x, 1)
    for k in 0..40: r = (r + x / r) / 2
    return r
```
After:
```text
# relative error up to 0.17 %, measured over [0.25, 1)
function root(x):                     # x is an integer below 2^31
    if x <= 0: return 0
    k = 0; t = x
    if t >= 65536: t = t >> 16; k += 8
    if t >= 256: t = t >> 8; k += 4
    if t >= 16: t = t >> 4; k += 2
    if t >= 4: k += 1
    k += 1
    m = x / pow(4, k)                 # a shift; 0.25 <= m < 1
    p = 0.22178 + m * (1.29227 + m * (-0.77070 + m * 0.25659))
    return p * pow(2, k)              # a shift
```

### Opus ef8115bd 2023-10-20 · `dnn/vec.h` · `tanh_approx`
Signal: A tanh/sigmoid helper that takes the absolute value, rounds x to a table index, reads a precomputed table and applies a derivative correction.
Source: https://github.com/xiph/opus/commit/ef8115bd (BSD-3-Clause)
Before:
```c
static inline float tanh_approx(float x)
{
    int i;
    float y, dy;
    float sign=1;
    if (x<0) { x=-x; sign=-1; }
    i = (int)floor(.5f+25*x);
    i = IMAX(0, IMIN(200, i));
    x -= .04f*i;
    y = tansig_table[i];
    dy = 1-y*y;
    y = y + x*dy*(1 - y*x);
    return sign*y;
}
```
After:
```c
#define fmadd(a, b, c) ((a)*(b)+(c))
static OPUS_INLINE float tanh_approx(float x)
{
    const float N0 = 952.52801514f, N1 = 96.39235687f, N2 = 0.60863042f;
    const float D0 = 952.72399902f, D1 = 413.36801147f, D2 = 11.88600922f;
    float X2, num, den;
    X2 = x*x;
    num = fmadd(fmadd(N2, X2, N1), X2, N0);
    den = fmadd(fmadd(D2, X2, D1), X2, D0);
    num = num*x/den;
    return MAX32(-1.f, MIN32(1.f, num));
}
```

### Opus 51231750 2014-01-29 · `celt/entcode.c` · `ec_tell_frac`
Signal: a loop that repeatedly squares a normalised mantissa to extract fractional log2 bits one at a time, when only 2-3 fractional bits are required.
Source: https://github.com/xiph/opus/commit/51231750 (BSD-3-Clause)
Before:
```c
nbits=_this->nbits_total<<BITRES;
l=EC_ILOG(_this->rng);
r=_this->rng>>(l-16);
for(i=BITRES;i-->0;){
  int b;
  r=r*r>>15;
  b=(int)(r>>16);
  l=l<<1|b;
  r>>=b;
}
return nbits-l;
```
After:
```c
static const unsigned correction[8] =
  {35733, 38967, 42495, 46340,
   50535, 55109, 60097, 65535};
nbits=_this->nbits_total<<BITRES;
l=EC_ILOG(_this->rng);
r=_this->rng>>(l-16);
b = (r>>12)-8;
b += r>correction[b];
l = (l<<3)+b;
return nbits-l;
```

### Opus b15b30ce 2012-07-04 · `src/analysis.c` · `fast_atan2f`
Signal: a per-bin or per-sample loop calling the standard library `atan2` to obtain a phase angle that is only used for a heuristic estimate.
Source: https://github.com/xiph/opus/commit/b15b30ce (BSD-3-Clause)
Before:
```c
for (i=1;i<N2;i++)
{
   /* ... */
   angle = (.5/M_PI)*atan2(X1i, X1r);
   d_angle = angle - A[i];
   /* ... */
   angle2 = (.5/M_PI)*atan2(X2i, X2r);
   /* ... */
}
```
After:
```c
#define cA 0.43157974f
#define cB 0.67848403f
#define cC 0.08595542f
#define cE (M_PI/2)
static inline float fast_atan2f(float y, float x) {
   float x2 = x*x, y2 = y*y;
   if(x2<y2){
      float den = (y2 + cB*x2) * (y2 + cC*x2);
      return -x*y*(y2 + cA*x2) / den + copysignf(cE,y);
   }else{
      float den = (x2 + cB*y2) * (x2 + cC*y2);
      return  x*y*(x2 + cA*y2) / den + copysignf(cE,y) - copysignf(cE,x*y);
   }
}
/* ... */
   angle = (.5/M_PI)*fast_atan2f(X1i, X1r);
   angle2 = (.5/M_PI)*fast_atan2f(X2i, X2r);
```

## h2o-087 — Version-stamped thread-local copies of read-mostly shared state

### Generic form
Before:
```text
read: lock(m); v = shared_config; unlock(m); use(v)
```
After:
```text
read:
    if load_acquire(version) != my_version:
        lock(m)
        my_copy = shared_config;  my_version = version
        unlock(m)
    use(my_copy)
write:
    lock(m);  shared_config = new;  add_release(version, 1);  unlock(m)
```

## h2o-089 — Offload CPU-heavy operations asynchronously over a pipelined channel

### Generic form
Before:
```text
function sign(helper, data):
    helper.socket.write(data)
    return helper.socket.read()          // all other connections of this thread wait
```
After:
```text
function sign(helper, data, done):       // helper.waiting and helper.later: empty at the start
    if length(helper.waiting) >= 64:     // more would not fit into the socket in one piece
        append(helper.later, [data, done])
        return
    append(helper.waiting, done)
    helper.socket.write(data)
function on_answer(helper, answer):      // answers come in the order of the questions
    done = helper.waiting.shift()
    if length(helper.later) > 0:
        next = helper.later.shift()
        append(helper.waiting, next[1])
        helper.socket.write(next[0])
    done(answer)
function on_helper_gone(helper):
    all = helper.waiting.concat(map(helper.later, x => x[1]))
    helper.waiting, helper.later = [], []
    for done in all:
        done(none)                       // the handshake fails; do not let it hang
// simulated for 1,000 signatures of 1 ms: the thread waits 0 instead of 1,000 ms
```

## h2o-092 — Encode the owner (thread, node) in server-issued IDs for stateless forwarding

### Generic form
Before:
```text
function owner_of(table, id):
    lock(table.mutex)                        // shared by all threads
    t = get(table.owner, id)
    unlock(table.mutex)
    return t                                 // none if unknown
```
After:
```text
function new_id(me, serial):                 // me: thread number, below 256
    return encrypt((serial * 256) + me)      // a secret block cipher over the whole id
function owner_of(id, threads):
    t = decrypt(id) % 256
    if t >= threads:
        return none                          // not ours, or forged
    return t                                 // only the owner looks the connection up
// 1.6-1.9x with one thread, 30x with eight that shared one locked table; a cipher of 8 cheap rounds
// without encryption, clients could choose the thread that they load
```

## h2o-096 — Run the most recently readied work first (LIFO) for cache locality

### Generic form
Before:
```text
function run_ready(q):                       // q.items: ready connections, oldest first
    n = len(q.items)
    for i in 0..n:
        handle(pop_front(q.items))           // touched longest ago: out of the cache by now
```
After:
```text
function make_ready(q, c):
    c.next = q.top                           // one pointer inside the object
    q.top = c
function run_ready(q):
    c = q.top
    q.top = none                             // take this batch; later ones wait for the next
    while c != none:
        next = c.next                        // handle may queue c again
        handle(c)
        c = next
// 0.7-1.2x for connections of 16 cache lines, depending on the set-up: measure before you change it
// differs: newest first, so order must not matter
```

## h2o-097 — Lazy one-time init with an acquire-load fast path

### Generic form
Before:
```text
lock(m)
v = slot[k]
if v == EMPTY:
  v = build(k)
  slot[k] = v
unlock(m)
return v
```
After:
```text
v = load_acquire(slot[k])
if v == EMPTY:
  lock(m)
  v = slot[k]                  // someone may have won
  if v == EMPTY:
    v = build(k)               // fully initialised first
    store_release(slot[k], v)
  unlock(m)
return v
```

## h2o-098 — Hold stable element pointers, not indexes into a vector another thread may grow

### Generic form
Before:
```text
function add_slot(t):                        // t.slots: a growing array of structs
    lock(t.mutex)
    append(t.slots, {value: 0})              // may move all elements
    i = len(t.slots) - 1
    unlock(t.mutex)
    return i
function bump(t, i):
    lock(t.mutex)                            // else the array may move during the access
    t.slots[i].value += 1
    unlock(t.mutex)
```
After:
```text
function add_slot(t):                        // t.slots: an array of pointers, to list them all
    s = {value: 0}                           // its own block: it never moves
    lock(t.mutex)
    append(t.slots, s)
    unlock(t.mutex)
    return s
function bump(s):                            // called by the one thread that owns s
    s.value += 1                             // others read it with an atomic load
// 2x with one thread, 14x with eight that shared the lock of the array
// costs one more block per element; an element may be freed only after its last reader
```

## h2o-103 — Make timer bookkeeping O(1) and minimal per object

### Generic form
Before:
```text
timers = ordered tree;  reset(t): remove t, insert t at now + D
```
After:
```text
// every timer in this list has the same duration D
reset(t):
    unlink t if linked
    t.deadline = now + D
    append t at the tail             // the list stays sorted by itself
expire(now):
    while list not empty and head.deadline <= now:
        t = head;  unlink t;  fire(t)
```

## h2o-104 — Act immediately when deferral buys nothing

### Generic form
Before:
```text
function on_answer_ready(c):
    arm_timer(c.write_timer, 0)          // always put off to the next turn, in case more comes
function on_write_timer(c):
    write_out(c)
```
After:
```text
function on_answer_ready(c):
    if c.in_callback or c.input_left > 0:
        if not c.write_wanted:           // more answers may follow: write them together
            c.write_wanted = true
            arm_timer(c.write_timer, 0)
        return
    if not c.write_wanted:
        write_out(c)                     // nothing else is under way
function on_write_timer(c):
    c.write_wanted = false
    write_out(c)
// counted, 100 single answers and 20 groups of 5: 20 instead of 120 extra turns of the loop, and as
// many writes (120)
```

## h2o-106 — O(1) priority scheduling with a few buckets and an occupancy bitmap or cursor

### Generic form
Before:
```text
best = scan all runnable tasks for the lowest priority number
```
After:
```text
push(t):  bucket[t.prio].append(t);  mask |= 1 << t.prio
pop():                               // mask != 0
    p = count_trailing_zeros(mask)
    t = bucket[p].pop_front()
    if bucket[p] is empty: mask &= ~(1 << p)
    return t
```

## h2o-107 — Keep blocked items off the scheduler's scan path

### Generic form
Before:
```text
function send_round(streams):
    for s in streams:
        if s.window > 0:                     // most are blocked, and looked at in every round
            send_some(s)
```
After:
```text
function send_round(active):                 // holds exactly the streams with window > 0
    for i in reverse(0..len(active)):
        s = active[i]
        send_some(s)
        if s.window == 0:
            remove_at(active, i)             // O(1) with links inside the stream
function on_window_update(active, s, n):
    if s.window == 0 and n > 0:
        append(active, s)
    s.window += n
// 21x per round with 20 of 1,000 streams able to send
// every path that opens a window must do this, or the stream hangs forever
// differs: the order follows the unblocking, not the stream number
```

## h2o-108 — Refill the top-priority producer synchronously inside the scheduler

### Generic form
Before:
```text
function fill_packet(streams, room):     // most important first
    out = []
    for s in streams:
        while length(out) < room and length(s.buffer) > 0:
            append(out, take_first(s.buffer))
        if length(s.buffer) == 0 and s.has_more():
            s.ask_for_more()             // arrives in a later turn, the packet goes to others
    return out
```
After:
```text
function fill_packet(streams, room):
    out = []
    for s in streams:
        repeat:
            while length(out) < room and length(s.buffer) > 0:
                append(out, take_first(s.buffer))
            if length(out) == room or not s.has_more():
                break
            s.produce(room - length(out))        // now; adds at least one item, does not wait or send
    return out
// counted for buffers of 4 items and packets of 10: the first stream fills whole packets,
// before 6 of 10 places went to less important ones
```

## h2o-109 — Let the party that knows what is critical set the priority

### Generic form
Before:
```text
function weight(r):
    return r.weight                      // what the client says; some say 16 for everything
```
After:
```text
function weight(r):
    if r.marked_critical:                // said by the application: it knows best
        return 257
    if r.client_sends_no_priorities and (r.type == "text/css" or r.type == "text/javascript"):
        return 257                       // 256 is the most a client can ask for
    return r.weight
// simulated, a style sheet of 20 KB beside 10 pictures of 200 KB, 1 KB in turn: complete after 20 instead of 220 KB
// a guess can be wrong, as for scripts that block nothing: let it be switched off
```

## h2o-110 — Round-robin long-lived bulk flows instead of running them to completion

### Generic form
Before:
```text
function next_stream(level):             // streams of equal importance, one after the other
    return level[0]                      // a tunnel that never ends keeps this place for ever
```
After:
```text
function next_stream(level):             // called when level is not empty
    s = level[0]
    if s.never_ends:                     // tunnels, long downloads: useful piece by piece
        take_first(level)
        append(level, s)                 // behind the others
    return s
// simulated: a response behind a tunnel gets every second turn; before it never got one
// responses that are useful only when complete keep the plain order: sharing would delay all of them
```

## h2o-111 — Keep bounded priority state for recently closed or not-yet-open streams

### Generic form
Before:
```text
function set_parent(c, id, parent):
    p = get(c.streams, parent)
    if p == none:                        // closed a moment ago, or not open yet
        p = c.root                       // the wanted order is lost
    move(get(c.streams, id), p)
function close(c, id):
    remove(c.streams, id)
```
After:
```text
function set_parent(c, id, parent):
    p = get(c.streams, parent)
    if p == none:
        for old in c.closed:             // at most 10
            if old != none and old.id == parent:
                p = old
    if p == none:
        p = c.root
    s = get(c.streams, id)
    if s.parent != p:                    // most messages change nothing
        move(s, p)
function close(c, id):                   // c.closed: 10 times none; c.next: 0
    c.closed[c.next] = get(c.streams, id)
    c.next = (c.next + 1) % 10           // a fixed number, or clients can fill the memory
    remove(c.streams, id)
// simulated for 1,000 streams that name one of the last 5: none instead of 795 loses its place
```

## h2o-112 — Admit only as much work as can be processed; let the kernel queue the rest

### Generic form
Before:
```text
function on_readable(conn):
    for r in parse_all(conn.read()):
        append(conn.waiting, r)          // grows without limit
    start_some(conn)
function on_done(conn):
    conn.running -= 1
    start_some(conn)
```
After:
```text
function on_readable(conn):              // called only while reading is on
    for r in parse_all(conn.read()):
        append(conn.waiting, r)
    start_some(conn)
    if length(conn.waiting) > 0 and conn.reading:
        conn.reading = false
        conn.stop_reading()              // the rest waits in the socket and slows the sender down
function on_done(conn):
    conn.running -= 1
    start_some(conn)
    if length(conn.waiting) == 0 and not conn.reading:
        conn.reading = true              // on every path that finishes a request
        conn.start_reading()
// counted for a client that sends 1,000 requests at once: at most one read's worth waits, before all of them
```

## h2o-113 — Do not treat probes and reordering as congestion

### Generic form
Before:
```text
function on_timeout(c):                  // no answer for a while; often only the answer was lost
    for p in c.sent:
        p.lost = true
        c.in_flight -= p.size
    c.window = c.smallest_window
    c.send_again(c.sent)
```
After:
```text
function on_timeout(c):
    c.send_again([c.sent[0]])            // a probe: neither the window nor the count changes
    c.timeout *= 2                       // set back by the next answer
function on_answer(c, p):
    if p.lost:                           // it was only late: do not judge so quickly
        c.patience = min(c.patience * 2, c.round_trip)
    else:
        c.in_flight -= p.size
// simulated for a lost answer, 40 packets in flight: 1 instead of 40 packets sent again, the window stays at 40
// the reaction to a real loss comes later: put the patience back for a new path
```

## h2o-114 — Start transfers from a remembered or configured window instead of re-discovering bandwidth

### Generic form
Before:
```text
function first_window(token):
    return 10                            // packets, for everybody
```
After:
```text
function first_window(token):            // token: made by the server at the last visit, signed
    if token == none or not token.is_valid or token.age_s > 3600:
        return 10
    seen = floor(token.bytes_per_s * token.round_trip_s / PACKET)
    return clamp(seen >> 1, 10, 200)     // half of it: the path may have changed
PACKET = 1200
// computed for doubling windows and a path that carried 400 packets: 200 packets arrive in 1 round trip
// instead of 5; go back to 10 at the first sign of loss
```

## h2o-115 — Pace transmissions at cwnd/RTT, but allow small bursts

### Generic form
Before:
```text
function send_window(c):
    while c.in_flight < c.window and has_data(c):
        send_packet(c)                   // 100 packets in one go; small buffers on the way overflow
```
After:
```text
function send_window(c):                 // c.credit and c.last: 0 at first; c.rtt in us
    t = now()
    rate = 1.25 * c.window / c.rtt       // packets per us; a little more than needed
    c.credit = min(c.credit + (t - c.last) * rate, BURST)       // BURST: 10 packets
    c.last = t
    while c.credit >= 1 and c.in_flight < c.window and has_data(c):
        send_packet(c)
        c.credit -= 1
    if c.in_flight < c.window and has_data(c):
        arm_timer(c, ceil((BURST - c.credit) / rate))    // again for a whole burst
// simulated, 1,000 packets, a window of 100 and a buffer for 30 on the way: 0 instead of 120 are
// lost, with 10 timers
```

## h2o-123 — Hand symmetric TLS record encryption to the kernel (kTLS)

### Generic form
Before:
```text
function send_file(c, file):
    while file.has_more():
        part = file.read(16384)          // disk -> program
        c.socket.write(encrypt(c.keys, part))    // program -> socket
```
After:
```text
function on_handshake_done(c):
    c.kernel = c.cipher in KERNEL_CIPHERS and c.socket.install_keys(c.keys)
function send_file(c, file):
    if c.kernel:
        c.socket.send_file(file)         // the system or the network card encrypts
        return
    while file.has_more():
        part = file.read(16384)
        c.socket.write(encrypt(c.keys, part))
KERNEL_CIPHERS = {aes128gcm: true, aes256gcm: true}
// counted for a file of 1 MB: 1 instead of 128 calls, and the data never enters the program
// a change of keys must be passed on; nothing gained if the program has to see the data anyway
```

## h2o-132 — Release kernel resources at the last byte, but close only after the final flush

### Generic form
Before:
```text
function on_sent(stream):                // everything has been confirmed
    stream.file.close()
    stream.connection.close()
```
After:
```text
function on_file_read(stream, end):
    if end == stream.last_byte_needed:   // over all ranges
        stream.file.close()              // the socket may need minutes for the rest
        stream.file = none
function on_request_done(c):             // the last frame is in the queue, not on the wire
    c.closing = true
    c.close_at = c.now + 10              // seconds, for one who takes nothing
    close_if_flushed(c)
function close_if_flushed(c):            // also after each write and by the timer
    if c.closing and (length(c.queue) == 0 or c.now >= c.close_at):
        c.close()
// computed for 10 new downloads a second that take 100 seconds, files read in 1: 10 instead of 1,000 open files
```

## h2o-134 — Reuse warm connections, with a cheap liveness check before reuse

### Generic form
Before:
```text
function get_connection(pool, key):
    return connect_new(key)              // one round trip, two or three with TLS
```
After:
```text
function get_connection(pool, key):      // key: host, port and all TLS settings
    list = get(pool, key)
    while list != none and len(list) > 0:
        c = pop(list)                    // the one used last is the most likely to be alive
        if peek_byte(c.fd) == WOULD_BLOCK:
            return c                     // open, and nothing unexpected has come in
        close(c.fd)                      // the end of the stream, or stray bytes
    return connect_new(key)
// saves the round trips of a new connection; the check costs one system call
// a request can still hit a connection that closes right now: be ready to repeat it
```

## h2o-135 — Always frame messages with an explicit length so connections survive

### Generic form
Before:
```text
function answer(c, r):
    write(c, "HTTP/1.1 " + r.status + "\r\n\r\n")
    write(c, r.body)
    close(c)                             // the only sign that the body has ended
```
After:
```text
function answer(c, r):
    head = "HTTP/1.1 " + r.status + "\r\n"
    if r.length != none:                 // known, or passed on from the server behind
        head = head + "content-length: " + r.length + "\r\n\r\n"       // also for 0
        write_gather(c, [head, r.body])
        return                           // the connection serves the next request
    write(c, head + "transfer-encoding: chunked\r\n\r\n")
    for part in r.parts:
        if len(part) > 0:                // an empty chunk would mean the end
            write_gather(c, [to_hex(len(part)), "\r\n", part, "\r\n"])
    write(c, "0\r\n\r\n")
// counted, 5 answers in a row: one connection instead of 5; a new local one alone took 260 instead
// of 21 us per request (timed)
// answers with status 1xx, 204 and 304 have no body and get neither of the two; never send both
```

## h2o-139 — Flush response headers before the body is ready

### Generic form
Before:
```text
function on_upstream(s, data):
    append(s.body, data)
    if s.upstream_done:
        send(s.client, s.head)           // the client sees nothing until all is there
        send(s.client, join(s.body))
```
After:
```text
function on_upstream_head(s, head):
    s.head = head
    arm_timer(s.flush, 0)                // next turn: a body from the same read can go along
function on_upstream(s, data):
    append(s.body, data)
    arm_timer(s.flush, 0)                // no effect if it is armed already
function on_flush(s):
    list = s.body
    s.body = []
    if s.head != none:
        list = [s.head] + list
        s.head = none
    send_gather(s.client, list)
// simulated, a body in 3 parts after 0, 5 and 9 ms: the first bytes leave after 0 instead of 9 ms,
// the head together with the first part
// after the head is sent an error can only be shown by breaking off the body
```

## h2o-140 — Use server think-time: 103 Early Hints sent immediately

### Generic form
Before:
```text
function handle(c, request):
    page = compute(request)              // takes 200 ms; the line is idle
    c.send(200, page)
```
After:
```text
function handle(c, request):
    if request.version >= 1.1 and has(HINTS, request.path):
        c.send(103, get(HINTS, request.path))    // "Link: </site.css>; rel=preload; as=style"
        c.flush()                        // else it waits for the page
    page = compute(request)
    c.send(200, page)
HINTS = new_map()                        // learned from the links of earlier answers
// simulated, 200 ms for the page and 50 ms for each round trip: the style sheet is there after 100 instead of 300 ms,
// before the page
// hints for things that the page does not use waste traffic; give clients that stumble over them a way out
```

## h2o-141 — Push only what the client lacks, as early as possible

### Generic form
Before:
```text
function send_page(c, page):
    c.send(page.body)
    for r in page.needs:                 // after the page, and also if the client has it
        c.push(r)
```
After:
```text
function send_page(c, page):             // c.pushed: a set, empty for a new connection
    for r in page.needs:
        if r.blocks_drawing and not has(c.pushed, r.path) and not c.digest.may_contain(r.tag):
            add(c.pushed, r.path)
            c.push(r)                    // before the page
    c.send(page.body)
// counted for 10 pages with the same 5 files: 5 instead of 50 files sent; none on a second visit
// browsers no longer take pushed files: use early hints there; a digest can be wrong: the client then asks as usual
```

## h2o-142 — Serve 0-RTT early data, and replay unsafe requests on the server instead of bouncing them

### Generic form
Before:
```text
function on_request(c, r):
    if not c.handshake_done:
        return c.answer(r, 425)          // too early: the client asks again, one more round trip
    c.answer(r, c.backend.ask(r))
```
After:
```text
function on_request(c, r):               // c.waiting: empty at the start
    if c.handshake_done:
        return c.answer(r, c.backend.ask(r))
    if not (r.method == "GET" or r.method == "HEAD"):    // an attacker can send early data a second time
        append(c.waiting, r)
        return
    r.early = true                       // tells the server behind, which may refuse
    a = c.backend.ask(r)
    if a == 425:
        append(c.waiting, r)
    else:
        c.answer(r, a)
function on_handshake_done(c):
    c.handshake_done = true
    list = c.waiting
    c.waiting = []
    for r in list:
        r.early = false
        c.answer(r, c.backend.ask(r))
// counted: no answer 425 for the client; safe requests are answered one round trip earlier
```

## h2o-144 — Compress only when it pays, and prefer the densest encoding the client accepts

### Generic form
Before:
```text
function send_body(r, body):
    if accepts(r, "gzip"):
        send(r, "gzip", gzip(body.data))
    else:
        send(r, "plain", body.data)
```
After:
```text
function send_body(r, body):             // body.ready: encoding -> bytes, made in advance
    best = none
    for name, data in entries(body.ready):
        if accepts(r, name) and (best == none or len(data) < len(get(body.ready, best))):
            best = name
    if best != none:
        send(r, best, get(body.ready, best))
    else if len(body.data) >= 200 and body.is_text and accepts(r, "gzip"):
        send(r, "gzip", gzip(body.data))
    else:
        send(r, "plain", body.data)      // too small to shrink, or compressed already
// no compression at all for prepared files
// decompressing is needed for a client that accepts none of the forms if only those are stored
```

## h2o-145 — Size compressor windows and buffers to the content

### Generic form
Before:
```text
function start_response(r):
    r.z = make_compressor(22)            // 4 MB of window for a page of 3 KB
```
After:
```text
function start_response(r):              // r.length: from the header, or -1
    bits = 18                            // nothing known: a moderate size
    if r.length >= 0:
        bits = 10
        while bits < 22 and (1 << bits) < r.length:
            bits += 1                    // the smallest window that holds all of it
    r.z = make_compressor(bits)
// computed for bodies of 1 KB to 1 MB: 20x less memory for the window
// the header may lie: a longer body only compresses less well, it must not overflow anything
```

## h2o-147 — Don't put useless bytes on the wire

### Generic form
Before:
```text
function fill_packet(room, data):        // the length of a frame is a number of 1 or 2 bytes
    n = length(data)
    head = 2
    if n > 63:
        head = 3
    if head + n > room:
        n = room - 3
    return {with_length: true, n: n, unused: room - n - head}
```
After:
```text
function fill_packet(room, data):        // the last frame may leave its length out: it reaches to the end
    if length(data) >= room - 1:
        return {with_length: false, n: room - 1, unused: 0}
    head = 2
    if length(data) > 63:
        head = 3
    if head + length(data) > room:       // with its length it does not fit: fill up with zeros in front
        return {with_length: false, n: length(data), padding: room - 1 - length(data), unused: 0}
    return {with_length: true, n: length(data), unused: room - length(data) - head}
// counted for a stream of 1 MB in packets of 1,200 bytes: 1.7 KB less; no empty frame only to say "end" either:
// set the flag on the last frame with data
```

## h2o-148 — Pluggable congestion control tuned for fast ramp-up and gentle response

### Generic form
Before:
```text
function on_loss(c):                     // or a mark from the network
    c.window = c.window / 2
function on_ack(c):                      // for each packet that has arrived
    c.window += 1 / c.window             // one packet more for each round trip
```
After:
```text
function on_loss(c, now, marked):        // seconds
    keep = 0.7
    if marked:
        keep = 0.85                      // a mark comes before anything is lost
    c.top = c.window
    c.window *= keep
    c.slow = c.window
    c.half = cube_root(c.top * (1 - keep) / 0.4)         // until the old window is reached; once, not for each packet
    c.since = now
function on_ack(c, now):                 // after the first loss
    d = now - c.since - c.half
    c.slow += 1 / c.slow                 // what the old rule would allow: it is faster if round trips are short
    c.window = max(c.slow, c.top + 0.4 * d * d * d)
// simulated for a window of 1,000 packets and 100 ms: back at the old window after 9.1 instead of 50 seconds after a loss, 7.2 after a mark
// this takes more from other connections: make the rule exchangeable and choose it for each path
```

## h2o-150 — Bound attacker-controlled protocol overhead before it costs work

### Generic form
Before:
```text
function on_frame(c, f):
    c.body += len(f.data)                // 1 byte of data in each frame: all work and no payload
    handle(c, f)
```
After:
```text
function on_frame(c, f):                 // c.overhead starts at 0
    c.overhead += FRAME_COST             // e.g. 100: what a frame costs besides its bytes
    c.overhead = max(c.overhead - len(f.data), 0)        // real payload pays for it
    if c.overhead > MAX_OVERHEAD:        // before any other work is done for it
        close_connection(c)
        return
    c.body += len(f.data)
    handle(c, f)
// simulated: a flood of 1-byte frames ends after 1,011 of them; pages in frames of 100 B and more pass
// apps that stream many tiny messages need a larger MAX_OVERHEAD, or a delay instead of the close
```

## h2o-152 — Decide "trace this connection?" once, then check a cached bit

### Generic form
Before:
```text
function on_event(c, e):
    if matches_filter(c.address, c.name) and is_sampled(c):      // for each event again
        write_trace(c.id, to_text(e))
```
After:
```text
function on_open(c):                     // c.name must be known: else call it after the hello
    c.traced = random_real() < RATIO and matches_filter(c.address, c.name)
function on_event(c, e):
    if c.traced:                         // before anything is turned into text
        write_trace(c.id, to_text(e))
// counted, 200 events per connection, RATIO of 1%: the filter runs 20,000x less often or better
// a new filter only concerns connections that open later, unless you store its version with c.traced
```

## h2o-153 — Filter and shrink trace events at the source

### Generic form
Before:
```text
function on_event(ring, kind, record):   // record: always the largest size, 512 bytes
    append(ring, [kind, record])
function read_events(ring, filter):
    out = []
    for e in ring:
        if filter(e[0], e[1]):
            append(out, [e[0], slice(e[1], 0, SIZES[e[0]])])
    return out
```
After:
```text
function on_event(ring, kind, record, filter):    // filter: made from the user's wishes, runs here
    if filter(kind, record):
        append(ring, [kind, slice(record, 0, SIZES[kind])])    // only the bytes that this kind uses
function read_events(ring):
    return ring
// timed as a test in front of the event: 9 to 25x faster than text made and then matched, 2.4 to 9.6x
// faster than handing every event to a reader that throws most away
```

## h2o-154 — Keep the tracer's own output path cheap

### Generic form
Before:
```text
function add_event(out, e):              // one general function for keys and values
    append(out, format("{%s:%d,%s:%s}", escaped("status"), e.status, escaped("path"), escaped(e.path)))
```
After:
```text
function add_event(out, e):
    append(out, "{\"status\":")          // fixed text of known length, nothing in it needs an escape
    append(out, number_text(e.status))
    append(out, ",\"path\":")
    append(out, escaped(e.path))         // comes from outside: always escaped
    append(out, "}")
// timed: 1.9 to 3.5x faster than a formatting routine with the same buffer; written out for each line
// it is only 1.0 to 1.6x faster, because the call to write costs more: collect the lines of a round
```

## h2o-156 — Measure event-loop iteration time, and use it both as a metric and as a control input

### Generic form
Before:
```text
function after_round(l, d):              // d: time of this round
    append(l.times, d)
    if len(l.times) > N:
        pop_first(l.times)
    l.average = sum(l.times) / len(l.times)
function may_do_extra_work(l):
    return true
```
After:
```text
function after_round(l, d):             // l.times: N zeros; l.at, l.total, l.filled start as 0; d in ns
    l.total += d - l.times[l.at]
    l.times[l.at] = d
    l.at = (l.at + 1) % N
    l.filled = min(l.filled + 1, N)
    l.average = l.total / l.filled
function may_do_extra_work(l):           // e.g. a second copy of a request to cut the longest waits
    return l.average < BUSY
// counted, N = 32: 1 addition and 1 subtraction instead of 32 additions; whole numbers, so no drift
```

## h2o-157 — Measure RTT from exchanges that already happen

### Generic form
Before:
```text
function measure(c, now):
    c.send("ping", now)                  // extra packets, extra timers
function on_pong(c, sent_at, now):
    c.round_trip = now - sent_at
```
After:
```text
function on_start(c, now):
    c.send("settings")                   // is sent anyway and must be confirmed
    c.settings_at = now
function on_settings_ack(c, now):
    if c.settings_at != none:            // later settings do not count
        c.round_trip = now - c.settings_at
        c.settings_at = none
// counted: no extra message; one value that includes the time the other side took: for rough decisions only
// for TCP the system knows a smoothed value (TCP_INFO)
```
