# Before/after examples for simdutf cards (42 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## simdutf-NNN /{p=1;print;next} /^## /{p=0} p' simdutf.md

## simdutf-001 — Rebuild carried state from the few elements before a new start point

### Generic form
Before:
```text
state = START
i = 0
while i < n:                         // every block misaligned
    (bad, state) = step(state, block(in, i))
    i += 64
```
After:
```text
bad = step(START, block(in, 0)).bad       // one unaligned block
i = (64 - address(in) % 64) % 64          // overlaps that block
state = state_from(in[max(i - 3, 0) .. i]) // 3 = longest look-back
while i < n:
    (b, state) = step(state, block(in, i))
    bad |= b
    i += 64
```

## simdutf-002 — Detect in bulk, then rescan a small region for the exact position

### Generic form
Before:
```text
for i in 0..n:
    kind = classify_error(in, i)       // exact and slow, everywhere
    if kind != NONE: return (kind, i)
return (OK, n)
```
After:
```text
for c in 0, CHUNK, 2*CHUNK .. below n:
    end = min(c + CHUNK, n)
    if any_error(in, c, end):          // wide OR over the chunk
        for i in c .. end:
            kind = classify_error(in, i)
            if kind != NONE: return (kind, i)
return (OK, n)
```

## simdutf-003 — Build the tolerant version from the strict kernel and patch between runs

### Generic form
Before:
```text
for i in 0..n:                        // scalar for all input
    if is_bad(in, i): emit(REPLACEMENT)
    else: emit(convert(in[i]))
```
After:
```text
i = 0; short = 0
while i < n and short < 2:
    k = strict_convert(in, i, n)      // valid prefix length, emits it
    i += k
    short = short + 1 if k < 512 else 0
    if i < n: emit(REPLACEMENT); i += 1
while i < n:                          // errors are dense: plain loop
    emit(REPLACEMENT if is_bad(in, i) else convert(in[i])); i += 1
```

## simdutf-004 — Bound every backward search by the longest valid element

### Generic form
Before:
```text
// called for each error at position p
s = p
while s > 0 and is_continuation(in[s]):
    s -= 1
```
After:
```text
// an element has at most 3 continuation bytes
// longer runs contain no start: treat p itself as the error
s = p
while s > 0 and p - s < 3 and is_continuation(in[s]):
    s -= 1
```

## simdutf-005 — Limit look-ahead to what the current call can use

### Generic form
Before:
```text
decode_some(in, n, out, room):
    p = find(in, 0, n, MARK)          // whole rest, on every call
    k = min(p, room / 3 * 4)
    return decode(in, k, out)
```
After:
```text
decode_some(in, n, out, room):
    w = min(n, room / 3 * 4)          // all this call can consume
    k = find(in, 0, w, MARK)          // returns w when not found
    return decode(in, k, out)
```

## simdutf-006 — Run the unchecked kernel on chunks that fit even in the worst case

### Generic form
Before:
```text
while i < n:
    s = size_of(in[i])
    if room < s: break                // test per element
    write(out, o, convert(in[i]))
    o += s; room -= s; i += 1
```
After:
```text
while true:
    k = min(n - i, room / 3)          // no element needs more than 3
    if k <= 16: break
    w = convert_unchecked(in, i, k, out, o)
    i += k; o += w; room -= w
finish_checked(in, i, n, out, o, room)   // the per-element loop
```

## simdutf-007 — Find rare markers inside the main pass rather than in a pass of their own

### Generic form
Before:
```text
end = find(in, 0, n, MARKER)          // first pass over everything
for each block b in in[0 .. end]:
    m = unusual_mask(b)
    if m != 0: handle(b, m)
    else: emit(b)
```
After:
```text
for each block b in in[0 .. n]:
    m = unusual_mask(b)                // the marker is unusual too
    if m != 0:
        if contains(b, MARKER):
            finish_at_marker(b); break
        handle(b, m)
    else: emit(b)
```

## simdutf-009 — Test competing hypotheses in one pass, drop the losers, hand over the last one

