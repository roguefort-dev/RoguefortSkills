# Before/after examples for highway cards (89 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## highway-NNN /{p=1;print;next} /^## /{p=0} p' highway.md

## highway-001 — Sample whole cache lines at random positions instead of single elements

### Generic form
Before:
```text
p = a[random(n)]; q = a[random(n)]; r = a[random(n)]   // 3 misses, 3 samples
pivot = median3(p, q, r)
```
After:
```text
chunks = n / L                       // L = elements per cache line
for g in 0..2
    c0, c1, c2 = three random chunk indices below chunks
    for lane in 0..L                 // one vector operation
        sample[g*L + lane] = median3(a[c0*L+lane], a[c1*L+lane], a[c2*L+lane])
sort_small(sample)                   // 6 misses, 6*L elements examined
pivot = sample[L]
```

## highway-002 — Switch to a cheaper estimator when the subproblem is small

### Generic form
Before:
```text
function split_value(a, n)
    sample = draw_random_sample(a, n)
    check_if_sorted(sample)
    sort(sample)
    return balanced_rank(sample)
```
After:
```text
function split_value(a, n)
    if n <= 8 * LEAF
        s = (n - 1) / 8
        m0 = median3(a[0],   a[3*s], a[6*s])
        m1 = median3(a[s],   a[4*s], a[7*s])
        m2 = median3(a[2*s], a[5*s], a[n-1])
        (lo, mid, hi) = sort3(m0, m1, m2)
        if lo < hi: return mid < hi ? mid : lo    // both sides non-empty
    return thorough_split_value(a, n)
```

## highway-003 — Reuse the sample you already drew to detect easy inputs, then verify in one linear pass

### Generic form
Before:
```text
function recurse(a, n)
    sample = draw_sample(a, n)
    pivot = choose(sample)
    k = partition(a, n, pivot)       // full work even for constant or sorted data
    recurse(a[0..k]); recurse(a[k..n])
```
After:
```text
function recurse(a, n)
    sample = draw_sample(a, n)       // sample order follows address order
    if inversions(sample) <= 1 and is_sorted(a, n): return
    if all_equal(sample)
        i = first_index_not_equal(a, n, sample[0])
        if i == n: return
    pivot = choose(sample)
    k = partition(a, n, pivot)
    recurse(a[0..k]); recurse(a[k..n])
```

## highway-004 — Partition two-valued data by counting and overwriting, and undo if a third value appears

### Generic form
Before:
```text
k = partition(a, n, pivot)      // compare, shuffle, two stores per vector
sort(a[0..k])                   // each side is constant, but still visited
sort(a[k..n])
```
After:
```text
countL = 0                      // n is a multiple of B; mask the tail otherwise
for i in 0..n step B
    v = load(a + i)
    if any(v != L and v != R)
        fill(a, 0, countL, L); fill(a, countL, i, R)   // a[0..i] is valid again
        return NOT_TWO_VALUED
    countL += count(v == L)
    store(a + i, broadcast(L))
fill(a, countL, n, R)
return DONE
```

## highway-006 — Sort indices by packing key and index into one wide integer

### Generic form
Before:
```text
idx = [0, 1, ..., n-1]
stable_sort(idx, by (i, j) -> key[i] < key[j])    // two random loads per compare
```
After:
```text
function order_bits(f)              // IEEE float32 to order-preserving uint32
    b = bits(f)
    return (b >> 31) ? ~b : b | 0x80000000
for i in 0..n: pair[i] = (uint64(order_bits(key[i])) << 32) | i
sort_u64(pair, n)
for i in 0..n: idx[i] = low32(pair[i])
```

## highway-007 — Give each bucket of keys a one-byte seed so that lookups need a single small table read

### Generic form
Before:
```text
i = hash(key) % capacity
while table[i].key != key and table[i] is used
    i = (i + 1) % capacity          // unpredictable number of steps
return table[i].key == key
```
After:
```text
// query
s = seed[hash(key) & bucket_mask]            // 1 byte, small array
return table[slot(hash(key), s)] == key
// build
for bucket in buckets ordered by size, largest first
    for s in 0..256
        if slot(hash(k), s) are distinct and free for all k in bucket
            seed[bucket] = s; mark the slots as used; break
    if no s fits: evict an overlapping bucket or retry with another hash key
```

## highway-008 — Compute once which pairs could ever conflict, and test only those for each candidate

### Generic form
Before:
```text
for seed in candidates
    pos[k] = base[k] + (mix(h[k], seed) & (W - 1))   for all k in 0..m
    ok = true
    for i in 0..m: for j in i+1..m
        if pos[i] == pos[j]: ok = false
    if ok: return seed
```
After:
```text
close = [(i, j) for i < j if abs(base[i] - base[j]) < W]   // once
for seed in candidates
    pos[k] = base[k] + (mix(h[k], seed) & (W - 1))   for all k in 0..m
    ok = true
    for (i, j) in close                   // usually empty
        if pos[i] == pos[j]: ok = false
    if ok: return seed
```

## highway-009 — Decouple a two-parameter search and stop at the first proof of failure

### Generic form
Before:
```text
for seed in seeds
    groups = split(keys, seed)
    if every group has some m in multipliers with
           distinct(f(k, seed, m) for k in group)       // f recomputed in full
        return success
```
After:
```text
seed = the tried seed with the smallest largest group
groups = split(keys, seed)
parallel for g in groups
    pre = [precompute(k, seed) for k in g]     // independent of m
    for m in multipliers
        v = sort(combine(p, m) for p in pre)
        if all_unique(v): mult[g] = m; break   // stops at first duplicate
```

## highway-010 — Offer a reduced finalisation when the caller needs less than the full guarantee

### Generic form
Before:
```text
digest = xor over state words w of encrypt_10_rounds(w, subkeys)
return encrypt_10_rounds(digest ^ nonce_term, k3)
```
After:
```text
// variant for accidental corruption with a public key; different output by design
digest = xor over state words w of encrypt_4_rounds(w, subkeys)
return digest ^ encrypt_4_rounds(nonce, k2)
```

## highway-011 — Split a full node unevenly when inserts arrive in order

