# Before/after examples for opus cards (70 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## opus-NNN /{p=1;print;next} /^## /{p=0} p' opus.md

## opus-001 — Peel small problem sizes into closed-form special cases

### Generic form
Before:
```text
function codebook_size(n, k):                // vectors of n integers with sum of magnitudes k
    row = array(k + 1, 2)
    row[0] = 1
    for i in 1..n:
        [before, sum] = [0, 0]
        for x in 0..=k:
            old = row[x]
            if x == 0: sum = 1
            else: sum = old + before + sum
            row[x] = sum
            before = old
    return row[k]
```
After:
```text
function codebook_size(n, k):                // n >= 1
    if k == 0: return 1
    if n == 1: return 2
    if n == 2: return 4 * k
    if n == 3: return 4 * k * k + 2
    return general_codebook_size(n, k)       // the loop above
// 34-36x for n = 1 to 3 and k below 16; 1.02x for larger n, where the three tests cost nothing visible
// test every special case against the general routine over the whole range of k
```

### Opus d98d8ae0 2009-05-26 · `libcelt/cwrs.c` · `encode_pulses32`
Signal: A general table-driven recurrence used for every problem size, including tiny sizes where the quantity is a known low-degree polynomial in one parameter.
Source: https://github.com/xiph/opus/commit/d98d8ae0 (BSD-3-Clause)
Before:
```c
static inline void encode_pulse32(int _n,int _m,const int *_y,ec_enc *_enc){
  VARDECL(celt_uint32_t,u);
  celt_uint32_t nc, i;
  ALLOC(u,_m+2,celt_uint32_t);
  i=icwrs32(_n,_m,&nc,_y,u);   /* O(n*m) unext32 row updates */
  ec_enc_uint(_enc,i,nc);
}
```
After:
```c
/*Compute U(3,_k).*/
static inline celt_uint32_t ucwrs3(unsigned _k){
  return _k?(2*(celt_uint32_t)_k-2)*_k+1:0;
}
static inline celt_uint32_t icwrs3(const int *_y,int *_k){
  celt_uint32_t i;
  int k;
  i=icwrs2(_y+1,&k);
  i+=ucwrs3(k);
  k+=abs(_y[0]);
  if(_y[0]<0)i+=ucwrs3(k+1U);
  *_k=k;
  return i;
}
static inline void encode_pulses32(int _n,int _k,const int *_y,ec_enc *_enc){
  switch(_n){
    case 3:{
      i=icwrs3(_y,&_k);
      ec_enc_uint(_enc,i,ncwrs3(_k));
    }break;
    /* cases 1,2,4,5 similar */
    default: /* generic table-based icwrs() */
  }
}
```

### Opus 63f744d5 2013-06-15 · `celt/cwrs.c` · `cwrsi`
Signal: a loop that iterates a general table-driven search down to the smallest dimension even though the last iterations have a simple arithmetic formula.
Source: https://github.com/xiph/opus/commit/63f744d5 (BSD-3-Clause)
Before:
```c
do{
  /* general table-driven decode of one dimension */
  _i-=p;
  *_y++=(k0-_k+s)^s;
}
while(--_n>1);
s=-(_i>=1);
*_y=(_k+s)^s;
```
After:
```c
while(_n>2){
  /* general table-driven decode of one dimension */
  _i-=p;
  *_y++=(k0-_k+s)^s;
  _n--;
}
/*_n==2*/
p=2*_k+1;
s=-(_i>=p);
_i-=p&s;
k0=_k;
_k=(_i+1)>>1;
if(_k)_i-=2*_k-1;
*_y++=(k0-_k+s)^s;
/*_n==1*/
s=-_i;
*_y=(_k+s)^s;
```

## opus-002 — Choose the enumeration order that indexes data in its natural form

### Generic form
Before:
```text
function number_of(v, k):                // v: whole numbers whose sizes add up to k
    places = []                          // first another form: the sorted places of the pulses
    for i in 0..length(v):
        for j in 0..abs(v[i]):
            append(places, i)
    signs = 0
    for i in 0..length(v):
        if v[i] != 0:
            signs = signs * 2
            if v[i] < 0:
                signs += 1
    return rank_of_places(places, length(v)) + signs * count_of_places(length(v), k)
```
After:
```text
function count(n, k):                    // vectors of n numbers with sizes that add up to k; keep these
    if k == 0:                           // values in a table
        return 1
    if n == 0:
        return 0
    return count(n - 1, k) + count(n, k - 1) + count(n - 1, k - 1)
function number_of(v, k):                // walks the vector as it is stored
    r = 0
    left = k
    for i in 0..length(v):
        rest = length(v) - i - 1
        for j in 0..abs(v[i]):           // skip the vectors with a smaller size here, both signs
            r += count(rest, left - j)
            if j > 0:
                r += count(rest, left - j)
        left -= abs(v[i])
        if v[i] < 0:
            r += count(rest, left)       // the negative one follows the positive one
    return r
// timed with the counts in a table: 1.3 to 2.5x faster
// differs on purpose: another order of the numbers, so old files need the old function
```

### Opus d910274f 2008-09-19 · `libcelt/cwrs.c` · `encode_pulses`
Signal: A codec that converts its natural vector into an intermediate sorted list of positions and signs only to feed an indexing routine, then converts back on decode.
Source: https://github.com/xiph/opus/commit/d910274f (BSD-3-Clause)
Before:
```c
void encode_pulses(int *_y, int N, int K, ec_enc *enc)
{
   VARDECL(int, comb);
   VARDECL(int, signs);
   ALLOC(comb, K, int);
   ALLOC(signs, K, int);
   pulse2comb(N, K, comb, signs, _y);
   /* encode_comb32: */
   ALLOC(u,N,celt_uint32_t);
   nc=ncwrs_u32(N,K,u);
   i=icwrs32(N,K,comb,signs,u);
   ec_enc_uint(enc,i,nc);
}
```
After:
```c
void encode_pulses(int *_y, int N, int K, ec_enc *enc)
{
   /* encode_pulse32: */
   ALLOC(u,K+2,celt_uint32_t);
   i=icwrs32(N,K,&nc,_y,u);   /* walks _y directly, returns nc too */
   ec_enc_uint(enc,i,nc);
}
celt_uint32_t icwrs32(int _n,int _m,celt_uint32_t *_nc,const int *_y,celt_uint32_t *_u){
  /* ... */
  while(j-->0){
    unext32(_u,_m+2,0);
    nc+=_u[_m];
    i+=_u[k];
    k+=abs(_y[j]);
    if(_y[j]<0)i+=_u[k+1];
  }
  *_nc=nc<<1;
  return i;
}
```

## opus-003 — Prune candidates that cannot win and shrink the survivor count

### Generic form
Before:
```text
function best_move(target, y, c, energy):
    best = {score: -infinity}
    for i in 0..len(target):
        for sign in [1, -1]:
            q = score(c + sign * target[i], energy + 2 * sign * y[i] + 1)
            if q > best.score: best = {score: q, at: i, sign: sign}
    return best
```
After:
```text
function best_move(target, y, c, energy):    // y[i] never has the opposite sign of target[i]
    best = {score: -infinity}
    for i in 0..len(target):
        sign = 1
        if target[i] < 0: sign = -1          // the other direction leads away from the target
        q = score(c + sign * target[i], energy + 2 * sign * y[i] + 1)
        if q > best.score: best = {score: q, at: i, sign: sign}
    return best
// 1.07-1.3x for 16 values and 8 steps, where the tests cost as much as the scores they save
// the total quality fell by 0.05%: keep the full search as a mode, and measure on real data
```

### Opus ac1e03d7 2008-02-12 · `libcelt/vq.c` · `alg_quant`
Signal: a search loop that tries both signs (or all directions) for every position and scores each one, even directions that obviously oppose the target value at that position.
Source: https://github.com/xiph/opus/commit/ac1e03d7 (BSD-3-Clause)
Before:
```c
for (j=0;j<N;j++)
{
   int sign;
   for (sign=-1;sign<=1;sign+=2)
   {
      /* All pulses at one location must have the same size */
      if (iy[m][j]*sign < 0)
         continue;
      /* ... compute tmp_xy, tmp_yy, tmp_yp, g (sqrt, divide) and score ... */
   }
}
```
After:
```c
for (j=0;j<N;j++)
{
   int sign;
   for (sign=-1;sign<=1;sign+=2)
   {
      /* All pulses at one location must have the same size */
      if (iy[m][j]*sign < 0 || (x[j]*sign<0 && pulsesLeft>((K+1)>>1)))
         continue;
      /* ... compute tmp_xy, tmp_yy, tmp_yp, g (sqrt, divide) and score ... */
   }
}
```

## opus-004 — Place most units with a cheap projection before greedy refinement

### Generic form
Before:
```text
function place(x, k):                // k unit pulses, one at a time, each after a full search
    y = array(len(x), 0); xy = 0; yy = 0
    for p in 0..k:
        place_one(x, y)              // tries every position; updates y
    return y
```
After:
```text
function place(x, k):                // x holds magnitudes; k is at least 1
    n = len(x); y = array(n, 0); left = k
    total = 0
    for v in x: total += v
    if k > n and total > 0:          // the cheap projection only pays with many pulses
        for i in 0..n:
            y[i] = (k * x[i]) / total          // rounds down, so the sum never exceeds k
            left -= y[i]
    for p in 0..left: place_one(x, y)          // at most n - 1 pulses remain
    return y
// 8.4-8.6x for 64 pulses in 16 positions, with equal quality scores in that test
// no gain when pulses are fewer than positions; the result can differ slightly from the full greedy search
```

### Opus b7c76539 2016-08-15 · `celt/vq.c` · `op_pvq_search_c`
Signal: a quantizer that first floors a scaled projection to place units, then adds the remaining units one at a time with a full scan, where the projection scale is deliberately conservative.
Source: https://github.com/xiph/opus/commit/b7c76539 (BSD-3-Clause)
Before:
```c
rcp = EXTRACT16(MULT16_32_Q16(K-1, celt_rcp(sum)));
j=0; do {
   iy[j] = MULT16_16_Q15(X[j],rcp);
   y[j] = (celt_norm)iy[j];
   pulsesLeft -= iy[j];
} while (++j<N);
celt_assert2(pulsesLeft>=1, "Allocated too many pulses in the quick pass");
/* greedy loop runs pulsesLeft times, each O(N) */
```
After:
```c
/* Using K+e with e < 1 guarantees we cannot get more than K pulses. */
rcp = EXTRACT16(MULT16_32_Q16(K+0.8, celt_rcp(sum)));
j=0; do {
   iy[j] = MULT16_16_Q15(X[j],rcp);
   y[j] = (celt_norm)iy[j];
   pulsesLeft -= iy[j];
} while (++j<N);
celt_assert2(pulsesLeft>=0, "Allocated too many pulses in the quick pass");
```

## opus-005 — Shrink the input before a costly analysis by downmixing or decimating

### Generic form
Before:
```text
for lag in min_lag..max_lag:
    for i in 0..n:
        corr[lag] += x[i] * x[i + lag]
```
After:
```text
# approximate: lags are now in units of D samples
for j in 0..floor(length(x) / D):
    s = 0
    for k in 0..D: s += x[j * D + k]     # average, then drop
    y[j] = s / D
for lag in floor(min_lag / D)..floor(max_lag / D):
    for i in 0..floor(n / D):
        corr[lag] += y[i] * y[i + lag]
```

### Opus a556694e 2008-03-01 · `libcelt/pitch.c` · `find_spectral_pitch`
Signal: a multichannel analysis that lays out each channel in a C-times-larger buffer and runs one large transform over it, when only one combined result is used.
Source: https://github.com/xiph/opus/commit/a556694e (BSD-3-Clause)
Before:
```c
st->fft = kiss_fftr_alloc(MAX_PERIOD*C, 0, 0);
/* ... */
ALLOC(xx, lag*C, celt_word32_t);
ALLOC(X, lag*C, celt_word32_t);
for (i=0;i<C*lag;i++)
   xx[i] = 0;
for (c=0;c<C;c++)
   for (i=0;i<len;i++)
      xx[c*lag+i] = x[C*i+c];
kiss_fftr(fft, xx, X);
compute_masking(decay, X, curve, lag*C);
```
After:
```c
st->fft = kiss_fftr_alloc(MAX_PERIOD, 0, 0);
/* ... */
ALLOC(xx, lag, celt_word32_t);
ALLOC(X, lag, celt_word32_t);
for (i=0;i<lag;i++)
   xx[i] = 0;
for (c=0;c<C;c++)
   for (i=0;i<len;i++)
      xx[i] += SHR32(x[C*i+c],1);
kiss_fftr(fft, xx, X);
compute_masking(decay, X, curve, lag);
```

## opus-007 — Transform a scratch copy instead of undoing in-place transforms

### Generic form
Before:
```text
function energy(x):                          // x belongs to the caller
    scale(x, 1 / 2)
    e = measure(x)
    scale(x, 2)                              // put it back
    return e
```
After:
```text
function energy(x, scratch):
    for i in 0..len(x): scratch[i] = x[i] * (1 / 2)   // copy and change in one pass
    return measure(scratch, len(x))
// 1.73-1.78x
// the caller's data also stays free of rounding from the way back
```

### Opus 79b45338 2010-09-14 · `libcelt/bands.c` · `quant_band`
Signal: Code that applies a sequence of in-place transforms to a buffer it does not own and later applies the inverse transforms in reverse order only to restore the buffer's original contents.
Source: https://github.com/xiph/opus/commit/79b45338 (BSD-3-Clause)
Before:
```c
for (k=0;k<recombine;k++)
{
   if (encode) haar1(X, N_B, B);
   if (lowband) haar1(lowband, N_B, B);
   /* ... */
}
/* ... quantise using lowband ... */
if (B0>1)
{
   interleave_vector(X, N_B, B0);
   if (lowband) interleave_vector(lowband, N_B, B0);
}
for (k=0;k<time_divide;k++)
{
   B >>= 1; N_B <<= 1;
   haar1(X, N_B, B);
   if (lowband) haar1(lowband, N_B, B);
}
for (k=0;k<recombine;k++)
{
   haar1(X, N_B, B);
   if (lowband) haar1(lowband, N_B, B);
   N_B>>=1; B <<= 1;
}
```
After:
```c
if (lowband && (recombine || ((N_B&1) == 0 && tf_change<0) || B0>1))
{
   for (j=0;j<N;j++)
      lowband_scratch[j] = lowband[j];
   lowband = lowband_scratch;
}
for (k=0;k<recombine;k++)
{
   if (encode) haar1(X, N_B, B);
   if (lowband) haar1(lowband, N_B, B);
   /* ... */
}
/* ... quantise using lowband ... */
if (B0>1)
   interleave_vector(X, N_B, B0);
for (k=0;k<time_divide;k++)
{
   B >>= 1; N_B <<= 1;
   haar1(X, N_B, B);
}
for (k=0;k<recombine;k++)
{
   haar1(X, N_B, B);
   N_B>>=1; B <<= 1;
}
```

## opus-008 — Route duplicate inner loops through one optimised shared kernel

### Generic form
Before:
```text
function correlations(x, y, lags):
    out = []
    for l in 0..lags:                    // each caller has such a loop, one lag after the other
        s = 0
        for i in 0..length(x):
            s += x[i] * y[i + l]
        append(out, s)
    return out
```
After:
```text
function correlate(x, y, lags):          // the one tuned kernel: four lags in each pass
    out = zeros(lags)
    for l in 0..lags - lags % 4 step 4:
        a, b, c, d = 0, 0, 0, 0
        for i in 0..length(x):
            a += x[i] * y[i + l]
            b += x[i] * y[i + l + 1]
            c += x[i] * y[i + l + 2]
            d += x[i] * y[i + l + 3]
        out[l..l + 4] = [a, b, c, d]
    for l in lags - lags % 4..lags:
        for i in 0..length(x):
            out[l] += x[i] * y[i + l]
    return out
function correlations(x, y, lags):       // other callers use the kernel as well
    return correlate(x, y, lags)
// timed: 1.5 to 4x faster than one lag at a time
// sums in the same order give the same result; a caller with its own rounding needs its own kernel
```

### Opus 02fed471 2013-08-29 · `silk/LPC_analysis_filter.c` · `silk_LPC_analysis_filter`
Signal: a per-output-sample FIR loop with an explicitly unrolled tap sequence that duplicates the arithmetic of a faster FIR routine already present in the codebase.
Source: https://github.com/xiph/opus/commit/02fed471 (BSD-3-Clause)
Before:
```c
for( ix = d; ix < len; ix++ ) {
    in_ptr = &in[ ix - 1 ];
    out32_Q12 = silk_SMULBB( in_ptr[  0 ], B[ 0 ] );
    out32_Q12 = silk_SMLABB_ovflw( out32_Q12, in_ptr[ -1 ], B[ 1 ] );
    /* ... taps 2..5 ... */
    for( j = 6; j < d; j += 2 ) {
        out32_Q12 = silk_SMLABB_ovflw( out32_Q12, in_ptr[ -j     ], B[ j     ] );
        out32_Q12 = silk_SMLABB_ovflw( out32_Q12, in_ptr[ -j - 1 ], B[ j + 1 ] );
    }
    out32_Q12 = silk_SUB32_ovflw( silk_LSHIFT( (opus_int32)in_ptr[ 1 ], 12 ), out32_Q12 );
    out32 = silk_RSHIFT_ROUND( out32_Q12, 12 );
    out[ ix ] = (opus_int16)silk_SAT16( out32 );
}
silk_memset( out, 0, d * sizeof( opus_int16 ) );
```
After:
```c
opus_int16 mem[SILK_MAX_ORDER_LPC];
opus_int16 num[SILK_MAX_ORDER_LPC];
for ( j = 0; j < d; j++ )
    num[ j ] = -B[ j ];
for ( j = 0; j < d; j++ )
    mem[ j ] = in[ d - j - 1 ];
celt_fir( in + d, num, out + d, len - d, d, mem );
for ( j = 0; j < d; j++ )
    out[ j ] = 0;
```

### Opus e8e57a32 2013-05-25 · `celt/celt_lpc.c` · `_celt_autocorr`
Signal: an autocorrelation computed with a naive per-lag inner loop while a fast multi-lag cross-correlation routine exists elsewhere in the code.
Source: https://github.com/xiph/opus/commit/e8e57a32 (BSD-3-Clause)
Before:
```c
while (lag>=0)
{
   for (i = lag, d = 0; i < n; i++)
      d = MAC16_16(d, xx[i], xx[i-lag]);
   ac[lag] = d;
   lag--;
}
```
After:
```c
int fastN=n-lag;
pitch_xcorr(xx, xx, ac, fastN, lag+1);
while (lag>=0)
{
   for (i = lag+fastN, d = 0; i < n; i++)
      d = MAC16_16(d, xx[i], xx[i-lag]);
   ac[lag] += d;
   lag--;
}
```

### Opus 4259d354 2023-10-29 · `dnn/lpcnet_enc.c` · `compute_frame_features`
Signal: A per-sample FIR loop that computes a dot product with a history buffer and then shifts the whole history array by one element every sample.
Source: https://github.com/xiph/opus/commit/4259d354 (BSD-3-Clause)
Before:
```c
for (i=0;i<FRAME_SIZE;i++) {
  int j;
  float sum = aligned_in[i];
  for (j=0;j<LPC_ORDER;j++)
    sum += st->lpc[j]*st->pitch_mem[j];
  OPUS_MOVE(st->pitch_mem+1, st->pitch_mem, LPC_ORDER-1);
  st->pitch_mem[0] = aligned_in[i];
  st->lp_buf[PITCH_MAX_PERIOD+i] = sum;
  st->exc_buf[PITCH_MAX_PERIOD+i] = sum + .7f*st->pitch_filt;
  st->pitch_filt = sum;
}
```
After:
```c
float x[FRAME_SIZE+LPC_ORDER];
OPUS_COPY(&x[0], st->pitch_mem, LPC_ORDER);
OPUS_COPY(&x[LPC_ORDER], aligned_in, FRAME_SIZE);
OPUS_COPY(st->pitch_mem, &aligned_in[FRAME_SIZE-LPC_ORDER], LPC_ORDER);
celt_fir(&x[LPC_ORDER], st->lpc, &st->lp_buf[PITCH_MAX_PERIOD], FRAME_SIZE, LPC_ORDER, st->arch);
for (i=0;i<FRAME_SIZE;i++) {
  st->exc_buf[PITCH_MAX_PERIOD+i] = st->lp_buf[PITCH_MAX_PERIOD+i] + .7f*st->pitch_filt;
  st->pitch_filt = st->lp_buf[PITCH_MAX_PERIOD+i];
}
```

## opus-009 — Choose the FFT factorisation that avoids twiddle multiplications

### Generic form
Before:
```text
for j in 0..3: a[j] = dft2(x[j], x[j+3])
for j in 0..3: a[j][1] *= rotation(j, 6)
out = dft3 over columns of a
```
After:
```text
# 6 = 2 * 3, gcd = 1
(s0, d0) = dft2(x[0], x[3])
(s1, d1) = dft2(x[2], x[5])
(s2, d2) = dft2(x[4], x[1])
(out[0], out[4], out[2]) = dft3(s0, s1, s2)
(out[3], out[1], out[5]) = dft3(d0, d1, d2)
```

### Opus e2bcb3fe 2013-12-22 · `celt/kiss_fft.c` · `kf_bfly4`
Signal: a generic FFT butterfly loop that multiplies by twiddle factors even when the stage's sub-transform length is 1 and every twiddle is unity.
Source: https://github.com/xiph/opus/commit/e2bcb3fe (BSD-3-Clause)
Before:
```c
for (i=0;i<N;i++)
{
   Fout = Fout_beg + i*mm;
   tw3 = tw2 = tw1 = st->twiddles;
   for (j=0;j<m;j++)
   {
      C_MUL(scratch[0],Fout[m] , *tw1 );
      C_MUL(scratch[1],Fout[m2] , *tw2 );
      C_MUL(scratch[2],Fout[m3] , *tw3 );
      C_SUB( scratch[5] , *Fout, scratch[1] );
      C_ADDTO(*Fout, scratch[1]);
      C_ADD( scratch[3] , scratch[0] , scratch[2] );
      C_SUB( scratch[4] , scratch[0] , scratch[2] );
      C_SUB( Fout[m2], *Fout, scratch[3] );
      tw1 += fstride; tw2 += fstride*2; tw3 += fstride*3;
      C_ADDTO( *Fout , scratch[3] );
      /* ... write Fout[m], Fout[m3] ... */
      ++Fout;
   }
}
```
After:
```c
if (m==1)
{
   /* Degenerate case where all the twiddles are 1. */
   for (i=0;i<N;i++)
   {
      kiss_fft_cpx scratch0, scratch1;
      C_SUB( scratch0 , *Fout, Fout[2] );
      C_ADDTO(*Fout, Fout[2]);
      C_ADD( scratch1 , Fout[1] , Fout[3] );
      C_SUB( Fout[2], *Fout, scratch1 );
      C_ADDTO( *Fout , scratch1 );
      C_SUB( scratch1 , Fout[1] , Fout[3] );
      Fout[1].r = scratch0.r + scratch1.i;
      Fout[1].i = scratch0.i - scratch1.r;
      Fout[3].r = scratch0.r - scratch1.i;
      Fout[3].i = scratch0.i + scratch1.r;
      Fout+=4;
   }
} else { /* ... general twiddled butterfly ... */ }
/* kf_factor(): after factoring, reverse facbuf so radix 4 is the last stage */
```

## opus-010 — Work in the logit domain to avoid exp, pow and sigmoid

### Generic form
Before:
```text
function sharpen(scores, t):                 // probabilities, raised to 1/t, normalised again
    p = softmax(scores)
    q = [pow(v, 1 / t) for v in p]
    s = sum(q)
    return [v / s for v in q]
```
After:
```text
function sharpen(scores, t):
    return softmax([v / t for v in scores])  // the same distribution
// 4.1-4.3x for 256 scores
// also keeps tiny probabilities that the first form rounds to zero
```

### Opus d7f0abcd 2018-11-29 · `dnn/nnet.c` · `sample_from_pdf`
Signal: code that computes exp-normalized probabilities and then raises each to a power (temperature/sharpening) with pow() before renormalizing.
Source: https://github.com/xiph/opus/commit/d7f0abcd (BSD-3-Clause)
Before:
```c
/* compute_activation, SOFTMAX */
softmax(output, input, N);
for (i=0;i<N;i++) sum += output[i];
sum = 1.f/(sum+1e-30);
for (i=0;i<N;i++) output[i] = sum*output[i];
/* sample_from_pdf */
for (i=0;i<N;i++)
{
    tmp[i] = pow(pdf[i], 1.f+exp_boost);
    sum += tmp[i];
}
norm = 1.f/sum;
```
After:
```c
/* compute_activation, SOFTMAX: pass logits through */
for (i=0;i<N;i++) output[i] = input[i];
/* sample_from_pdf */
for (i=0;i<N;i++)
    tmp[i] = pdf[i] * (1.f+exp_boost);
softmax(tmp, tmp, N);
for (i=0;i<N;i++)
    sum += tmp[i];
norm = 1.f/sum;
```