### Generic form
Before:
```text
r = {}
if valid_a(in, n): r += A
if valid_b(in, n): r += B
if valid_c(in, n): r += C
return r
```
After:
```text
alive = formats_allowed_by_length(n)
for c in chunks of 1024 bytes:
    if alive is empty: return {}
    if alive == {A}:                    // resume at a safe boundary
        return {A} if valid_a_from(in, boundary(c), n) else {}
    for each block in c: update_errors(alive)
    alive -= formats with an error
return those in alive that also end properly
```

## simdutf-013 — Learn a repeating layout once, then verify instead of searching

### Generic form
Before:
```text
for each block of 64:
    m = separator_mask(block)
    v = remove_lanes(block, m)          // data dependent
    append_to_buffer(v)
```
After:
```text
P = make_plan(first line)               // L/gcd(L, 64) steps
s = 0
while blocks remain:
    (pos, mask) = P[s]
    v = merge(load64(in, pos), load64(in, pos + SEP), mask)
    if not separator_ok(in, P[s]) or not valid(v): break
    emit(v)
    s = s + 1 if s + 1 < len(P) else 0
general(in from here)                    // same result for any input
```

## simdutf-014 — Precompute position masks for each small period

### Generic form
Before:
```text
for j in 0..32:
    if col == L: out[o] = SEP; o += 1; col = 0
    out[o] = v[j]; o += 1
    col += 1
```
After:
```text
// PLAN: the loop's decisions, built once per (L, col), L >= 1
// or one mask per L, shifted by col; at most 64 lanes result
p = PLAN[L][col]
r = expand(v, p.value_lanes, fill = SEP)
store(out, o, r)                      // needs slack after the end
o += p.count; col = p.next_col
```

## simdutf-015 — Look up what each element contributes from its top few bits

### Generic form
Before:
```text
total = 0
for b in in:                       // bytes
    if b >= 0xF0: total += 2
    else if b < 0x80 or b >= 0xC0: total += 1
```
After:
```text
// index = top four bits
UNITS = [1,1,1,1,1,1,1,1, 0,0,0,0, 1,1,1,2]
total = 0
for b in in:                       // 16+ lanes per step in vector form
    total += UNITS[b >> 4]
```

## simdutf-016 — Look up the whole rearrangement of a window by its boundary mask

### Generic form
Before:
```text
while i + 16 <= n:
    for k in 0 .. elements_in_window(i):
        len = length_of(in[i])        // branch per element
        out[o] = decode(in, i, len)
        o += 1; i += len
```
After:
```text
while i + 16 <= n:
    m = end_mask(in, i) & 0xFFF       // 12-bit window
    (p, consumed) = INDEX[m]          // 4096 small entries
    v = shuffle(load16(in, i), PATTERNS[p])   // few hundred
    store(out, o, decode_lanes(v))    // each element in its lane
    o += COUNT[p]; i += consumed
```

## simdutf-017 — Halve the window and store the output length next to the pattern

### Generic form
Before:
```text
m = mask16(v)                        // 65536 patterns of 16 bytes
store(out, o, shuffle(v, BIG[m]))
o += popcount(m)
```
After:
```text
m = mask16(v)
e = SMALL[m & 0xFF]                  // 256 entries: pattern + length
store(out, o, shuffle(low_half(v), e.pattern));  o += e.length
e = SMALL[m >> 8]
store(out, o, shuffle(high_half(v), e.pattern)); o += e.length
```

## simdutf-018 — Widen the table index so that one lookup yields several outputs

### Generic form
Before:
```text
while i + 3 <= n:
    w = (in[i] << 16) | (in[i+1] << 8) | in[i+2]
    out[o]     = T6[w >> 18]
    out[o + 1] = T6[(w >> 12) & 63]
    out[o + 2] = T6[(w >> 6) & 63]
    out[o + 3] = T6[w & 63]
    i += 3; o += 4
```
After:
```text
// T12[x] = T6[x >> 6], T6[x & 63]
while i + 3 <= n:
    w = (in[i] << 16) | (in[i+1] << 8) | in[i+2]
    store2(out, o,     T12[w >> 12])
    store2(out, o + 2, T12[w & 4095])
    i += 3; o += 4
```

