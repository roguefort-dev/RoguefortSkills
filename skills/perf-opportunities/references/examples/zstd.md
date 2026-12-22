# Before/after examples for zstd cards (12 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## zstd-NNN /{p=1;print;next} /^## /{p=0} p' zstd.md

## zstd-016 — Fixed-size bucket rows filtered by small fingerprints

### Generic form
Before:
```text
c = head[bucket(key)]
while c != NONE:
    if verify(c, key): use(c)
    c = next[c]                 # dependent load per candidate
```
After:
```text
# row: up to R positions plus one tag byte for each
row = rows[bucket(key)]
mask = bits i in 0..row.count where row.tag[i] == tag(key)   # one vector compare
while mask != 0:
    i = countTrailingZeros(mask)
    mask = mask and (mask - 1)
    if verify(row.pos[i], key): use(row.pos[i])
# the row keeps only the newest R candidates
```

## zstd-032 — Skip derived work that low-effort modes don't benefit from

### Opus c4a95d16 2012-07-27 · `celt/celt.c` · `celt_encode_with_ec`
Signal: an extra full-size transform or analysis pass computed for every qualifying frame regardless of a speed/quality knob that the codec already exposes.
Source: https://github.com/xiph/opus/commit/c4a95d16 (BSD-3-Clause)
Before:
```c
ALLOC(bandLogE2, C*st->mode->nbEBands, opus_val16);
if (shortBlocks)
{
   VARDECL(celt_sig, freq2);
   ALLOC(freq2, CC*N, celt_sig);
   compute_mdcts(st->mode, 0, in, freq2, CC, LM);
   /* ... band energies into bandLogE2 ... */
}
```
After:
```c
ALLOC(bandLogE2, C*st->mode->nbEBands, opus_val16);
if (shortBlocks && st->complexity>=8)
{
   VARDECL(celt_sig, freq2);
   ALLOC(freq2, CC*N, celt_sig);
   compute_mdcts(st->mode, 0, in, freq2, CC, LM);
   /* ... band energies into bandLogE2 ... */
}
```

### Opus 8d43b185 2023-10-18 · `silk/PLC.c` · `silk_PLC_conceal`
Signal: An expensive optional processing stage that always runs regardless of a caller-configurable quality/complexity level.
Source: https://github.com/xiph/opus/commit/8d43b185 (BSD-3-Clause)
Before:
```c
if ( lpcnet != NULL && psDec->sPLC.fs_kHz == 16 ) {
    for( k = 0; k < psDec->nb_subfr; k += 2 ) {
        lpcnet_plc_conceal( lpcnet, frame + k * psDec->subfr_length );
    }
    for( i = 0; i < psDec->frame_length; i++ ) {
        sLPC_Q14_ptr[ MAX_LPC_ORDER + i ] = (int)floor(.5 + frame[ i ] * (float)(1 << 24) / prevGain_Q10[ 1 ] );
    }
}
```
After:
```c
if ( lpcnet != NULL && psDec->sPLC.fs_kHz == 16 ) {
    int run_deep_plc = psDec->sPLC.enable_deep_plc || lpcnet->fec_fill_pos != 0;
    if( run_deep_plc ) {
        for( k = 0; k < psDec->nb_subfr; k += 2 ) {
            lpcnet_plc_conceal( lpcnet, frame + k * psDec->subfr_length );
        }
        for( i = 0; i < psDec->frame_length; i++ ) {
            sLPC_Q14_ptr[ MAX_LPC_ORDER + i ] = (int)floor(.5 + frame[ i ] * (float)(1 << 24) / prevGain_Q10[ 1 ] );
        }
    } else {
        for( k = 0; k < psDec->nb_subfr; k += 2 ) {
            lpcnet_plc_update( lpcnet, frame + k * psDec->subfr_length );
        }
    }
}
/* decoder: st->DecControl.enable_deep_plc = st->complexity >= 5; */
```

## zstd-038 — Turn short-period overlapping copies into wide copies with a fix-up table

### Generic form
Before:
```text
for k in 0..len:                  # byte by byte when period < 8
  dst[o + k] = dst[o + k - period]
```
After:
```text
ADD = [0, 1, 2, 1, 0, 4, 4, 4];  SUB = [0, 0, 0, -1, -4, 1, 2, 3]
s = o - period;  end = o + len     # period >= 1, 8 spare bytes after end
if period < 8:
  for k in 0..4: dst[o + k] = dst[s + k]
  s = s + ADD[period];  copy4(dst, o + 4, dst, s)
  s = s - SUB[period]              # same phase, now >= 8 behind
else:
  copy8(dst, o, dst, s);  s = s + 8
o = o + 8
while o < end:
  copy8(dst, o, dst, s);  o = o + 8;  s = s + 8
# pays most for periods 1, 2, 4, 8; for long runs of
# periods 3, 5, 6, 7 doubling the written span is faster
```

## zstd-056 — Make reuse cheap: invalidate by moving markers, not by clearing memory

### Generic form
Before:
```text
at start of each job:
    zero(table)                               // cost follows table size
is_set(i): return table[i] != 0
```
After:
```text
at start of each job:
    current += 1                              // older marks become stale
set(i):    table[i] = current
is_set(i): return table[i] == current
when current wraps around: zero(table) once
```

## zstd-059 — Move large temporaries off the stack into caller-supplied scratch

