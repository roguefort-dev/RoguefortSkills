# Before/after examples for zlibng cards (29 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## zlibng-NNN /{p=1;print;next} /^## /{p=0} p' zlibng.md

## zlibng-004 — Replace a heap by sorted input plus a queue when new items appear in rising order

### Generic form
Before:
```text
heap = make_heap(frequencies)
while heap.size > 1:
    a = heap.pop(); b = heap.pop()
    heap.push(join(a, b))             # key = a.key + b.key
```
After:
```text
leaves = counting_sort(frequencies)   # ascending
made = empty queue                    # ascending by itself
take(): if made is empty or (leaves not empty and
           leaves.front.key <= made.front.key): return leaves.pop_front()
        return made.pop_front()
repeat max(0, leaves.size - 1) times:
    a = take(); b = take()
    made.push_back(join(a, b))
# equal keys may give another tree with the same total cost
```

## zlibng-005 — Use the order in which nodes were created instead of recording a visiting order

### Generic form
Before:
```text
order = []
visit(node):
    order.append(node)
    for child in node.children: visit(child)
visit(root)
for n in order:
    depth[n] = 0 if n == root else depth[parent[n]] + 1
```
After:
```text
# nodes are numbered in creation order, parents after children
depth[root] = 0                       # root is the last node
for n from root - 1 down to 0:
    depth[n] = depth[parent[n]] + 1
```

## zlibng-006 — Compute the size of each output form from counts, then produce only the best one

### Generic form
Before:
```text
a = encode_dynamic(block)
b = encode_static(block)
c = encode_raw(block)
output(shortest(a, b, c))
```
After:
```text
size_dynamic = header_bits; size_static = 0
for s in symbols:
    size_dynamic += count[s] * (dynamic_len[s] + extra[s])
    size_static  += count[s] * (static_len[s] + extra[s])
size_raw = 8 * block.bytes + raw_header_bits
# pick the smallest, first in the same order on ties
output(encode_with(best_of(size_dynamic, size_static, size_raw)))
```

## zlibng-008 — Zero only the part of a buffer that a read could reach, and remember how far you got

### Generic form
Before:
```text
open(): fill_zero(buffer, 0, capacity)
```
After:
```text
open(): high = 0
after_append(used):                   # valid data is buffer[0..used]
    want = min(used + MARGIN, capacity)
    if high < used: high = used       # data covers it
    if high < want:
        fill_zero(buffer, high, want - high)
        high = want
```

## zlibng-010 — Combine partial results with precomputed power operators

### Generic form
Before:
```text
# checksum of A followed by B, from c(A), c(B), length(B)
for i in 0..length_b:
    ca = advance_one_byte(ca)
result = ca XOR cb
```
After:
```text
# POWER[k] = operator for 2^k bytes, built once
n = length_b; k = 0
while n > 0:
    if n & 1: ca = apply(POWER[k], ca)
    n >>= 1; k += 1
result = ca XOR cb
```

## zlibng-011 — Give a sliding buffer extra room so that it has to be shifted rarely

### Generic form
Before:
```text
cap = 2 * W
append(x):
    if len == cap:                    # after every W items
        move(buf, 0, buf, cap - W, W)
        rebase_indexes(cap - W)
        len = W
    buf[len] = x; len += 1
```
After:
```text
cap = max(2 * W, 32768)
append(x):
    if len == cap:                    # after cap - W items
        move(buf, 0, buf, cap - W, W)
        rebase_indexes(cap - W)
        len = W
    buf[len] = x; len += 1
```

## zlibng-014 — Use a small first-level table for the likely keys and enlarge it only when the data pays for it

### Generic form
Before:
```text
root_bits = max_len                   # one flat table
build_table(root_bits)                # 2^max_len entries per block
```
After:
```text
# count[len] = number of codes with that length
root_bits = min(max_len, 10)
if max_len > 10:
    covered = 0                       # code space beyond 10 bits
    for len in 11..=max_len:
        covered += count[len] << (max_len - len)
    if covered * PAYOFF > (1 << max_len):
        root_bits = 11
build_two_level_table(root_bits)      # longer codes go to level 2
```