## simdutf-019 — Compress an irregular mapping into a tiny table with a cheap hash

### Generic form
Before:
```text
if 'A' <= c <= 'Z': r = c - 65
else if 'a' <= c <= 'z': r = c - 71
else if '0' <= c <= '9': r = c + 4
else if c == '+': r = 62
else if c == '/': r = 63
else: invalid
```
After:
```text
// four 16-entry tables found by an offline search
h = ((A1[c & 15] + (c >> 3) + 1) / 2) & 15   // rounded average
r = c + DELTA[h]                      // correct for all valid c
g = ((A2[c & 15] + (c >> 3) + 1) / 2) & 15
bad = signed_saturating_add(CHECK[g], c) < 0
// c >= 128 needs no table: index reads as 0, result stays bad
```

## simdutf-021 — Switch to a wider stride once a block turns out to be plain

### Generic form
Before:
```text
while i + 64 <= n:
    if plain(block(in, i)): i += 64; continue
    process(block(in, i)); i += 64
process_tail(i)
```
After:
```text
while i + 64 <= n:
    if plain(block(in, i)):
        i += 64
        while i + 128 <= n and plain(block128(in, i)):
            i += 128
        continue
    process(block(in, i)); i += 64
process_tail(i)
```

## simdutf-022 — After a screen fails, skip it for the next few blocks

### Generic form
Before:
```text
for b in 0 .. blocks:
    if screen_is_clean(b): fast(b)
    else: full(b)
```
After:
```text
skip = 0
for b in 0 .. blocks:
    if skip > 0:
        full(b); skip -= 1            // full handles clean blocks too
    else if screen_is_clean(b):
        fast(b)
    else:
        full(b); skip = K
```

## simdutf-023 — Test for the few uniform block shapes before using the general table path

### Generic form
Before:
```text
while i < n:
    e = TABLE[mask(i)]            // the next i waits for this load
    out += convert_by(e.pattern, in, i)
    i += e.consumed
```
After:
```text
while i < n:
    m = mask(i)
    if m == ALL_KIND_A: out += convert_a(in, i); i += STEP_A; continue
    if m == ALL_KIND_B: out += convert_b(in, i); i += STEP_B; continue
    e = TABLE[m]
    out += convert_by(e.pattern, in, i)
    i += e.consumed
```

## simdutf-024 — Compare only the bits a fast path consumes

### Generic form
Before:
```text
m = mask of 64 elements from i
if m == 0xFFF:                 // needs 52 further zero bits
    fast_12(in, i); i += 12
else:
    general(in, i)
```
After:
```text
m = mask of 64 elements from i
if (m & 0xFFF) == 0xFFF:       // only the 12 elements used
    fast_12(in, i); i += 12
else:
    general(in, i)
```

## simdutf-025 — Special-case the removal of exactly one element

### Generic form
Before:
```text
if m != 0:
    for each group g of 8 lanes:
        store(out, o, shuffle(v[g], TABLE[m_g]))
        o += 8 - popcount(m_g)
```
After:
```text
if m != 0 and (m & (m - 1)) == 0:     // exactly one bit
    p = count_trailing_zeros(m)
    store(out, o, v[0 .. p])
    store(out, o + p, v[p + 1 .. 64])
    o += 63
else if m != 0:
    ... general loop ...
```

## simdutf-030 — Patch rare corrections one by one, dense ones with a whole-block select

### Generic form
Before:
```text
m = to_fix(block)
while m != 0:
    j = count_trailing_zeros(m)
    out[o + j] = REPLACEMENT
    m = m & (m - 1)
```
After:
```text
m = to_fix(block)
if popcount(m) > 8:
    store64(out, o, select(m, all(REPLACEMENT), block))
else:
    while m != 0:
        j = count_trailing_zeros(m)
        out[o + j] = REPLACEMENT
        m = m & (m - 1)
```