### Opus 7d8b00f1 2021-07-08 · `dnn/nnet.c` · `sample_mdense`
Signal: a loop that applies a sigmoid (or other monotonic function) to a value only to compare the result against a random or fixed threshold.
Source: https://github.com/xiph/opus/commit/7d8b00f1 (BSD-3-Clause)
Before:
```c
for (b=0;b<8;b++)
{
   /* ... compute logit sum1 ... */
   sum1 = sigmoid_approx(sum1);
   bit = .025+.95*((rand()+.5f)/(RAND_MAX+1.f)) < sum1;
   val = (val << 1) | bit;
}
```
After:
```c
/* init, once */
for (i=0;i<256;i++) {
    float prob = .025+.95*i/255.;
    lpcnet->sampling_logit_table[i] = -log((1-prob)/prob);
}

float thresholds[8];
for (b=0;b<8;b++) thresholds[b] = sampling_logit_table[rand()&0xFF];
for (b=0;b<8;b++)
{
   /* ... compute logit sum1 ... */
   bit = thresholds[b] < sum1;
   val = (val << 1) | bit;
}
```

## opus-011 — Do not clear buffer regions that no consumer reads

### Generic form
Before:
```text
function make_packet(buf, payload):          // buf = 1,024 bytes; len(payload) < 1,024
    fill(buf, 0)
    buf[0 .. len(payload)] = payload
```
After:
```text
function make_packet(buf, payload):          // readers look only at the padded length
    n = len(payload)
    buf[0 .. n] = payload
    end = round_up(n, 8)
    fill(buf[n .. end], 0)                   // padding that is sent
    return end
// 1.3-1.8x with payloads of 16, 256 and 1,000 bytes
// bytes past end keep old data: a checksum or copy of the whole buffer would read it
```

### Opus 30d5125b 2010-06-21 · `libcelt/celt.c` · `celt_encode_with_ec_float`
Signal: A function that memsets its whole output buffer at entry and then overwrites most or all of it with encoded data.
Source: https://github.com/xiph/opus/commit/30d5125b (BSD-3-Clause)
Before:
```c
int celt_encode_with_ec_float(CELTEncoder *st, const celt_sig *pcm, int frame_size,
                              unsigned char *compressed, int nbCompressedBytes, ec_enc *enc)
{
   /* The memset is important for now in case the encoder doesn't
      fill up all the bytes */
   CELT_MEMSET(compressed, 0, nbCompressedBytes);
   /* ... encode the frame into compressed ... */
   ec_enc_done(enc);
}
```
After:
```c
int celt_encode_with_ec_float(CELTEncoder *st, const celt_sig *pcm, int frame_size,
                              unsigned char *compressed, int nbCompressedBytes, ec_enc *enc)
{
   /* ... encode the frame into compressed ... */
   /* If there's any room left (can only happen for very high rates),
      fill it with zeros */
   while (nbCompressedBytes*8 - ec_enc_tell(enc,0) >= 8)
      ec_enc_bits(enc, 0, 8);
   ec_enc_done(enc);
}
```

### Opus 8b906c10 2012-11-07 · `celt/bands.c` · `denormalise_bands`
Signal: callers that clear the head and tail of a buffer before and after calling a routine that then also iterates over those regions.
Source: https://github.com/xiph/opus/commit/8b906c10 (BSD-3-Clause)
Before:
```c
/* caller */
for (i=0;i<M*eBands[start];i++)  X[c*N+i] = 0;
for (i=M*eBands[effEnd];i<N;i++) X[c*N+i] = 0;
/* ... */
denormalise_bands(mode, X, freq, bandE, effEnd, C, M);
/* callee */
x = X+c*N;
for (i=0;i<end;i++)
{
   /* scale band i of x into f */
}
```
After:
```c
/* caller */
denormalise_bands(mode, X, freq, bandE, start, effEnd, C, M);
/* callee */
x = X+c*N+M*eBands[start];
for (i=0;i<M*eBands[start];i++)
   *f++ = 0;
for (i=start;i<end;i++)
{
   /* scale band i of x into f */
}
```

## opus-012 — Skip computing outputs that are discarded or known in advance

### Generic form
Before:
```text
for plane in [luma, chroma_u, chroma_v, alpha]:
    convert(plane)
strength = compute_boundary_strength(block)
prefetch(reference_list_0); prefetch(reference_list_1)
```
After:
```text
for plane in planes_needed_by_output:
    convert(plane)
if deblocking_enabled: strength = compute_boundary_strength(block)
prefetch(reference_list_0)
if block_uses(list_1): prefetch(reference_list_1)
```

### Opus 3afc6fff 2013-06-16 · `celt/celt_decoder.c` · `celt_decode_with_ec`
Signal: a code path that, for a frame known to be silent, sets gains to zero and still runs the full scaling/synthesis loop.
Source: https://github.com/xiph/opus/commit/3afc6fff (BSD-3-Clause)
Before:
```c
if (silence)
{
   for (i=0;i<C*nbEBands;i++)
   {
      bandE[i] = 0;
      oldBandE[i] = -QCONST16(28.f,DB_SHIFT);
   }
}
ALLOC(freq, IMAX(CC,C)*N, celt_sig);
/* Synthesis */
denormalise_bands(mode, X, freq, bandE, st->start, effEnd, C, M);
```
After:
```c
ALLOC(freq, IMAX(CC,C)*N, celt_sig);
if (silence)
{
   for (i=0;i<C*nbEBands;i++)
      oldBandE[i] = -QCONST16(28.f,DB_SHIFT);
   for (i=0;i<C*N;i++)
      freq[i] = 0;
} else {
   /* Synthesis */
   denormalise_bands(mode, X, freq, bandE, st->start, effEnd, C, M);
}
```

### Opus 82595311 2008-09-30 · `libcelt/celt.c` · `celt_encode_float`
Signal: A function that always computes and writes back a by-product (e.g. a reconstruction or preview) into a caller buffer even when most callers discard it.
Source: https://github.com/xiph/opus/commit/82595311 (BSD-3-Clause)
Before:
```c
int celt_encode_float(CELTEncoder * restrict st, celt_sig_t * restrict pcm, unsigned char *compressed, int nbCompressedBytes)
{
   /* ... */
   if (st->pitch_enabled)
   {
      compute_inv_mdcts(st->mode, shortBlocks, freq, transient_time, transient_shift, st->out_mem);
      for (c=0;c<C;c++)
         for (j=0;j<N;j++) {
            celt_sig_t tmp = MAC16_32_Q15(st->out_mem[C*(MAX_PERIOD-N)+C*j+c], preemph, st->preemph_memD[c]);
            st->preemph_memD[c] = tmp;
            pcm[C*j+c] = SCALEOUT(SIG2WORD16(tmp));
         }
   }
}
```
After:
```c
int celt_encode_float(CELTEncoder * restrict st, const celt_sig_t * pcm, celt_sig_t * optional_synthesis, unsigned char *compressed, int nbCompressedBytes)
{
   /* ... */
   if (st->pitch_enabled || optional_synthesis!=NULL)
   {
      compute_inv_mdcts(st->mode, shortBlocks, freq, transient_time, transient_shift, st->out_mem);
      if (optional_synthesis != NULL) {
         for (c=0;c<C;c++)
            for (j=0;j<N;j++) {
               celt_sig_t tmp = MAC16_32_Q15(st->out_mem[C*(MAX_PERIOD-N)+C*j+c], preemph, st->preemph_memD[c]);
               st->preemph_memD[c] = tmp;
               optional_synthesis[C*j+c] = SCALEOUT(SIG2WORD16(tmp));
            }
      }
   }
}
```

### Opus 83e95a5c 2023-08-01 · `dnn/nnet.c` · `compute_activation`
Signal: An elementwise copy loop `out[i] = in[i]` that is frequently called with `out == in`.
Source: https://github.com/xiph/opus/commit/83e95a5c (BSD-3-Clause)
Before:
```c
} else {
   celt_assert(activation == ACTIVATION_LINEAR);
   for (i=0;i<N;i++)
      output[i] = input[i];
}
```
After:
```c
} else {
   celt_assert(activation == ACTIVATION_LINEAR);
   if (input != output) {
      for (i=0;i<N;i++)
         output[i] = input[i];
   }
}
```

## opus-013 — Recompute derived values only for entries that changed

### Generic form
Before:
```text
function boost(energy, log_energy, selected):
    for i in 0..len(energy):
        if selected[i]: energy[i] += 1
    for i in 0..len(energy): log_energy[i] = log(energy[i])
```
After:
```text
function boost(energy, log_energy, selected):              // log_energy matches energy on entry
    for i in 0..len(energy):
        if selected[i]:
            energy[i] += 1
            log_energy[i] = log(energy[i])
// 1,024 entries: 1.8-1.9x when 1% change, 1.5x at 30%, a tie at 100%
// measured with a scalar log; a vectorised log over the whole array narrows the gap
```

### Opus b450ed48 2010-04-18 · `libcelt/quant_bands.c` · `quant_fine_energy`
Signal: A loop that computes an expensive derived value per element followed by another loop that unconditionally recomputes the same derived value for all elements.
Source: https://github.com/xiph/opus/commit/b450ed48 (BSD-3-Clause)
Before:
```c
/* quant_fine_energy */
for (i=start;i<m->nbEBands;i++) {
   /* ... */
   oldEBands[i+c*m->nbEBands] += offset;
   error[i+c*m->nbEBands] -= offset;
   eBands[i+c*m->nbEBands] = log2Amp(oldEBands[i+c*m->nbEBands]);
}
for (i=start;i<C*m->nbEBands;i++)
   eBands[i] = log2Amp(oldEBands[i]);
/* quant_energy_finalise */
for (i=start;i<C*m->nbEBands;i++)
{
   eBands[i] = log2Amp(oldEBands[i]);
   if (oldEBands[i] < -QCONST16(7.f,DB_SHIFT))
      oldEBands[i] = -QCONST16(7.f,DB_SHIFT);
}
```
After:
```c
/* quant_fine_energy */
for (i=start;i<m->nbEBands;i++) {
   /* ... */
   oldEBands[i+c*m->nbEBands] += offset;
   error[i+c*m->nbEBands] -= offset;
}
for (i=start;i<C*m->nbEBands;i++)
   eBands[i] = log2Amp(oldEBands[i]);
/* quant_energy_finalise: inside the branch that adds offset */
oldEBands[i+c*m->nbEBands] += offset;
eBands[i+c*m->nbEBands] = log2Amp(oldEBands[i+c*m->nbEBands]);
/* ... */
for (i=start;i<C*m->nbEBands;i++)
{
   if (oldEBands[i] < -QCONST16(7.f,DB_SHIFT))
      oldEBands[i] = -QCONST16(7.f,DB_SHIFT);
}
```

## opus-015 — Defer analysis until the rare event that needs it

### Generic form
Before:
```text
function on_frame(s, frame, lost):
    s.state = analyse(frame, s.state)        // depends on the state after the frame before
    if lost: conceal(s.state)
```
After:
```text
function on_frame(s, frame, lost):
    s.pending.append(copy(frame))
    if lost:
        for f in s.pending: s.state = analyse(f, s.state)
        s.pending.clear()
        conceal(s.state)
// analysis of about 0.9 us per frame of 160 samples: 5.3-6x when 0 to 2% of the frames are lost
// loses (0.86x) at 50%, and one loss after 64 good frames costs 64 analyses at once: bound pending
```

### Opus 000af034 2023-10-18 · `dnn/lpcnet_plc.c` · `lpcnet_plc_update`
Signal: An update function called for every normal input frame that computes features which are only read when an infrequent error/recovery path runs.
Source: https://github.com/xiph/opus/commit/000af034 (BSD-3-Clause)
Before:
```c
int lpcnet_plc_update(LPCNetPLCState *st, opus_int16 *pcm) {
  float x[FRAME_SIZE];
  float plc_features[2*NB_BANDS+NB_FEATURES+1];
  for (i=0;i<FRAME_SIZE;i++) x[i] = pcm[i];
  burg_cepstral_analysis(plc_features, x);
  lpcnet_compute_single_frame_features_float(&st->enc, x, st->features);
  if (st->blend) {
    replace_features(st, st->features);
  } else {
    queue_features(st, st->features);
    /* ... */
    compute_plc_pred(st, st->features, plc_features);
  }
  OPUS_MOVE(st->pcm, &st->pcm[FRAME_SIZE], PLC_BUF_SIZE-FRAME_SIZE);
  /* append pcm */
}
```
After:
```c
int lpcnet_plc_update(LPCNetPLCState *st, opus_int16 *pcm) {
  if (st->blend) st->analysis_pos = PLC_BUF_SIZE-FRAME_SIZE;
  if (st->analysis_pos - FRAME_SIZE >= 0) st->analysis_pos -= FRAME_SIZE;
  OPUS_MOVE(st->pcm, &st->pcm[FRAME_SIZE], PLC_BUF_SIZE-FRAME_SIZE);
  /* append pcm */
}
int lpcnet_plc_conceal(LPCNetPLCState *st, opus_int16 *pcm) {
  if (st->blend == 0) {
    int count = 0;
    while (st->analysis_pos + FRAME_SIZE <= PLC_BUF_SIZE) {
      for (i=0;i<FRAME_SIZE;i++) x[i] = 32768.f*st->pcm[st->analysis_pos+i];
      burg_cepstral_analysis(plc_features, x);
      lpcnet_compute_single_frame_features_float(&st->enc, x, st->features);
      if (count > 0) { /* queue/replace features, compute_plc_pred(...) */ }
      st->analysis_pos += FRAME_SIZE;
      count++;
    }
    /* ... */
```

## opus-016 — Advance a combinatorial count row by its recurrence instead of recomputing each value

### Generic form
Before:
```text
function visit_rows(n, visit):               // C(i, k) for all k of rows 0..n
    for i in 0..n:
        for k in 0..=i:
            c = 1
            for j in 0..k: c = c * (i - j) / (j + 1)
            visit(i, k, c)
```
After:
```text
function visit_rows(n, visit):
    row = [0; n + 1]
    row[0] = 1
    for i in 0..n:
        for k in i down to 1:                // C(i, k) = C(i - 1, k) + C(i - 1, k - 1); nothing for i = 0
            row[k] += row[k - 1]
        for k in 0..=i: visit(i, k, row[k])
// 2.8-3x for 8 rows, 23-24x for 32
// 64-bit counts hold up to row 67; the product form above overflows earlier
```

### Opus 31348844 2008-02-14 · `libcelt/cwrs.c` · `cwrsi64`
Signal: a loop that calls a closed-form count function f(n-j, m-k) on every iteration while j and k change by one at a time.
Source: https://github.com/xiph/opus/commit/31348844 (BSD-3-Clause)
Before:
```c
for(k=j=0;k<_m;k++){
  p=ncwrs64(_n-j,_m-k-1);
  pn=ncwrs64(_n-j-1,_m-k-1);
  p+=pn;
  /* ... */
  while(p<=_i){
    _i-=p; j++;
    p=pn;
    pn=ncwrs64(_n-j-1,_m-k-1);
    p+=pn;
  }
  /* ... */
}
```
After:
```c
celt_uint64_t nc[_n+1];
for (j=0;j<_n+1;j++) nc[j] = 1;
for (k=0;k<_m-1;k++) update_ncwrs64(nc, _n+1, 0);
for(k=j=0;k<_m;k++){
  p=nc[_n-j];
  pn=nc[_n-j-1];
  p+=pn;
  /* ... */
  while(p<=_i){
    _i-=p; j++;
    p=pn;
    pn=nc[_n-j-1];
    p+=pn;
  }
  /* ... */
  reverse_ncwrs64(nc, _n+1, k<_m-2 ? 0 : 1);
}

static void update_ncwrs64(celt_uint64_t *nc, int len, int nc0){
  celt_uint64_t mem = nc[0];
  nc[0] = nc0;
  for (i=1;i<len;i++){
    celt_uint64_t tmp = nc[i]+nc[i-1]+mem;
    mem = nc[i];
    nc[i] = tmp;
  }
}
```

### Opus d98d8ae0 2009-05-26 · `libcelt/cwrs.c` · `get_required_bits`
Signal: A loop over k that calls a function which internally computes a full table up to k and returns only the last entry.
Source: https://github.com/xiph/opus/commit/d98d8ae0 (BSD-3-Clause)
Before:
```c
int get_required_bits32(int N, int K, int frac)
{
   VARDECL(celt_uint32_t,u);
   ALLOC(u,K+2,celt_uint32_t);
   return log2_frac(ncwrs_u32(N,K,u), frac);
}
/* get_required_bits */
bits[0]=0;
for(k=1;k<MAXK;k++)bits[k]=get_required_bits32(N,k,frac);
```
After:
```c
/* get_required_bits */
_bits[0]=0;
if(_maxk>1){
  VARDECL(celt_uint32_t,u);
  ALLOC(u,_maxk+1U,celt_uint32_t);
  ncwrs_urow(_n,_maxk-1,u);   /* u[i] = U(_n,i) for all i */
  for(k=1;k<_maxk;k++)_bits[k]=log2_frac(u[k]+u[k+1],_frac);
}
```

### Opus 233e3172 2008-03-26 · `libcelt/cwrs.c` · `cwrsi`
Signal: A loop that recomputes an entire array each iteration while subsequent code only indexes positions below a bound that decreases as the loop progresses.
Source: https://github.com/xiph/opus/commit/233e3172 (BSD-3-Clause)
Before:
```c
for(k=j=0;k<_m;k++){
   p=nc[_n-j]; pn=nc[_n-j-1]; p+=pn;
   /* ... advance j while p<=_i ... */
   if (k<_m-2)
     prev_ncwrs32(nc, _n+1, 0);
   else
     prev_ncwrs32(nc, _n+1, 1);
}
```
After:
```c
for(k=j=0;k<_m;k++){
   p=nc[_n-j]; pn=nc[_n-j-1]; p+=pn;
   /* ... advance j while p<=_i ... */
   if (k<_m-2)
     prev_ncwrs32(nc, _n-j+1, 0);
   else
     prev_ncwrs32(nc, _n-j+1, 1);
}
```

## opus-019 — Memoize expensive trials keyed by their quantised parameters

### Generic form
Before:
```text
function search(band):
    for candidate in candidates:
        cost = quantize_and_measure(band, candidate.scale, candidate.codebook)
        keep best
```
After:
```text
function cached_cost(band, scale, codebook):
    slot = memo[band][scale & MASK]
    if slot.generation == current and slot.key == (scale, codebook): return slot.cost
    slot = {current, (scale, codebook), quantize_and_measure(...)}
    return slot.cost
# per frame: current += 1        (invalidates everything)
```

### Opus 43a0de4a 2011-10-24 · `silk/fixed/encode_frame_FIX.c` · `silk_encode_frame_FIX`
Signal: A bisection or secant loop that, on every iteration, runs a full encode or simulation using parameters that pass through a quantizer, without checking whether the quantized parameters equal those of a previous iteration.
Source: https://github.com/xiph/opus/commit/43a0de4a (BSD-3-Clause)
Before:
```c
for( iter = 0; ; iter++ ) {
    /* ... snapshot state ... */
    silk_NSQ( /* ... */ sEncCtrl.Gains_Q16, /* ... */ );
    silk_encode_indices( &psEnc->sCmn, psRangeEnc, /* ... */ );
    silk_encode_pulses( psRangeEnc, /* ... */ );
    nBits = ec_tell( psRangeEnc );
    /* ... update lower/upper bound, copy output snapshot if under budget ... */
    /* ... compute new gainMult_Q8, apply to gains ... */
    silk_gains_quant( psEnc->sCmn.indices.GainsIndices, sEncCtrl.Gains_Q16, /* ... */ );
    /* ... restore input state ... */
}
```
After:
```c
gainsID = silk_gains_ID( psEnc->sCmn.indices.GainsIndices, psEnc->sCmn.nb_subfr );
gainsID_lower = -1;
gainsID_upper = -1;
for( iter = 0; ; iter++ ) {
    if( gainsID == gainsID_lower ) {
        nBits = nBits_lower;
    } else if( gainsID == gainsID_upper ) {
        nBits = nBits_upper;
    } else {
        silk_NSQ( /* ... */ sEncCtrl.Gains_Q16, /* ... */ );
        silk_encode_indices( &psEnc->sCmn, psRangeEnc, /* ... */ );
        silk_encode_pulses( psRangeEnc, /* ... */ );
        nBits = ec_tell( psRangeEnc );
    }
    /* ... update bounds; copy output snapshot only if gainsID != gainsID_lower ... */
    silk_gains_quant( psEnc->sCmn.indices.GainsIndices, sEncCtrl.Gains_Q16, /* ... */ );
    gainsID = silk_gains_ID( psEnc->sCmn.indices.GainsIndices, psEnc->sCmn.nb_subfr );
    /* ... restore input state ... */
}
/* silk_gains_ID: for( k = 0; k < nb_subfr; k++ ) gainsID = silk_ADD_LSHIFT32( ind[ k ], gainsID, 8 ); */
```

## opus-020 — Precompute a bounded two-parameter recurrence into a constant table

### Generic form
Before:
```text
function choose(n, k):               // 0 <= k <= n
    row = array(k + 1);  row[0] = 1
    for i in 0..n:
        for j in reversed(1..=k):
            row[j] += row[j - 1]
    return row[k]
```
After:
```text
function build(limit):               // once, or as a generated constant table
    C = [array(limit, 0) for n in 0..limit]
    for n in 0..limit:
        C[n][0] = 1
        for k in 1..=n: C[n][k] = C[n - 1][k - 1] + C[n - 1][k]
    return C
function choose(C, n, k): return C[n][k]
// 115-144x for n below 30, 4 KB of 32-bit values
// 27-31x over the product formula; 32 bits hold every value up to n = 34
```

### Opus 006273c5 2013-05-21 · `celt/cwrs.c` · `icwrs`
Signal: an encode/decode routine that allocates a scratch row and advances it with a recurrence step each iteration to obtain counts that depend only on two small bounded integers.
Source: https://github.com/xiph/opus/commit/006273c5 (BSD-3-Clause)
Before:
```c
static inline opus_uint32 icwrs(int _n,int _k,opus_uint32 *_nc,const int *_y,
 opus_uint32 *_u){
  opus_uint32 i; int j, k;
  _u[0]=0;
  for(k=1;k<=_k+1;k++)_u[k]=(k<<1)-1;
  i=icwrs1(_y+_n-1,&k);
  j=_n-2;
  i+=_u[k];
  k+=abs(_y[j]);
  if(_y[j]<0)i+=_u[k+1];
  while(j-->0){
    unext(_u,_k+2,0);
    i+=_u[k];
    k+=abs(_y[j]);
    if(_y[j]<0)i+=_u[k+1];
  }
  *_nc=_u[k]+_u[k+1];
  return i;
}
```
After:
```c
static const opus_uint32 CELT_PVQ_U_DATA[1272]={ /* ... */ };
const opus_uint32 *const CELT_PVQ_U_ROW[15]={ CELT_PVQ_U_DATA+0, /* ... */ };
#define CELT_PVQ_U(_n,_k) (CELT_PVQ_U_ROW[IMIN(_n,_k)][IMAX(_n,_k)])
#define CELT_PVQ_V(_n,_k) (CELT_PVQ_U(_n,_k)+CELT_PVQ_U(_n,(_k)+1))

static opus_uint32 icwrs(int _n,const int *_y){
  opus_uint32 i; int j, k;
  j=_n-1;
  i=_y[j]<0;
  k=abs(_y[j]);
  do{
    j--;
    i+=CELT_PVQ_U(_n-j,k);
    k+=abs(_y[j]);
    if(_y[j]<0)i+=CELT_PVQ_U(_n-j,k+1);
  }
  while(j>0);
  return i;
}
```

## opus-022 — Index a lookup cache on geometrically spaced levels instead of every integer

### Generic form
Before:
```text
function table_for(q):                   // q: 1 to 4,096
    if cache[q] == none:
        cache[q] = make_table(q)         // up to 4,096 tables
    return cache[q]
```
After:
```text
function table_for(q):                   // cache: 48 entries
    k = level_of(q)
    if cache[k] == none:
        cache[k] = make_table(value_of(k))
    return cache[k]
function level_of(q):                    // 4 levels for each doubling
    if q < 4:
        return q - 1
    e = floor_log2(q)
    return (e - 1) * 4 - 1 + ((q >> (e - 2)) & 3)
function value_of(k):                    // the smallest q of the level
    if k < 3:
        return k + 1
    e = floor((k + 1) / 4) + 1
    return (4 + (k + 1) % 4) << (e - 2)
// counted, all values of q: 44 tables instead of 4,096; the value used is at most 20% below q
// differs by design: only where the caller accepts the coarser value, e.g. a quality setting
```