### CMSIS-DSP e45dc7c2 2021-11-15 · `Source/MatrixFunctions/arm_mat_mult_opt_q31.c` · `arm_mat_mult_opt_q31`
Signal: a function that declares a variable-length local array sized from its input dimensions to hold an intermediate copy of the data.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/e45dc7c2 (Apache-2.0)
Before:
```c
arm_status arm_mat_mult_q31(
    const arm_matrix_instance_q31 * pSrcA,
    const arm_matrix_instance_q31 * pSrcB,
    arm_matrix_instance_q31 * pDst)
{
    q31_t  State[numRowsB * numColsB * 1];
    q31_t *pSrcBT = State;
    /* ... */
    arm_mat_trans_q31(pSrcB, &BT);
    /* ... 2x2 blocked multiply ... */
}
```
After:
```c
arm_status arm_mat_mult_opt_q31(
  const arm_matrix_instance_q31 * pSrcA,
  const arm_matrix_instance_q31 * pSrcB,
        arm_matrix_instance_q31 * pDst,
        q31_t *pState)
{
    q31_t *pSrcBT = pState;
    /* ... */
    arm_mat_trans_q31(pSrcB, &BT);
    /* ... 2x2 blocked multiply ... */
}
```

## zstd-076 — Dispatch through a switch of direct calls, not a function-pointer table

### Generic form
Before:
```text
table = [run_a, run_b, run_c]
function call(kind, args):
    return table[kind](args)           # indirect, never inlined
```
After:
```text
function call(kind, args):
    switch kind:                       # small closed set
        case A: return run_a(args)     # direct calls
        case B: return run_b(args)
        case C: return run_c(args)
# measure both: a pointer to a fixed target can be just as fast
```

## zstd-113 — Encode one long serial bitstream as several independently decodable streams

### Generic form
Before:
```text
// one bitstream: each code length decides where the next code starts
for i in 0..n:
    e = table[peek(stream, MAX_BITS)]
    out[i] = e.symbol;  skip(stream, e.bits)
```
After:
```text
// encoder splits the input into 4 parts, one bitstream each, and stores the sizes
q = n / 4                               // the 4th part also takes n mod 4
for i in 0..q:
    for s in 0..4:                      // 4 independent chains overlap
        e = table[peek(stream[s], MAX_BITS)]
        out[s*q + i] = e.symbol;  skip(stream[s], e.bits)
decode the rest of part 4 from stream[3]
// refill once per several symbols when the bit word is wide enough
```

## zstd-114 — Design the bit reader around a wide container, plain shift-and-mask and a cheap refill

### Generic form
Before:
```text
read(n):                       # n <= 16
    if count < n:              # refill test on every read
        cache |= next_16_bits() << (16 - count)
        count += 16
    value = top n bits of cache
    cache <<= n; count -= n
    return value
```
After:
```text
refill():                      # once per 3 reads of <= 16 bits
    ptr += used / 8; used = used mod 8
    if ptr + 8 <= end: word = load_be64(ptr)
read(n):                       # n >= 1, no test
    value = (word << used) >> (64 - n)
    used += n
    return value
loop: a = read(n1); b = read(n2); c = read(n3); refill()
```

## zstd-115 — Pack each code into one word and write through independent accumulators

### Generic form
Before:
```text
for s in symbols:
    v = code[s]; n = length[s]             # two loads
    word = load_be32(out + pos / 8)        # read-modify-write
    word |= v << (32 - n - pos mod 8)
    store_be32(out + pos / 8, word)
    pos += n
```
After:
```text
# entry = value << 8 | length; codes <= 12 bits
for s0, s1, s2, s3 in symbols by 4:
    e0..e3 = entry[s0..s3]
    a = (acc << len(e0) | val(e0)) << len(e1) | val(e1)
    b = val(e2) << len(e3) | val(e3)       # independent chain
    acc = a << (len(e2) + len(e3)) | b
    bits += len(e0) + len(e1) + len(e2) + len(e3)
    store_be64(out, acc aligned to top)    # always, needs 8 bytes slack
    out += bits / 8; bits = bits mod 8
```

## zstd-119 — Count symbols into several private sub-tables and merge in a fixed-length pass

### Generic form
Before:
```text
for b in bytes: count[b] += 1      // repeats wait on the same counter
```
After:
```text
c = 4 tables of 256 zeros
for each group of 4 bytes b0..b3:
    c[0][b0] += 1;  c[1][b1] += 1
    c[2][b2] += 1;  c[3][b3] += 1
for b in the last 0..3 bytes: c[0][b] += 1
for i in 0..256: count[i] = c[0][i] + c[1][i] + c[2][i] + c[3][i]
// one table wins under about 1 KB; on newer cores measure on real data
```

## zstd-122 — Build length-limited prefix codes by repaying a Kraft debt, and sort symbols with buckets

### Generic form
Before:
```text
while live nodes > 1:
    a, b = two smallest live weights       # full scan each time
    replace them with node(a.weight + b.weight)
depth of each leaf = code length
```
After:
```text
leaves = sort symbols by count             # buckets, or any fast sort
merged = empty queue                       # fills in increasing order
repeat n - 1 times:
    a = pop smaller of leaves.front, merged.front
    b = pop smaller of leaves.front, merged.front
    parent[a] = parent[b] = new node
    merged.push(a.weight + b.weight)
for node from root down: depth[node] = depth[parent[node]] + 1
if any depth > LIMIT: cap it, then lengthen the
    cheapest codes until the Kraft sum fits
```

## zstd-128 — Create more jobs than threads, with a size cap tied to how far each job looks back

### Generic form
Before:
```text
thread t handles n*t/T .. n*(t+1)/T   // one slow slice delays the join
```
After:
```text
chunk = max(1, n / (T * 8))
run on every thread:
    loop:
        a = atomic_add(next, chunk)  // returns the old value
        if a >= n: break
        for i in a .. min(a + chunk, n): f(i)
join
```