## simdutf-031 — Do not assemble a padded block with small writes and then load it wide

### Generic form
Before:
```text
bad = scan_blocks(in, n - n % 64)
tmp[0..64] = 0
for j in 0 .. n % 64:
    tmp[j] = in[n - n % 64 + j]
bad |= check64(load64(tmp, 0))      // waits for the small stores
```
After:
```text
// n >= 64; zero padding never sets a flag in either version
bad = scan_blocks(in, n - n % 64)
bad |= check64(load64(in, n - 64))  // plain load of settled memory
```

## simdutf-032 — Process the head separately and align the loads of a long scan

### Generic form
Before:
```text
return scan(in, 0, n)            // start address may be anything
```
After:
```text
if n >= 65536:
    h = (64 - address(in) % 64) % 64
    if h > 0:                        // sum shown; and / first error also work
        return scan(in, 0, h) + scan(in, h, n - h)
return scan(in, 0, n)
```

## simdutf-034 — Process fixed-size chunks independently instead of chaining on "bytes consumed"

### Generic form
Before:
```text
i = 0
while i < 64:                      // next i depends on this one
    e = TABLE[bits(m, i, 12)]
    store(out, o, convert(load16(in, i), e))
    i += e.consumed; o += e.produced
```
After:
```text
// m: elements that end a character; stragglers use the previous byte
for c in 0 .. 4:                   // offsets 0, 16, 32, 48
    k = bits(m, 16*c, 16)
    v = combine(load16(in, 16*c), load16(in, 16*c - 1))
    store(out, o, pack(v, k))      // keep lanes selected by k
    o += popcount(k)
```

## simdutf-035 — Compute the number of blocks ahead of the loop and unroll the body

### Generic form
Before:
```text
while n - i >= 64:                    // loads 64, uses 48
    store(out, o, f(load64(in, i)))
    i += 48; o += 64
```
After:
```text
blocks = 0 if n < 64 else (n - 64) / 48 + 1
for g in 0 .. blocks / 8:
    for j in 0..8:                    // unrolled by the compiler
        store(out, o + 64*j, f(load64(in, i + 48*j)))
    i += 8 * 48; o += 8 * 64
for b in 0 .. blocks % 8:
    store(out, o, f(load64(in, i)))
    i += 48; o += 64
```

## simdutf-036 — Bias values so that the answer lands in the sign bit

### Generic form
Before:
```text
for i in 0..16:
    is3[i] = (x2[i] >= 0xE0)          // comparison per condition
    is4[i] = (x3[i] >= 0xF0)
    must[i] = is3[i] or is4[i]
```
After:
```text
for i in 0..16:
    a = max(0, x2[i] - (0xE0 - 0x80))   // saturating subtract
    b = max(0, x3[i] - (0xF0 - 0x80))
    must[i] = ((a | b) & 0x80) != 0     // top bit only
```

## simdutf-038 — Use a comparison result as minus one instead of masking a constant

### Generic form
Before:
```text
// value x in 0..=63 -> small class index
m = (x < 26)                        // 0 or -1
k = saturating_sub(x, 51)           // 0 for 0..=51
k = k | (m & 13)                    // class 13 for 0..=25
r = x + OFFSET_A[k]
```
After:
```text
m = (x > 25)                        // 0 or -1
k = saturating_sub(x, 51)
k = k - m                           // 0: 0..=25, 1: 26..=51, 2 and up: rest
r = x + OFFSET_B[k]                 // table reordered to match
```

## simdutf-039 — Shift differently in each lane with one multiplication

### Generic form
Before:
```text
for each group (a, b, c, d) of 6-bit values:
    w = a << 18
    w = w | (b << 12)
    w = w | (c << 6)
    w = w | d
```
After:
```text
for each group (a, b, c, d) of 6-bit values:
    x = a * 64 + b                // multiply-add on byte pairs
    y = c * 64 + d
    w = x * 4096 + y              // multiply-add on 16-bit pairs
```