### Opus 164a2296 2009-07-22 · `libcelt/rate.c` · `compute_alloc_cache`
Signal: A per-configuration table with one entry for every integer value up to a large maximum, where callers would accept a coarser, geometrically spaced set of values.
Source: https://github.com/xiph/opus/commit/164a2296 (BSD-3-Clause)
Before:
```c
bits[i] = celt_alloc(MAX_PULSES*sizeof(celt_int16_t));   /* 128 */
get_required_bits(bits[i], N, MAX_PULSES, BITRES);
/* bits2pulses: binary search over MAX_PULSES entries */
lo = 0;
hi = MAX_PULSES-1;
for (i=0;i<LOG_MAX_PULSES;i++) { /* ... */ }
```
After:
```c
#define MAX_PSEUDO 40
static inline int get_pulses(int i)
{
   return i<8 ? i : (8 + (i&7)) << ((i>>3)-1);
}
bits[i] = celt_alloc(MAX_PSEUDO*sizeof(celt_int16_t));
celt_int16_t tmp[MAX_PULSES];
get_required_bits(tmp, N, MAX_PULSES, BITRES);
for (j=0;j<MAX_PSEUDO;j++)
   bits[i][j] = tmp[get_pulses(j)];
/* bits2pulses: binary search over MAX_PSEUDO entries */
lo = 0;
hi = MAX_PSEUDO-1;
for (i=0;i<LOG_MAX_PSEUDO;i++) { /* ... */ }
```

## opus-023 — Exploit symmetry to halve trig and odd-function lookup tables

### Generic form
Before:
```text
table[0..256] = sin(2*pi*k/256)      # all entries
y = table[k]
```
After:
```text
quarter[0..65] = sin(2*pi*k/256)     # 0..64 inclusive
h = k % 128
idx = h >= 64 ? 128 - h : h
y = (k > 128 ? -1 : +1) * quarter[idx]
# cos(k) = sin((k + 64) % 256)
```

### Opus 027ff070 2012-09-14 · `src/mlp.c` · `tansig_approx`
Signal: a lookup table for a symmetric or antisymmetric function that stores both the negative and positive halves, indexed with a fixed offset at the midpoint.
Source: https://github.com/xiph/opus/commit/027ff070 (BSD-3-Clause)
Before:
```c
static const opus_val16 tansig_table[501] = { -1.000000, /* ... */ 1.000000 };
static inline double tansig_approx(double x)
{
	int i;
	double y, dy;
	if (x>=10) return 1;
	if (x<=-10) return -1;
	i = lrint(25*x);
	x -= .04*i;
	y = tansig_table[250+i];
	dy = 1-y*y;
	y = y + x*dy*(1 - y*x);
	return y;
}
```
After:
```c
static const opus_val16 tansig_table[201] = { 0.000000, /* ... */ 1.000000 };
static inline double tansig_approx(double x)
{
	int i;
	double y, dy;
	double sign=1;
	if (x>=8) return 1;
	if (x<=-8) return -1;
	if (x<0) { x=-x; sign=-1; }
	i = lrint(25*x);
	x -= .04*i;
	y = tansig_table[i];
	dy = 1-y*y;
	y = y + x*dy*(1 - y*x);
	return sign*y;
}
```

### Opus f7547a4e 2010-04-28 · `libcelt/mdct.c` · `clt_mdct_forward`
Signal: A precomputed trig table of length N/2 that includes a fixed fractional phase offset and is read as t[i] and t[i+N/4] for cosine and sine.
Source: https://github.com/xiph/opus/commit/f7547a4e (BSD-3-Clause)
Before:
```c
/* init */
l->trig = celt_alloc(N2*sizeof(kiss_twiddle_scalar));
for (i=0;i<N2;i++)
   l->trig[i] = cos(2*M_PI*(i+.125f)/N);
/* pre-rotation */
for(i=0;i<N4;i++)
{
   re = yp[0];
   im = yp[1];
   *yp++ = -S_MUL(re,t[0])  +  S_MUL(im,t[N4]);
   *yp++ = -S_MUL(im,t[0])  -  S_MUL(re,t[N4]);
   t++;
}
```
After:
```c
/* init */
l->trig = celt_alloc((N4+1)*sizeof(kiss_twiddle_scalar));
for (i=0;i<=N4;i++)
   l->trig[i] = cos(2*M_PI*i/N);
/* sin(x) ~= x here */
sine = 2*M_PI*(.125f)/N;
/* pre-rotation */
for(i=0;i<N4;i++)
{
   re = yp[0];
   im = yp[1];
   yr = -S_MUL(re,t[i])  -  S_MUL(im,t[N4-i]);
   yi = -S_MUL(im,t[i])  +  S_MUL(re,t[N4-i]);
   /* works because the cos is nearly one */
   *yp++ = yr + S_MUL(yi,sine);
   *yp++ = yi - S_MUL(yr,sine);
}
```

## opus-025 — Store weights derived from a codebook entry in a table next to it

### Generic form
Before:
```text
function weights(codebook, index):           // for each vector, in encoder and decoder
    c = codebook[index]
    w = array(len(c))
    for i in 0..len(c):
        left = 0
        if i > 0:
            left = c[i - 1]
        right = 256
        if i + 1 < len(c):
            right = c[i + 1]
        w[i] = floor(1024 / max(c[i] - left, 1)) + floor(1024 / max(right - c[i], 1))
    return w
```
After:
```text
// WEIGHTS[index] = weights(codebook, index), computed offline and shipped next to the codebook
function weights(index):
    return WEIGHTS[index]                    // a row of the constant table, not a copy
// 35 ns -> 0.4 ns for vectors of 16 values, which need 32 divisions
// 32 vectors take 1 KB with 16-bit weights; generate the table again when the codebook changes
```

### Opus c462ae92 2016-02-21 · `silk/NLSF_encode.c` · `silk_NLSF_encode`
Signal: a candidate-search loop that recomputes a derived weight vector (with divisions or square roots) from a constant codebook entry each time that entry is evaluated.
Source: https://github.com/xiph/opus/commit/c462ae92 (BSD-3-Clause)
Before:
```c
for( s = 0; s < nSurvivors; s++ ) {
    ind1 = tempIndices1[ s ];
    pCB_element = &psNLSF_CB->CB1_NLSF_Q8[ ind1 * psNLSF_CB->order ];
    for( i = 0; i < psNLSF_CB->order; i++ ) {
        NLSF_tmp_Q15[ i ] = silk_LSHIFT16( (opus_int16)pCB_element[ i ], 7 );
        res_Q15[ i ] = pNLSF_Q15[ i ] - NLSF_tmp_Q15[ i ];
    }
    silk_NLSF_VQ_weights_laroia( W_tmp_QW, NLSF_tmp_Q15, psNLSF_CB->order );
    for( i = 0; i < psNLSF_CB->order; i++ ) {
        W_tmp_Q9 = silk_SQRT_APPROX( silk_LSHIFT( (opus_int32)W_tmp_QW[ i ], 18 - NLSF_W_Q ) );
        res_Q10[ i ] = (opus_int16)silk_RSHIFT( silk_SMULBB( res_Q15[ i ], W_tmp_Q9 ), 14 );
    }
    for( i = 0; i < psNLSF_CB->order; i++ ) {
        W_adj_Q5[ i ] = silk_DIV32_16( silk_LSHIFT( (opus_int32)pW_QW[ i ], 5 ), W_tmp_QW[ i ] );
    }
    /* ... */
```
After:
```c
for( s = 0; s < nSurvivors; s++ ) {
    ind1 = tempIndices1[ s ];
    pCB_element = &psNLSF_CB->CB1_NLSF_Q8[ ind1 * psNLSF_CB->order ];
    pCB_Wght_Q9 = &psNLSF_CB->CB1_Wght_Q9[ ind1 * psNLSF_CB->order ];
    for( i = 0; i < psNLSF_CB->order; i++ ) {
        NLSF_tmp_Q15[ i ] = silk_LSHIFT16( (opus_int16)pCB_element[ i ], 7 );
        W_tmp_Q9 = pCB_Wght_Q9[ i ];
        res_Q10[ i ] = (opus_int16)silk_RSHIFT( silk_SMULBB( pNLSF_Q15[ i ] - NLSF_tmp_Q15[ i ], W_tmp_Q9 ), 14 );
        W_adj_Q5[ i ] = silk_DIV32_varQ( (opus_int32)pW_Q2[ i ], silk_SMULBB( W_tmp_Q9, W_tmp_Q9 ), 21 );
    }
    /* ... */
```

## opus-027 — Keep values away from zero at the source instead of testing every use

### Opus a56c34f3 2008-03-26 · `libcelt/bands.c` · `normalise_bands`
Signal: A loop that checks a value for zero before computing its reciprocal, where the value comes from an earlier stage that could instead be clamped to a small positive minimum.
Source: https://github.com/xiph/opus/commit/a56c34f3 (BSD-3-Clause)
Before:
```c
/* compute_band_energies */
if (maxval > 0) {
   /* ... */
   bank[i*C+c] = 1+VSHR32(EXTEND32(celt_sqrt(sum)),-shift);
} else {
   bank[i*C+c] = 0;
}
/* normalise_bands */
E = VSHR32(bank[i*C+c], shift);
if (E>0)
   g = EXTRACT16(celt_rcp(SHR32(MULT16_16(E,sqrtC_1[C-1]),11)));
else
   g = 0;
```
After:
```c
/* compute_band_energies */
if (maxval > 0) {
   /* ... */
   bank[i*C+c] = EPSILON+VSHR32(EXTEND32(celt_sqrt(sum)),-shift);
} else {
   bank[i*C+c] = EPSILON;
}
/* normalise_bands */
E = VSHR32(bank[i*C+c], shift);
g = EXTRACT16(celt_rcp(SHR32(MULT16_16(E,sqrtC_1[C-1]),11)));
```

### Opus fe4d91c2 2016-05-11 · `src/analysis.c` · `fast_atan2f`
Signal: a math approximation that rescales tiny inputs to avoid underflow and then also checks every denominator for zero before dividing.
Source: https://github.com/xiph/opus/commit/fe4d91c2 (BSD-3-Clause)
Before:
```c
static OPUS_INLINE float fast_atan2f(float y, float x) {
   float x2, y2;
   if (ABS16(x)+ABS16(y)<1e-9f) { x*=1e12f; y*=1e12f; }
   x2 = x*x;
   y2 = y*y;
   if(x2<y2){
      float den = (y2 + cB*x2) * (y2 + cC*x2);
      if (den!=0)
         return -x*y*(y2 + cA*x2) / den + (y<0 ? -cE : cE);
      else
         return (y<0 ? -cE : cE);
   }else{
      float den = (x2 + cB*y2) * (x2 + cC*y2);
      if (den!=0)
         return  x*y*(x2 + cA*y2) / den + (y<0 ? -cE : cE) - (x*y<0 ? -cE : cE);
      else
         return (y<0 ? -cE : cE) - (x*y<0 ? -cE : cE);
   }
}
```
After:
```c
static OPUS_INLINE float fast_atan2f(float y, float x) {
   float x2, y2;
   x2 = x*x;
   y2 = y*y;
   if (x2 + y2 < 1e-18f)
      return 0;
   if(x2<y2){
      float den = (y2 + cB*x2) * (y2 + cC*x2);
      return -x*y*(y2 + cA*x2) / den + (y<0 ? -cE : cE);
   }else{
      float den = (x2 + cB*y2) * (x2 + cC*y2);
      return  x*y*(x2 + cA*y2) / den + (y<0 ? -cE : cE) - (x*y<0 ? -cE : cE);
   }
}
```

## opus-030 — Replace per-element range checks with one block-level test

### Generic form
Before:
```text
function f(xs):                      // halve; replace anything outside -1..=1 (or NaN)
    out = []
    for x in xs:
        if not (abs(x) <= 1.0): out.append(repair(x))
        else: out.append(x * 0.5)
    return out
```
After:
```text
function f(xs):
    out = []
    for i in 0..length(xs) step 256:
        block = xs[i .. min(i + 256, length(xs))]
        bad = false
        for x in block: bad = bad | (not (abs(x) <= 1.0))      // no exit; NaN sets bad
        if not bad: out.extend([x * 0.5 for x in block])       // vectorises
        else: out.extend([repair(x) if not (abs(x) <= 1.0) else x * 0.5 for x in block])
    return out
// 1.2-3.4x on clean data; slower (0.5-0.9x) with one bad value per 100
```

### Opus c94e4bb1 2013-12-08 · `celt/celt_encoder.c` · `celt_preemphasis`
Signal: a per-sample loop that tests every input value for NaN or out-of-range and always runs a clipping pass, even though bad input is rare and detectable with one block-level reduction.
Source: https://github.com/xiph/opus/commit/c94e4bb1 (BSD-3-Clause)
Before:
```c
for (i=0;i<Nu;i++)
{
   celt_sig x = SCALEIN(pcmp[CC*i]);
   /* Replace NaNs with zeros */
   if (!(x==x))
      x = 0;
   inp[i*upsample] = x;
}
/* caller */
celt_preemphasis(pcm+c, in+..., N, CC, st->upsample,
                 mode->preemph, st->preemph_memE+c, st->clip);
```
After:
```c
for (i=0;i<Nu;i++)
   inp[i*upsample] = SCALEIN(pcmp[CC*i]);
/* caller */
int need_clip = st->clip && sample_max>65536.f;
celt_preemphasis(pcm+c, in+..., N, CC, st->upsample,
                 mode->preemph, st->preemph_memE+c, need_clip);
/* once per frame, in opus_encode_native() */
opus_val32 sum=0;
for (i=0;i<frame_size*st->channels;i++)
   sum += pcm_buf[off+i]*pcm_buf[off+i];
if (!(sum < 1e9))
   OPUS_CLEAR(&pcm_buf[off], frame_size*st->channels);
```

### Opus a41a344a 2024-10-03 · `src/opus.c` · `opus_pcm_soft_clip_impl`
Signal: a function that clamps every sample in one loop and then rescans the same buffer sample-by-sample with a branch to find the first value outside a tighter range.
Source: https://github.com/xiph/opus/commit/a41a344a (BSD-3-Clause)
Before:
```c
for (i=0;i<N*C;i++)
   _x[i] = MAX16(-2.f, MIN16(2.f, _x[i]));
for (c=0;c<C;c++)
{
   /* ... */
   for (i=curr;i<N;i++)
   {
      if (x[i*C]>1 || x[i*C]<-1)
         break;
   }
   if (i==N) { /* nothing to clip */ break; }
   /* ... */
}
```
After:
```c
all_within_neg1pos1 = opus_limit2_checkwithin1(_x, N*C, arch);
for (c=0;c<C;c++)
{
   /* ... */
   if (all_within_neg1pos1) {
      i = N;
   } else {
      for (i=curr;i<N;i++)
         if (x[i*C]>1 || x[i*C]<-1)
            break;
   }
   if (i==N) { break; }
}
/* Neon helper core: */
for (i = 0; i < blockedSize; i += 16) {
   a = vld1q_f32(&s[i]); b = vld1q_f32(&s[i+4]); /* c, d */
   max_all_0 = vmaxq_f32(max_all_0, vmaxq_f32(a, b));
   min_all_0 = vminq_f32(min_all_0, vminq_f32(a, b));
   /* ... */
}
max = vmaxvf(vmaxq_f32(max_all_0, max_all_1));
min = vminvf(vminq_f32(min_all_0, min_all_1));
if (min < -2.0f || max > 2.0f) { /* vector clamp pass */ }
exceeding1 |= max > 1.0f || min < -1.0f;
```

## opus-031 — Peel the first argmax iteration and mark the update branch unlikely

### Generic form
Before:
```text
best = SENTINEL
for i in 0..n:
    s = score(i)
    if s > best: best = s; idx = i
```
After:
```text
best = score(0); idx = 0                  // peeled, no sentinel
for i in 1..n:
    s = score(i)
    if unlikely(s > best): best = s; idx = i  // new best is rare on unsorted data
```

### Opus c7bbc3e3 2016-08-06 · `celt/vq.c` · `alg_quant`
Signal: an argmax loop that starts the best value at a sentinel such as -infinity, starts at index 0, and has an if-update that is rarely true after the first few iterations.
Source: https://github.com/xiph/opus/commit/c7bbc3e3 (BSD-3-Clause)
Before:
```c
int best_id;
opus_val32 best_num = -VERY_LARGE16;
opus_val16 best_den = 0;
j=0;
do {
   opus_val16 Rxy, Ryy;
   Rxy = EXTRACT16(SHR32(ADD32(xy, EXTEND32(X[j])),rshift));
   Ryy = ADD16(yy, y[j]);
   Rxy = MULT16_16_Q15(Rxy,Rxy);
   if (MULT16_16(best_den, Rxy) > MULT16_16(Ryy, best_num))
   {
      best_den = Ryy;
      best_num = Rxy;
      best_id = j;
   }
} while (++j<N);
```
After:
```c
#define opus_unlikely(x) (__builtin_expect(!!(x), 0))
Rxy = EXTRACT16(SHR32(ADD32(xy, EXTEND32(X[0])),rshift));
Ryy = ADD16(yy, y[0]);
Rxy = MULT16_16_Q15(Rxy,Rxy);
best_den = Ryy;
best_num = Rxy;
j=1;
do {
   Rxy = EXTRACT16(SHR32(ADD32(xy, EXTEND32(X[j])),rshift));
   Ryy = ADD16(yy, y[j]);
   Rxy = MULT16_16_Q15(Rxy,Rxy);
   if (opus_unlikely(MULT16_16(best_den, Rxy) > MULT16_16(Ryy, best_num)))
   {
      best_den = Ryy;
      best_num = Rxy;
      best_id = j;
   }
} while (++j<N);
```

## opus-036 — Choose fixed-point scaling so products use the native fractional multiply

### Generic form
Before:
```text
function scale(x, coef, out):                // coef as Q14 in 16-bit integers
    for i in 0..len(x):
        out[i] = (x[i] * coef[i] + 8192) >> 14   // 32-bit product, add, shift, narrow
```
After:
```text
// once: coef15[i] = 2 * coef[i], which must fit in 16 bits (|coef| < 1.0 in Q14)
function scale(x, coef15, out):
    n = len(x)
    for i in 0..n - (n % 8) step 8:
        store(out, i, mul_high_round(load(x, i, 8), load(coef15, i, 8)))   // one Q15 instruction, 8 lanes
    for i in n - (n % 8)..n:
        out[i] = (x[i] * coef15[i] + 16384) >> 15
// 3.5x with 128-bit vectors; 1.2x against a compiler that vectorises the Q14 form with wider ones
// no gain for 8 values. x = coef15 = -32768 overflows: keep it out
```

### Opus d583b246 2008-04-18 · `libcelt/bands.c` · `normalise_bands`
Signal: Fixed-point inner loops using a Q14 (or other non-native) multiply right after a variable shift that could absorb the extra bit.
Source: https://github.com/xiph/opus/commit/d583b246 (BSD-3-Clause)
Before:
```c
for (i=0;i<m->nbEBands;i++)
{
   /* ... shift, g ... */
   for (j=eBands[i];j<eBands[i+1];j++)
      X[j*C+c] = MULT16_16_Q14(VSHR32(freq[j*C+c],shift),g);
}
```
After:
```c
i=0; do {
   /* ... shift, g ... */
   for (j=eBands[i];j<eBands[i+1];j++)
      X[j*C+c] = MULT16_16_Q15(VSHR32(freq[j*C+c],shift-1),g);
} while (++i<m->nbEBands);
```

## opus-037 — Narrow fixed-point intermediates so multiplies are 16x16

### Generic form
Before:
```text
function energy(x):                          // x: 16-bit samples
    s = 0
    for i in 0..len(x) - 1:
        d = x[i] + x[i + 1]                  // 17 bits: needs a 32-bit multiply
        s += floor((d * d) / 256)
    return s
```
After:
```text
function energy(x):
    s = 0
    for i in 0..len(x) - 1:
        d = (x[i] + x[i + 1]) >> 2           // fits 16 bits: a 16 by 16 multiply is enough
        s += (d * d) >> 4
    return s                                 // close, not equal: the two lowest bits of d are lost
// 1.7-2.4x for a loop the compiler vectorises, when a wide sum was narrowed to 16 bits first
// 0.8-1.0x when the operands were already 16 bits wide: nothing left to narrow
```

### Opus 7fd98c57 2013-06-16 · `celt/bands.c` · `denormalise_bands`
Signal: a per-sample loop scaling 16-bit samples by a 32-bit gain derived from an exponential, using a 16x32 multiply each time.
Source: https://github.com/xiph/opus/commit/7fd98c57 (BSD-3-Clause)
Before:
```c
celt_ener bandE;
opus_val32 g;
lg = ADD16(bandLogE[i+c*m->nbEBands], SHL16((opus_val16)eMeans[i],6));
bandE = PSHR32(celt_exp2(lg),4);
g = SHR32(bandE,1);
do {
   *f++ = SHL32(MULT16_32_Q15(*x, g),2);
   x++;
} while (++j<band_end);
```
After:
```c
opus_val16 g;
int shift;
lg = ADD16(bandLogE[i+c*m->nbEBands], SHL16((opus_val16)eMeans[i],6));
shift = 16-(lg>>DB_SHIFT);
if (shift>31) {
   shift=0;
   g=0;
} else {
   g = celt_exp2_frac(lg&((1<<DB_SHIFT)-1));
}
do {
   *f++ = SHR32(MULT16_16(*x++, g), shift);
} while (++j<band_end);
```

### Opus 0a864645 2008-04-16 · `libcelt/vq.c` · `intra_prediction`
Signal: A comparison inside a search loop that multiplies a 16-bit value by a 32-bit value, where the 32-bit operand could be rounded to 16 bits without changing the decision much.
Source: https://github.com/xiph/opus/commit/0a864645 (BSD-3-Clause)
Before:
```c
celt_word32_t best_num=-SHR32(VERY_LARGE32,4);
celt_word16_t best_den=0;
/* in loop: */
celt_word32_t num;
celt_word16_t den;
num = MULT16_16(ROUND16(xy,14),ROUND16(xy,14));
den = ROUND16(yy,14);
if (MULT16_32_Q15(best_den, num) > MULT16_32_Q15(den, best_num)) { /* ... */ }
```
After:
```c
celt_word16_t best_num=-VERY_LARGE16;
celt_word16_t best_den=0;
/* in loop: */
celt_word16_t num;
celt_word16_t den;
num = MULT16_16_Q15(ROUND16(xy,14),ROUND16(xy,14));
den = ROUND16(yy,14);
if (MULT16_16(best_den, num) > MULT16_16(den, best_num)) { /* ... */ }
```

## opus-038 — Encode power-of-two symbol ranges with shifts or raw bits instead of division

### Generic form
Before:
```text
split(range, probability):       // 15-bit probability
  return (((range >> 8) * (probability >> 6)) >> 1) + 4

v = split(range, 16384)          // one half
```
After:
```text
split_half(range):
  return ((range >> 8) << 7) + 4

v = split_half(range)
```

### Opus 45a7ab52 2008-03-27 · `libcelt/quant_bands.c` · `enc_frac`
Signal: Calls to a generic range-coder uniform-symbol routine where the alphabet size is a runtime value that is often, or always, a small power of two.
Source: https://github.com/xiph/opus/commit/45a7ab52 (BSD-3-Clause)
Before:
```c
ec_enc_uint(enc, q2, frac[i]);
/* ... */
ec_enc_uint(enc, id, 128);
```
After:
```c
static inline void enc_frac(ec_enc *enc, int val, int ft)
{
   switch(ft) {
      case 1: break;
      case 2: ec_enc_bits(enc, val, 1); break;
      case 4: ec_enc_bits(enc, val, 2); break;
      case 8: ec_enc_bits(enc, val, 3); break;
      default: ec_enc_uint(enc, val, ft); break;
   }
}
enc_frac(enc, q2, frac[i]);
/* ... */
ec_enc_bits(enc, id, 7);
```

### Opus 949a29bf 2009-07-25 · `libcelt/rangeenc.c` · `ec_encode_bin`
Signal: An arithmetic or range coder call that divides the current range by a frequency total that is always a constant power of two.
Source: https://github.com/xiph/opus/commit/949a29bf (BSD-3-Clause)
Before:
```c
void ec_encode(ec_enc *_this,unsigned _fl,unsigned _fh,unsigned _ft){
  ec_uint32 r;
  r=_this->rng/_ft;
  if(_fl>0){
    _this->low+=_this->rng-IMUL32(r,(_ft-_fl));
    _this->rng=IMUL32(r,(_fh-_fl));
  }
  else _this->rng-=IMUL32(r,(_ft-_fh));
  ec_enc_normalize(_this);
}
/* laplace */
ec_encode(enc, fl, fl+fs, ft);   /* ft = 32768 */
```
After:
```c
void ec_encode_bin(ec_enc *_this,unsigned _fl,unsigned _fh,unsigned _bits){
  ec_uint32 r;
  r=_this->rng>>_bits;
  if(_fl>0){
    _this->low+=_this->rng-IMUL32(r,((1<<_bits)-_fl));
    _this->rng=IMUL32(r,(_fh-_fl));
  }
  else _this->rng-=IMUL32(r,((1<<_bits)-_fh));
  ec_enc_normalize(_this);
}
/* laplace */
ec_encode_bin(enc, fl, fl+fs, 15);
```

## opus-041 — Apply the window inside the transform's first or last pass