### Generic form
Before:
```text
split_at = total / 2                  // sorted inserts leave nodes half full
```
After:
```text
split_at = total / 2
if node is last and new_key is the largest:       split_at = total - 1
else if node is first and new_key is the smallest: split_at = 1
move keys[split_at..total] to the new node
```

## highway-013 — Visit items in a different pseudo-random order per worker with one addition and a modulo

### Generic form
Before:
```text
for i in 1..n: visit((w + i) % n)          // all workers move in convoy
```
After:
```text
step = the w-th number with gcd(step, n) == 1     // computed once
p = w
for i in 1..n                              // p itself is visited first
    p = (p + step) % n
    visit(p)
```

## highway-014 — Leave the unaffected prefix alone and start compacting at the first removal

### Generic form
Before:
```text
out = 0
for i in 0..n
    if not drop(a[i])
        a[out] = a[i]; out += 1     // rewrites every element, moved or not
return out
```
After:
```text
i = 0
while i < n and not drop(a[i]): i += 1    // vectorised: test a group of blocks at once
out = i
for i in (i + 1)..n
    if not drop(a[i])
        a[out] = a[i]; out += 1
return out
```

## highway-015 — Pass on a position you already know instead of searching for it again

### Generic form
Before:
```text
slot = find_slot(leaf, key)
if leaf is full: split_and_insert(leaf, key)
function split_and_insert(leaf, key)
    s = 0
    while s < leaf.count and leaf.key[s] < key: s += 1     // known already
```
After:
```text
slot = find_slot(leaf, key)
if leaf is full: split_and_insert(leaf, slot, key)
function insert_with_hint(pos, key)
    if key_before(pos) < key and key < key_at(pos)
        insert_at(pos, key)           // no descent
    else: insert(key)
```

## highway-017 — Seed a random generator from the operating system once per thread, and give small calls a fast exit

### Generic form
Before:
```text
function sort(a, n)
    rng = seed_from_os()            // system call every time
    scratch = heap_alloc(SCRATCH)
    quicksort(a, n, rng, scratch)
    heap_free(scratch)
```
After:
```text
thread_local rng = none
function sort(a, n)
    if n <= 1: return
    if rng is none: rng = seed_from_os()
    scratch = stack_array(SCRATCH)  // small, fixed upper bound
    quicksort(a, n, rng, scratch)
```

## highway-018 — Store spare hash bits with each candidate and reject mismatches without touching the data

### Generic form
Before:
```text
for p in bucket[hash(x)]
    if data[p..p+5] == x: consider(p)        // likely cache miss per candidate
```
After:
```text
h = wide_hash(x)
b = h >> (64 - INDEX_BITS)
tag = (h >> (64 - INDEX_BITS - 8)) & 255     // bits the index does not contain
for e in bucket[b]                           // e = tag << 24 | position
    if (e >> 24) != tag: continue            // rejected without a miss
    p = e & 0xFFFFFF
    if data[p..p+5] == x: consider(p)
```

## highway-020 — Replace a large precombined table by a compact index table plus arithmetic

### Generic form
Before:
```text
t = dense[x & 4095]                  // 4096 * 4 bytes: symbol, freq, bias
x = t.freq * (x >> 12) + t.bias
```
After:
```text
slot = x & 4095
s = slot_to_symbol[slot]             // 4096 * 1 byte
x = freq[s] * (x >> 12) + slot - start[s]    // 256 entries, or registers
```

## highway-021 — Compute the interval index with a small polynomial and place the interval borders accordingly

### Generic form
Before:
```text
k = 0
for t in 0..7: k += (y >= threshold[t])
```
After:
```text
// borders are where the cubic crosses an integer, so they differ slightly
y2 = y * y
k = int((k3 * y + k2) * y2 + (k1 * y + k0))
k = clamp(k, 0, 7)
```

## highway-024 — Replace a 256-entry table by two 16-entry tables if the function splits over nibbles

### Generic form
Before:
```text
for i in 0..n: out[i] = TABLE256[in[i]]        // address depends on data
```
After:
```text
// here for bit reversal; combine with + for bit counting
for each vector v
    lo = shuffle(G, v and 0x0F)               // G[k] = f(k)
    hi = shuffle(H, (v >> 4) and 0x0F)        // H[k] = f(k << 4)
    store(lo xor hi)
```

## highway-025 — Pick a specialised small-size kernel through a table indexed by the rounded-up log2 of the size

### Generic form
Before:
```text
if n <= 4:       sort4(a, n)
else if n <= 8:  sort8(a, n)
else if n <= 16: sort16(a, n)
else if n <= 32: sort32(a, n)
else:            sort64(a, n)
```
After:
```text
kernels = [sort1, sort2, sort4, sort8, sort16, sort32, sort64]
class = n <= 1 ? 0 : bit_width(n - 1)     // ceil(log2(n))
kernels[class](a, n)                      // handles (size/2, size] with padding
```

## highway-026 — Swap exceptional values for an ordinary sentinel, count them, and restore them at the end

### Generic form
Before:
```text
function less(x, y)                 // called in the innermost loop
    if is_nan(x): return false
    if is_nan(y): return true
    return x < y
sort(a, n, less)
```
After:
```text
nans = 0
for i in 0..n                       // vectorised compare + blend
    if is_nan(a[i]): a[i] = +INF; nans += 1
sort(a, n, plain_less)
fill(a, n - nans, n, NAN)
```

## highway-027 — Issue two independent lookups unconditionally when skipping the second would create a dependency

### Generic form
Before:
```text
e = table[b1]
if matches(e, fp1): return true     // second load waits on this
return matches(table[b2], fp2)
```
After:
```text
e1 = table[b1]
e2 = table[b2]                      // both addresses come from one hash
return matches(e1, fp1) | matches(e2, fp2)
```

## highway-028 — Always perform the read or write and make only the cursor movement conditional