## simdutf-040 — Fold several constant corrections into a single addition

### Generic form
Before:
```text
// (a, b, c, d) = the four bytes of a valid 4-byte character
v = ((a & 7) << 18) | ((b & 63) << 12) | ((c & 63) << 6) | (d & 63)
v = v - 0x10000
hi = 0xD800 + (v >> 10)
lo = 0xDC00 + (v & 0x3FF)
```
After:
```text
// 0xE7C0 = 0xD800 - 0xF000 (old tag) - 0x40 (offset), mod 2^16
x = (a << 8) | ((b & 63) << 2) | ((c >> 4) & 3)
y = ((c & 15) << 6) | (d & 63)
hi = (x + 0xE7C0) mod 2^16
lo = y + 0xDC00
```

## simdutf-041 — Generate the trusting variant from the checking kernel by a compile-time flag

### Generic form
Before:
```text
convert_checked(in, n, out):  kernel tuned over years
convert_trusted(in, n, out):  older, separate algorithm
```
After:
```text
kernel<CHECK>(in, n, out):
    for each block b:
        if CHECK: err |= check(b)       // absent when CHECK is false
        emit(b)
    return not (CHECK and any(err))
convert_checked = kernel<true>
convert_trusted = kernel<false>
```

## simdutf-042 — Drop run-time dispatch when the build already decides the answer

### Generic form
Before:
```text
implementations = [best, middle, fallback]     // always all
call(args): return active.run(args)            // always indirect
```
After:
```text
build:
    include fallback only if no included kernel is guaranteed
    SINGLE = (count of included kernels == 1)
call(args):
    if SINGLE: return ONLY.run(args)           // compile time, direct
    return active.run(args)
```

## simdutf-044 — Pass and return cursors by value so that they stay in registers

### Generic form
Before:
```text
step(ref i, ref o):
    store(out, o, f(load(in, i)))
    i += 16; o += 16
while i + 16 <= n: step(i, o)
tail(ref i, ref o)
```
After:
```text
step(i, o):
    store(out, o, f(load(in, i)))
    return (i + 16, o + 16)
while i + 16 <= n: (i, o) = step(i, o)
(i, o) = tail(i, o)
```

## simdutf-048 — Keep the special load forms for the edges and use plain loads in the main loop

### Generic form
Before:
```text
// each step consumes 48 bytes
while n - i >= 48:
    v = load64_masked(in, i, first 48)
    emit(encode(v))
    i += 48
```
After:
```text
while n - i >= 64:
    v = load64(in, i)            // top 16 bytes ignored by encode
    emit(encode(v))
    i += 48
while n - i >= 48:
    v = load64_masked(in, i, first 48)
    emit(encode(v))
    i += 48
```

## simdutf-049 — Overlap the output too when the tail maps one to one

### Generic form
Before:
```text
(i, o) = convert_blocks(in, n, out)
while i < n:
    (i, o) = convert_one(in, i, out, o)
```
After:
```text
(i, o) = convert_blocks(in, n, out)
r = n - i
// r < 64; the last 64 inputs each give one output
if r > 0 and n >= 64 and all_simple(in, n - 64, 64):
    store64(out, o + r - 64, widen(load64(in, n - 64)))
    (i, o) = (n, o + r)
while i < n:
    (i, o) = convert_one(in, i, out, o)
```

## simdutf-050 — Shift a load so that its unused bytes fall on data already consumed

### Generic form
Before:
```text
i = 0
while i + 28 <= n:                       // reads 28, uses 24
    v = join(load16(in, i), load16(in, i + 12))
    emit(pick(v, lanes 0..12 of each half))
    i += 24
scalar_tail(in, i, n)
```
After:
```text
i = first_block_or_scalar(in, n)         // leaves i = 0 or i >= 24
while i >= 4 and i + 24 <= n:            // reads 4 back, none ahead
    v = join(load16(in, i - 4), load16(in, i + 8))
    emit(pick(v, lanes 4..16 of each half))
    i += 24
scalar_tail(in, i, n)
```