### Generic form
Before:
```text
function fold(x, window):                    // x: 2n samples in, n values out
    n = len(window) / 2
    t = array(2 * n, 0)
    for i in 0..2 * n: t[i] = x[i] * window[i]
    out = array(n, 0)
    for i in 0..n: out[i] = t[i] - t[2 * n - 1 - i]
    return out
```
After:
```text
function fold(x, window):
    n = len(window) / 2
    out = array(n, 0)
    for i in 0..n:                           // window applied as the values are read
        j = 2 * n - 1 - i
        out[i] = x[i] * window[i] - x[j] * window[j]
    return out
// 1.33x for folding 1,024 samples into 512
```

### Opus 30e1b4d3 2008-04-22 · `libcelt/mdct.c` · `mdct_forward`
Signal: A frame-processing path that copies input into a scratch buffer, multiplies the edges by a window, zero-pads the ends, and only then passes the scratch buffer to a transform that reads it once.
Source: https://github.com/xiph/opus/commit/30e1b4d3 (BSD-3-Clause)
Before:
```c
/* compute_mdcts */
for (j=0;j<2*N-2*N4;j++)
   x[j+N4] = in[C*j+c];
for (j=0;j<overlap;j++) {
   *x1 = MULT16_32_Q15(window[j],*x1);
   *x2 = MULT16_32_Q15(window[j],*x2);
   x1++; x2--;
}
CELT_MEMSET(x, 0, N4);
CELT_MEMSET(x+2*N-N4, 0, N4);
mdct_forward(lookup, x, out);
/* mdct_forward fold loop */
for(i=0;i<N/8;i++) {
   re = -HALF32(xp1[N2] + *xp2);
   im = -HALF32(*xp1    - xp2[-N2]);
   xp1+=2; xp2-=2;
   /* ... rotate by t[] ... */
}
```
After:
```c
/* compute_mdcts, mono */
mdct_forward(lookup, in-N4, out, window, overlap);
/* mdct_forward fold loop split by window region */
for(i=0;i<overlap/4;i++) {
   re = -HALF32(MULT16_32_Q15(*wp2, xp1[N2]) + MULT16_32_Q15(*wp1,*xp2));
   im = -HALF32(MULT16_32_Q15(*wp1, *xp1)    - MULT16_32_Q15(*wp2, xp2[-N2]));
   xp1+=2; xp2-=2; wp1+=2; wp2-=2;
   /* ... rotate by t[] ... */
}
for(;i<N/8;i++) {
   re = -HALF32(*xp2);   /* window==1, other side is zero padding */
   im = -HALF32(*xp1);
   xp1+=2; xp2-=2;
   /* ... rotate by t[] ... */
}
```

## opus-042 — Use shifts for power-of-two division on values known non-negative

### Generic form
Before:
```text
function f(xs):                      // signed 32-bit values, known to be >= 0
    return [truncating_divide(x, 8) for x in xs]
```
After:
```text
function f(xs):
    return [x >> 3 for x in xs]      // no correction for negative values
// 1.5-1.75x in a vectorised loop
// differs for negative x: -1 divided by 8 is 0, but -1 >> 3 is -1
```

### Opus 348e6946 2015-08-04 · `src/opus_private.h` · `align`
Signal: a round-up-to-multiple expression using division and multiplication with a signed int divisor that is always a power of two.
Source: https://github.com/xiph/opus/commit/348e6946 (BSD-3-Clause)
Before:
```c
static OPUS_INLINE int align(int i)
{
    struct foo {char c; union { void* p; opus_int32 i; opus_val32 v; } u;};
    int alignment = offsetof(struct foo, u);
    return ((i + alignment - 1) / alignment) * alignment;
}
```
After:
```c
static OPUS_INLINE int align(int i)
{
    struct foo {char c; union { void* p; opus_int32 i; opus_val32 v; } u;};
    unsigned int alignment = offsetof(struct foo, u);
    return ((i + alignment - 1) / alignment) * alignment;
}
```

### Opus 66d429ab 2012-07-24 · `celt/cwrs.c` · `log2_frac`
Signal: a rounding-up shift implemented by masking off the low bits, adding a bias to them, shifting again and adding the two shifted parts.
Source: https://github.com/xiph/opus/commit/66d429ab (BSD-3-Clause)
Before:
```c
l=EC_ILOG(val);
if(val&(val-1)){
  if(l>16)val=(val>>(l-16))+(((val&((1<<(l-16))-1))+(1<<(l-16))-1)>>(l-16));
  else val<<=16-l;
  /* ... */
}
```
After:
```c
l=EC_ILOG(val);
if(val&(val-1)){
  /* Doesn't work for val=0, but that case fails the test above. */
  if(l>16)val=((val-1)>>(l-16))+1;
  else val<<=16-l;
  /* ... */
}
```

## opus-043 — Unroll by two to remove a per-element parity branch

### Generic form
Before:
```text
function dot(packed, x):             // two 4-bit values per byte, high half first
    s = 0
    for i in 0..length(x):
        if (i & 1) == 0: v = packed[i >> 1] >> 4
        else: v = packed[i >> 1] & 15
        s += v * x[i]
    return s
```
After:
```text
function dot(packed, x):
    s = 0;  n = length(x)
    for i in 0..(n & ~1) step 2:     // whole pairs only
        w = packed[i >> 1]           // one load per pair
        s += (w >> 4) * x[i] + (w & 15) * x[i + 1]
    if (n & 1) != 0: s += (packed[n >> 1] >> 4) * x[n - 1]     // odd last value
    return s
// 1.7-2.2x
```

### Opus 7cf79a7a 2008-03-24 · `libcelt/quant_pitch.c` · `vq_index`
Signal: an inner loop over packed two-per-word values that tests `i & 1` on every element to choose which half of the word to extract.
Source: https://github.com/xiph/opus/commit/7cf79a7a (BSD-3-Clause)
Before:
```c
#define PGAIN(codebook, i) ((i)&1 ? (celt_word16_t)(((codebook)[(i)>>1]&0x00ffU)<<7) \
                                  : (celt_word16_t)(((codebook)[(i)>>1]&0xff00U)>>1))
for (j=0;j<len;j++)
{
   celt_pgain_t tmp = SHR16(SUB16(in[j],PGAIN(codebook, ind)),1);
   ind++;
   dist = MAC16_16(dist, tmp, tmp);
}
```
After:
```c
#define PGAIN_ODD(codebook, i)  ((celt_word16_t)(((codebook)[(i)]&0x00ffU)<<7))
#define PGAIN_EVEN(codebook, i) ((celt_word16_t)(((codebook)[(i)]&0xff00U)>>1))
for (j=0;j<len>>1;j++)
{
   celt_pgain_t tmp1 = SHR16(SUB16(in[2*j],PGAIN_EVEN(codebook, ind)),1);
   celt_pgain_t tmp2 = SHR16(SUB16(in[2*j+1],PGAIN_ODD(codebook, ind)),1);
   ind++;
   dist = MAC16_16(dist, tmp1, tmp1);
   dist = MAC16_16(dist, tmp2, tmp2);
}
```

## opus-044 — Run binary search over a fixed-size table for a constant iteration count

### Generic form
Before:
```text
lo = 0; hi = SIZE
while lo < hi:                   // exit and direction both vary
    mid = (lo + hi) / 2
    if table[mid] < x: lo = mid + 1
    else:              hi = mid
```
After:
```text
// table ascending, SIZE a power of two
lo = 0; step = SIZE / 2
while step > 0:                  // always log2(SIZE) rounds
    lo = lo + (table[lo + step - 1] < x ? step : 0)   // select
    step = step / 2
lo = lo + (table[lo] < x ? 1 : 0)
// lo = number of entries below x, 0..=SIZE
// check that the compiler emits a select, not a branch
```

### Opus 0de9d8ab 2008-03-24 · `libcelt/rate.c` · `bits2pulses`
Signal: a binary search over a fixed-size table whose loop condition compares the bounds (`while (hi-lo != 1)`) rather than counting a known number of steps.
Source: https://github.com/xiph/opus/commit/0de9d8ab (BSD-3-Clause)
Before:
```c
lo = 0;
hi = MAX_PULSES-1;
while (hi-lo != 1)
{
   int mid = (lo+hi)>>1;
   if (m->bits[band][mid] >= bits)
      hi = mid;
   else
      lo = mid;
}
```
After:
```c
#define LOG_MAX_PULSES 6
lo = 0;
hi = MAX_PULSES-1;
for (i=0;i<LOG_MAX_PULSES;i++)
{
   int mid = (lo+hi)>>1;
   if (m->bits[band][mid] >= bits)
      hi = mid;
   else
      lo = mid;
}
```

## opus-045 — Rewrite a linear blend as base plus fraction times difference

### Generic form
Before:
```text
out = (a * m + b * (64 - m) + rounding) >> shift
```
After:
```text
out = ((a - b) * m + (b << 6) + rounding) >> shift
// a - b may be negative: use a signed type
```

### Opus 9ce95056 2010-09-14 · `libcelt/rate.c` · `interp_bits2pulses`
Signal: An outer search loop whose inner loop computes ((S-t)*a[j] + t*b[j]) for every element, where a[j] and b[j] do not change across outer iterations.
Source: https://github.com/xiph/opus/commit/9ce95056 (BSD-3-Clause)
Before:
```c
/* bits2[j] holds the upper allocation */
lo = 0;
hi = 1<<ALLOC_STEPS;
for (i=0;i<ALLOC_STEPS;i++)
{
   int mid = (lo+hi)>>1;
   psum = 0;
   for (j=start;j<end;j++)
      psum += (((1<<ALLOC_STEPS)-mid)*bits1[j] + mid*bits2[j])>>ALLOC_STEPS;
   if (psum > (total<<BITRES)) hi = mid; else lo = mid;
}
for (j=start;j<end;j++)
   bits[j] = (((1<<ALLOC_STEPS)-lo)*bits1[j] + lo*bits2[j])>>ALLOC_STEPS;
```
After:
```c
/* bits2[j] now holds (upper - lower) */
psum0 = 0;
for (j=start;j<end;j++)
   psum0 += bits1[j];
lo = 0;
hi = 1<<ALLOC_STEPS;
for (i=0;i<ALLOC_STEPS;i++)
{
   int mid = (lo+hi)>>1;
   psum = psum0;
   for (j=start;j<end;j++)
      psum += (mid*bits2[j]>>ALLOC_STEPS);
   if (psum > (total<<BITRES)) hi = mid; else lo = mid;
}
for (j=start;j<end;j++)
   bits[j] = bits1[j] + (lo*bits2[j]>>ALLOC_STEPS);
```

### Opus 1bc8a2e4 2008-03-25 · `libcelt/psy.c` · `spreading_func`
Signal: a recursive smoothing loop computing `out[i] = (1-a[i])*in[i] + a[i]*prev` with two multiplies per sample.
Source: https://github.com/xiph/opus/commit/1bc8a2e4 (BSD-3-Clause)
Before:
```c
static void spreading_func(const struct PsyDecay *d, celt_word32_t *psd, celt_mask_t *mask, int len)
{
   mem=psd[0];
   for (i=0;i<len;i++)
   {
      mask[i] = MULT16_32_Q15(Q15ONE-d->decayR[i],psd[i]) + MULT16_32_Q15(d->decayR[i],mem);
      if (mask[i]<1)
         mask[i]=1;
      mem = mask[i];
   }
```
After:
```c
static void spreading_func(const struct PsyDecay *d, celt_word32_t * restrict psd, int len)
{
   mem=psd[0];
   for (i=0;i<len;i++)
   {
      /* psd = (1-decay)*psd + decay*mem */
      psd[i] = EPSILON + psd[i] + MULT16_32_Q15(d->decayR[i],mem-psd[i]);
      mem = psd[i];
   }
```

## opus-047 — Pre-scale stored data so the inner loop skips a constant multiply or shift

### Generic form
Before:
```text
function best_offset(x, y, offsets):
    best = 0
    for o in offsets:                        // many candidates over the same x
        s = 0
        for i in 0..len(x):
            s += (3 * x[i]) * y[o + i]
        best = max(best, s)
    return best
```
After:
```text
function best_offset(x, y, offsets):
    scaled = [3 * v for v in x]              // the constant is applied once
    best = 0
    for o in offsets:
        s = 0
        for i in 0..len(x):
            s += scaled[i] * y[o + i]
        best = max(best, s)
    return best
// 1.35-1.8x with 64 candidates and an integer multiply, 1.06-1.2x for a shift, 1.0x in floating point
// 0.53-0.59x with a single candidate: scaling first is an extra pass
```

### Opus 54abdb6f 2021-07-06 · `dnn/vec_avx.h` · `sparse_sgemv_accum8x4`
Signal: an inner loop over a precomputed index list where each index is multiplied by the same constant before being used as an array offset.
Source: https://github.com/xiph/opus/commit/54abdb6f (BSD-3-Clause)
Before:
```c
# generator
idx = np.append(idx, j)

/* kernel */
for (j=0;j<colblocks;j++)
{
   int pos = 4 * (*idx++);
   vxj = _mm256_set1_epi32(*(int*)&x[pos]);
   /* ... */
}
```
After:
```c
# generator
idx = np.append(idx, j*4)

/* kernel */
for (j=0;j<colblocks;j++)
{
   int pos = (*idx++);
   vxj = _mm256_set1_epi32(*(int*)&x[pos]);
   /* ... */
}
```

### Opus 05778451 2008-04-18 · `libcelt/quant_pitch.c` · `vq_index`
Signal: A nested codebook search loop where each element difference is shifted by a constant before squaring, and the shift could be applied to the inputs beforehand.
Source: https://github.com/xiph/opus/commit/05778451 (BSD-3-Clause)
Before:
```c
#define PGAIN_EVEN(cb, i) ((celt_word16_t)(((cb)[(i)]&0xff00U)>>1))
for (i=0;i<len;i++)
   gains[i] = Q15ONE-celt_sqrt(Q1515ONE-MULT16_16(gains[i],gains[i]));
/* vq_index, per codebook entry: */
j=0; do {
   celt_pgain_t tmp1 = SHR16(SUB16(*inp++,PGAIN_EVEN(codebook, ind)),1);
   celt_pgain_t tmp2 = SHR16(SUB16(*inp++,PGAIN_ODD(codebook, ind)),1);
   ind++;
   dist = MAC16_16(dist, tmp1, tmp1);
   dist = MAC16_16(dist, tmp2, tmp2);
} while (++j<len>>1);
```
After:
```c
#define PGAIN_EVEN14(cb, i) ((celt_word16_t)(((cb)[(i)]&0xff00U)>>2))
for (i=0;i<len;i++)
   gains[i] = SHR16(Q15ONE-celt_sqrt(Q1515ONE-MULT16_16(gains[i],gains[i])),1);
/* vq_index, per codebook entry: */
j=0; do {
   celt_pgain_t tmp1 = SUB16(*inp++,PGAIN_EVEN14(codebook, ind));
   celt_pgain_t tmp2 = SUB16(*inp++,PGAIN_ODD14(codebook, ind));
   ind++;
   dist = MAC16_16(dist, tmp1, tmp1);
   dist = MAC16_16(dist, tmp2, tmp2);
} while (++j<len>>1);
```

## opus-048 — Write loops known to run at least once as do-while

### Opus 9743bf38 2010-11-04 · `libcelt/bands.c` · `compute_band_energies`
Signal: A for loop over a count that the surrounding code guarantees is at least 1, such as a channel count, wrapping a substantial body.
Source: https://github.com/xiph/opus/commit/9743bf38 (BSD-3-Clause)
Before:
```c
const int C = CHANNELS(_C);
for (c=0;c<C;c++)
{
   for (i=0;i<end;i++)
   {
      /* ... accumulate band energy ... */
      bank[i+c*m->nbEBands] = celt_sqrt(sum);
   }
}
```
After:
```c
const int C = CHANNELS(_C);
c=0; do {
   for (i=0;i<end;i++)
   {
      /* ... accumulate band energy ... */
      bank[i+c*m->nbEBands] = celt_sqrt(sum);
   }
} while (++c<C);
```

### Opus ba829524 2008-04-18 · `libcelt/cwrs.c` · `pulse2comb`
Signal: A for/while loop whose trip count is already known to be at least one because an enclosing test checked it, yet the loop still tests its condition before the first iteration.
Source: https://github.com/xiph/opus/commit/ba829524 (BSD-3-Clause)
Before:
```c
for(k=j=0;j<_n;j++){
  if(_y[j]){
    int n, s;
    n=abs(_y[j]);
    s=_y[j]<0;
    for(;n-->0;k++){
      _x[k]=j;
      _s[k]=s;
    }
  }
}
```
After:
```c
for(k=j=0;j<_n;j++){
  if(_y[j]){
    int n, s;
    n=abs(_y[j]);
    s=_y[j]<0;
    do {
      _x[k]=j;
      _s[k]=s;
      k++;
    } while (--n>0);
  }
}
```

## opus-049 — Compare ratio scores by cross-multiplication instead of dividing

### Generic form
Before:
```text
best = -1
for i in 0..n:
    score = corr[i] * corr[i] / (1 + energy[i])
    if score > best:
        best = score
        best_i = i
```
After:
```text
best_num = -1; best_den = 0           # any real score beats -1/0
for i in 0..n:
    num = corr[i] * corr[i]
    den = 1 + energy[i]
    if num * best_den > best_num * den:
        best_num = num; best_den = den
        best_i = i
```

### Opus 89c5fd16 2008-03-26 · `libcelt/vq.c` · `intra_prediction`
Signal: A search loop that divides two per-candidate quantities to get a score and keeps the maximum.
Source: https://github.com/xiph/opus/commit/89c5fd16 (BSD-3-Clause)
Before:
```c
celt_word32_t best_score=0;
for (i=0;i<max_pos*B;i+=B) {
   celt_word32_t xy=0, yy=0, score;
   for (j=0;j<N;j++) { /* accumulate xy, yy */ }
   score = celt_div(MULT16_16(ROUND16(xy,14),ROUND16(xy,14)), ROUND16(yy,14));
   if (score > best_score) {
      best_score = score;
      best = i;
   }
}
```
After:
```c
celt_word32_t best_num=-SHR32(VERY_LARGE32,4);
celt_word16_t best_den=0;
for (i=0;i<max_pos*B;i+=B) {
   celt_word32_t xy=0, yy=0, num;
   celt_word16_t den;
   for (j=0;j<N;j++) { /* accumulate xy, yy */ }
   num = MULT16_16(ROUND16(xy,14),ROUND16(xy,14));
   den = ROUND16(yy,14);
   if (MULT16_32_Q15(best_den, num) > MULT16_32_Q15(den, best_num)) {
      best_num = num;
      best_den = den;
      best = i;
   }
}
```

## opus-053 — Replace base-10 pow and log10 with exp and log times a constant

### Generic form
Before:
```text
function gain(db):
    return pow(10.0, db / 20.0)
```
After:
```text
K = 0.11512925464970228              // ln(10) / 20
function gain(db):
    return exp(K * db)               // single-precision exp for single-precision data
// 2.5-4x; the last bits differ
// 20 * log10(x) as 8.685889638 * ln(x) gave only 1.04-1.09x
```

### Opus 58b3727f 2008-08-30 · `libcelt/quant_bands.c` · `dB2Amp`
Signal: Decibel or base-10 conversions written as pow(10, k*x) or k*log10(x) inside per-band or per-sample code.
Source: https://github.com/xiph/opus/commit/58b3727f (BSD-3-Clause)
Before:
```c
static inline celt_ener_t dB2Amp(celt_ener_t dB)
{
   celt_ener_t amp;
   amp = pow(10, .05*dB)-.3;
   if (amp < 0)
      amp = 0;
   return amp;
}
static inline celt_word16_t amp2dB(celt_ener_t amp)
{
   return 20*log10(.3+amp);
}
```
After:
```c
static inline celt_ener_t dB2Amp(celt_ener_t dB)
{
   celt_ener_t amp;
   amp = exp(0.115129f*dB)-.3f;
   if (amp < 0)
      amp = 0;
   return amp;
}
static inline celt_word16_t amp2dB(celt_ener_t amp)
{
   return 8.68589f*log(.3f+amp);
}
```

## opus-054 — Use the native float-to-int conversion instruction for rounding

### Generic form
Before:
```text
function to_int(x):                  // 32-bit float to nearest integer
    return truncate(floor(x + 0.5))
```
After:
```text
function to_int(x):
    return convert_f32_to_i32(x)     // one instruction; uses the current rounding mode
// 1.8x with AVX-512, 5x in a baseline x86-64 build, where floor is a call
// exact halves go to the even neighbour (2.5 -> 2), not up (3)
// out-of-range values and NaN give one fixed bad value on x86
```

### Opus cd159fd1 2016-08-13 · `celt/float_cast.h` · `float2int`
Signal: a hot float-to-integer rounding helper implemented with lrintf, lrint or a manual rounding expression on a target that has a native SSE conversion instruction.
Source: https://github.com/xiph/opus/commit/cd159fd1 (BSD-3-Clause)
Before:
```c
#if (HAVE_LRINTF)
#include <math.h>
#define float2int(x) lrintf(x)
```
After:
```c
#if defined(__GNUC__) && defined(__SSE__)
#include <xmmintrin.h>
static OPUS_INLINE opus_int32 float2int(float x) {return _mm_cvt_ss2si(_mm_set_ss(x));}
#elif defined(HAVE_LRINTF)
#include <math.h>
#define float2int(x) lrintf(x)
```

### Opus d4494e6e 2024-09-11 · `celt/float_cast.h` · `float2int`
Signal: a scalar float-to-int rounding helper that calls a C library rounding function on a platform that has a native round-to-nearest convert instruction.
Source: https://github.com/xiph/opus/commit/d4494e6e (BSD-3-Clause)
Before:
```c
#elif defined(HAVE_LRINTF) && defined(__STDC_VERSION__) && __STDC_VERSION__ >= 199901L
#include <math.h>
#define float2int(x) lrintf(x)
```
After:
```c
#elif defined(__aarch64__)
        #include <arm_neon.h>
        static OPUS_INLINE opus_int32 float2int(float flt)
        {
                return vcvtns_s32_f32(flt);
        }
#elif defined(HAVE_LRINTF) && defined(__STDC_VERSION__) && __STDC_VERSION__ >= 199901L
#include <math.h>
#define float2int(x) lrintf(x)
```

## opus-056 — Keep a sliding filter window in registers and pre-add symmetric taps

### Generic form
Before:
```text
# h[t] == h[taps-1-t]
for t in 0..taps: acc += x[i + t] * h[t]
```
After:
```text
for t in 0..taps / 2:
    acc += (x[i + t] + x[i + taps-1-t]) * h[t]
if taps is odd:
    acc += x[i + taps/2] * h[taps/2]
```

### Opus cc9f28c2 2012-10-24 · `celt/celt.c` · `comb_filter`
Signal: a filter loop that multiplies x[i-k] and x[i+k] by the same coefficient separately and reloads all neighbouring delayed samples from memory on each iteration.
Source: https://github.com/xiph/opus/commit/cc9f28c2 (BSD-3-Clause)
Before:
```c
for (i=overlap;i<N;i++)
   y[i] = x[i]
            + MULT16_32_Q15(g10,x[i-T1])
            + MULT16_32_Q15(g11,x[i-T1-1])
            + MULT16_32_Q15(g11,x[i-T1+1])
            + MULT16_32_Q15(g12,x[i-T1-2])
            + MULT16_32_Q15(g12,x[i-T1+2]);
```
After:
```c
x1 = x[-T1+1];
x2 = x[-T1  ];
x3 = x[-T1-1];
x4 = x[-T1-2];
/* ... overlap loop ... */
for (;i<N;i++)
{
   x0=x[i-T1+2];
   y[i] = x[i]
            + MULT16_32_Q15(g10,x2)
            + MULT16_32_Q15(g11,ADD32(x1,x3))
            + MULT16_32_Q15(g12,ADD32(x0,x4));
   x4=x3;
   x3=x2;
   x2=x1;
   x1=x0;
}
```

### Opus 9b3a3ad7 2014-01-21 · `celt/celt.c` · `comb_filter_const`
Signal: a filter loop whose body ends with `x4=x3; x3=x2; x2=x1; x1=x0;` to slide a short window of past inputs.
Source: https://github.com/xiph/opus/commit/9b3a3ad7 (BSD-3-Clause)
Before:
```c
for (i=0;i<N;i++)
{
   opus_val32 t;
   x0=SHL32(x[i-T+2],1);
   t = MAC16_32_Q16(x[i], g10, x2);
   t = MAC16_32_Q16(t, g11, ADD32(x1,x3));
   t = MAC16_32_Q16(t, g12, ADD32(x0,x4));
   y[i] = t;
   x4=x3;
   x3=x2;
   x2=x1;
   x1=x0;
}
```
After:
```c
for (i=0;i<N-4;i+=5)
{
   opus_val32 t;
   x0=SHL32(x[i-T+2],1);
   t = MAC16_32_Q16(x[i], g10, x2);
   t = MAC16_32_Q16(t, g11, ADD32(x1,x3));
   t = MAC16_32_Q16(t, g12, ADD32(x0,x4));
   y[i] = t;
   x4=SHL32(x[i-T+3],1);
   t = MAC16_32_Q16(x[i+1], g10, x1);
   t = MAC16_32_Q16(t, g11, ADD32(x0,x2));
   t = MAC16_32_Q16(t, g12, ADD32(x4,x3));
   y[i+1] = t;
   /* ... three more steps, each loading one new sample into the freed slot ... */
}
```