### Generic form
Before:
```text
if x >= limit
    write16(out, low16(x)); out += 2
    x = x >> 16
...
if x < LOW
    x = (x << 16) | read16(in); in += 2
```
After:
```text
full = (x >= limit)                  // 0 or 1
write16(out, low16(x))               // harmless if not committed
out += 2 * full
x = x >> (16 * full)
...
need = (x < LOW)                     // 0 or 1
w = read16(in)                       // always readable: keep slack at the end
x = need ? (x << 16) | w : x         // conditional move
in += 2 * need
```

## highway-029 — Run an unchecked interior loop while far from every limit, then a fully checked loop

### Generic form
Before:
```text
while tokens remain
    if lit_len > out_left or lit_len > lit_left: fail
    copy(out, lit, lit_len)                      // variable length
    if dist > out_pos or match_len > out_left: fail
    copy_overlapping(out, out - dist, match_len)
```
After:
```text
while tokens remain and out_left >= 64 and lit_left >= 8 and off_left >= 2
    if lit_len < 7: copy8(out, lit)              // always 8 bytes
    else: checked_copy(out, lit, lit_len)
    advance out and lit by lit_len
    if match_len <= 16 and 16 <= dist <= out_pos: copy16(out, out - dist)
    else: checked_match(out, dist, match_len)
    advance out by match_len
while tokens remain: same as before              // tail and malformed input
```

## highway-031 — Let callers declare what they know about the input and drop the special cases

### Generic form
Before:
```text
function log(x)
    tiny = x < MIN_NORMAL
    x = tiny ? x * SCALE : x
    r = core(x)
    return tiny ? r - LOG_SCALE : r
```
After:
```text
function log<HANDLE_SUBNORMALS = true>(x)
    if HANDLE_SUBNORMALS                   // decided at compile time
        tiny = x < MIN_NORMAL
        x = tiny ? x * SCALE : x
    r = core(x)
    return HANDLE_SUBNORMALS and tiny ? r - LOG_SCALE : r
```

## highway-032 — Get an all-ones mask for negative values by an arithmetic shift, without constants

### Generic form
Before:
```text
mask = (x < 0) ? -1 : 0                  // compare, constant, maybe 64-bit emulation
```
After:
```text
mask = x >> (BITS - 1)                   // arithmetic
// 64-bit lanes with only 32-bit shifts
s = each 32-bit part >> 31
mask = copy the upper part of each 64-bit lane to both parts
```

## highway-034 — Probe a hash table in batches: hash all, prefetch all, then collect misses without branching

### Generic form
Before:
```text
for q in 0..n
    found[q] = in_bucket(table[h1(key[q])], key[q])      // stall per key
    if not found[q]                                      // unpredictable
        found[q] = in_bucket(table[h2(key[q])], key[q])
```
After:
```text
for each group of G keys starting at s
    b[0..G] = h1(key[s..s+G])            // vectorised
    for j in 0..G: prefetch(table[b[j]])
    misses = 0
    for j in 0..G
        found[s+j] = in_bucket(table[b[j]], key[s+j])
        miss[misses] = j                 // always written
        misses += (found[s+j] == false)
    for t in 0..misses
        j = miss[t]
        found[s+j] = in_bucket(table[h2(key[s+j])], key[s+j])
```

## highway-035 — Run independent streams in separate passes if together they do not fit in the registers

### Generic form
Before:
```text
for i in 0..steps
    state0 = round(state0, in[2*i])         // 13 registers
    state1 = round(state1, in[2*i + 1])     // 13 more: spills with 16 registers
```
After:
```text
for c in 0..steps step CHUNK                // CHUNK of input fits in L1
    e = min(c + CHUNK, steps)
    if registers >= 32
        for i in c..e: state0 = round(state0, in[2*i]); state1 = round(state1, in[2*i+1])
    else
        for i in c..e: state0 = round(state0, in[2*i])
        for i in c..e: state1 = round(state1, in[2*i + 1])
```

## highway-036 — Pad unused slots with a sentinel so the hot path never reads the element count

### Generic form
Before:
```text
slot = count_le(node.key[0..CAPACITY], x)
return min(slot, node.count)          // count lives in another cache line
```
After:
```text
// unused slots hold MAX
if x == MAX: return node.count        // rare
return count_le(node.key[0..CAPACITY], x)
```

## highway-039 — Evaluate polynomials as a tree rather than as one chain

### Generic form
Before:
```text
p = ((c4 * x + c3) * x + c2) * x + c1
p = p * x + c0                            // 4 dependent steps
```
After:
```text
// rounding differs slightly
x2 = x * x
p01 = c1 * x + c0
p23 = c3 * x + c2                         // independent of p01
p = x2 * (x2 * c4 + p23) + p01
```

## highway-041 — Zero the destination of instructions that merge into their old output

### Generic form
Before:
```text
for i in 0..n
    d = gather(base, index[i])         // d also depends on the old d
```
After:
```text
for i in 0..n
    d = 0                              // zeroing idiom, ends the chain
    d = gather_merge(d, base, index[i], all_lanes)
```

## highway-042 — Move a value between register files directly instead of through a store and reload

### Generic form
Before:
```text
store(tmp, v)
x = tmp[k]
```
After:
```text
x = first_lane(shift_lanes_down(v, k))      // k == 0: just the move
```

## highway-044 — Get the middle of three values by XORing them all with the minimum and maximum

### Generic form
Before:
```text
if x > y: swap(x, y)
if y > z: swap(y, z)
if x > y: swap(x, y)      // third compare-exchange on wide keys
return y
```
After:
```text
lo = min(min(x, y), z)
hi = max(max(x, y), z)
return x ^ y ^ z ^ lo ^ hi
```

## highway-046 — Choose hash steps by what the vector unit does cheaply: xor-shift and one-width multiplies

### Generic form
Before:
```text
(hi, lo) = widening_multiply_64(key ^ K0, K1)   // no vector instruction
h = hi ^ lo                                     // scalar, can collide
```
After:
```text
x = key ^ seed              // all 32-bit lanes at once
x = x ^ (x >> 16)
x = x * 0x21F0AAAD          // odd, so reversible modulo 2^32
x = x ^ (x >> 15)
x = x * 0xF35A2D97
x = x ^ (x >> 15)           // a different hash function, still a bijection
```

## highway-048 — Use a float division for integer quotients that fit in the mantissa