## simdutf-054 — Compress the positions once, then gather every field with a permute

### Generic form
Before:
```text
k = 0
for i in 0 .. 64:
    if ends[i]:
        last[k]  = in[i]
        prev[k]  = in[i-1] if len(i) >= 2 else 0
        prev2[k] = in[i-2] if len(i) >= 3 else 0
        k += 1
```
After:
```text
idx = compress([0, 1, .. 63], ends)      // one instruction
last  = permute(in, idx)
prev  = permute(in, idx - 1) where len >= 2 else 0
prev2 = permute(in, idx - 2) where len >= 3 else 0
```

## simdutf-055 — Pack only the deciding byte of wide elements before testing

### Generic form
Before:
```text
for each vector v of 8 wide elements:     // two rounds for 16
    H = to_mask((v & 0xFC00) == 0xD800)
    L = to_mask((v & 0xFC00) == 0xDC00)
    combine(H, L)
```
After:
```text
for each pair (a, b) of vectors:
    t = pack_bytes(a >> 8, b >> 8)        // 16 top bytes
    H = to_mask((t & 0xFC) == 0xD8)
    L = to_mask((t & 0xFC) == 0xDC)
    combine(H, L)
```

## simdutf-056 — Insert a value through an unused lane and a single shuffle

### Generic form
Before:
```text
s = shuffle(v, GAP[k])               // hole at position k
m = (GAP[k] == HOLE)
r = blend(s, all(NEWLINE), m)
tail = v[15]                         // written separately
```
After:
```text
tail = v[15]                         // written separately
v[15] = NEWLINE
r = shuffle(v, INS[k])               // INS[k] has 15 at position k
```

## simdutf-058 — Store too much, and let the next store cover the excess

### Generic form
Before:
```text
for b in 0 .. blocks:
    store_exact(out, o, v[b], 48)     // several partial stores
    o += 48
```
After:
```text
for b in 0 .. blocks - 1:             // all but the last
    store64(out, o, v[b])             // 16 surplus bytes
    o += 48
if blocks > 0:
    store_exact(out, o, v[blocks - 1], 48)   // closes the run
    o += 48
```

## simdutf-059 — Tell the compiler that a scratch buffer needs no initial value

### Generic form
Before:
```text
encode(in, n):
    tmp = buffer[4096]                 // filled by the compiler
    for each part of in:
        k = produce(part, tmp)
        consume(tmp, k)
```
After:
```text
encode(in, n):
    tmp = buffer[4096] marked "indeterminate"
    for each part of in:
        k = produce(part, tmp)         // writes tmp[0 .. k]
        consume(tmp, k)                // reads only that
```

## simdutf-060 — Work in a private buffer and touch shared memory only with cheap relaxed copies

### Generic form
Before:
```text
for i in 0..n:
    x = atomic_load_relaxed(shared[i])     // one byte at a time
    step(x)
```
After:
```text
while i < n:
    k = min(4096, n - i)
    copy_in_atomic_words(tmp, shared + i, k)  // bytes at the edges
    fast_kernel(tmp, k)
    i += k
```

## simdutf-061 — Turn a per-element state machine into bit masks shifted against each other

### Generic form
Before:
```text
need = 0; ok = true
for i in 0..n:
    if need > 0:
        ok = ok and is_follow(in[i]); need -= 1
    else:
        ok = ok and not is_follow(in[i])
        need = follows(in[i])         // 0, 1, 2 or 3
ok = ok and need == 0
```
After:
```text
carry = 0; ok = true                  // input padded to 64 with plain
for each block of 64:
    (F, L1, L2, L3) = masks(follow, lead of >=1, >=2, >=3)
    want = (L1 << 1) | (L2 << 2) | (L3 << 3)     // 67-bit value
    ok = ok and ((want mod 2^64) | carry) == F
    carry = want >> 64
ok = ok and carry == 0
```