## opus-057 — Compute peak magnitude from separate max and min reductions

### Generic form
Before:
```text
m = 0
for i in 0..n: m = max(m, abs(x[i]))
```
After:
```text
hi = MIN_VALUE; lo = MAX_VALUE
for i in 0..n:
    hi = max(hi, x[i])                       // two independent reductions
    lo = min(lo, x[i])
m = max(hi, -lo)                             // saturate -lo for the most negative value
```

### Opus 702458ac 2012-11-06 · `celt/mathops.h` · `celt_maxabs16`
Signal: a reduction loop of the form max = MAX(max, ABS(x[i])).
Source: https://github.com/xiph/opus/commit/702458ac (BSD-3-Clause)
Before:
```c
static inline opus_val16 celt_maxabs16(const opus_val16 *x, int len)
{
   int i;
   opus_val16 maxval = 0;
   for (i=0;i<len;i++)
      maxval = MAX16(maxval, ABS16(x[i]));
   return maxval;
}
```
After:
```c
static inline opus_val16 celt_maxabs16(const opus_val16 *x, int len)
{
   int i;
   opus_val16 maxval = 0;
   opus_val16 minval = 0;
   for (i=0;i<len;i++)
   {
      maxval = MAX16(maxval, x[i]);
      minval = MIN16(minval, x[i]);
   }
   return MAX16(maxval,-minval);
}
```

## opus-058 — Shorten loop-carried dependency chains in recursive filters

### Generic form
Before:
```text
for i in 0..n:
    y0 = b0*x0 - a1*y1 + b1*x1 - a2*y2 + b2*x2   // y1 enters early, long chain after it
    shift x and y history
```
After:
```text
for i in 0..n:
    t  = b0*x0 + b1*x1 + b2*x2 - a2*y2          // no dependence on newest output
    y0 = t - a1*y1                              // newest state: one multiply and one add
    shift x and y history
```

### Opus 9f7e502e 2016-08-12 · `celt/celt_decoder.c` · `deemphasis`
Signal: a first-order IIR loop where the state variable appears early in a chain of additions with other terms that do not depend on the previous iteration.
Source: https://github.com/xiph/opus/commit/9f7e502e (BSD-3-Clause)
Before:
```c
for (j=0;j<N;j++)
{
   celt_sig tmp = x[j] + m + VERY_SMALL;
   m = MULT16_32_Q15(coef0, tmp);
   scratch[j] = tmp;
}
```
After:
```c
for (j=0;j<N;j++)
{
   celt_sig tmp = x[j] + VERY_SMALL + m;
   m = MULT16_32_Q15(coef0, tmp);
   scratch[j] = tmp;
}
```

### Opus 9ac94266 2016-08-15 · `src/opus_encoder.c` · `dc_reject`
Signal: a recursive smoothing update written as state += coef*(input - state) inside a per-sample loop.
Source: https://github.com/xiph/opus/commit/9ac94266 (BSD-3-Clause)
Before:
```c
for (i=0;i<len;i++)
{
   x = in[channels*i+c];
   tmp = x-hp_mem[2*c];
   hp_mem[2*c] = hp_mem[2*c] + coef*(x - hp_mem[2*c]) + VERY_SMALL;
   y = tmp - hp_mem[2*c+1];
   hp_mem[2*c+1] = hp_mem[2*c+1] + coef*(tmp - hp_mem[2*c+1]) + VERY_SMALL;
   out[channels*i+c] = y;
}
```
After:
```c
for (i=0;i<len;i++)
{
   x = in[channels*i+c];
   tmp = x-hp_mem[2*c];
   hp_mem[2*c] = coef*x + VERY_SMALL - (1-coef)*hp_mem[2*c];
   y = tmp - hp_mem[2*c+1];
   hp_mem[2*c+1] = coef*tmp + VERY_SMALL + (1-coef)*hp_mem[2*c+1];
   out[channels*i+c] = y;
}
```

### Opus ddbdbec4 2023-11-24 · `dnn/lpcnet_enc.c` · `biquad`
Signal: A per-sample IIR loop that reads and writes its state through a pointer/array each iteration and computes the next state from the output it just produced.
Source: https://github.com/xiph/opus/commit/ddbdbec4 (BSD-3-Clause)
Before:
```c
static void biquad(float *y, float mem[2], const float *x, const float *b, const float *a, int N) {
  int i;
  for (i=0;i<N;i++) {
    float xi, yi;
    xi = x[i];
    yi = x[i] + mem[0];
    mem[0] = mem[1] + (b[0]*xi - a[0]*yi);
    mem[1] = (b[1]*xi - a[1]*yi);
    y[i] = yi;
  }
}
```
After:
```c
static void biquad(float *y, float mem[2], const float *x, const float *b, const float *a, int N) {
  int i;
  float mem0, mem1;
  mem0 = mem[0];
  mem1 = mem[1];
  for (i=0;i<N;i++) {
    float xi, yi, mem00;
    xi = x[i];
    yi = x[i] + mem0;
    mem00 = mem0;
    mem0 = (b[0]-a[0])*xi + mem1 - a[0]*mem0;
    mem1 = (b[1]-a[1])*xi + 1e-30f - a[1]*mem00;
    y[i] = yi;
  }
  mem[0] = mem0;
  mem[1] = mem1;
}
```

## opus-059 — Pre-shift the narrow operand so the product's high word is the result

### Opus ee90c140 2025-08-22 · `celt/mips/fixed_generic_mipsr1.h` · `MULT16_32_Q16`
Signal: a fixed-point multiply that forms a 64-bit product and shifts it right by an amount other than 32 on a 32-bit CPU.
Source: https://github.com/xiph/opus/commit/ee90c140 (BSD-3-Clause)
Before:
```c
#define MULT16_32_Q16(a,b) ((opus_val32)SHR((opus_int64)((opus_val16)(a))*(b),16))
```
After:
```c
#undef MULT16_32_Q16
#define MULT16_32_Q16(a,b) ((opus_val32)SHR((opus_int64)(SHL32((a), 16))*(b),32))
```

### Opus 247aa220 2025-08-24 · `silk/mips/macros_mipsr1.h` · `silk_SMULWB`
Signal: a fixed-point 32x16 multiply implemented as a 64-bit product shifted right by 16 on a 32-bit target.
Source: https://github.com/xiph/opus/commit/247aa220 (BSD-3-Clause)
Before:
```c
#define silk_SMULWB(a32, b32) ((opus_int32)(((a32) * (opus_int64)((opus_int16)(b32))) >> 16))
```
After:
```c
#undef silk_SMULWB
static inline int silk_SMULWB(int a, int b)
{
    long long ac = (long long)a * (int)(b << 16);
    return ac >> 32;
}
```

## opus-060 — Accumulate products at full width and shift once after the loop

### Generic form
Before:
```text
sum = 0
for i in 0..n:
  sum += (x[i] * y[i]) >> S       # S >= 1, a shift per term
```
After:
```text
sum = 0                           # 64-bit accumulator
for i in 0..n:
  sum += x[i] * y[i]              # full product
sum = (sum + (1 << (S - 1))) >> S # drop the added term to floor
# closer to the exact value, so the last bits differ
# where the per-term loop vectorises in 32 bits it was 1.3 to
# 4x faster than this one; use it for precision or slow shifts
```

### Opus 51644d58 2025-08-23 · `celt/celt_lpc.c` · `_celt_lpc`
Signal: a loop that adds up products each individually shifted right by a constant (a Q-format multiply) into a narrow accumulator.
Source: https://github.com/xiph/opus/commit/51644d58 (BSD-3-Clause)
Before:
```c
for (i = 0; i < p; i++) {
   opus_val32 rr = 0;
   for (j = 0; j < i; j++)
      rr += MULT32_32_Q31(lpc[j],ac[i - j]);   /* ((int64)a*b)>>31 per term */
   rr += SHR32(ac[i + 1],6);
   /* ... */
}
```
After:
```c
for (i = 0; i < p; i++) {
   opus_val32 rr = 0;
   opus_int64 acc = 0;
   for (j = 0; j < i; j++)
      acc += (opus_int64)(lpc[j]) * (opus_int64)(ac[i - j]);
   rr = (opus_val32)SHR(acc, 31);
   rr += SHR32(ac[i + 1],6);
   /* ... */
}
```

### Opus ea8f175f 2025-08-23 · `celt/mips/celt_mipsr1.h` · `comb_filter`
Signal: a per-sample filter expression that adds several Q15 multiplies, each of which internally forms a wide product and shifts it.
Source: https://github.com/xiph/opus/commit/ea8f175f (BSD-3-Clause)
Before:
```c
for (i=0;i<overlap;i++)
{
   x0=x[i-T1+2];
   f = MULT_COEF(window[i],window[i]);
   y[i] = x[i]
      + MULT_COEF_32(MULT_COEF((COEF_ONE-f),g00),x[i-T0])
      + MULT_COEF_32(MULT_COEF((COEF_ONE-f),g01),ADD32(x[i-T0+1],x[i-T0-1]))
      + MULT_COEF_32(MULT_COEF((COEF_ONE-f),g02),ADD32(x[i-T0+2],x[i-T0-2]))
      + MULT_COEF_32(MULT_COEF(f,g10),x2)
      + MULT_COEF_32(MULT_COEF(f,g11),ADD32(x1,x3))
      + MULT_COEF_32(MULT_COEF(f,g12),ADD32(x0,x4));
   x4=x3; x3=x2; x2=x1; x1=x0;
}
```
After:
```c
for (i=0;i<overlap;i++)
{
   f = MULT16_16_Q15(window[i],window[i]);
   x0= x[i-T1+2];
   acc = MIPS_MULT((int)MULT16_16_Q15((Q15ONE-f),g00), (int)x[i-T0]);
   acc = MIPS_MADD(acc, (int)MULT16_16_Q15((Q15ONE-f),g01), (int)ADD32(x[i-T0-1],x[i-T0+1]));
   acc = MIPS_MADD(acc, (int)MULT16_16_Q15((Q15ONE-f),g02), (int)ADD32(x[i-T0-2],x[i-T0+2]));
   acc = MIPS_MADD(acc, (int)MULT16_16_Q15(f,g10), (int)x2);
   acc = MIPS_MADD(acc, (int)MULT16_16_Q15(f,g11), (int)ADD32(x3,x1));
   acc = MIPS_MADD(acc, (int)MULT16_16_Q15(f,g12), (int)ADD32(x4,x0));
   res = MIPS_EXTR(acc, 15);
   y[i] = x[i] + res;
   x4=x3; x3=x2; x2=x1; x1=x0;
}
```

## opus-061 — Schedule hand-written assembly for in-order cores

### Generic form
Before:
```text
for each row:
  v = load(p); p += stride
  a = prepare(v)                // stalls for the load
  sum += use(a)
```
After:
```text
if rows == 0: return
v = load(p); p += stride
for i in 0..rows - 1:
  next = load(p); p += stride   // overlaps with the work
  sum += use(prepare(v))
  v = next
sum += use(prepare(v))
```

### Opus c16a96b4 2013-11-27 · `celt/arm/celt_pitch_xcorr_arm.s` · `celt_pitch_xcorr_edsp`
Signal: an unrolled asm loop over unaligned 16-bit pairs that performs a shift each iteration to realign a value carried from the previous load.
Source: https://github.com/xiph/opus/commit/c16a96b4 (BSD-3-Clause)
Before:
```asm
  LDR          r6, [r4], #4
  LDR          r9, [r5], #4
  LDR          r7, [r4], #4
celt_pitch_xcorr_edsp_process1u_loop4
  SMLABB       r14, r6, r8, r14
  SUBS         r12, r12, #4
  SMLATB       r14, r6, r9, r14
  LDR          r10, [r5], #4
  SMLABT       r14, r7, r9, r14
  LDRGT        r6, [r4], #4
  SMLATB       r14, r7, r10, r14
  LDRGT        r9, [r5], #4
  MOV          r8, r10, LSR #16
  LDRGT        r7, [r4], #4
  BGT celt_pitch_xcorr_edsp_process1u_loop4
```
After:
```asm
  LDR          r6, [r4], #4
  MOV          r8, r8, LSL #16
celt_pitch_xcorr_edsp_process1u_loop4
  LDR          r9, [r5], #4
  SMLABT       r14, r6, r8, r14
  LDR          r7, [r4], #4
  SMLATB       r14, r6, r9, r14
  LDR          r8, [r5], #4
  SMLABT       r14, r7, r9, r14
  SUBS         r12, r12, #4
  SMLATB       r14, r7, r8, r14
  LDRGT        r6, [r4], #4
  BGT celt_pitch_xcorr_edsp_process1u_loop4
  MOV          r8, r8, LSR #16
```

### Opus cd3850c1 2013-05-22 · `celt/arm/kiss_fft_armv4.h` · `C_MUL`
Signal: an inline assembly block whose dependent loads are issued back-to-back before use and which writes intermediate results into a fixed scratch register while an input register is already dead.
Source: https://github.com/xiph/opus/commit/cd3850c1 (BSD-3-Clause)
Before:
```asm
"ldm %[ap], {r0,r1}\n\t"
"ldrsh %[br], [%[bp], #0]\n\t"
"ldrsh %[bi], [%[bp], #2]\n\t"
"smull %[tt], %[mi], r1, %[br]\n\t"
"smlal %[tt], %[mi], r0, %[bi]\n\t"
"rsb %[bi], %[bi], #0\n\t"
"smull r0, %[mr], %[br], r0\n\t"
"mov %[tt], %[tt], lsr #15\n\t"
"smlal r0, %[mr], r1, %[bi]\n\t"
"orr %[mi], %[tt], %[mi], lsl #17\n\t"
"mov r0, r0, lsr #15\n\t"
"orr %[mr], r0, %[mr], lsl #17\n\t"
```
After:
```asm
"ldrsh %[br], [%[bp], #0]\n\t"
"ldm %[ap], {r0,r1}\n\t"
"ldrsh %[bi], [%[bp], #2]\n\t"
"smull %[tt], %[mi], r1, %[br]\n\t"
"smlal %[tt], %[mi], r0, %[bi]\n\t"
"rsb %[bi], %[bi], #0\n\t"
"smull %[br], %[mr], r0, %[br]\n\t"
"mov %[tt], %[tt], lsr #15\n\t"
"smlal %[br], %[mr], r1, %[bi]\n\t"
"orr %[mi], %[tt], %[mi], lsl #17\n\t"
"mov %[br], %[br], lsr #15\n\t"
"orr %[mr], %[br], %[mr], lsl #17\n\t"
```

## opus-062 — Express multiply-add pairs as multiply-accumulate operations

### Opus ed01a596 2014-01-04 · `celt/vq.c` · `exp_rotation1`
Signal: a rotation loop computing `c*x2 + s*x1` and `c*x1 - s*x2` with two independent multiplies and an add/subtract per output.
Source: https://github.com/xiph/opus/commit/ed01a596 (BSD-3-Clause)
Before:
```c
for (i=0;i<len-stride;i++)
{
   celt_norm x1, x2;
   x1 = Xptr[0];
   x2 = Xptr[stride];
   Xptr[stride] = EXTRACT16(PSHR32(MULT16_16(c,x2) + MULT16_16(s,x1), 15));
   *Xptr++      = EXTRACT16(PSHR32(MULT16_16(c,x1) - MULT16_16(s,x2), 15));
}
```
After:
```c
ms = NEG16(s);
for (i=0;i<len-stride;i++)
{
   celt_norm x1, x2;
   x1 = Xptr[0];
   x2 = Xptr[stride];
   Xptr[stride] = EXTRACT16(PSHR32(MAC16_16(MULT16_16(c, x2),  s, x1), 15));
   *Xptr++      = EXTRACT16(PSHR32(MAC16_16(MULT16_16(c, x1), ms, x2), 15));
}
```

### Opus a0981592 2019-03-20 · `dnn/vec_neon.h` · `sparse_sgemv_accum16`
Signal: a SIMD loop using a multiply-accumulate-by-scalar intrinsic (e.g. vmlaq_n_f32) with a scalar loaded each iteration.
Source: https://github.com/xiph/opus/commit/a0981592 (BSD-3-Clause)
Before:
```c
for (j=0;j<cols;j++)
{
    float xj= x[*idx++];
    float32x4_t wvec;
    wvec = vld1q_f32(&w[0]); y0_3 = vmlaq_n_f32(y0_3, wvec, xj);
    wvec = vld1q_f32(&w[4]); y4_7 = vmlaq_n_f32(y4_7, wvec, xj);
    wvec = vld1q_f32(&w[8]); y8_11 = vmlaq_n_f32(y8_11, wvec, xj);
    wvec = vld1q_f32(&w[12]); y12_15 = vmlaq_n_f32(y12_15, wvec, xj);
    w += 16;
}
```
After:
```c
for (j=0;j<cols;j++)
{
    float32x4_t xj= vld1q_dup_f32(&x[*idx++]);
    float32x4_t wvec;
    wvec = vld1q_f32(&w[0]); y0_3 = vmlaq_f32(y0_3, wvec, xj);
    wvec = vld1q_f32(&w[4]); y4_7 = vmlaq_f32(y4_7, wvec, xj);
    wvec = vld1q_f32(&w[8]); y8_11 = vmlaq_f32(y8_11, wvec, xj);
    wvec = vld1q_f32(&w[12]); y12_15 = vmlaq_f32(y12_15, wvec, xj);
    w += 16;
}
```

## opus-064 — Push several samples through a recursive filter per pass

### Generic form
Before:
```text
for i in 0..n:
    f = b0*x[i] + b1*x[i-1] + b2*x[i-2]
    y[i] = f - a1*y[i-1] - a2*y[i-2]          // one output per chain latency
```
After:
```text
p = a1*a1 - a2;  q = a1*a2
for i in 0..n step 2:
    f0 = b0*x[i]   + b1*x[i-1] + b2*x[i-2]
    f1 = b0*x[i+1] + b1*x[i]   + b2*x[i-1]
    y[i]   = f0 - a1*y[i-1] - a2*y[i-2]
    y[i+1] = (f1 - a1*f0) + p*y[i-1] + q*y[i-2]  // both from old state, in parallel
handle an odd last sample with the plain update
```

### Opus 531cf591 2013-05-25 · `celt/celt_lpc.c` · `celt_iir`
Signal: an IIR filter loop that for every output sample does an inner loop over coefficients against a state array and then shifts the entire state array by one element.
Source: https://github.com/xiph/opus/commit/531cf591 (BSD-3-Clause)
Before:
```c
for (i=0;i<N;i++)
{
   opus_val32 sum = x[i];
   for (j=0;j<ord;j++)
      sum -= MULT16_16(den[j],mem[j]);
   for (j=ord-1;j>=1;j--)
      mem[j]=mem[j-1];
   mem[0] = ROUND16(sum,SIG_SHIFT);
   y[i] = sum;
}
```
After:
```c
for(i=0;i<ord;i++) rden[i] = den[ord-i-1];
for(i=0;i<ord;i++) y[i] = -mem[ord-i-1];
for (i=0;i<N-3;i+=4)
{
   opus_val32 sum1=_x[i], sum2=_x[i+1], sum3=_x[i+2], sum4=_x[i+3];
   /* 4-way rotated MAC loop over rden[] and y[i..i+ord+3] into sum1..sum4 */
   y[i+ord  ] = -ROUND16(sum1,SIG_SHIFT); _y[i  ] = sum1;
   sum2 = MAC16_16(sum2, y[i+ord  ], den[0]);
   y[i+ord+1] = -ROUND16(sum2,SIG_SHIFT); _y[i+1] = sum2;
   sum3 = MAC16_16(sum3, y[i+ord+1], den[0]);
   sum3 = MAC16_16(sum3, y[i+ord  ], den[1]);
   y[i+ord+2] = -ROUND16(sum3,SIG_SHIFT); _y[i+2] = sum3;
   sum4 = MAC16_16(sum4, y[i+ord+2], den[0]);
   sum4 = MAC16_16(sum4, y[i+ord+1], den[1]);
   sum4 = MAC16_16(sum4, y[i+ord  ], den[2]);
   y[i+ord+3] = -ROUND16(sum4,SIG_SHIFT); _y[i+3] = sum4;
}
```

### Opus 8207ebba 2026-06-04 · `celt/arm/celt_neon_aarch64.S` · `celt_deemphasis_neon`
Signal: a scalar loop where each output sample is the input plus a constant times the previous output, forming a single serial dependency chain across the whole buffer.
Source: https://github.com/xiph/opus/commit/8207ebba (BSD-3-Clause)
Before:
```asm
opus_val32 celt_deemphasis_c(opus_res *y, const opus_val32 *x, opus_val16 coef0,
      opus_val32 m, int N)
{
   int j;
   for (j=0;j<N;j++)
   {
      celt_sig tmp = SATURATE(x[j] + VERY_SMALL + m, SIG_SAT);
      m = MULT16_32_Q15(coef0, tmp);
      y[j] = SIG2RES(tmp);
   }
   return m;
}
```
After:
```asm
        // v4 = {c, c^2, c^3, c^4}; v5,v6,v7 = v4 shifted right by 1,2,3 lanes
        // v0 = {1, c, c^2, c^3} * m ; v24 = 1/CELT_SIG_SCALE splat
1:      ld1     {v1.4s, v2.4s}, [x1], #32    // 8 inputs
        fmla    v0.4s, v5.4s, v1.s[0]
        fmul    v3.4s, v7.4s, v2.s[2]
        fmla    v0.4s, v6.4s, v1.s[1]
        fmla    v3.4s, v6.4s, v2.s[1]
        fmla    v0.4s, v7.4s, v1.s[2]
        fmla    v3.4s, v5.4s, v2.s[0]
        fadd    v1.4s, v1.4s, v0.4s          // y[0..3]
        fadd    v2.4s, v2.4s, v3.4s
        fmla    v2.4s, v4.4s, v1.s[3]        // y[4..7] gets carry from y[3]
        fmul    v0.4s, v4.4s, v2.s[3]        // state for next block
        fmul    v1.4s, v1.4s, v24.4s
        fmul    v2.4s, v2.4s, v24.4s
        st1     {v1.4s, v2.4s}, [x0], #32
        subs    w2, w2, #8
        b.ge    1b
        // scalar tail: tmp = x + m; m = c*tmp; y = tmp*scale
```

## opus-065 — Move overflow detection out of the inner loop

### Generic form
Before:
```text
function energy(xs):                 // signed 16-bit; none if the sum exceeds LIMIT = 2^31 - 1
    s = 0
    for x in xs:
        t = s + ((x * x) >> 16)
        if t > LIMIT: return none    // a test and an exit per sample
        s = t
    return s
```
After:
```text
function energy(xs):
    s = 0                            // unsigned 64-bit: cannot overflow for any real length
    for x in xs:
        s += (x * x) >> 16           // no exit, so the loop vectorises
    return s if s <= LIMIT else none // one test at the end
// 4.3x in a baseline x86-64 build, 13x with AVX-512, when nothing overflows
// loses if overflow is common and comes early
```

### Opus 7c645606 2016-02-19 · `silk/sum_sqr_shift.c` · `silk_sum_sqr_shift`
Signal: a sum-of-squares loop that tests the accumulator for overflow on every iteration and rescales and increments a shift when it does.
Source: https://github.com/xiph/opus/commit/7c645606 (BSD-3-Clause)
Before:
```c
nrg  = 0;
shft = 0;
len--;
for( i = 0; i < len; i += 2 ) {
    nrg = silk_SMLABB_ovflw( nrg, x[ i ], x[ i ] );
    nrg = silk_SMLABB_ovflw( nrg, x[ i + 1 ], x[ i + 1 ] );
    if( nrg < 0 ) {
        nrg = (opus_int32)silk_RSHIFT_uint( (opus_uint32)nrg, 2 );
        shft = 2; i+=2; break;
    }
}
for( ; i < len; i += 2 ) {
    nrg_tmp = silk_SMULBB( x[ i ], x[ i ] );
    nrg_tmp = silk_SMLABB_ovflw( nrg_tmp, x[ i + 1 ], x[ i + 1 ] );
    nrg = (opus_int32)silk_ADD_RSHIFT_uint( nrg, (opus_uint32)nrg_tmp, shft );
    if( nrg < 0 ) {
        nrg = (opus_int32)silk_RSHIFT_uint( (opus_uint32)nrg, 2 );
        shft += 2;
    }
}
```
After:
```c
shft = 31-silk_CLZ32(len);          /* max shift we could need */
nrg  = len;
for( i = 0; i < len - 1; i += 2 ) {
    nrg_tmp = silk_SMULBB( x[ i ], x[ i ] );
    nrg_tmp = silk_SMLABB_ovflw( nrg_tmp, x[ i + 1 ], x[ i + 1 ] );
    nrg = (opus_int32)silk_ADD_RSHIFT_uint( nrg, nrg_tmp, shft );
}
/* ... odd tail ... */
shft = silk_max_32(0, shft+3 - silk_CLZ32(nrg));
nrg = 0;
for( i = 0 ; i < len - 1; i += 2 ) {
    nrg_tmp = silk_SMULBB( x[ i ], x[ i ] );
    nrg_tmp = silk_SMLABB_ovflw( nrg_tmp, x[ i + 1 ], x[ i + 1 ] );
    nrg = (opus_int32)silk_ADD_RSHIFT_uint( nrg, nrg_tmp, shft );
}
```