## zlibng-015 — Repeat the test for the most common symbol inline while one refill still covers it

### Generic form
Before:
```text
while pos < end:
    refill()
    e = table[hold & mask]; consume(e.width)
    if e.is_literal: emit(e.value)
    else:            decode_match(e)
```
After:
```text
while pos < end:                 # room for 3 outputs, 3 codes per refill
    refill()
    e = table[hold & mask]; consume(e.width)
    if e.is_literal:
        emit(e.value)
        e = table[hold & mask]; consume(e.width)
        if e.is_literal:
            emit(e.value)
            e = table[hold & mask]; consume(e.width)
            if e.is_literal: emit(e.value); continue
    decode_match(e)
```

## zlibng-017 — Remove the "is there anything to do" test when doing nothing is already correct

### Generic form
Before:
```text
if extra > 0:
    length += hold & ((1 << extra) - 1)
    hold >>= extra
    bits -= extra
```
After:
```text
length += hold & ((1 << extra) - 1)   # adds 0 when extra == 0
hold >>= extra
bits -= extra
```

## zlibng-021 — Start the next table lookup with the bits you already hold, then refill

### Generic form
Before:
```text
while more:                      # each symbol uses at most 15 bits
    refill()                     # input load feeds ...
    entry = table[hold & mask]   # ... this load
    consume(entry.width)
    emit(entry.value)
```
After:
```text
refill()
while more:
    entry = table[hold & mask]   # uses bits already held
    refill()                     # overlaps with the table load
    consume(entry.width)
    emit(entry.value)
```

## zlibng-022 — Copy two chunks per iteration with both loads before both stores, only for data with long copies

### Generic form
Before:
```text
for c in copies:
    for i in 0..chunks(c.len):
        v = load(c.src + i*V)
        store(c.dst + i*V, v)
```
After:
```text
# copy_wide needs distance >= 2*V and 2*V-1 bytes of slack
copy = copy_wide if block.max_len > 2*V else copy_single
for c in copies: copy(c)

copy_wide(c):
    for i in 0..ceil(c.len / (2*V)):
        a = load(c.src + (2*i)*V)
        b = load(c.src + (2*i + 1)*V)
        store(c.dst + (2*i)*V, a)
        store(c.dst + (2*i + 1)*V, b)
```

## zlibng-024 — Break a serial state update into interleaved streams that are merged at the end

### Generic form
Before:
```text
# step(x): advance state x over one word (linear in x)
for w in words:
    c = step(c XOR w)
```
After:
```text
# step2(x) = step(step(x)), from its own tables
i = 0
if n >= 4:
    c0 = c; c1 = 0
    while n - i > 3:                  # keep a last pair
        c0 = step2(c0 XOR words[i])
        c1 = step2(c1 XOR words[i + 1])
        i += 2
    c = step(c0 XOR words[i])         # merge the streams
    c = step(c XOR c1 XOR words[i + 1])
    i += 2
while i < n: c = step(c XOR words[i]); i += 1
```

## zlibng-025 — Process a few items first so that the main loop can use aligned access

### Generic form
Before:
```text
while n - i >= V:
    sum = f(sum, load_unaligned(p, i))
    i += V
while i < n: sum = f1(sum, p[i]); i += 1
```
After:
```text
head = min((V - address(p) mod V) mod V, n)
while i < head: sum = f1(sum, p[i]); i += 1
while n - i >= V:
    sum = f(sum, load_aligned(p, i))
    i += V
while i < n: sum = f1(sum, p[i]); i += 1
```

## zlibng-027 — Write a small record with one wide store and unroll a replicated fill