### Generic form
Before:
```text
for each lane: q[lane] = value[lane] / range[lane]      // scalar integer divide
```
After:
```text
// value < 2^24, 1 <= range < 2^12
q = truncate_to_int(to_float(value) / to_float(range))  // all lanes at once
```

## highway-049 — Round floats and build powers of two by adding a magic constant

### Generic form
Before:
```text
half = (x < 0) ? -0.5 : +0.5
qi = int(x * INV_LN2 + half)
q = float(qi)
scale = as_float((qi + 127) << 23)          // 2^qi
```
After:
```text
// ties round to even instead of away from zero
MAGIC = 12582912.0                          // 1.5 * 2^23
q = (x * INV_LN2 + MAGIC) - MAGIC
EXP_MAGIC = 8388735.0                       // 2^23 + 127
scale = as_float(bits(q + EXP_MAGIC) << 23) // 2^q for -126 <= q <= 127
```

## highway-050 — Replace a piecewise coefficient table with one global rational fit after removing the pole

### Generic form
Before:
```text
k = count of thresholds t[0..7] that are <= y
a = A[k]; b = B[k]; c = C[k]; d = D[k]        // 4 to 6 lookups per vector
return y * (a * y + b) / (c * y + d)
```
After:
```text
// approximation; coefficients differ
u = y * y
p = (p2 * u + p1) * u + p0
q = q1 * u + q0
pole = (HALF_PI - y) * (HALF_PI + y)          // tangent: exact singularity
return y * p / (pole * q)
```

## highway-051 — Order the operands first so that one division covers all cases

### Generic form
Before:
```text
q = |y / x|
if q > 1: r = HALF_PI - poly(1 / q)       // vector code computes both divisions
else: r = poly(q)
```
After:
```text
lo = min(|x|, |y|); hi = max(|x|, |y|)
q = (hi == 0) ? 0 : lo / hi
r = poly(q)
if |y| > |x|: r = HALF_PI - r             // then fix quadrant and sign
```

## highway-053 — Shift the range-reduction boundaries so that the critical point lies inside an interval

### Generic form
Before:
```text
e = exponent(x); m = mantissa(x)         // m in [1, 2)
if m > 1.5: m = m / 2; e = e + 1          // compare and two selects
```
After:
```text
b = bits(x) + 0x00400000                  // carries into the exponent if m >= 1.5
e = (b >> 23) - 127
y = as_float(bits(x) - (e << 23))         // y in [0.75, 1.5)
z = y - 1                                 // fit log(1 + z)
```

## highway-054 — Evaluate narrow-format functions in the next wider format and round once

### Generic form
Before:
```text
r = exp_half_native(x)                 // separate kernel, error accumulates in 11 bits
```
After:
```text
r = to_half(exp_single(to_single(x)))   // each half of the vector separately
```

## highway-056 — Convert integers to floating point by inserting them into the mantissa of a large constant

### Generic form
Before:
```text
for each lane: out[lane] = scalar_convert(v[lane])     // out of and back into the vector
```
After:
```text
// v: signed 64-bit; shifts are logical
hi = as_double((v >> 32) ^ 0x4530000080000000)        // 2^84 + 2^63 + upper part
lo = as_double((v & 0xFFFFFFFF) | 0x4330000000000000) // 2^52 + lower part
out = (hi - as_double(0x4530000080100000)) + lo       // order matters
```

## highway-057 — Split off the sign bit to use an unsigned-by-signed multiply without overflow

### Generic form
Before:
```text
for each group of 4: sum += int16(a[k]) * int16(b[k])     // widen both, 2x the vectors
```
After:
```text
lo = a and 0x7F; hi = a and 0x80               // as unsigned: a = lo - hi
p = pair_madd(hi, b) - pair_madd(lo, b)          // = -(a0*b0 + a1*b1), fits in 16 bits
sum += pair_madd16(p, -1)                        // negate and widen to 32 bits
```

## highway-058 — Emulate a carry-less multiply by spreading bits so that carries fall into gaps

### Generic form
Before:
```text
r = 0
for i in 0..32
    if (b >> i) & 1: r ^= a << i
```
After:
```text
// a, b: 32 bits; result: 64 bits
for k in 0..4
    A[k] = a & (0x11111111 << k)
    B[k] = b & (0x11111111 << k)
r = 0
for k in 0..4
    t = 0
    for j in 0..4: t ^= A[j] * B[(k - j) & 3]      // 64-bit product
    r |= t & (0x1111111111111111 << k)
```

## highway-060 — Share one compiled implementation among key types by mapping them to one unsigned form

### Generic form
Before:
```text
class Tree<Key>            // full copy of the code for i32, u32, i64, u64, pointers
```
After:
```text
class TreeImpl<Unsigned>   // only u32 and u64
class Tree<Key>
    function encode(k): return bits(k) XOR (Key is signed ? SIGN_BIT : 0)
    function insert(k): impl.insert(encode(k))
    function decode(u): return as Key (u XOR (Key is signed ? SIGN_BIT : 0))
```

## highway-061 — Choose between a tree and a chain according to the number of registers

### Generic form
Before:
```text
s = ((m0 + m1) + (m2 + m3)) + ((m4 + m5) + m6)     // seven values live at once
```
After:
```text
if REGISTERS >= 32
    s = ((m0 + m1) + (m2 + m3)) + ((m4 + m5) + m6)
else
    a = m0; a += m2; a += m4; a += m6            // each m computed just before use
    b = m1; b += m3; b += m5
    s = a + b
```

## highway-063 — Compile an additional version in which a run-time size is a constant

### Generic form
Before:
```text
function kernel(p, n)
    N = query_vector_length()              // unknown to the compiler
    half = make_mask(N / 2)
    ...
```
After:
```text
function kernel<FIXED>(p, n)
    N = (FIXED != 0) ? FIXED : query_vector_length()
    ...                                     // masks and shifts fold to immediates
kernel_ptr = (query_vector_length() == 32) ? kernel<32> : kernel<0>
```

## highway-064 — Phrase the cold path differently so that the compiler does not move its work into the hot loop