## opus-066 — Cancel paired sign flips out of rotation arithmetic

### Generic form
Before:
```text
for i in 0..n:                               // first rotation
    t_re[i] = -(re[i] * c[i]) + im[i] * s[i]
    t_im[i] = -(im[i] * c[i]) - re[i] * s[i]
for i in 0..n:                               // second rotation negates again
    out_re[i] = -(t_re[i] * c[i]) + t_im[i] * s[i]
    out_im[i] = -(t_im[i] * c[i]) - t_re[i] * s[i]
```
After:
```text
for i in 0..n:
    t_re[i] = re[i] * c[i] - im[i] * s[i]    // both signs of t flipped
    t_im[i] = im[i] * c[i] + re[i] * s[i]
for i in 0..n:
    out_re[i] = t_re[i] * c[i] - t_im[i] * s[i]
    out_im[i] = t_im[i] * c[i] + t_re[i] * s[i]
// 1.00-1.02x where the compiler folds the sign into a subtraction
// useful where a negation is an instruction of its own. Every other reader of t must know the new sign
```

### Opus 4c1a90a8 2013-12-28 · `celt/mdct.c` · `clt_mdct_backward`
Signal: a loop computing rotated complex values where both components are built with leading negations (e.g. `-a*c + b*s`) and stored with another negation later.
Source: https://github.com/xiph/opus/commit/4c1a90a8 (BSD-3-Clause)
Before:
```c
for(i=0;i<N4;i++)
{
   rev = *bitrev++;
   yr = -S_MUL(*xp2, t[i]) - S_MUL(*xp1,t[N4+i]);
   yi =  S_MUL(*xp2, t[N4+i]) - S_MUL(*xp1,t[i]);
   yp[2*rev+1] = yr;
   yp[2*rev] = yi;
   /* ... */
}
/* post-rotate */
yr = S_MUL(re,t0) + S_MUL(im,t1);
yi = S_MUL(im,t0) - S_MUL(re,t1);
yp0[0] = -yr;
yp1[1] = yi;
```
After:
```c
for(i=0;i<N4;i++)
{
   rev = *bitrev++;
   yr = S_MUL(*xp2, t[i]) + S_MUL(*xp1, t[N4+i]);
   yi = S_MUL(*xp1, t[i]) - S_MUL(*xp2, t[N4+i]);
   yp[2*rev+1] = yr;
   yp[2*rev] = yi;
   /* ... */
}
/* post-rotate */
yr = S_MUL(re,t0) + S_MUL(im,t1);
yi = S_MUL(re,t1) - S_MUL(im,t0);
yp0[0] = yr;
yp1[1] = yi;
```

## opus-069 — Handle signs without data-dependent branches

### Generic form
Before:
```text
value = negative ? -value : value

if condition: flags |= BIT
else:         flags &= ~BIT
```
After:
```text
// negative and condition are exactly 0 or 1
value = (value - negative) ^ -negative

flags ^= (-condition ^ flags) & BIT
```

### Opus 09b53529 2016-08-06 · `celt/vq.c` · `alg_quant`
Signal: a per-element if/else on the sign of unpredictable data that writes different variables in each arm, such as setting a sign flag and negating in only one branch.
Source: https://github.com/xiph/opus/commit/09b53529 (BSD-3-Clause)
Before:
```c
j=0; do {
   if (X[j]>0)
      signx[j]=1;
   else {
      signx[j]=-1;
      X[j]=-X[j];
   }
   iy[j] = 0;
   y[j] = 0;
} while (++j<N);
/* ... */
j=0; do {
   X[j] = MULT16_16(signx[j],X[j]);
   if (signx[j] < 0)
      iy[j] = -iy[j];
} while (++j<N);
```
After:
```c
j=0; do {
   signx[j] = X[j]>0 ? 1 : -1;
   X[j] = ABS16(X[j]);
   iy[j] = 0;
   y[j] = 0;
} while (++j<N);
/* ... */
j=0; do {
   X[j] = MULT16_16(signx[j],X[j]);
   iy[j] = signx[j] < 0 ? -iy[j] : iy[j];
} while (++j<N);
```

### Opus e806d6a7 2016-08-06 · `celt/vq.c` · `alg_quant`
Signal: a loop that stores +1/-1 per element and later multiplies by it or uses a ternary to negate integers, including for arrays whose restored values are never read.
Source: https://github.com/xiph/opus/commit/e806d6a7 (BSD-3-Clause)
Before:
```c
VARDECL(opus_val16, signx);
j=0; do {
   signx[j] = X[j]>0 ? 1 : -1;
   X[j] = ABS16(X[j]);
} while (++j<N);
/* ... search ... */
j=0; do {
   X[j] = MULT16_16(signx[j],X[j]);
   iy[j] = signx[j] < 0 ? -iy[j] : iy[j];
} while (++j<N);
```
After:
```c
VARDECL(int, signx);
j=0; do {
   signx[j] = X[j]<0;
   X[j] = ABS16(X[j]);
} while (++j<N);
/* ... search ... */
j=0; do {
   iy[j] = (iy[j]^-signx[j]) + signx[j];
} while (++j<N);
```

## opus-070 — Process stereo channels jointly in recursive filter loops

### Generic form
Before:
```text
function filter(x, state, k):        // interleaved stereo; state = one value per channel
    for ch in 0..2:
        s = state[ch]
        for i in 0..length(x) div 2:
            t = x[2 * i + ch] + s
            s = k * t                // the next sample waits for this one
            x[2 * i + ch] = t
        state[ch] = s
```
After:
```text
function filter(x, state, k):
    left = state[0];  right = state[1]         // in locals
    for i in 0..length(x) div 2:
        a = x[2 * i] + left          // two independent chains overlap
        b = x[2 * i + 1] + right
        left = k * a
        right = k * b
        x[2 * i] = a
        x[2 * i + 1] = b
    state[0] = left;  state[1] = right
// 1.9x: both channels in the time of one
```

### Opus 11dba8d9 2016-08-14 · `celt/celt_decoder.c` · `deemphasis_stereo_simple`
Signal: an outer loop over channels wrapping an inner sample loop that runs a recursive filter whose state depends on the previous sample.
Source: https://github.com/xiph/opus/commit/11dba8d9 (BSD-3-Clause)
Before:
```c
c=0; do {
   celt_sig * OPUS_RESTRICT x = in[c];
   celt_sig m = mem[c];
   opus_val16 * OPUS_RESTRICT y = pcm+c;
   for (j=0;j<N;j++)
   {
      celt_sig tmp = x[j] + VERY_SMALL + m;
      m = MULT16_32_Q15(coef0, tmp);
      y[j*C] = SCALEOUT(SIG2WORD16(tmp));
   }
   mem[c] = m;
} while (++c<C);
```
After:
```c
m0 = mem[0];
m1 = mem[1];
for (j=0;j<N;j++)
{
   celt_sig tmp0, tmp1;
   tmp0 = x0[j] + VERY_SMALL + m0;
   tmp1 = x1[j] + VERY_SMALL + m1;
   m0 = MULT16_32_Q15(coef0, tmp0);
   m1 = MULT16_32_Q15(coef0, tmp1);
   pcm[2*j  ] = SCALEOUT(SIG2WORD16(tmp0));
   pcm[2*j+1] = SCALEOUT(SIG2WORD16(tmp1));
}
mem[0] = m0;
mem[1] = m1;
```

### Opus 60eb7d88 2016-09-01 · `silk/biquad_alt.c` · `silk_biquad_alt_stride2`
Signal: a filter function taking a stride parameter that is called in a loop or twice for interleaved stereo, indexing in[k*stride] and out[k*stride].
Source: https://github.com/xiph/opus/commit/60eb7d88 (BSD-3-Clause)
Before:
```c
void silk_biquad_alt(const opus_int16 *in, const opus_int32 *B_Q28, const opus_int32 *A_Q28,
                     opus_int32 *S, opus_int16 *out, const opus_int32 len, opus_int stride)
{
    for( k = 0; k < len; k++ ) {
        inval = in[ k * stride ];
        out32_Q14 = silk_LSHIFT( silk_SMLAWB( S[ 0 ], B_Q28[ 0 ], inval ), 2 );
        /* ... update S[0], S[1] ... */
        out[ k * stride ] = (opus_int16)silk_SAT16( silk_RSHIFT( out32_Q14 + (1<<14) - 1, 14 ) );
    }
}
/* caller */
silk_biquad_alt( in, B_Q28, A_Q28, hp_mem, out, len, channels );
if( channels == 2 )
    silk_biquad_alt( in+1, B_Q28, A_Q28, hp_mem+2, out+1, len, channels );
```
After:
```c
void silk_biquad_alt_stride2(const opus_int16 *in, const opus_int32 *B_Q28, const opus_int32 *A_Q28,
                             opus_int32 *S, opus_int16 *out, const opus_int32 len)
{
    for( k = 0; k < len; k++ ) {
        out32_Q14[ 0 ] = silk_LSHIFT( silk_SMLAWB( S[ 0 ], B_Q28[ 0 ], in[ 2 * k + 0 ] ), 2 );
        out32_Q14[ 1 ] = silk_LSHIFT( silk_SMLAWB( S[ 2 ], B_Q28[ 0 ], in[ 2 * k + 1 ] ), 2 );
        /* ... update S[0..3] for both channels ... */
        out[ 2 * k + 0 ] = (opus_int16)silk_SAT16( silk_RSHIFT( out32_Q14[ 0 ] + (1<<14) - 1, 14 ) );
        out[ 2 * k + 1 ] = (opus_int16)silk_SAT16( silk_RSHIFT( out32_Q14[ 1 ] + (1<<14) - 1, 14 ) );
    }
}
/* caller */
if( channels == 1 ) silk_biquad_alt_stride1( in, B_Q28, A_Q28, hp_mem, out, len );
else                silk_biquad_alt_stride2( in, B_Q28, A_Q28, hp_mem, out, len );
```

## opus-072 — Generate sin and cos of a steadily advancing phase with a rotating phasor

### Generic form
Before:
```text
for i in 0..n:
    s[i] = sin(phase + i * step)
    c[i] = cos(phase + i * step)
```
After:
```text
x = cos(phase); y = sin(phase)
a = cos(step);  b = sin(step)
for i in 0..n:
    c[i] = x; s[i] = y
    (x, y) = (x*a - y*b, x*b + y*a)
    if (i + 1) mod 512 == 0:           # undo magnitude drift
        g = 1 / sqrt(x*x + y*y)
        x = x * g; y = y * g
```

### Opus 3eac8c12 2023-08-01 · `dnn/fwgan.c` · `pitch_embeddings`
Signal: A loop that adds a constant increment to a phase and calls sin() and cos() on it every sample.
Source: https://github.com/xiph/opus/commit/3eac8c12 (BSD-3-Clause)
Before:
```c
static void pitch_embeddings(float *pembed, double *phase, double w0) {
  int i;
  for (i=0;i<SUBFRAME_SIZE;i++) {
    *phase += w0;
    pembed[i] = sin(*phase);
    pembed[SUBFRAME_SIZE+i] = cos(*phase);
  }
}
```
After:
```c
static void pitch_embeddings(float *pembed, float *phase, double w0) {
  int i;
  float wreal, wimag;
  float w2 = w0*w0;
  wreal = 1 - .5*w2*(1.f - 0.083333333f*w2);
  wimag = w0*(1 - 0.166666667f*w2*(1.f - 0.05f*w2));
  for (i=0;i<SUBFRAME_SIZE;i++) {
    float tmp;
    tmp = phase[0]*wreal - phase[1]*wimag;
    phase[1] = phase[0]*wimag + phase[1]*wreal;
    phase[0] = tmp;
    pembed[i] = phase[1];
    pembed[SUBFRAME_SIZE+i] = phase[0];
  }
  {
    float r = 1.f/sqrt(phase[0]*phase[0] + phase[1]*phase[1]);
    phase[0] *= r;
    phase[1] *= r;
  }
}
```

## opus-073 — Load unaligned multi-byte values with fixed-size memcpy

### Generic form
Before:
```text
function read(buf, p):               // unsigned 32-bit big-endian value, any alignment
    v = 0
    for i in 0..4:
        v = (v << 8) | buf[p + i]
    return v
```
After:
```text
function read(buf, p):
    w = load_le32(buf, p)            // fixed-size 4-byte copy into a local: one load
    return byte_swap_32(w)           // leave this out if the data has the machine's order
// 1.3x in a baseline x86-64 build, 5x with AVX-512, where the byte form did not vectorise
// p + 4 must not pass the end of the buffer
```

### Opus 59dc75fa 2024-02-22 · `celt/x86/x86cpu.h` · `OP_CVTEPI8_EPI32_M32`
Signal: an unaligned multi-byte load written as a sum of individually loaded bytes shifted into place, used to feed a vector register.
Source: https://github.com/xiph/opus/commit/59dc75fa (BSD-3-Clause)
Before:
```c
#define OP_LOADU_EPI32(x) \
  (int)((*(unsigned char *)(x) | *((unsigned char *)(x) + 1) << 8U |\
   *((unsigned char *)(x) + 2) << 16U | (opus_uint32)*((unsigned char *)(x) + 3) << 24U))

#define OP_CVTEPI8_EPI32_M32(x) \
 (_mm_cvtepi8_epi32(_mm_cvtsi32_si128(OP_LOADU_EPI32(x))))

/* vec_avx.h */
vxj = _mm256_set1_epi32(*(int*)(void*)&x[*idx++]);
```
After:
```c
static inline __m128i WORKAROUND_mm_loadu_si32(void const* mem_addr) {
  int val;
  memcpy(&val, mem_addr, sizeof(val));
  return _mm_cvtsi32_si128(val);
}
#define _mm_loadu_si32 WORKAROUND_mm_loadu_si32

#define OP_CVTEPI8_EPI32_M32(x) \
 (_mm_cvtepi8_epi32(_mm_loadu_si32(x)))

/* vec_avx.h */
vxj = _mm256_broadcastd_epi32(_mm_loadu_si32(&x[*idx++]));
```

## opus-074 — Add a tiny bias to float filter input to prevent denormals

### Generic form
Before:
```text
for x in block:
    state = state * 0.995 + x          # silence: decays into denormals
    emit(state)
```
After:
```text
TINY = 1e-18                           # far below audibility
for x in block:
    state = state * 0.995 + (x + TINY)
    emit(state)
```

### Opus 6b151b8b 2025-11-19 · `dnn/dred_encoder.c` · `dred_convert_to_16k`
Signal: a loop that copies or downmixes float samples into a buffer that is then fed to a resampling or IIR filter, with no protection against values decaying toward zero.
Source: https://github.com/xiph/opus/commit/6b151b8b (BSD-3-Clause)
Before:
```c
OPUS_CLEAR(downmix, up*in_len);
if (enc->channels == 1) {
    for (i=0;i<in_len;i++) downmix[up*i] = FLOAT2INT16(up*in[i]);
} else {
    for (i=0;i<in_len;i++) downmix[up*i] = FLOAT2INT16(.5*up*(in[2*i]+in[2*i+1]));
}
/* ... downmix is then filtered/resampled to 16 kHz ... */
```
After:
```c
OPUS_CLEAR(downmix, up*in_len);
if (enc->channels == 1) {
    for (i=0;i<in_len;i++) downmix[up*i] = FLOAT2INT16(up*in[i])+VERY_SMALL;
} else {
    for (i=0;i<in_len;i++) downmix[up*i] = FLOAT2INT16(.5*up*(in[2*i]+in[2*i+1]))+VERY_SMALL;
}
/* ... downmix is then filtered/resampled to 16 kHz ... */
```

## opus-077 — Make configuration values compile-time constants in specialised builds

### Opus 05e56c4d 2008-04-10 · `libcelt/bands.c` · `compute_band_energies`
Signal: Hot loops whose stride and outer iteration count come from a runtime struct field that, in common deployments, always holds the same small value.
Source: https://github.com/xiph/opus/commit/05e56c4d (BSD-3-Clause)
Before:
```c
int i, c, B, C;
B = m->nbMdctBlocks;
C = m->nbChannels;
for (c=0;c<C;c++)
   for (i=0;i<m->nbEBands;i++)
      for (j=B*eBands[i];j<B*eBands[i+1];j++)
         maxval = MAX32(maxval, ABS32(X[j*C+c]));
```
After:
```c
#ifdef DISABLE_STEREO
#define CHANNELS(mode) (1)
#else
#define CHANNELS(mode) ((mode)->nbChannels)
#endif
int i, c;
const int C = CHANNELS(m);
for (c=0;c<C;c++)
   for (i=0;i<m->nbEBands;i++)
      for (j=eBands[i];j<eBands[i+1];j++)
         maxval = MAX32(maxval, ABS32(X[j*C+c]));
```

## opus-080 — Let the compiler vectorise simple kernels with targeted flags

### Generic form
Before:
```text
# default rules: the sum stays one long scalar chain
compile(hot_dsp_files, optimise = 3)
```
After:
```text
# reordering allowed, only where it has been judged safe
compile(hot_dsp_files, optimise = 3, relaxed_float_math = on)
compile(other_files,   optimise = 3)
```

### Opus 7cc30ec6 2023-11-27 · `dnn/nnet_arch.h`
Signal: a header or source file of small element-wise numeric loops that are expected to be vectorized but are built with default flags that do not enable the auto-vectorizer.
Source: https://github.com/xiph/opus/commit/7cc30ec6 (BSD-3-Clause)
Before:
```c
#define RTCD_SUF(name) CAT_SUFFIX(name, RTCD_ARCH)

#define MAX_ACTIVATIONS (4096)
/* ... DNN kernels: compute_activation, compute_linear, compute_conv2d ... */
#endif
```
After:
```c
#define RTCD_SUF(name) CAT_SUFFIX(name, RTCD_ARCH)

/* Force vectorization on for DNN code because some of the loops rely on
   compiler vectorization rather than explicitly using intrinsics. */
#ifdef __GNUC__
#pragma GCC push_options
#pragma GCC optimize("tree-vectorize")
#endif

#define MAX_ACTIVATIONS (4096)
/* ... DNN kernels: compute_activation, compute_linear, compute_conv2d ... */

#ifdef __GNUC__
#pragma GCC pop_options
#endif
#endif
```

## opus-081 — Gate large constant tables behind a build-time maximum

### Opus 9bac46c8 2026-10-17 · `src/mapping_matrix.h` · `mapping_matrix_get_ambisonic`
Signal: a source file that unconditionally defines very large constant arrays for every supported level of an optional feature, regardless of whether a given build uses them.
Source: https://github.com/xiph/opus/commit/9bac46c8 (BSD-3-Clause)
Before:
```c
/* Highest ambisonic order with a built-in projection matrix. */
#define MAPPING_MATRIX_MAX_AMBISONIC_ORDER 12

const opus_int16 mapping_matrix_soa_mixing_data[121] = { /* ... */ };
/* ... every order up to 12 always compiled ... */
const opus_int16 mapping_matrix_twelfthoa_mixing_data[29241] = { /* ... */ };

  if (order < 1 || order > MAPPING_MATRIX_MAX_AMBISONIC_ORDER)
    return OPUS_BAD_ARG;
```
After:
```c
#ifndef OPUS_AMBISONICS_MAX_ORDER
# define OPUS_AMBISONICS_MAX_ORDER 5
#endif
#define MAPPING_MATRIX_MAX_AMBISONIC_ORDER OPUS_AMBISONICS_MAX_ORDER

#if MAPPING_MATRIX_MAX_AMBISONIC_ORDER >= 2
const opus_int16 mapping_matrix_soa_mixing_data[121] = { /* ... */ };
#endif
/* ... */
#if MAPPING_MATRIX_MAX_AMBISONIC_ORDER >= 12
const opus_int16 mapping_matrix_twelfthoa_mixing_data[29241] = { /* ... */ };
#endif

  if (order < 1 || order > MAPPING_MATRIX_MAX_AMBISONIC_ORDER)
    return OPUS_UNIMPLEMENTED;
```

## opus-084 — Vectorise dot products with widening multiply-accumulate and one final reduction

### Generic form
Before:
```text
total = 0
for each chunk:
    prod = multiply lanes(a_chunk, b_chunk)
    total += horizontal_sum(prod)        # reduction every iteration
```
After:
```text
acc = zero vector
for each chunk:
    acc = multiply-add lanes(a_chunk, b_chunk, acc)
total = horizontal_sum(acc)              # once
```

### Opus c95c9a04 2014-04-30 · `celt/x86/pitch_sse.c` · `celt_inner_prod_sse2`
Signal: a scalar loop accumulating `sum += (int32)x[i] * (int32)y[i]` over 16-bit integer arrays.
Source: https://github.com/xiph/opus/commit/c95c9a04 (BSD-3-Clause)
Before:
```c
static inline opus_val32 celt_inner_prod_c(const opus_val16 *x,
      const opus_val16 *y, int N)
{
   int i;
   opus_val32 xy=0;
   for (i=0;i<N;i++)
      xy = MAC16_16(xy, x[i], y[i]);
   return xy;
}
```
After:
```c
dataSize16 = N & ~15;
acc1 = _mm_setzero_si128();
acc2 = _mm_setzero_si128();
for (i=0;i<dataSize16;i+=16)
{
   __m128i a0 = _mm_loadu_si128((__m128i *)(&x[i + 0]));
   __m128i b0 = _mm_loadu_si128((__m128i *)(&y[i + 0]));
   __m128i a1 = _mm_loadu_si128((__m128i *)(&x[i + 8]));
   __m128i b1 = _mm_loadu_si128((__m128i *)(&y[i + 8]));
   acc1 = _mm_add_epi32(acc1, _mm_madd_epi16(a0, b0));
   acc2 = _mm_add_epi32(acc2, _mm_madd_epi16(a1, b1));
}
acc1 = _mm_add_epi32(acc1, acc2);
/* ... one more 8-wide step if N-i >= 8 ... */
acc1 = _mm_add_epi32(acc1, _mm_unpackhi_epi64(acc1, acc1));
acc1 = _mm_add_epi32(acc1, _mm_shufflelo_epi16(acc1, 0x0E));
sum = _mm_cvtsi128_si32(acc1);
for (;i<N;i++)
   sum = silk_SMLABB(sum, x[i], y[i]);
```

### Opus 4e018b22 2013-06-13 · `celt/x86/pitch_sse.h` · `dual_inner_prod`
Signal: a scalar loop that accumulates x[i]*y1[i] + x[i]*y2[i] over the same index.
Source: https://github.com/xiph/opus/commit/4e018b22 (BSD-3-Clause)
Before:
```c
xy=0;
for (i=0;i<N;i++)
{
   xy = MAC16_16(xy, x[i], x[i-T1]);
   xy = MAC16_16(xy, x[i], x[i-T1b]);
}
```
After:
```c
__m128 xsum1 = _mm_setzero_ps(), xsum2 = _mm_setzero_ps();
for (i=0;i<N-3;i+=4)
{
   __m128 xi = _mm_loadu_ps(x+i);
   __m128 y1i = _mm_loadu_ps(y1+i);
   __m128 y2i = _mm_loadu_ps(y2+i);
   xsum1 = _mm_add_ps(xsum1,_mm_mul_ps(xi, y1i));
   xsum2 = _mm_add_ps(xsum2,_mm_mul_ps(xi, y2i));
}
xsum1 = _mm_add_ps(xsum1,xsum2);
xsum1 = _mm_add_ps(xsum1, _mm_movehl_ps(xsum1, xsum1));
xsum1 = _mm_add_ss(xsum1, _mm_shuffle_ps(xsum1, xsum1, 0x55));
_mm_store_ss(&xy, xsum1);
for (;i<N;i++)
{
   xy = MAC16_16(xy, x[i], y1[i]);
   xy = MAC16_16(xy, x[i], y2[i]);
}
```

## opus-085 — Route transforms to size-specialised SIMD kernels with a portable fallback

### Generic form
Before:
```text
function spectrum(x):
    p = make_plan(length(x))             // one general routine for every size
    return run_plan(p, x)
```
After:
```text
KERNELS = {}                             // size: a function with lanes, or none on this processor
PLANS = {}
function spectrum(x):
    n = length(x)
    if KERNELS[n] != none:
        return KERNELS[n](x)
    if PLANS[n] == none:
        PLANS[n] = make_plan(n)          // every other size and processor
    return run_plan(PLANS[n], x)
// timed: a kernel in lanes was 2.5 to 2.8x faster than plans with small kernels (240 and 1,024 points)
// and 12 to 25x faster than two general stages
// the results differ in the last bits; it pays for the few sizes that take most of the time
```