### Generic form
Before:
```text
i = start
while i < size:
    table[i].op = op
    table[i].bits = bits
    table[i].value = value
    i += step
```
After:
```text
word = pack(op, bits, value)          # same bytes as the record
i = start
while i + 3 * step < size:
    table_words[i]            = word
    table_words[i + step]     = word
    table_words[i + 2 * step] = word
    table_words[i + 3 * step] = word
    i += 4 * step
while i < size:
    table_words[i] = word; i += step
```

## zlibng-029 — Enable a specialised routine only where it is faster, not wherever it runs

### Generic form
Before:
```text
if cpu.has(FEATURE_X): use(kernel_x)
else:                  use(kernel_base)
```
After:
```text
needed = [FEATURE_X, FEATURE_X_EXTRA]  # all that it uses
if cpu.has_all(needed) and cpu.model in FAST_X_MODELS:
    use(kernel_x)
else:
    use(kernel_base)
```

## zlibng-031 — Hash a short key with one load, one multiply and one shift

### Generic form
Before:
```text
h = 0
for i in 0..4:
    h = ((h << 5) XOR text[p + i]) & MASK
bucket = h
```
After:
```text
v = load4_little_endian(text, p)
bucket = ((v * 2654435761) mod 2^32) >> (32 - TABLE_BITS)
# by design: another hash function, so other bucket numbers
```

## zlibng-033 — Sum many small values inside one ordinary integer register

### Generic form
Before:
```text
sum = 0
for i in 0..n:                        # n is a multiple of 8
    sum += bytes[i]
```
After:
```text
M = 0x00FF00FF00FF00FF; sum = 0; i = 0
while i < n:                          # n is a multiple of 8
    lanes = 0
    stop = min(i + 8 * 128, n)        # 2*255*128 < 65536
    while i < stop:
        w = load8(bytes, i)
        lanes += (w & M) + ((w >> 8) & M)
        i += 8
    for k in 0..4:                    # fold four 16-bit lanes
        sum += (lanes >> (16 * k)) & 0xFFFF
```

## zlibng-034 — Eliminate leading words with a sparse multiple instead of a lookup table

### Generic form
Before:
```text
c = 0
for word in msg:                      # most significant bit first
    c = table_step(c XOR word)
```
After:
```text
# x^D is congruent to the sum of x^(D - t) over t in TAPS,
# every t >= 32; msg is a scratch copy
i = 0
while n - i > MAX_TAP / 32 + 1:
    w = msg[i]
    for t in TAPS:                    # add w again, t bits later
        q = i + t / 32; r = t mod 32
        msg[q]     ^= w >> r
        if r: msg[q + 1] ^= (w << (32 - r)) mod 2^32
    i += 1
c = 0
while i < n: c = table_step(c XOR msg[i]); i += 1
```

## zlibng-042 — Tell the compiler that a library's own functions cannot be replaced from outside

### Generic form
Before:
```text
compile: cc -O2 -fPIC -shared lib.c
```
After:
```text
compile: cc -O2 -fPIC -shared -fno-semantic-interposition lib.c
```

## zlibng-047 — Turn a running sum of sums into a weighted sum over a block

### Generic form
Before:
```text
for x in data:
    a += x
    b += a
```
After:
```text
i = 0
while n - i >= V:
    sum = 0; weighted = 0
    for k in 0..V:                    # independent lanes
        sum += data[i + k]
        weighted += (V - k) * data[i + k]
    b += V * a + weighted
    a += sum
    i += V
while i < n:
    a += data[i]; b += a; i += 1
```

## zlibng-050 — Rebase a table of positions with a saturating subtraction

### Generic form
Before:
```text
for i in 0..table_size:
    if table[i] >= shift: table[i] = table[i] - shift
    else:                 table[i] = 0
```
After:
```text
for i in 0..table_size step LANES:    # size is a multiple of LANES
    v = load_vector(table, i)
    store_vector(table, i, subtract_saturating(v, shift))
```

## zlibng-051 — Count into a small histogram by adding one-hot vectors