### Generic form
Before:
```text
for each vector
    if not all_true(m1 or m2)              // could be one fused test
        i = first_true(not (m1 or m2))     // "m1 or m2" is now a shared value
        return i
```
After:
```text
for each vector
    if not all_true(m1 or m2)
        i = first_true(neither(m1, m2))    // same result because m1 and m2 are exclusive
        return i
```

## highway-065 — Let rarely called slow paths save registers themselves so that the fast path does not have to

### Generic form
Before:
```text
function push(q, x)
    if q.size == q.capacity: grow(q)          // forces saves in push on every call
    q.data[q.size] = x; q.size += 1
```
After:
```text
@preserve_most @noinline
function grow_slow(q): ...                    // saves what it uses

function push(q, x)
    if unlikely(q.size == q.capacity): grow_slow(q)
    q.data[q.size] = x; q.size += 1
```

## highway-067 — State known ranges so that the compiler can drop code for impossible cases

### Generic form
Before:
```text
function sort_9_to_16(p, n)
    for i in n..16: buf[i] = PAD               // compiled for any n
```
After:
```text
function sort_9_to_16(p, n)
    debug_assert(n >= 9 and n <= 16)
    assume(n >= 9)
    assume(n <= 16)
    for i in n..16: buf[i] = PAD               // at most 7 iterations
```

## highway-068 — Partition in place with vectors by parking the ends in registers and always reading the fuller side

### Generic form
Before:
```text
i = 0
for j in 0..n
    if a[j] <= pivot          // unpredictable, once per element
        swap(a[i], a[j])
        i += 1
return i
```
After:
```text
// n is a multiple of B and n >= 2*B; smaller parts go through a side buffer
first = load(a[0..B]); last = load(a[n-B..n])
readL = B; readR = n - B; writeL = 0; remaining = n
function put(block)
    k = count(block <= pivot)
    packed = left_pack(block, block <= pivot)   // small keys, then large keys
    store(a + writeL, packed)
    store(a + writeL + remaining - B, packed)
    writeL += k; remaining -= B
while readL < readR
    gapL = readL - writeL
    if gapL > B: readR -= B; put(load(a + readR))
    else:        put(load(a + readL)); readL += B    // must load before storing
put(first); put(last); return writeL
```

## highway-069 — Split a vector into both output sides with one permute and two overlapping full-width stores

### Generic form
Before:
```text
mask = block <= pivot
left  = left_pack(block, mask)
right = left_pack(block, not mask)
k = count(mask)
masked_store(out + writeL, left, first k lanes);          writeL += k
masked_store(out + writeR - (B - k), right, first B-k lanes); writeR -= B - k
```
After:
```text
mask = block <= pivot
both = partition_shuffle(block, mask)    // accepted first, rejected last
k = count(mask)
store(out + writeL, both);      writeL += k
store(out + writeR - B, both);  writeR -= B - k
// needs writeR - writeL >= 2*B before the step
```

## highway-070 — Sort small arrays as a matrix: sort the columns with a network, then merge the rows

### Generic form
Before:
```text
for i in 1..n                       // small n, called at every leaf
    x = a[i]; j = i
    while j > 0 and a[j-1] > x      // mispredicts
        a[j] = a[j-1]; j -= 1
    a[j] = x
```
After:
```text
rows[0..4] = load a into 4 rows of 4, pad with MAX
for (p, q) in [(0,2),(1,3),(0,1),(2,3),(1,2)]     // sorts all 4 columns
    (rows[p], rows[q]) = (min(rows[p], rows[q]), max(rows[p], rows[q]))
// columns are sorted; merge them, still with whole-row operations
merge_columns_pairwise(rows)        // width 1 -> 2: shuffles + min/max
merge_columns_pairwise(rows)        // width 2 -> 4
store first n lanes of rows to a
```

## highway-072 — Let sloppy vector stores overrun into a small staging buffer, then bulk-copy to the exact destination

### Generic form
Before:
```text
for i in 0..n step B
    m = keep(load(in + i))
    packed = left_pack(load(in + i), m)
    masked_store(out, packed, first count(m) lanes)    // must not overrun
    out += count(m)
```
After:
```text
for s in 0..n step BLOCK                 // BLOCK ~ 2 KiB, buffer has B spare lanes
    c = 0
    for i in s..min(s + BLOCK, n) step B
        m = keep(load(in + i))
        store(buf + c, left_pack(load(in + i), m))      // full store, may overrun
        c += count(m)
    copy(out, buf, c); out += c
```

## highway-073 — Count matches in narrow lanes and widen only just before they can overflow

### Generic form
Before:
```text
total = 0
for i in 0..n step B
    total += popcount(to_scalar_mask(load(a + i) == x))
```
After:
```text
total = 0
for s in 0..n step 255 * B              // 8-bit lanes: at most 255 steps
    c = zero_vector_u8
    for i in s..min(s + 255 * B, n) step B
        c = c - (load(a + i) == x)      // true is -1
    total += sum_widened(c)
```

## highway-074 — Find the position of an extreme value by tracking a block number per lane

### Generic form
Before:
```text
best = a[0]; at = 0
for i in 1..n
    if a[i] < best          // branch or a serial chain of selects
        best = a[i]; at = i
return at
```
After:
```text
acc = vector(MAX_VALUE); blk = vector(K)   // K blocks per segment, K fits a lane
c = K                                       // counts down: larger = earlier
for i in 0..n step B                        // n <= K*B, tail padded with MAX_VALUE
    v = load(a + i)
    lt = v < acc                            // strict, so earlier values win
    acc = select(lt, v, acc)
    blk = select(lt, vector(c), blk)
    c -= 1
m = reduce_min(acc)
e = reduce_max(select(acc == m, blk, 0))    // 0 is never a valid block number
lane = first lane with acc == m and blk == e
return (K - e) * B + lane
```

## highway-075 — Build the offset-by-one vector from two registers instead of loading it again

