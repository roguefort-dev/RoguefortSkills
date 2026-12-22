# Before/after examples for pcsx2 cards (8 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## pcsx2-NNN /{p=1;print;next} /^## /{p=0} p' pcsx2.md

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
