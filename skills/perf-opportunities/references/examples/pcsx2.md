# Before/after examples for pcsx2 cards (19 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## pcsx2-NNN /{p=1;print;next} /^## /{p=0} p' pcsx2.md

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

## pcsx2-139 — Compare against a shadow copy before re-uploading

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

## pcsx2-159 — Produce data directly in the destination buffer

### liquid-dsp aeb381fcf 2011-10-25 · `src/fec/src/fec_secded.c` · `fec_secded7264_decode_symbol`
Signal: a per-item routine that computes a full intermediate array, copies part of it to a second temporary array, then copies that to the output.
Source: https://github.com/jgaeddert/liquid-dsp/commit/aeb381fcf (MIT)
Before:
```c
// compute estimated transmit vector
v_hat[0] = _sym_enc[0] ^ e_hat[0];
v_hat[1] = _sym_enc[1] ^ e_hat[1];
v_hat[2] = _sym_enc[2] ^ e_hat[2];
// estimated original message (last 64 bits)
m_hat[0] = v_hat[1];
m_hat[1] = v_hat[2];
// copy and return
_sym_dec[0] = m_hat[0];
_sym_dec[1] = m_hat[1];
```
After:
```c
// first element holds the parity bits, so skip it
_sym_dec[0] = _sym_enc[1] ^ e_hat[1];
_sym_dec[1] = _sym_enc[2] ^ e_hat[2];
```

### liquid-dsp 5980d7fc4 2012-04-17 · `sandbox/fft_recursive_test.c` · `fft_recursion`
Signal: a loop that writes results row-wise into a temporary matrix, immediately followed by a nested loop whose only job is to copy that matrix transposed into the output.
Source: https://github.com/jgaeddert/liquid-dsp/commit/5980d7fc4 (MIT)
Before:
```c
for (i=0; i<p; i++) {
    for (k=0; k<q; k++) t0[k] = _x[q*i+k];
    fft_recursion(q, t0, t1, _dir);
    // copy
    for (k=0; k<q; k++)
        _x[q*i+k] = t1[k];
}

// transpose...
for (i=0; i<p; i++) {
    for (k=0; k<q; k++)
        _y[k*p+i] = _x[i*q+k];
}
```
After:
```c
for (i=0; i<p; i++) {
    for (k=0; k<q; k++) t0[k] = _x[q*i+k];
    fft_recursion(q, t0, t1, _dir);
    // copy and transpose
    for (k=0; k<q; k++)
        _y[k*p+i] = t1[k];
}
```

### Opus dbeb86fd 2011-08-15 · `libcelt/celt.c` · `compute_inv_mdcts`
Signal: A loop that copies every B-th element of an interleaved buffer into a temporary array solely to pass that temporary to a function that then reads it sequentially once.
Source: https://github.com/xiph/opus/commit/dbeb86fd (BSD-3-Clause)
Before:
```c
ALLOC(tmp, N, opus_val32);
for (b=0;b<B;b++)
{
   /* De-interleaving the sub-frames */
   for (j=0;j<N2;j++)
      tmp[j] = X[(j*B+b)+c*N2*B];
   clt_mdct_backward(&mode->mdct, tmp, x+N2*b, mode->window, overlap, shift);
}
/* in clt_mdct_backward pre-rotate: */
const kiss_fft_scalar *xp1 = in;
const kiss_fft_scalar *xp2 = in+N2-1;
for (i=0;i<N4;i++) { /* ... use *xp1, *xp2 ... */ xp1+=2; xp2-=2; }
```
After:
```c
for (b=0;b<B;b++)
{
   /* IMDCT on the interleaved the sub-frames */
   clt_mdct_backward(&mode->mdct, &X[b+c*N2*B], x+N2*b, mode->window, overlap, shift, B);
}
/* in clt_mdct_backward pre-rotate: */
const kiss_fft_scalar *xp1 = in;
const kiss_fft_scalar *xp2 = in+stride*(N2-1);
for (i=0;i<N4;i++) { /* ... use *xp1, *xp2 ... */ xp1+=2*stride; xp2-=2*stride; }
```

### Opus 783ad767 2016-06-16 · `celt/celt_lpc.c` · `celt_fir_c`
Signal: a filter function that allocates a temporary buffer each call, copies saved state and the whole input into it, and copies the tail back out to the state array.
Source: https://github.com/xiph/opus/commit/783ad767 (BSD-3-Clause)
Before:
```c
void celt_fir_c(const opus_val16 *_x, const opus_val16 *num, opus_val16 *_y,
                int N, int ord, opus_val16 *mem, int arch)
{
   VARDECL(opus_val16, x);
   ALLOC(x, N+ord, opus_val16);
   for(i=0;i<ord;i++) x[i] = mem[ord-i-1];
   for (i=0;i<N;i++)  x[i+ord] = _x[i];
   for(i=0;i<ord;i++) mem[i] = _x[N-i-1];
   for (i=0;i<N-3;i+=4) {
      opus_val32 sum[4]={0,0,0,0};
      xcorr_kernel(rnum, x+i, sum, ord, arch);
      _y[i] = SATURATE16(ADD32(EXTEND32(_x[i]), PSHR32(sum[0], SIG_SHIFT)));
      /* ... */
   }
}
```
After:
```c
/* caller guarantees x[-ord..-1] holds the history */
void celt_fir_c(const opus_val16 *x, const opus_val16 *num, opus_val16 *y,
                int N, int ord, int arch)
{
   for (i=0;i<N-3;i+=4) {
      opus_val32 sum[4]={0,0,0,0};
      xcorr_kernel(rnum, x+i-ord, sum, ord, arch);
      y[i] = SATURATE16(ADD32(EXTEND32(x[i]), PSHR32(sum[0], SIG_SHIFT)));
      /* ... */
   }
}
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