### Generic form
Before:
```text
for i in 0..n - B step B              // n - 1 pairs
    a0 = load(x + i)
    a1 = load(x + i + 1)              // second load, crosses cache lines
    if any(a1 < a0): return false
```
After:
```text
cur = load(x)
for i in 0..n - 2*B + 1 step B
    next = load(x + i + B)
    shifted = concat_shift(cur, next, 1)   // lanes 1..B-1 of cur, lane 0 of next
    if any(shifted < cur): return false
    cur = next
check the remaining pairs one vector or element at a time
```

## highway-076 — Pack two results into one horizontal sum by giving each lane a combined weight

### Generic form
Before:
```text
bits  = horizontal_sum(select(mask, [1, 2, 4, 8, ...], 0))
count = horizontal_sum(select(mask, 1, 0))
```
After:
```text
weights = [1 + 2^B, 2 + 2^B, 4 + 2^B, 8 + 2^B, ...]   // B lanes
s = horizontal_sum(select(mask, weights, 0))
bits  = s & (2^B - 1)
count = s >> B
```

## highway-077 — Find a slot in a sorted node by counting smaller keys instead of binary searching

### Generic form
Before:
```text
lo = 0; hi = node.count
while lo < hi                         // unpredictable
    mid = (lo + hi) / 2
    if node.key[mid] < x: lo = mid + 1
    else: hi = mid
return lo
```
After:
```text
// unused slots hold MAX, so "key < x" is false there
c = zero vector
for i in 0..CAPACITY step B
    c = c - (load(node.key + i) < x)  // true is -1
return horizontal_sum(c)
```

## highway-078 — Rewrite a comparison into the form your instruction set has natively

### Generic form
Before:
```text
for each vector v                        // unsigned <= is emulated
    m = not ((v xor SIGN) >signed (t xor SIGN))
    count += popcount(m)
```
After:
```text
for each vector v
    count += popcount(max(v, t) == t)    // same as v <= t

// if there is no native unsigned max at this width
for each vector v
    above += popcount(v > t)
count = total_lanes - above              // one inversion in total
```

## highway-080 — Give each lane and thread its own non-overlapping random stream through jump-ahead

### Generic form
Before:
```text
for i in 0..n: out[i] = next(state)      // each step waits for the previous one
```
After:
```text
s = seed_state(seed)
repeat thread times: s = long_jump(s)     // 2^192 steps
for k in 0..B: lane_state[k] = s; s = jump(s)    // 2^128 steps
for i in 0..n step B                      // different sequence by design
    store first min(B, n - i) of next_vector(lane_state) to out + i
```

## highway-081 — Turn a comparison result into a 64-bit integer with four bits per byte

### Generic form
Before:
```text
w = mask and [1, 2, 4, ..., 128, 1, 2, 4, ..., 128]
bits = horizontal_add(w[0..8]) | horizontal_add(w[8..16]) << 8
if bits != 0: index = count_trailing_zeros(bits)
```
After:
```text
for j in 0..8: byte[j] = (mask16[j] >> 4) & 255     // one narrowing shift
nib = the 8 bytes as a 64-bit integer
if nib != 0: index = count_trailing_zeros(nib) / 4
// also: count = popcount(nib) / 4, all = (nib == ~0)
```

## highway-082 — Reduce with cheap lane-wise operations until one special horizontal instruction finishes the job

### Generic form
Before:
```text
lo = widen_to_16(v[0..8]); hi = widen_to_16(v[8..16])
result = min(horizontal_min16(lo), horizontal_min16(hi))
```
After:
```text
// v: 16 unsigned bytes; each 16-bit unit gets the minimum of its two bytes
p = min_bytes(v, shift_right_each_16bit(v, 8))      // upper byte becomes 0
result = horizontal_min16(p)
// for wider vectors first: v = min_bytes(lower_half(v), upper_half(v))
```

## highway-083 — Serve signed, reversed and other variants with one kernel by flipping bits before and after

### Generic form
Before:
```text
max_signed(v) = generic_reduction(v)             // log2(N) shuffle and max steps
```
After:
```text
// bytes; umin is the fast native reduction
min_signed(v)   = umin(v xor 0x80) xor 0x80
max_unsigned(v) = umin(v xor 0xFF) xor 0xFF
max_signed(v)   = umin(v xor 0x7F) xor 0x7F
sum_signed(v)   = as_signed(sum_unsigned(v))     // same bits modulo 2^k
```

## highway-084 — Emulate a missing narrow operation with a wider one and a mask

### Generic form
Before:
```text
lo = widen16(v[0..8]) >> k; hi = widen16(v[8..16]) >> k
r = narrow8(lo, hi)
```
After:
```text
r = shift_right_each_16bit(v, k) and (0xFF >> k)       // for every byte

// with a per-byte bit-matrix instruction
r = bit_matrix(v, MATRIX_SHIFT[k])
s = bit_matrix(v, all rows select bit 7)               // 0x00 or 0xFF: sign mask
```

## highway-085 — Compare multi-word keys by combining per-word results and moving the result, not the inputs

### Generic form
Before:
```text
for each pair k
    if a.hi[k] != b.hi[k]: r[k] = a.hi[k] < b.hi[k]
    else: r[k] = a.lo[k] < b.lo[k]
```
After:
```text
lt = (a < b); eq = (a == b)              // per 64-bit word, as all-ones masks
lt_lo_up = shift lt by one word           // low result under the high word
r_hi = lt or (eq and lt_lo_up)            // one three-input operation
r = copy the high word's result to both words
```

## highway-087 — Hash with a bijection so that the bucket number already verifies part of the key

### Generic form
Before:
```text
h = hash(key)                       // any hash; collisions possible
b = h & (2^M - 1)
found = any(slot.key == key for slot in table[b])    // 32 bits per slot
```
After:
```text
h = bijective_mix(key)              // x ^= x >> 16; x *= ODD; ... reversible
b  = h & (2^M - 1)                  // M >= 18
fp = h >> 18                        // the other 14 bits
b2 = b ^ (fp + 1)                   // second choice, never equal to b
found = any(e == (fp | TAG1) for e in table[b])
     or any(e == (fp | TAG2) for e in table[b2])     // 16 bits per slot
```

## highway-089 — Store sorted keys as offsets from a per-node base in the narrowest width that fits