### Opus f48abe83 2015-05-15 · `celt/arm/celt_ne10_fft.c` · `opus_fft_float_neon`
Signal: a transform-heavy encoder that always calls its own portable scalar FFT even on CPUs where an optimized vector FFT library is available.
Source: https://github.com/xiph/opus/commit/f48abe83 (BSD-3-Clause)
Before:
```c
void opus_fft(const kiss_fft_state *st, const kiss_fft_cpx *fin, kiss_fft_cpx *fout)
{
   /* scale + bit-reverse copy, then scalar radix passes */
   for (i=0;i<st->nfft;i++) {
      fout[st->bitrev[i]].r = SHR32(MULT16_32_Q16(scale, fin[i].r), scale_shift);
      fout[st->bitrev[i]].i = SHR32(MULT16_32_Q16(scale, fin[i].i), scale_shift);
   }
   opus_fft_impl(st, fout);
}
```
After:
```c
void opus_fft_float_neon(const kiss_fft_state *st,
                         const kiss_fft_cpx *fin, kiss_fft_cpx *fout)
{
   ne10_fft_state_float32_t state;
   ne10_fft_cfg_float32_t cfg = &state;
   ALLOC(buffer, st->nfft, ne10_fft_cpx_float32_t);
   if (!st->arch_fft->is_supported) {
      opus_fft_c(st, fin, fout);          /* size not supported by NE10 */
   } else {
      memcpy(cfg, st->arch_fft->priv, sizeof(ne10_fft_state_float32_t));
      state.buffer = buffer;
      state.is_forward_scaled = 1;
      ne10_fft_c2c_1d_float32_neon(fout, fin, cfg, 0);
   }
}
/* dispatch table indexed by detected arch */
void (*const OPUS_FFT[OPUS_ARCHMASK+1])(...) = {
   opus_fft_c, opus_fft_c, opus_fft_c, opus_fft_float_neon };
```

### Opus 30a1ef4b 2026-06-11 · `celt/arm/celt_mdct_tx.c` · `celt_tx_mdct_kernel`
Signal: a size-dispatch switch in front of an optimised kernel whose default case falls back to a slow generic implementation for sizes that are actually used in some configurations.
Source: https://github.com/xiph/opus/commit/30a1ef4b (BSD-3-Clause)
Before:
```c
static const OpusTXContext *celt_tx_mdct_kernel(int len)
{
   switch (len) {
      case  120: return &celt_tx_mdct_120;
      case  240: return &celt_tx_mdct_240;
      case  480: return &celt_tx_mdct_480;
      case  960: return &celt_tx_mdct_960;
      default:   return NULL;   /* -> clt_mdct_backward_c() scalar path */
   }
}
```
After:
```c
static const OpusTXContext celt_tx_sr_64  = {  64, 1, NULL, NULL, NULL, NULL, NULL };
/* ... celt_tx_sr_32 .. celt_tx_sr_512 ... */
static const OpusTXContext celt_tx_mdct_128 = { 128, 1, celt_tx_mdct_map_128,
      celt_tx_mdct_exp_128, NULL, &celt_tx_sr_64, celt_tx_fft_sr_ns_float_neon };
/* ... 64, 256, 512, 1024 ... */

static const OpusTXContext *celt_tx_mdct_kernel(int len)
{
   switch (len) {
      case  120: return &celt_tx_mdct_120;
      case  240: return &celt_tx_mdct_240;
      case  480: return &celt_tx_mdct_480;
      case  960: return &celt_tx_mdct_960;
#if defined(CUSTOM_MODES)
      case   64: return &celt_tx_mdct_64;
      case  128: return &celt_tx_mdct_128;
      case  256: return &celt_tx_mdct_256;
      case  512: return &celt_tx_mdct_512;
      case 1024: return &celt_tx_mdct_1024;
#endif
      default:   return NULL;
   }
}
```

## opus-086 — Vectorise short fixed-order prediction by preparing coefficients once per block

### Generic form
Before:
```text
function predict(x, coef, out):              // out[i] depends on the 8 results before it
    hist = zeros(8)                          // newest first
    for i in 0..len(x):
        s = 0
        for k in 0..8: s += hist[k] * coef[k]
        y = x[i] + (s >> 14)
        for k in 7 down to 1: hist[k] = hist[k - 1]
        hist[0] = y
        out[i] = y
```
After:
```text
function predict(x, coef, out):              // 16-bit values, 32-bit sums
    rev = reverse(coef)                      // once per block: matches a history with the newest last
    hist = fill(8, 0)
    for i in 0..len(x):
        s = sum_lanes(mul(hist, rev))
        y = x[i] + (s >> 14)
        hist = shift_in_last(hist, y)        // one register shift plus one insert
        out[i] = y
// 1.4-1.5x for order 8, and 0.96x in one case where the compiler vectorised the scalar loop
// the result feeds the next step, so the sum across lanes is the limit
```

### Opus 44e8e738 2015-12-22 · `silk/arm/NSQ_neon.c` · `silk_noise_shape_quantizer_short_prediction_neon`
Signal: an unrolled per-sample dot product of 16-bit coefficients with a backwards-indexed 32-bit history buffer, inside a loop where the coefficients do not change.
Source: https://github.com/xiph/opus/commit/44e8e738 (BSD-3-Clause)
Before:
```c
for( i = 0; i < length; i++ ) {
    LPC_pred_Q10 = silk_RSHIFT( predictLPCOrder, 1 );
    LPC_pred_Q10 = silk_SMLAWB( LPC_pred_Q10, psLPC_Q14[  0 ], a_Q12[ 0 ] );
    LPC_pred_Q10 = silk_SMLAWB( LPC_pred_Q10, psLPC_Q14[ -1 ], a_Q12[ 1 ] );
    /* ... taps 2..9 ... */
    if( predictLPCOrder == 16 ) {
        /* ... taps 10..15 ... */
    }
    /* ... */
}
```
After:
```c
/* once per block: reverse, widen, pre-shift for vqdmulhq_s32 */
out[15] = in[0] << 15;  out[14] = in[1] << 15;  /* ... */  out[0] = in[15] << 15;

opus_int32 short_prediction_neon(const opus_int32 *buf32, const opus_int32 *coef32, int order)
{
    int32x4_t b0 = vqdmulhq_s32(vld1q_s32(coef32),      vld1q_s32(buf32 - 15));
    int32x4_t b1 = vqdmulhq_s32(vld1q_s32(coef32 + 4),  vld1q_s32(buf32 - 11));
    int32x4_t b2 = vqdmulhq_s32(vld1q_s32(coef32 + 8),  vld1q_s32(buf32 - 7));
    int32x4_t b3 = vqdmulhq_s32(vld1q_s32(coef32 + 12), vld1q_s32(buf32 - 3));
    int32x4_t d = vaddq_s32(vaddq_s32(b0, b1), vaddq_s32(b2, b3));
    int64x2_t e = vpaddlq_s32(d);
    int64x1_t f = vadd_s64(vget_low_s64(e), vget_high_s64(e));
    return vget_lane_s32(vreinterpret_s32_s64(f), 0) + (order >> 1);
}
```

## opus-087 — Vectorise a greedy argmax search with approximate reciprocal square root

### Generic form
Before:
```text
function best(num, den):                     // den > 0; first maximum of num / sqrt(den)
    b = 0
    top = -MAX_FLOAT
    for i in 0..len(num):
        v = num[i] / sqrt(den[i])
        if v > top: top = v; b = i
    return b
```
After:
```text
function best(num, den):                     // padded to a multiple of 4 with num = -MAX_FLOAT, den = 1
    top = 4 lanes of -MAX_FLOAT
    at = 4 lanes of 0
    idx = lanes [0, 1, 2, 3]
    for i in 0..len(num) step 4:
        v = load 4 lanes from num at i * approx_reciprocal_sqrt(load 4 lanes from den at i)
        m = v > top
        top = max(v, top)
        at = select(m, idx, at)
        idx += 4
    k = lane with the largest top; among equal ones the smallest at
    return at[k]
// 7-10x for 16 candidates, 12-14x for 64 and 13-14x for 1,024
// the estimate is good to about 12 bits: near-ties can pick a neighbour of the true maximum
```

### Opus 76674fea 2016-08-09 · `celt/x86/vq_sse2.c` · `op_pvq_search_sse2`
Signal: a nested loop that adds one unit at a time to the element that maximizes a ratio, scanning all N candidates per step with a multiply-compare and a conditional best-index update.
Source: https://github.com/xiph/opus/commit/76674fea (BSD-3-Clause)
Before:
```c
for (i=0;i<pulsesLeft;i++)
{
   yy = ADD16(yy, 1);
   best_num = -VERY_LARGE16; best_den = 0;
   j=0;
   do {
      Rxy = EXTRACT16(SHR32(ADD32(xy, EXTEND32(X[j])),rshift));
      Ryy = ADD16(yy, y[j]);
      Rxy = MULT16_16_Q15(Rxy,Rxy);
      if (MULT16_16(best_den, Rxy) > MULT16_16(Ryy, best_num))
      {
         best_den = Ryy; best_num = Rxy; best_id = j;
      }
   } while (++j<N);
   xy = ADD32(xy, EXTEND32(X[best_id]));
   yy = ADD16(yy, y[best_id]);
   y[best_id] += 2;
   iy[best_id]++;
}
```
After:
```c
X[N] = X[N+1] = X[N+2] = -100;   /* sentinel padding */
y[N] = y[N+1] = y[N+2] = 100;
for (i=0;i<pulsesLeft;i++)
{
   yy = ADD16(yy, 1);
   xy4 = _mm_load1_ps(&xy);
   yy4 = _mm_load1_ps(&yy);
   max = _mm_setzero_ps();
   pos = _mm_setzero_si128();
   count = _mm_set_epi32(3, 2, 1, 0);
   for (j=0;j<N;j+=4)
   {
      x4 = _mm_add_ps(_mm_loadu_ps(&X[j]), xy4);
      y4 = _mm_rsqrt_ps(_mm_add_ps(_mm_loadu_ps(&y[j]), yy4));
      r4 = _mm_mul_ps(x4, y4);
      pos = _mm_max_epi16(pos, _mm_and_si128(count, _mm_castps_si128(_mm_cmpgt_ps(r4, max))));
      max = _mm_max_ps(max, r4);
      count = _mm_add_epi32(count, fours);
   }
   max2 = _mm_max_ps(max, _mm_shuffle_ps(max, max, _MM_SHUFFLE(1, 0, 3, 2)));
   max2 = _mm_max_ps(max2, _mm_shuffle_ps(max2, max2, _MM_SHUFFLE(2, 3, 0, 1)));
   pos = _mm_and_si128(pos, _mm_castps_si128(_mm_cmpeq_ps(max, max2)));
   pos = _mm_max_epi16(pos, _mm_unpackhi_epi64(pos, pos));
   pos = _mm_max_epi16(pos, _mm_shufflelo_epi16(pos, _MM_SHUFFLE(1, 0, 3, 2)));
   best_id = _mm_cvtsi128_si32(pos);
   xy = ADD32(xy, EXTEND32(X[best_id]));
   yy = ADD16(yy, y[best_id]);
   y[best_id] += 2;
   iy[best_id]++;
}
```

## opus-089 — Register-block matrix-vector products and broadcast the input

### Generic form
Before:
```text
for c in 0..count:
    s = 0
    for i in 0..n:                    # n may be shorter than W
        s += x[i] * code[c * n + i]
    score[c] = s
```
After:
```text
# packed[g * n * W + i * W + l] = code[(g * W + l) * n + i]
# count is a multiple of W
for g in 0..count / W:
    parallel for l in 0..W: acc[l] = 0
    for i in 0..n:
        parallel for l in 0..W:       # one vector multiply-add
            acc[l] += x[i] * packed[(g * n + i) * W + l]
    parallel for l in 0..W: score[g * W + l] = acc[l]
```

### Opus ec671ed9 2018-11-28 · `dnn/nnet.c` · `gemm_accum16`
Signal: a doubly nested loop out[i] += weights[j*stride + i]*x[j] with the row loop outermost, so each output element is read and written once per column.
Source: https://github.com/xiph/opus/commit/ec671ed9 (BSD-3-Clause)
Before:
```c
static void gemm_accum(float *out, const float *weights, int rows, int cols, int col_stride, const float *x)
{
   int i, j;
   for (i=0;i<rows;i++)
   {
      for (j=0;j<cols;j++)
         out[i] += weights[j*col_stride + i]*x[j];
   }
}
```
After:
```c
for (i=0;i<rows;i+=16)
{
   float * restrict y = &out[i];
   __m256 vy0 = _mm256_loadu_ps(&y[0]);
   __m256 vy8 = _mm256_loadu_ps(&y[8]);
   for (j=0;j<cols;j++)
   {
      __m256 vxj = _mm256_broadcast_ss(&x[j]);
      __m256 vw;
      vw = _mm256_loadu_ps(&weights[j*col_stride + i]);
      vy0 = _mm256_fmadd_ps(vw, vxj, vy0);
      vw = _mm256_loadu_ps(&weights[j*col_stride + i + 8]);
      vy8 = _mm256_fmadd_ps(vw, vxj, vy8);
   }
   _mm256_storeu_ps(&y[0], vy0);
   _mm256_storeu_ps(&y[8], vy8);
}
```

### Opus c045702e 2020-12-24 · `dnn/vec_avx.h` · `sparse_sgemv_accum8x4`
Signal: a sparse matrix-vector loop that, for each nonzero block, reads a few input values and updates eight output elements with separate scalar multiply-adds.
Source: https://github.com/xiph/opus/commit/c045702e (BSD-3-Clause)
Before:
```c
for (i=0;i<rows;i+=8)
{
   int cols = *idx++;
   for (j=0;j<cols;j++)
   {
      int pos = 4 * (*idx++);
      float * restrict y = &out[i];
      float xj0 = x[pos+0], xj1 = x[pos+1], xj2 = x[pos+2], xj3 = x[pos+3];
      y[0] += w[0]*xj0;
      y[1] += w[4]*xj0;
      /* ... y[2..7] for xj0, then the same for xj1, xj2, xj3 ... */
      y[7] += w[31]*xj3;
      w += 32;
   }
}
```
After:
```c
for (i=0;i<rows;i+=8)
{
   float * restrict y = &out[i];
   __m256 vy0 = _mm256_loadu_ps(&y[0]);
   int cols = *idx++;
   for (j=0;j<cols;j++)
   {
      int id = *idx++;
      __m256 vxj, vw;
      vxj = _mm256_broadcast_ss(&x[4*id]);
      vw = _mm256_loadu_ps(&weights[0]);
      vy0 = _mm256_fmadd_ps(vw, vxj, vy0);
      vxj = _mm256_broadcast_ss(&x[4*id+1]);
      vw = _mm256_loadu_ps(&weights[8]);
      vy0 = _mm256_fmadd_ps(vw, vxj, vy0);
      /* ... same for x[4*id+2], x[4*id+3] ... */
      weights += 32;
   }
   _mm256_storeu_ps(&y[0], vy0);
}
```

## opus-093 — Compute 8-bit dot products with byte multiply-add and pairwise widening

### Generic form
Before:
```text
function dot(u, w):                          // u: unsigned 8-bit, w: signed 8-bit
    sum = int32(0)
    for i in 0..len(u): sum += int32(u[i]) * w[i]
    return sum
```
After:
```text
function dot(u, w):                          // w within -64..=64
    acc = 8 lanes of int32(0)
    i = 0
    while i + 32 <= len(u):
        p = multiply 32 lanes of u and w at i, add neighbours into 16 lanes of int16, saturating
        acc += add neighbours of p into 8 lanes of int32
        i += 32
    sum = sum of the lanes of acc
    while i < len(u):
        sum += int32(u[i]) * w[i]
        i += 1
    return sum
// 5.7x for 256 values, 12x for 4,096, 1.2-1.3x for 32
// only 1.0-1.6x where the compiler vectorises the plain loop with 512-bit registers
// weights beyond 64 can saturate a pair: 255 * 127 * 2 does not fit in 16 bits
```

### Opus be392e38 2020-12-26 · `dnn/vec_avx.h` · `sparse_sgemv_accum8x4`
Signal: a quantized (8-bit) matrix-vector loop that multiplies and accumulates each weight-input pair with scalar integer arithmetic.
Source: https://github.com/xiph/opus/commit/be392e38 (BSD-3-Clause)
Before:
```c
unsigned char x[MAX_INPUTS];
for (i=0;i<rows;i++) out[i] *= SCALE;
for (i=0;i<cols;i++) x[i] = 127+floor(.5+127*_x[i]);
for (i=0;i<rows;i+=8)
{
   int colblocks = *idx++;
   for (j=0;j<colblocks;j++)
   {
      int pos = 4 * (*idx++);
      float * restrict y = &out[i];
      int xj0 = x[pos+0], xj1 = x[pos+1], xj2 = x[pos+2], xj3 = x[pos+3];
      y[0] += (w[0]*xj0+w[1]*xj1+w[2]*xj2+w[3]*xj3);
      /* ... y[1]..y[6] ... */
      y[7] += (w[28]*xj0+w[29]*xj1+w[30]*xj2+w[31]*xj3);
      w += 32;
   }
}
for (i=0;i<rows;i++) out[i] *= SCALE_1;
```
After:
```c
__m256i ones = _mm256_set1_epi16(1);
unsigned char x[MAX_INPUTS];
int out[MAX_OUTPUTS];
for (i=0;i<rows;i++) out[i] = SCALE*_out[i];
for (i=0;i<cols;i++) x[i] = 127+floor(.5+127*_x[i]);
for (i=0;i<rows;i+=8)
{
   int * restrict y = &out[i];
   int colblocks = *idx++;
   __m256i vy0 = _mm256_loadu_si256((const __m256i *)&y[0]);
   for (j=0;j<colblocks;j++)
   {
      int pos = 4 * (*idx++);
      __m256i vxj = _mm256_set1_epi32(*(int*)&x[pos]);
      __m256i vw = _mm256_loadu_si256((const __m256i *)w);
      __m256i tmp = _mm256_maddubs_epi16(vxj, vw);
      tmp = _mm256_madd_epi16(tmp, ones);
      vy0 = _mm256_add_epi32(vy0, tmp);
      w += 32;
   }
   _mm256_storeu_si256((__m256i *)&y[0], vy0);
}
for (i=0;i<rows;i++) _out[i] = SCALE_1*out[i];
```

## opus-094 — Cascade wide, narrow and scalar blocks for vector remainders

### Generic form
Before:
```text
if n mod 32 == 0:
    process_32_wide(all)
else:
    for i in 0..n: process_one(i)      # any other size: all scalar
```
After:
```text
i = 0
while i + 32 <= n: process_32(i);  i += 32
if i + 16 <= n:    process_16(i);  i += 16
if i + 8 <= n:     process_8(i);   i += 8
while i < n:       process_one(i); i += 1     # at most 7
# each element is handled once, so sums and counts stay exact;
# a repeatable operation can overlap its last vector instead
```

### Opus 62b54643 2023-10-30 · `dnn/vec_avx.h` · `sgemv`
Signal: A dispatcher that uses a SIMD kernel only when the size is divisible by the vector width and otherwise processes the whole array with a scalar loop.
Source: https://github.com/xiph/opus/commit/62b54643 (BSD-3-Clause)
Before:
```c
static inline void sgemv(float *out, const float *weights, int rows, int cols, int col_stride, const float *x)
{
   if ((rows&0xf) == 0) sgemv16x1(out, weights, rows, cols, col_stride, x);
   else if ((rows&0x7) == 0) sgemv8x1(out, weights, rows, cols, col_stride, x);
   else {
      for (i=0;i<rows;i++) {
         out[i] = 0;
         for (j=0;j<cols;j++) out[i] += weights[j*col_stride + i]*x[j];
      }
   }
}
```
After:
```c
static inline void sgemv(float *out, const float *weights, int rows, int cols, int col_stride, const float *x)
{
  i=0;
  for (;i<rows-15;i+=16) {
     __m256 vy0 = _mm256_setzero_ps(), vy8 = _mm256_setzero_ps();
     for (j=0;j<cols;j++) {
        __m256 vxj = _mm256_broadcast_ss(&x[j]);
        vy0 = _mm256_fmadd_ps(_mm256_loadu_ps(&weights[j*col_stride + i]), vxj, vy0);
        vy8 = _mm256_fmadd_ps(_mm256_loadu_ps(&weights[j*col_stride + i + 8]), vxj, vy8);
     }
     _mm256_storeu_ps(&out[i], vy0);
     _mm256_storeu_ps(&out[i+8], vy8);
  }
  for (;i<rows-7;i+=8) { /* same with one __m256 accumulator */ }
  for (;i<rows;i++) {
    out[i] = 0;
    for (j=0;j<cols;j++) out[i] += weights[j*col_stride + i]*x[j];
  }
}
```

## opus-095 — Split serial and vectorisable work into separate loops

### Generic form
Before:
```text
for k in 0..n:
    v = coef[order[k]]
    mag = abs(v) >> shift
    if mag == 0:
        run += 1
    else:
        emit(run, mag, v < 0)
        run = 0
```
After:
```text
for k in 0..n:                        // vectorisable
    mags[k] = abs(coef[order[k]]) >> shift
    negs[k] = coef[order[k]] < 0
for k in 0..n:                        // serial, little work left
    if mags[k] == 0:
        run += 1
    else:
        emit(run, mags[k], negs[k])
        run = 0
```

### Opus 984f35b3 2023-11-24 · `dnn/lpcnet_enc.c` · `compute_frame_features`
Signal: A loop that maintains a sliding-window sum and divides an output by an expression of that sum in every iteration.
Source: https://github.com/xiph/opus/commit/984f35b3 (BSD-3-Clause)
Before:
```c
ener1 = celt_inner_prod(&buf[0], &buf[0], FRAME_SIZE-1, arch);
for (i=0;i<PITCH_MAX_PERIOD-PITCH_MIN_PERIOD;i++) {
  ener1 += buf[i+FRAME_SIZE-1]*buf[i+FRAME_SIZE-1];
  ener = 1 + ener0 + ener1;
  st->xcorr_features[i] = 2*xcorr[i] / ener;
  ener1 -= buf[i]*buf[i];
}
```
After:
```c
float ener_norm[PITCH_MAX_PERIOD - PITCH_MIN_PERIOD];
ener1 = celt_inner_prod(&buf[0], &buf[0], FRAME_SIZE, arch);
for (i=0;i<PITCH_MAX_PERIOD-PITCH_MIN_PERIOD;i++) {
  ener = 1 + ener0 + ener1;
  st->xcorr_features[i] = 2*xcorr[i];
  ener_norm[i] = ener;
  ener1 += buf[i+FRAME_SIZE]*(double)buf[i+FRAME_SIZE] - buf[i]*(double)buf[i];
}
for (i=0;i<PITCH_MAX_PERIOD-PITCH_MIN_PERIOD;i++) {
  st->xcorr_features[i] /= ener_norm[i];
}
```

### Opus 98b8be09 2023-11-03 · `silk/dred_encoder.c` · `dred_encode_latents`
Signal: A single per-element loop that does arithmetic and a scalar transcendental call and then feeds each result into a sequential encoder or I/O call.
Source: https://github.com/xiph/opus/commit/98b8be09 (BSD-3-Clause)
Before:
```c
for (i=0;i<dim;i++) {
    float delta, xq;
    int q;
    delta = dzone[i]*(1.f/1024.f);
    xq = x[i]*scale[i]*(1.f/256.f);
    xq = xq - delta*tanh_approx(xq/(delta+eps));
    q = (int)floor(.5f+xq);
    if (r[i] == 0 || p0[i] >= 32767) q = 0;
    ec_laplace_encode_p0(enc, q, p0[i], r[i]);
}
```
After:
```c
int q[MAXDIM];
float xq[MAXDIM], delta[MAXDIM], deadzone[MAXDIM];
for (i=0;i<dim;i++) {
    delta[i] = dzone[i]*(1.f/1024.f);
    xq[i] = x[i]*scale[i]*(1.f/256.f);
    deadzone[i] = xq[i]/(delta[i]+eps);
}
compute_activation(deadzone, deadzone, dim, ACTIVATION_TANH);
for (i=0;i<dim;i++) {
    xq[i] = xq[i] - delta[i]*deadzone[i];
    q[i] = (int)floor(.5f+xq[i]);
}
for (i=0;i<dim;i++) {
    if (r[i] == 0 || p0[i] >= 32767) q[i] = 0;
    ec_laplace_encode_p0(enc, q[i], p0[i], r[i]);
}
```

## opus-097 — Store identical lookup-table rows once and index into them

### Generic form
Before:
```text
// 16,384 rows of 64 numbers, only 20 different ones: 2 MB
function value(r, c): return row[r][c]
```
After:
```text
// built once: distinct holds each different row, id[r] says which one row r is
function value(r, c): return distinct[id[r]][c]      // 18 KB in total
// random reads: 1.1-1.35x for 2 MB of rows, 0.95-1.2x for 32 MB, 0.84-1.0x for 32 KB
// the sure gain is the size, about 110x here; the second load eats most of the time saved
```

### Opus 6a0d97eb 2008-03-10 · `libcelt/dump_modes.c` · `dump_modes`
Signal: a table generator that writes one constant array per entry even though many consecutive entries share the same contents (or the same pointer at runtime).
Source: https://github.com/xiph/opus/commit/6a0d97eb (BSD-3-Clause)
Before:
```c
for (j=0;j<mode->nbEBands;j++)
{
   fprintf (file, "const int allocCache_band%d[MAX_PULSES] = {\n", j);
   for (k=0;k<MAX_PULSES;k++)
      fprintf (file, "%2d, ", mode->bits[j][k]);
   fprintf (file, "};\n");
}
```
After:
```c
for (j=0;j<mode->nbEBands;j++)
{
   if (j==0 || (mode->bits[j] != mode->bits[j-1]))
   {
      fprintf (file, "const int allocCache_band%d[MAX_PULSES] = {\n", j);
      for (k=0;k<MAX_PULSES;k++)
         fprintf (file, "%2d, ", mode->bits[j][k]);
      fprintf (file, "};\n");
   } else {
      fprintf (file, "#define allocCache_band%d allocCache_band%d\n", j, j-1);
   }
}
```