### Generic form
Before:
```text
counts = [0] * 16
for x in items:                       # 0 <= x < 16
    counts[x] += 1
```
After:
```text
# ONE_HOT[x] = 16 lanes, lane x is 1, others 0
# a lane must be able to hold the number of items
acc = zero_vector(16 lanes)
for x in items:
    acc = acc + load_vector(ONE_HOT[x])
counts = store_lanes(acc)
```

## zlibng-053 — Compute cheap derived values, or fix them at compile time, instead of loading them

### Generic form
Before:
```text
bucket = hash(x) & s.hash_mask
slot   = pos & s.window_mask
```
After:
```text
HASH_SIZE = 65536                     # compile-time constant
bucket = hash(x) & (HASH_SIZE - 1)
slot   = pos & (s.window_size - 1)    # size is a power of two
```

## zlibng-054 — Create a large buffer only when a call actually has to leave data in it

### Generic form
Before:
```text
open():
    s.window = allocate(32768)
decode(s, input, output):
    run(s, input, output)
    save_history(s.window, output)
```
After:
```text
open():
    s.window = NONE
decode(s, input, output):
    done = run(s, input, output)
    if not done:                      # another call will follow
        if s.window == NONE: s.window = allocate(32768)
        save_history(s.window, output)
```

## zlibng-057 — Make an outer buffer a multiple of the inner layer's output unit

### Generic form
Before:
```text
OUT = 8 KB                            # engine delivers up to 64 KB
while engine.has_output():
    n = engine.drain(buf, OUT)
    write(file, buf, n)
```
After:
```text
OUT = 2 * ENGINE_UNIT                 # 128 KB
while engine.has_output():
    n = engine.drain(buf, OUT)
    write(file, buf, n)
```

## zlibng-058 — Flush a bit buffer with one unconditional word store, then advance by the whole bytes it held

### Generic form
Before:
```text
for (value, width) in symbols:        # width <= 56
    for b in 0..width:
        acc |= ((value >> b) & 1) << count
        count += 1
        if count == 8:
            out[pos] = acc; pos += 1
            acc = 0; count = 0
```
After:
```text
for (value, width) in symbols:        # width <= 56, out has 8 spare bytes
    acc |= value << count             # acc is 64 bits, count <= 7 here
    count += width
    store_64_little_endian(out, pos, acc)
    pos += count >> 3
    acc >>= count & ~7
    count &= 7
```

## zlibng-059 — Assemble several short codes in a register and send them to the bit writer as one

### Generic form
Before:
```text
for m in matches:
    put_bits(len_code[m],  len_width[m])
    put_bits(len_extra[m], len_extra_width[m])
    put_bits(dist_code[m], dist_width[m])
    put_bits(dist_extra[m], dist_extra_width[m])
```
After:
```text
for m in matches:                 # the four widths sum to at most 48
    v = len_code[m];                  w = len_width[m]
    v |= len_extra[m]  << w;          w += len_extra_width[m]
    v |= dist_code[m]  << w;          w += dist_width[m]
    v |= dist_extra[m] << w;          w += dist_extra_width[m]
    put_bits(v, w)                # v is a 64-bit value
```

## zlibng-060 — Refill a bit reader with one unaligned word load and no "do I need more" loop

### Generic form
Before:
```text
while bits <= 56:
    hold |= input[pos] << bits        # hold is 64 bits
    pos += 1
    bits += 8
```
After:
```text
# bits < 64, 8 bytes readable at pos
hold |= load_64_little_endian(input, pos) << bits
pos  += (63 ^ bits) >> 3              # bytes that fit completely
bits |= 56                            # now 56..63 valid bits
```

## zlibng-062 — Hand the whole operation to a hardware unit when the request fits, and keep software for the rest

### Generic form
Before:
```text
compress(data, options):
    return software_compress(data, options)
```
After:
```text
compress(data, options):
    if hardware.present and hardware.supports(options):
        return hardware_compress(data, options)
    return software_compress(data, options)
# by design: valid output, but not the same bytes
```