### Generic form
Before:
```text
node: key[61] as u64                  // 488 bytes
slot = count_less(node.key, x)
```
After:
```text
node: base as u64, mode, offs[488 / width] // up to 488 keys in the same space
function lower_slot(node, x)
    if x <= node.base: return 0
    d = x - node.base
    if d > max_offset(node.mode): return node.count
    return count_less(node.offs, d)   // unused slots hold the maximum
```

## highway-091 — Offset parallel streams within a page so they do not fight for the same cache sets

### Generic form
Before:
```text
off = 0
for i in 0..K
    stream[i] = base + off                  // often equal modulo 4096
    off += round_up(capacity[i], 4096)
```
After:
```text
SKEW = (4096 / K) rounded down to a multiple of 64
off = 0
for i in 0..K
    stream[i] = base + off + i * SKEW
    off = round_up(off + i * SKEW + capacity[i], 4096)
```

## highway-092 — Collect a full cache line of results locally and write it past the cache

### Generic form
Before:
```text
parallel for r in 0..rows
    out[r] = dot(matrix[r], v)              // neighbours share a line
```
After:
```text
L = values per cache line
parallel for c in 0..rows / L
    local buf[L]                            // aligned
    for k in 0..L: buf[k] = dot(matrix[c * L + k], v)
    stream_store(out + c * L, buf, L)       // out is line-aligned
store_fence()
for r in rows - rows % L..rows: out[r] = dot(matrix[r], v)
```

## highway-093 — Place all synchronisation state in one aligned block with a fixed maximum size

### Generic form
Before:
```text
workers = heap array of pointers to Worker      // two loads, unknown neighbours
```
After:
```text
struct Pool aligned to LINE
    shared read-mostly fields                    // written before the wake-up
    worker: Worker[MAX_WORKERS]                  // size_of(Worker) == LINE
static_assert(size_of(Worker) == LINE)
```

## highway-094 — Pad every row of a multi-dimensional array to a multiple of the vector size

### Generic form
Before:
```text
data = aligned_alloc(rows * cols)
row(r) = data + r * cols                     // only row 0 is aligned
```
After:
```text
stride = round_up(cols, VECTOR_LANES)
data = aligned_alloc(rows * stride)          // zero-initialised
row(r) = data + r * stride
```

## highway-097 — Pass a callback as a plain function pointer plus the address of the caller's closure

### Generic form
Before:
```text
task: OwningFunction                       // may allocate and copy captures
function run(f: OwningFunction): task = f; wake(); join()
```
After:
```text
task_fn: function pointer; task_ctx: pointer
function call_closure<C>(ctx, i, worker)
    (*(ctx as C*))(i, worker)
function run<C>(closure: reference to C)
    task_ctx = address of closure
    task_fn = call_closure<C>
    wake(); join()                         // closure outlives all uses
```

## highway-099 — Compress independent chunks in private, huge-page-aligned workspaces and concatenate afterwards

### Generic form
Before:
```text
table = new HashTable(); out = growing vector
for chunk in input: compress(chunk, table, out)     // serial; reallocates
```
After:
```text
ws = aligned_alloc(2 MiB, workers * REGION)         // REGION multiple of 2 MiB
parallel for c in 0..chunks on worker w
    len[c] = compress(chunk[c], ws + w * REGION, slot[c])
pos = 0
for c in 0..chunks: copy(out + pos, slot[c], len[c]); pos += len[c]
```

## highway-100 — Give each worker its own task range and let idle workers claim from the others

### Generic form
Before:
```text
on each worker:
    loop
        t = atomic_fetch_add(shared_next, 1)     // contended by all cores
        if t >= end: break
        run(t)
```
After:
```text
on each worker w:
    for v in [w, then others in a per-worker random order]
        loop
            t = atomic_fetch_add(state[v].next, 1)   // own cache line per v
            if t >= state[v].end: break
            run(t)
// setup: base = tasks / workers, extra = tasks % workers;
// the first "extra" workers get base + 1 consecutive tasks
```

## highway-101 — Signal with an increasing epoch number so that no flag needs to be reset

### Generic form
Before:
```text
main:   atomic remaining = N; atomic go = true
        wait until remaining == 0; go = false; wait until all saw go == false
worker: wait until go; work(); atomic_decrement(remaining)
```
After:
```text
main:   e += 1
        for w in 1..N+1: store_release(start[w], e)
        work()
        for w in 1..N+1: wait until load_acquire(done[w]) == e
worker: my_e += 1
        wait until load_acquire(start[me]) == my_e
        work()
        store_release(done[me], my_e)            // each slot in its own line
```

## highway-102 — Let each thread poll its own cache line and update all of them from one side

### Generic form
Before:
```text
go: atomic u32                              // everyone polls this line
struct Slot { done: u32 }                   // 16 slots share one line
```
After:
```text
struct Worker aligned to 128 bytes
    start: atomic u32                       // written by main only
    done:  atomic u32                       // written by this worker only
    next, end: atomic u64
    private fields ...
static_assert(size_of(Worker) == 128)
```

## highway-103 — Make the wait mode an agreed state so that waking needs no system call when all threads spin

### Generic form
Before:
```text
store_release(command, c)
futex_wake_all(command)                 // always, since the mode is unknown
```
After:
```text
store_release(command, c)
if mode == BLOCK: futex_wake_all(command)

function set_mode(m)
    broadcast(SET_MODE, m)              // still using the old mode
    wait_until_all_acknowledged()
    mode = m                            // used from the next broadcast on
```

## highway-104 — Run a single task directly, and use static assignment if there is at most one task per worker

### Generic form
Before:
```text
function parallel_for(begin, end, f)
    split_ranges(begin, end); wake_all(); run_and_steal(); barrier()
```
After:
```text
function parallel_for(begin, end, f)
    n = end - begin
    if n == 0: return
    if workers == 1 or n == 1
        for t in begin..end: f(t, 0)
        return
    if n <= workers: each worker i runs f(begin + i, i) if i < n
    else: split_ranges(begin, end); run_and_steal()
    // both cases are enclosed by wake_all() and barrier()
```

## highway-105 — Pass the worker index as an argument rather than reading thread-local storage