### Opus 3ad8db49 2010-08-25 · `libcelt/rate.c` · `compute_pulse_cache`
Signal: A table of pointers to per-entry heap arrays of fixed maximum length, many of which hold identical contents, with values that would fit in a byte after a constant offset.
Source: https://github.com/xiph/opus/commit/3ad8db49 (BSD-3-Clause)
Before:
```c
celt_int16 **compute_alloc_cache(CELTMode *m, int M)
{
   celt_int16 **bits = celt_alloc(m->nbEBands*sizeof(celt_int16*));
   int prevN = -1;
   for (i=0;i<m->nbEBands;i++) {
      int N = M*(eBands[i+1]-eBands[i]);
      if (N == prevN) {
         bits[i] = bits[i-1];
      } else {
         celt_int16 tmp[MAX_PULSES];
         bits[i] = celt_alloc(MAX_PSEUDO*sizeof(celt_int16));
         get_required_bits(tmp, N, MAX_PULSES, BITRES);
         for (j=0;j<MAX_PSEUDO;j++)
            bits[i][j] = tmp[get_pulses(j)];
         prevN = N;
      }
   }
   return bits;
}
static inline int pulses2bits(const celt_int16 *cache, int N, int pulses)
{
   return cache[pulses];
}
```
After:
```c
void compute_pulse_cache(CELTMode *m, int LM)
{
   cache->index = celt_alloc(sizeof(cache->index[0])*cache->nbBands*(LM+2));
   for (i=0;i<=LM+1;i++)
      for (j=0;j<cache->nbBands;j++) {
         int N = (eBands[j+1]-eBands[j])<<i>>1;
         /* reuse index of any earlier (k,n) with the same N, else new entry */
         /* ... */
         K = 0;
         while (fits_in32(N,get_pulses(K+1)) && K<MAX_PSEUDO-1) K++;
         cache->index[i*cache->nbBands+j] = curr;
         curr += K+1;
      }
   cache->bits = celt_alloc(sizeof(unsigned char)*curr);
   for (i=0;i<nbEntries;i++) {
      unsigned char *ptr = cache->bits+entryI[i];
      get_required_bits(tmp, entryN[i], get_pulses(entryK[i]), BITRES);
      for (j=1;j<=entryK[i];j++)
         ptr[j] = tmp[get_pulses(j)]-1;
      ptr[0] = entryK[i];
   }
}
static inline int pulses2bits(const CELTMode *m, int band, int LM, int pulses)
{
   unsigned char *cache = m->cache.bits + m->cache.index[(LM+1)*m->cache.nbBands+band];
   return pulses == 0 ? 0 : cache[pulses]+1;
}
```

## opus-104 — Order processing stages so scratch-buffer lifetimes do not overlap

### Generic form
Before:
```text
function encode(x):
    a = scratch(BIG)
    b = scratch(BIG)
    lag = find_lag(x)                 # needs its own large scratch
    return refine(x, lag, a, b)
```
After:
```text
function encode(x):
    lag = find_lag(x)                 # its scratch is free again
    a = scratch(BIG)
    b = scratch(BIG)
    return refine(x, lag, a, b)
```

### Opus ddb181b7 2008-03-03 · `libcelt/celt.c` · `celt_encode`
Signal: a pipeline function that allocates output buffers for later stages up front and then calls an intermediate stage that needs large temporary buffers of its own.
Source: https://github.com/xiph/opus/commit/ddb181b7 (BSD-3-Clause)
Before:
```c
ALLOC(in, (B+1)*C*N-2*N4, celt_sig_t);
ALLOC(freq, B*C*N, celt_sig_t);
ALLOC(bandE,st->mode->nbEBands*C, celt_ener_t);
ALLOC(gains,st->mode->nbPBands, celt_pgain_t);
/* ... pre-emphasis into in ... */
curr_power = compute_mdcts(&st->mode->mdct, st->mode->window, in, freq, N, st->overlap, B, C);
find_spectral_pitch(st->fft, &st->psy, in, st->out_mem, /* ... */, &pitch_index);
ALLOC(X, B*C*N, celt_norm_t);
ALLOC(P, B*C*N, celt_norm_t);
```
After:
```c
ALLOC(in, (B+1)*C*N-2*N4, celt_sig_t);
/* ... pre-emphasis into in ... */
/* Pitch analysis: we do it early to save on the peak stack space */
find_spectral_pitch(st->fft, &st->psy, in, st->out_mem, /* ... */, &pitch_index);
ALLOC(freq, B*C*N, celt_sig_t);
curr_power = compute_mdcts(&st->mode->mdct, st->mode->window, in, freq, N, st->overlap, B, C);
ALLOC(X, B*C*N, celt_norm_t);
ALLOC(P, B*C*N, celt_norm_t);
ALLOC(bandE,st->mode->nbEBands*C, celt_ener_t);
ALLOC(gains,st->mode->nbPBands, celt_pgain_t);
```

### Opus c2583620 2014-01-07 · `silk/dec_API.c` · `silk_Decode`
Signal: a function that allocates a temporary up front and keeps it live across a deep, stack-heavy call, while a larger caller-provided output buffer sits unused until the end.
Source: https://github.com/xiph/opus/commit/c2583620 (BSD-3-Clause)
Before:
```c
ALLOC( samplesOut1_tmp_storage,
       nChannelsInternal*( frame_length + 2 ), opus_int16 );
samplesOut1_tmp[ 0 ] = samplesOut1_tmp_storage;
samplesOut1_tmp[ 1 ] = samplesOut1_tmp_storage + frame_length + 2;
/* ... decode channels into samplesOut1_tmp (peak stack here) ... */
/* ... resample samplesOut1_tmp into samplesOut ... */
```
After:
```c
delay_stack_alloc = internalSampleRate*nChannelsInternal
                  < API_sampleRate*nChannelsAPI;
ALLOC( storage1, delay_stack_alloc ? ALLOC_NONE
       : nChannelsInternal*( frame_length + 2 ), opus_int16 );
if ( delay_stack_alloc ) {
   samplesOut1_tmp[ 0 ] = samplesOut;
   samplesOut1_tmp[ 1 ] = samplesOut + frame_length + 2;
} else { /* point at storage1 */ }
/* ... decode channels (peak stack here) ... */
ALLOC( storage2, delay_stack_alloc ? nChannelsInternal*( frame_length + 2 )
       : ALLOC_NONE, opus_int16 );
if ( delay_stack_alloc ) {
   OPUS_COPY(storage2, samplesOut, nChannelsInternal*(frame_length + 2));
   samplesOut1_tmp[ 0 ] = storage2;
   samplesOut1_tmp[ 1 ] = storage2 + frame_length + 2;
}
/* ... resample into samplesOut ... */
```

## opus-108 — Size per-instance state to the configuration actually used

### Generic form
Before:
```text
state = {
    hash_table,
    links,            # sized for the most demanding mode
    sequence_store,
}
allocate(size_of(state))
```
After:
```text
state = {
    sequence_store,
    hash_table,
    links,            # last: only the used part is allocated
}
allocate(offset_of(state.links) + link_size(mode) * num_links)
```

### Opus 4b59c08a 2025-11-13 · `src/opus_encoder.c` · `opus_encoder_init`
Signal: a fixed worst-case-sized array in the middle of a heap-allocated state struct whose used length depends on a runtime parameter such as channel count.
Source: https://github.com/xiph/opus/commit/4b59c08a (BSD-3-Clause)
Before:
```c
struct OpusEncoder {
    /* ... */
    StereoWidthState width_mem;
    opus_res     delay_buffer[MAX_ENCODER_BUFFER*2];
    /* ... more fields ... */
    opus_uint32  rangeFinal;
};
tot_size = align(sizeof(OpusEncoder))+silkEncSizeBytes+celtEncSizeBytes;
st->silk_enc_offset = align(sizeof(OpusEncoder));
```
After:
```c
struct OpusEncoder {
    /* ... */
    opus_uint32  rangeFinal;
    /* Needs to be the last field because it may be partially or completely omitted. */
    opus_res     delay_buffer[MAX_ENCODER_BUFFER*2];
};
base_size = align(sizeof(OpusEncoder));
if (application == OPUS_APPLICATION_RESTRICTED_SILK || application == OPUS_APPLICATION_RESTRICTED_CELT)
   base_size = align(base_size - MAX_ENCODER_BUFFER*2*sizeof(opus_res));
else if (channels==1)
   base_size = align(base_size - MAX_ENCODER_BUFFER*sizeof(opus_res));
tot_size = base_size+silkEncSizeBytes+celtEncSizeBytes;
st->silk_enc_offset = base_size;
```

### Opus 52dfc510 2025-10-10 · `src/opus_encoder.c` · `opus_encoder_init`
Signal: a create/init function that always allocates and initializes the state for every optional sub-engine regardless of which one the configuration will actually use.
Source: https://github.com/xiph/opus/commit/52dfc510 (BSD-3-Clause)
Before:
```c
silkEncSizeBytes = align(silkEncSizeBytes);
celtEncSizeBytes = celt_encoder_get_size(channels);
if (st == NULL)
    return align(sizeof(OpusEncoder))+silkEncSizeBytes+celtEncSizeBytes;
OPUS_CLEAR((char*)st, opus_encoder_get_size(channels));
silk_enc = (char*)st+st->silk_enc_offset;
celt_enc = (CELTEncoder*)((char*)st+st->celt_enc_offset);
ret = silk_InitEncoder( silk_enc, st->channels, st->arch, &st->silk_mode );
err = celt_encoder_init(celt_enc, Fs, channels, st->arch);
/* create: */
st = (OpusEncoder *)opus_alloc(opus_encoder_get_size(channels));
```
After:
```c
silkEncSizeBytes = align(silkEncSizeBytes);
if (application == OPUS_APPLICATION_RESTRICTED_CELT)
    silkEncSizeBytes = 0;
if (application != OPUS_APPLICATION_RESTRICTED_SILK)
    celtEncSizeBytes = celt_encoder_get_size(channels);
tot_size = align(sizeof(OpusEncoder))+silkEncSizeBytes+celtEncSizeBytes;
if (st == NULL)
    return tot_size;
OPUS_CLEAR((char*)st, tot_size);
if (application != OPUS_APPLICATION_RESTRICTED_CELT) {
   silk_enc = (char*)st+st->silk_enc_offset;
   ret = silk_InitEncoder( silk_enc, st->channels, st->arch, &st->silk_mode );
}
if (application != OPUS_APPLICATION_RESTRICTED_SILK) {
   celt_enc = (CELTEncoder*)((char*)st+st->celt_enc_offset);
   err = celt_encoder_init(celt_enc, Fs, channels, st->arch);
}
/* create: */
size = opus_encoder_init(NULL, Fs, channels, application);
st = (OpusEncoder *)opus_alloc(size);
```

## opus-110 — Size scratch arrays from runtime or generated dimensions, not fixed maxima

### Generic form
Before:
```text
function process(x):                         // len(x) <= 2880
    int32 tmp[2880] = zeros                  // sized and cleared for the longest frame
    for i in 0..len(x): tmp[i] = scale(x[i])
    return finish(tmp[0..len(x)])
```
After:
```text
function process(x, scratch):                // the caller owns scratch, at least len(x) long
    n = len(x)
    assert n <= len(scratch)
    tmp = scratch[0..n]
    for i in 0..n: tmp[i] = scale(x[i])      // writes every element before it is read
    return finish(tmp)
// 2.7-6.9x for 120 of 2,880 samples, 1.2-2x for 960, 1.1-1.4x for a full frame
// the gain is the clearing: a language that leaves tmp uninitialised loses little here
```

### Opus c152d602 2013-05-08 · `silk/NSQ.c` · `silk_NSQ`
Signal: functions that declare several local arrays dimensioned by compile-time maximums while the loop bounds come from runtime configuration fields.
Source: https://github.com/xiph/opus/commit/c152d602 (BSD-3-Clause)
Before:
```c
void silk_NSQ(const silk_encoder_state *psEncC, /* ... */)
{
    opus_int32 sLTP_Q15[ 2 * MAX_FRAME_LENGTH ];
    opus_int16 sLTP[     2 * MAX_FRAME_LENGTH ];
    opus_int32 x_sc_Q10[ MAX_SUB_FRAME_LENGTH ];
    /* ... */
}
```
After:
```c
void silk_NSQ(const silk_encoder_state *psEncC, /* ... */)
{
    VARDECL( opus_int32, sLTP_Q15 );
    VARDECL( opus_int16, sLTP );
    VARDECL( opus_int32, x_sc_Q10 );
    SAVE_STACK;
    /* ... */
    ALLOC( sLTP_Q15, psEncC->ltp_mem_length + psEncC->frame_length, opus_int32 );
    ALLOC( sLTP, psEncC->ltp_mem_length + psEncC->frame_length, opus_int16 );
    ALLOC( x_sc_Q10, psEncC->subfr_length, opus_int32 );
    /* ... */
    RESTORE_STACK;
}
```

### Opus 94ac0841 2018-11-24 · `dnn/nnet.c` · `compute_gru`
Signal: functions that declare several local arrays sized by a large fixed constant like 1024 while the actual dimensions are known at build time and much smaller.
Source: https://github.com/xiph/opus/commit/94ac0841 (BSD-3-Clause)
Before:
```c
#define MAX_NEURONS 1024
void compute_gru(const GRULayer *gru, float *state, const float *input)
{
   float tmp[MAX_NEURONS];
   float z[MAX_NEURONS];
   float r[MAX_NEURONS];
   float h[MAX_NEURONS];
   celt_assert(gru->nb_neurons <= MAX_NEURONS);
```
After:
```c
/* generated header: #define MAX_RNN_NEURONS <largest GRU size> */
void compute_gru(const GRULayer *gru, float *state, const float *input)
{
   float tmp[MAX_RNN_NEURONS];
   float z[MAX_RNN_NEURONS];
   float r[MAX_RNN_NEURONS];
   float h[MAX_RNN_NEURONS];
   celt_assert(gru->nb_neurons <= MAX_RNN_NEURONS);
```

## opus-113 — Run the per-channel chain one channel at a time through small scratch

### Generic form
Before:
```text
a = new array of channels * n
for c in 0..channels:
    for i in 0..n: a[c][i] = gain(x[c][i])
b = new array of channels * n
for c in 0..channels: filter(a[c], b[c])
for c in 0..channels:
    for i in 0..n: out[c][i] = b[c][i] * window[i]
```
After:
```text
a = scratch of n; b = scratch of n           // one channel, reused
for c in 0..channels:
    for i in 0..n: a[i] = gain(x[c][i])
    filter(a, b)
    for i in 0..n: out[c][i] = b[i] * window[i]
// 960 samples: 1.8-4x for 2 channels, 2.4-4.3x for 8; 64 channels of 4,800: 2.9-5.5x
// part of the gain is the allocation; steps that mix channels must stay outside the loop
```

### Opus bdc7b933 2014-01-06 · `celt/celt_decoder.c` · `celt_synthesis`
Signal: a function that fills an intermediate buffer sized channels×frame for all channels and only afterwards runs a per-channel transform over it.
Source: https://github.com/xiph/opus/commit/bdc7b933 (BSD-3-Clause)
Before:
```c
ALLOC(freq, IMAX(CC,C)*N, celt_sig); /* all channels */
denormalise_bands(mode, X, freq, oldBandE, start, effEnd, C, M,
                  st->downsample, silence);   /* loops over C inside */
/* ... */
compute_inv_mdcts(mode, shortBlocks, freq, out_syn, CC, LM); /* loops over CC */
```
After:
```c
ALLOC(freq, N, celt_sig); /* one channel */
c=0; do {
   denormalise_bands(mode, X+c*N, freq, oldBandE+c*nbEBands, start, effEnd, M,
                     downsample, silence);
   compute_inv_mdcts(mode, shortBlocks, freq, out_syn[c], LM);
} while (++c<CC);
```

## opus-114 — Store layer weights as 8-bit integers in a blocked layout

### Generic form
Before:
```text
function mul(w, x, n):                       // floating-point weights, n by n, column after column
    out = array(n, 0)
    for j in 0..n:
        for i in 0..n: out[i] += w[j * n + i] * x[j]
    return out
```
After:
```text
function mul(q, x, n):                       // q: 8-bit weights in blocks of 8 rows by 4 columns
    out = array(n, 0)                        // x: 8-bit input; n a multiple of 8
    for top in 0..n step 8:
        for j in 0..n step 4:
            b = top * n + j * 8
            for i in 0..8:                   // one instruction: 8 sums of 4 products each
                for c in 0..4: out[top + i] += q[b + 4 * i + c] * x[j + c]
    return out                               // scale to floating point at the end
// 1.3-1.85x with a dot-product instruction for bytes; weights take a quarter of the memory
// 0.23-0.63x without that instruction and layout. Largest error 0.03 at n = 64, 0.13 at n = 512
```

### Opus 40b309d9 2020-12-29 · `dnn/vec.h` · `sgemv_accum8x4`
Signal: a recurrent or dense layer whose large weight matrix is stored and multiplied as 32-bit floats in a simple row/column-strided layout.
Source: https://github.com/xiph/opus/commit/40b309d9 (BSD-3-Clause)
Before:
```c
/* const float *input_weights; */
for (i=0;i<3*N;i++)
   zrh[i] = gru->bias[i];
sgemv_accum(zrh, gru->input_weights, 3*N, M, stride, input);
```
After:
```c
/* const qweight *input_weights;  (signed char) */
for (i=0;i<3*N;i++)
   zrh[i] = gru->bias[i];
sgemv_accum8x4(zrh, gru->input_weights, 3*N, M, stride, input);

static inline void sgemv_accum8x4(float *out, const qweight *w, int rows, int cols, int col_stride, const float *_x)
{
   signed char x[MAX_INPUTS];
   for (i=0;i<rows;i++) out[i] *= SCALE;
   for (i=0;i<cols;i++) x[i] = (int)floor(.5+127*_x[i]);
   for (i=0;i<rows;i+=8)
      for (j=0;j<cols;j+=4)
      {
         float * restrict y = &out[i];
         float xj0 = x[j+0], xj1 = x[j+1], xj2 = x[j+2], xj3 = x[j+3];
         y[0] += (w[0]*xj0+w[1]*xj1+w[2]*xj2+w[3]*xj3);
         /* ... y[1]..y[7] ... */
         w += 32;
      }
   for (i=0;i<rows;i++) out[i] *= SCALE_1;
}
```

## opus-117 — Map fixed-point multiply macros onto native DSP and widening multiplies

### Opus 70485d89 2013-05-22 · `celt/arm/fixed_armv4.h` · `MULT32_32_Q31`
Signal: a fixed-point 32x32 multiply macro built from 16-bit halves and partial products on a platform that has a native widening multiply.
Source: https://github.com/xiph/opus/commit/70485d89 (BSD-3-Clause)
Before:
```c
/* generic definition from fixed_generic.h, built from 16-bit pieces */
#define MULT32_32_Q31(a,b) ADD32(ADD32(SHL(MULT16_16(SHR((a),16),SHR((b),16)),1), \
        SHR(MULT16_16SU(SHR((a),16),((b)&0x0000ffff)),15)), \
        SHR(MULT16_16SU(SHR((b),16),((a)&0x0000ffff)),15))
```
After:
```c
/** 32x32 multiplication, followed by a 31-bit shift right. Results fits in 32 bits */
#undef MULT32_32_Q31
#define MULT32_32_Q31(a,b) (opus_val32)((((opus_int64)(a)) * ((opus_int64)(b)))>>31)
```

### Opus 12331447 2025-08-17 · `celt/arch.h`
Signal: a feature macro that enables 64-bit integer arithmetic only for 64-bit platforms, leaving 32-bit CPUs with hardware widening multiply on a multi-instruction emulation.
Source: https://github.com/xiph/opus/commit/12331447 (BSD-3-Clause)
Before:
```c
#if defined(__x86_64__) || defined(__LP64__) || defined(_WIN64)
#define OPUS_FAST_INT64 1
#else
#define OPUS_FAST_INT64 0
#endif
/* with OPUS_FAST_INT64 0: */
#define MULT16_32_Q16(a,b) ADD32(MULT16_16((a),SHR((b),16)), SHR(MULT16_16SU((a),((b)&0x0000ffff)),16))
```
After:
```c
#if defined(__x86_64__) || defined(__LP64__) || defined(_WIN64) || defined (__mips)
#define OPUS_FAST_INT64 1
#else
#define OPUS_FAST_INT64 0
#endif
/* with OPUS_FAST_INT64 1: */
#define MULT16_32_Q16(a,b) ((opus_val32)SHR((opus_int64)((opus_val16)(a))*(b),16))
```

## opus-119 — Factor hot loops into overridable kernels with a stable signature

### Opus 06925511 2026-06-04 · `celt/celt_decoder.c` · `deemphasis`
Signal: a hot per-sample loop written inline inside a larger function's branches, with no way to substitute a CPU-specific implementation.
Source: https://github.com/xiph/opus/commit/06925511 (BSD-3-Clause)
Before:
```c
void deemphasis(celt_sig *in[], opus_res *pcm, int N, int C, int downsample,
      const opus_val16 *coef, celt_sig *mem, int accum)
{
   /* ... */
   } else
   {
      for (j=0;j<N;j++)
      {
         celt_sig tmp = SATURATE(x[j] + VERY_SMALL + m, SIG_SAT);
         m = MULT16_32_Q15(coef0, tmp);
         y[j*C] = SIG2RES(tmp);
      }
   }
   mem[c] = m;
}
```
After:
```c
/* pitch.h */
#ifndef OVERRIDE_CELT_DEEMPHASIS
# define celt_deemphasis(y, x, coef, m, N, arch) \
    ((void)(arch), celt_deemphasis_c(y, x, coef, m, N))
#endif

void deemphasis(celt_sig *in[], opus_res *pcm, int N, int C, int downsample,
      const opus_val16 *coef, celt_sig *mem, int accum, int arch)
{
   /* ... */
   } else if (C == 1)
   {
      m = celt_deemphasis(y, x, coef0, m, N, arch);
   } else
   {
      for (j=0;j<N;j++) { /* strided stereo fallback as before */ }
   }
   mem[c] = m;
}
```

## opus-120 — Audit dispatch so capable CPUs actually reach the fast kernel

### Opus 9b1da1fb 2024-02-15 · `silk/arm/NSQ_neon.h` · `silk_noise_shape_quantizer_short_prediction`
Signal: a runtime dispatch that compares a detected CPU feature level for equality with one specific level even though higher levels are supersets of it.
Source: https://github.com/xiph/opus/commit/9b1da1fb (BSD-3-Clause)
Before:
```c
#define silk_short_prediction_create_arch_coef(out, in, order) \
    do { if (arch == OPUS_ARCH_ARM_NEON) { silk_short_prediction_create_arch_coef_neon(out, in, order); } } while (0)

#define silk_noise_shape_quantizer_short_prediction(in, coef, coefRev, order, arch)  \
    (arch == OPUS_ARCH_ARM_NEON ? \
        silk_noise_shape_quantizer_short_prediction_neon(in, coefRev, order) : \
        silk_noise_shape_quantizer_short_prediction_c(in, coef, order))
```
After:
```c
#define silk_short_prediction_create_arch_coef(out, in, order) \
    do { if (arch >= OPUS_ARCH_ARM_NEON) { silk_short_prediction_create_arch_coef_neon(out, in, order); } } while (0)

#define silk_noise_shape_quantizer_short_prediction(in, coef, coefRev, order, arch)  \
    (arch >= OPUS_ARCH_ARM_NEON ? \
        silk_noise_shape_quantizer_short_prediction_neon(in, coefRev, order) : \
        silk_noise_shape_quantizer_short_prediction_c(in, coef, order))
```

### Opus a1ae821c 2016-09-07 · `celt/bands.c` · `compute_band_energies`
Signal: a call site that names the _c or reference variant of a function that has runtime- or compile-time-dispatched SIMD versions elsewhere.
Source: https://github.com/xiph/opus/commit/a1ae821c (BSD-3-Clause)
Before:
```c
void compute_band_energies(const CELTMode *m, const celt_sig *X, celt_ener *bandE, int end, int C, int LM)
{
   /* ... */
   sum = 1e-27f + celt_inner_prod_c(&X[c*N+(eBands[i]<<LM)], &X[c*N+(eBands[i]<<LM)],
                                    (eBands[i+1]-eBands[i])<<LM);
}
```
After:
```c
void compute_band_energies(const CELTMode *m, const celt_sig *X, celt_ener *bandE, int end, int C, int LM, int arch)
{
   /* ... */
   sum = 1e-27f + celt_inner_prod(&X[c*N+(eBands[i]<<LM)], &X[c*N+(eBands[i]<<LM)],
                                  (eBands[i+1]-eBands[i])<<LM, arch);
}
```