### Generic form
Before:
```text
parallel_for(tasks, f(task))
function f(task)
    state = thread_local_state()              // per call, maybe several times
    state.count += 1
```
After:
```text
states = array[workers], one or more cache lines each
parallel_for(tasks, f(task, worker))
function f(task, worker)
    states[worker].count += 1
```

## highway-106 — Create one thread pool per group of cores that share a cache

### Generic form
Before:
```text
pool = ThreadPool(all logical processors)
pool.run(all_tasks)
```
After:
```text
topo = detect_topology()                       // respects affinity and offline CPUs
outer = ThreadPool(number of clusters)
inner[c] = ThreadPool(cores in cluster c), pinned there
outer.run(c in clusters)
    inner[c].run(tasks of cluster c)
```

## highway-107 — Split an entropy-coded stream into interleaved lanes so that decoding can run in parallel

### Generic form
Before:
```text
for i in 0..n
    out[i] = symbol[x & (M - 1)]
    x = freq[out[i]] * (x >> BITS) + (x & (M - 1)) - start[out[i]]
    if x < LOW: x = (x << 16) | next_word()      // unpredictable
```
After:
```text
// different stream layout by design; i advances by K, tail handled per lane
for i in 0..n step K
    slot = x & (M - 1)                            // K lanes
    out[i..i+K] = symbol[slot]
    x = freq[sym] * (x >> BITS) + slot - start[sym]
    need = x < LOW
    w = expand(load(input), need)                 // k-th set lane gets the k-th word
    x = select(need, (x << 16) | w, x)
    input += count(need)
```

## highway-108 — Pack bits vertically: combine whole vectors with shifts so that no field crosses a lane

### Generic form
Before:
```text
bit = 0
for i in 0..n                            // values below 2^w
    out[bit / 32] |= value[i] << (bit % 32)
    if bit % 32 + w > 32: out[bit / 32 + 1] |= value[i] >> (32 - bit % 32)
    bit += w
```
After:
```text
// different layout by design: lane k holds values k, k+B, k+2B, ...
acc = zero vector; used = 0
for r in 0..32                           // 32 rows of B values
    v = load(value + r * B)
    acc = acc | (v << used)
    used += w
    if used >= 32
        store(out, acc); out += B; used -= 32
        acc = used > 0 ? v >> (w - used) : zero vector
```

## highway-109 — Wait for a cache-line write with a monitor instruction rather than spinning

### Generic form
Before:
```text
while load_acquire(flag) == old
    pause()
```
After:
```text
loop
    if load_acquire(flag) != old: break
    monitor(address of flag)
    if load_acquire(flag) != old: break     // a write may have come before arming
    wait_for_write()
```

## highway-111 — Do the work in a register and store it plainly when the memory form of an instruction is slow

### Generic form
Before:
```text
compress_and_store(out, v, mask)            // microcoded on some CPUs
out += popcount(mask)
```
After:
```text
store(out, compress(v, mask))               // full vector; the next store overwrites
out += popcount(mask)
// or, if bytes behind the output must stay unchanged:
masked_store(out, compress(v, mask), first_n(popcount(mask)))
```

## highway-112 — Choose the variant with the weaker guarantee if your data does not need the stronger one

### Generic form
Before:
```text
r = strict_min(a, b)             // propagates NaN, orders -0 below +0
```
After:
```text
r = (a < b) ? a : b              // for equal or NaN input the second operand wins
```

## highway-114 — Use the widest vector unit only if the work is large enough to pay for switching it on

### Generic form
Before:
```text
kernel = has_wide_unit ? wide : narrow        // decided by features only
```
After:
```text
function run(p, n)
    if has_wide_unit and (n >= MIN_WIDE or wide_recently_used)
        wide(p, n)
    else: narrow(p, n)
// MIN_WIDE comes from a cold-start benchmark: new process, one call, many runs
```

## highway-115 — Estimate cost by clamping outliers to moving limits, not by minimum or plain mean

### Generic form
Before:
```text
best = min(best, x)                      // or: sum += x; count += 1
```
After:
```text
// after a warm-up that sets mean and sd from a trimmed sample
x = clamp(x, mean - 3.5 * sd, mean + 3.5 * sd)
n += 1
d = x - m1
m1 += d / n
m2 += d * d * (n - 1) / n                 // running variance
mean = 0.8 * mean + 0.2 * m1
sd   = 0.8 * sd   + 0.2 * sqrt(m2 / max(1, n - 1))
```

## highway-116 — Compute self time by adding each duration to the parent, without branches

### Generic form
Before:
```text
function exit(now, zone)
    f = stack.pop()
    d = now - f.start
    self = zone.inclusive ? d : d - f.children
    total[zone] += self
    if not stack.empty(): stack.top().children += d
```
After:
```text
function enter(now)
    start[depth] = now; children[depth + 1] = 0; depth += 1
function exit(now, zone)
    depth -= 1
    d = now - start[depth]
    total[zone] += d - (children[depth + 1] & zone.child_mask)  // mask: 0 or all ones
    children[depth] += d                       // slot 0 absorbs the root
```

## highway-117 — Benchmark short functions with shuffled inputs, fences and subtraction of the overhead

### Generic form
Before:
```text
for x in inputs
    t0 = now()
    repeat R times: f(x)                      // perfectly predicted
    report(x, (now() - t0) / R)
```
After:
```text
full = shuffle(each x repeated according to its frequency)
for x in unique(inputs)
    part = full without S randomly chosen occurrences of x
    T1 = robust(time(for y in full: sink(f(y))))
    T2 = robust(time(for y in part: sink(f(y))))
    report(x, (T1 - T2) / S - overhead)       // time() fences before and after
```

## highway-118 — Estimate the typical time by repeatedly taking the densest half of the sorted samples

### Generic form
Before:
```text
estimate = mean(samples)
```
After:
```text
sort(s)                                   // s has n >= 1 elements
begin = 0; half = n / 2
while half > 1
    begin = the i in begin..begin + half with minimal s[i + half] - s[i]
    half = half / 2
estimate = (half == 0) ? s[begin] : (s[begin] + s[begin + 1]) / 2
```
