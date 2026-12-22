# Before/after examples for volk cards (20 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## volk-NNN /{p=1;print;next} /^## /{p=0} p' volk.md

## volk-001 — Reverse bits with log-step mask-and-shift swaps

### Generic form
Before:
```text
function reverse32(x):
    r = 0
    repeat 32 times:
        r = (r << 1) | (x & 1)
        x = x >> 1
    return r
```
After:
```text
function reverse32(x):                 # unsigned 32-bit
    x = ((x >> 1) & 0x55555555) | ((x & 0x55555555) << 1)
    x = ((x >> 2) & 0x33333333) | ((x & 0x33333333) << 2)
    x = ((x >> 4) & 0x0F0F0F0F) | ((x & 0x0F0F0F0F) << 4)
    return byte_swap(x)
# only shifts and masks, so a loop over it vectorises
```

## volk-002 — Replace library tanh with a clamped rational approximation evaluated in vectors

### Generic form
Before:
```text
function activate(v):
    out = []
    for x in v: out.append(tanh(x))
    return out
```
After:
```text
function activate(v):
    out = []
    for x in v:                              // no call and no branch: the loop vectorises
        q = x * x
        a = x * (135135 + q * (17325 + q * (378 + q)))
        b = 135135 + q * (62370 + q * (3150 + 28 * q))
        out.append(min(1, max(-1, a / b)))
    return out
// 3.5x for values spread over -8 to 8, 1.8x for tiny values; largest error 1e-4 for inputs below 1,000,000
// a wrong choice where the last digits matter
```

## volk-003 — Resolve a dispatched function pointer on first call, then call directly

### Generic form
Before:
```text
function find(data, key):
  if cpu_supports(WIDE): return find_wide(data, key)
  if cpu_supports(BASIC): return find_basic(data, key)
  return find_scalar(data, key)
```
After:
```text
implementation = detect            // global, relaxed atomic

function detect(data, key):
  best = find_scalar
  if cpu_supports(BASIC): best = find_basic
  if cpu_supports(WIDE): best = find_wide
  implementation = best
  return best(data, key)

function find(data, key):
  return implementation(data, key)
```

## volk-005 — Turn sign-threshold slicing into compare masks narrowed to bytes

### Generic form
Before:
```text
function slice(xs):
    out = array(length(xs))
    for i in 0..length(xs):
        if xs[i] >= 0.0: out[i] = 1
        else: out[i] = 0
    return out
```
After:
```text
function slice(xs):
    out = array(length(xs))
    for i in 0..length(xs):
        out[i] = to_integer(xs[i] >= 0.0)      // one unconditional store of the compare
    return out
// 5-18x, 55x with AVX-512 on random signs; NaN gives 0 in both
```

## volk-006 — Replace per-element conditional updates with compare masks and bitwise selects

### Generic form
Before:
```text
function f(xs):                      // wrapped neighbour differences
    out = [];  wraps = 0;  prev = 0.0
    for x in xs:
        d = x - prev
        prev = x
        if d > 0.5:
            d -= 1.0;  wraps += 1
        else if d < -0.5:
            d += 1.0;  wraps += 1
        out.append(d)
    return (out, wraps)
```
After:
```text
function f(xs):
    out = [];  wraps = 0
    for i in 0..length(xs):
        d = xs[i] - (xs[i - 1] if i > 0 else 0.0)  // overlapping load, no carried value
        up = to_integer(d > 0.5)               // 0 or 1
        down = to_integer(d < -0.5)
        out.append(d - up + down)              // in lanes: AND an all-ones mask with 1.0
        wraps += up + down
    return (out, wraps)
// 1.2-4.6x on random or constant conditions, because the loop vectorises
```

## volk-011 — Evaluate vector polynomials in Horner form with broadcast coefficients and FMA

### Generic form
Before:
```text
for i in 0..n:
    y[i] = c0 + c1*x[i] + c2*pow(x[i], 2) + c3*pow(x[i], 3)
```
After:
```text
C0, C1, C2, C3 = each coefficient in all lanes   // once
for i in 0..n step B:            // n is a multiple of B
    v = load(x + i)
    r = fma(C3, v, C2)           // C3 * v + C2
    r = fma(r, v, C1)
    r = fma(r, v, C0)
    store(y + i, r)
// rounding differs in the last bits; without a fused
// instruction use multiply and add
```

## volk-012 — Call the cheapest math routine that meets precision, folding constants

### Generic form
Before:
```text
function to_db(power):
    out = []
    for p in power: out.append(10 * log10(p))
    return out
```
After:
```text
DB_PER_OCTAVE = 3.0102999566398120           // 10 / log2(10), folded by hand
function to_db(power):
    out = []
    for p in power: out.append(DB_PER_OCTAVE * log2_single(p))
    return out
// 1.86-1.88x; only calling the single-precision log10 already gives 1.64-1.77x
// single-precision sine against double: 1.23-1.26x. The result has single precision only
```

## volk-013 — Remove volatile qualifiers from hot-loop temporaries

### Generic form
Before:
```text
function count_loud(samples, gain, limit):
    n = 0
    volatile t = 0.0                         // forces a store and a load for each sample
    for x in samples:
        t = x * gain
        if t > limit: n += 1
    return n
```
After:
```text
function count_loud(samples, gain, limit):
    n = 0
    for x in samples:
        t = x * gain                         // stays in a register, and the loop vectorises
        if t > limit: n += 1
    return n
// 2.6x, 12x with wide vectors
// keep volatile for device registers; for other threads it is wrong anyway: use an atomic
```

## volk-018 — Map elementwise array operations onto full-width vector instructions with a scalar tail

### liquid-dsp 4b9eb7e5c 2012-07-23 · `src/dotprod/src/sumsq.mmx.c` · `liquid_sumsqf`
Signal: a scalar loop accumulating `v[i]*v[i]` (or re*re + im*im for complex values) over a contiguous float array.
Source: https://github.com/jgaeddert/liquid-dsp/commit/4b9eb7e5c (MIT)
Before:
```c
float liquid_sumsqf(float * _v, unsigned int _n)
{
    float r=0;
    unsigned int t=(_n>>2)<<2;
    unsigned int i;
    for (i=0; i<t; i+=4) {
        r += _v[i  ] * _v[i  ];
        r += _v[i+1] * _v[i+1];
        r += _v[i+2] * _v[i+2];
        r += _v[i+3] * _v[i+3];
    }
    for ( ; i<_n; i++)
        r += _v[i] * _v[i];
    return r;
}
```
After:
```c
float liquid_sumsqf(float * _v, unsigned int _n)
{
    __m128 v, s;
    __m128 sum = _mm_setzero_ps();
    unsigned int t = (_n >> 2) << 2;
    unsigned int i;
    for (i=0; i<t; i+=4) {
        v = _mm_loadu_ps(&_v[i]);
        s = _mm_mul_ps(v, v);
        sum = _mm_add_ps( sum, s );
    }
    float w[4] __attribute__((aligned(16)));
    __m128 z = _mm_setzero_ps();
    sum = _mm_hadd_ps(sum, z);
    sum = _mm_hadd_ps(sum, z);
    _mm_store_ss(w, sum);
    float total = w[0];
    for (; i<_n; i++)
        total += _v[i] * _v[i];
    return total;
}

float liquid_sumsqcf(float complex * _v, unsigned int _n)
{
    return liquid_sumsqf((float*) _v, 2*_n);
}
```

### liquid-dsp d98da536b 2025-06-27 · `src/vector/src/vectorf_mul.avx.c` · `liquid_vectorf_mul`
Signal: a loop multiplying two float arrays element by element, unrolled by four with scalar operations.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d98da536b (MIT)
Before:
```c
unsigned int t=(_n>>2)<<2;
for (i=0; i<t; i+=4) {
    _z[i  ] = _x[i  ] * _y[i  ];
    _z[i+1] = _x[i+1] * _y[i+1];
    _z[i+2] = _x[i+2] * _y[i+2];
    _z[i+3] = _x[i+3] * _y[i+3];
}
for ( ; i<_n; i++)
    _z[i] = _x[i] * _y[i];
```
After:
```c
unsigned int t = (_n >> 3) << 3;
float w[8] __attribute__((aligned(32)));
for (i=0; i<t; i+=8) {
    v0 = _mm256_loadu_ps(&_v0[i]);
    v1 = _mm256_loadu_ps(&_v1[i]);
    y = _mm256_mul_ps(v0, v1);
    _mm256_store_ps(w, y);
    memmove(&_y[i], w, 8*sizeof(float));
}
for (; i<_n; i++)
    _y[i] = _v0[i] * _v1[i];
```

## volk-022 — Multiply interleaved complex vectors with duplicated parts, pair swap and addsub

### Generic form
Before:
```text
re = 0;  im = 0                        // a, b: n complex values as re, im, re, im ..
for k in 0..n:
    re += a[2k] * b[2k]   - a[2k+1] * b[2k+1]
    im += a[2k] * b[2k+1] + a[2k+1] * b[2k]
```
After:
```text
P = Q = zero vectors of W floats       // W even
i = 0
while i + W <= 2n:
    x = a[i .. i+W];  y = b[i .. i+W]
    P += x * duplicate_even_lanes(y)   // ar*br, ai*br
    Q += x * duplicate_odd_lanes(y)    // ar*bi, ai*bi
    i += W
s = subtract_even_add_odd(P, swap_pairs(Q))      // even: P - Q', odd: P + Q'
re = sum of even lanes of s;  im = sum of odd lanes of s
finish pairs i/2 to n-1 with the scalar loop, adding to re and im
// the sums are reordered, so the last bits differ from the scalar loop
// for a plain elementwise product, compilers often vectorise the scalar loop as well
```

### liquid-dsp 815d8829f 2025-06-27 · `src/vector/src/vectorcf_mul.neon.c` · `liquid_vectorcf_mul`
Signal: a loop that multiplies two arrays of interleaved complex floats element by element using scalar complex arithmetic.
Source: https://github.com/jgaeddert/liquid-dsp/commit/815d8829f (MIT)
Before:
```c
// generic version, T = float complex
unsigned int t=(_n>>2)<<2;
for (i=0; i<t; i+=4) {
    _z[i  ] = _x[i  ] * _y[i  ];
    _z[i+1] = _x[i+1] * _y[i+1];
    _z[i+2] = _x[i+2] * _y[i+2];
    _z[i+3] = _x[i+3] * _y[i+3];
}
for ( ; i<_n; i++)
    _z[i] = _x[i] * _y[i];
```
After:
```c
float * v0 = (float*) _v0;
float * v1 = (float*) _v1;
float * y  = (float*) _y;
unsigned int n = 2*_n;
float w0[4], w1[4];
unsigned int t = (n >> 2) << 2;
for (i=0; i<t; i+=4) {
    float32x4_t _r0 = vld1q_f32(&v0[i]);   // {a, b, e, f}
    float32x4_t _r1 = vld1q_f32(&v1[i]);   // {c, d, g, h}
    float32x4_t _w0 = vmulq_f32(_r0, _r1);              // {ac, bd, eg, fh}
    float32x4_t _w1 = vmulq_f32(_r0, vrev64q_f32(_r1)); // {ad, bc, eh, fg}
    vst1q_f32(w0, _w0);
    vst1q_f32(w1, _w1);
    y[i+0] = w0[0] - w0[1];
    y[i+1] = w1[0] + w1[1];
    y[i+2] = w0[2] - w0[3];
    y[i+3] = w1[2] + w1[3];
}
for (i=t/2; i<_n; i++)
    _y[i] = _v0[i] * _v1[i];
```

## volk-024 — Do complex arithmetic on split real and imaginary planes via de-interleaving loads

### CMSIS-DSP 5792f80c 2019-04-17 · `Source/ComplexMathFunctions/arm_cmplx_mag_f32.c` · `arm_cmplx_mag_f32`
Signal: a loop over interleaved real/imaginary pairs that reads two scalars per sample and computes one output per iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/5792f80c (Apache-2.0)
Before:
```c
blkCnt = numSamples >> 2U;
while (blkCnt > 0U) {
  real = *pSrc++;
  imag = *pSrc++;
  arm_sqrt_f32((real * real) + (imag * imag), pDst++);
  real = *pSrc++;
  imag = *pSrc++;
  arm_sqrt_f32((real * real) + (imag * imag), pDst++);
  /* ... two more samples ... */
  blkCnt--;
}
blkCnt = numSamples % 0x4U;
/* scalar tail */
```
After:
```c
float32x4x2_t vecA, vecB;
float32x4_t vMagSqA, vMagSqB;
blkCnt = numSamples >> 3;
while (blkCnt > 0U) {
  vecA = vld2q_f32(pSrc); pSrc += 8;     /* val[0]=real, val[1]=imag */
  vecB = vld2q_f32(pSrc); pSrc += 8;
  vMagSqA = vaddq_f32(vmulq_f32(vecA.val[0], vecA.val[0]),
                      vmulq_f32(vecA.val[1], vecA.val[1]));
  vMagSqB = vaddq_f32(vmulq_f32(vecB.val[0], vecB.val[0]),
                      vmulq_f32(vecB.val[1], vecB.val[1]));
  vst1q_f32(pDst, __arm_vec_sqrt_f32_neon(vMagSqA)); pDst += 4;
  vst1q_f32(pDst, __arm_vec_sqrt_f32_neon(vMagSqB)); pDst += 4;
  blkCnt--;
}
blkCnt = numSamples & 7;
/* scalar tail */
```

### CMSIS-DSP dcf079cb 2019-10-03 · `Source/ComplexMathFunctions/arm_cmplx_mult_cmplx_f32.c` · `arm_cmplx_mult_cmplx_f32`
Signal: a loop over interleaved complex pairs that loads real and imaginary parts one scalar at a time and writes two scalar results per element.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/dcf079cb (Apache-2.0)
Before:
```c
while (blkCnt > 0U) {
    a = *pSrcA++;
    b = *pSrcA++;
    c = *pSrcB++;
    d = *pSrcB++;
    *pDst++ = (a * c) - (b * d);
    *pDst++ = (a * d) + (b * c);
    blkCnt--;
}
```
After:
```c
blkCnt = blockSize >> 2;
while (blkCnt > 0U) {
    vecA = vld2q(pSrcA);
    vecB = vld2q(pSrcB);
    pSrcA += 8;
    pSrcB += 8;
    vecDst.val[0] = vmulq(vecA.val[0], vecB.val[0]);
    vecDst.val[0] = vfmsq(vecDst.val[0], vecA.val[1], vecB.val[1]);
    vecDst.val[1] = vmulq(vecA.val[0], vecB.val[1]);
    vecDst.val[1] = vfmaq(vecDst.val[1], vecA.val[1], vecB.val[0]);
    vst2q(pDst, vecDst);
    pDst += 8;
    blkCnt--;
}
```

## volk-030 — Run a recursive phase rotator in SIMD with staggered phasors and periodic renormalization

### Generic form
Before:
```text
(x, y) = (cos(phase), sin(phase))
for i in 0..n:
    out[i] = in[i] * complex(x, y)
    (x, y) = (x*a - y*b, x*b + y*a)    # serial chain
```
After:
```text
# W lanes; lane k starts at phase + k * step
P = [unit(phase + k * step) for k in 0..W]
R = unit(W * step)                     # advances every lane
for block in blocks of 512 items:
    for i in block step W:
        m = min(W, items left)
        store_first(out, i, load_first(in, i, m) * P, m)
        P = P * R
    P = P / abs(P)                     # renormalise per block
```

## volk-044 — Count bits with a per-byte popcount instruction and widening pairwise adds

### Generic form
Before:
```text
total = 0
for i in 0..n:                       // 64-bit words
    x = word[i]
    x = x - ((x >> 1) & 0x5555555555555555)
    x = (x & 0x3333333333333333)
      + ((x >> 2) & 0x3333333333333333)
    x = (x + (x >> 4)) & 0x0F0F0F0F0F0F0F0F
    total += (x * 0x0101010101010101) >> 56   // wraps at 64 bits
```
After:
```text
total = zero vector of 64-bit lanes
i = 0
while i + W <= n:                    // W words per vector
    v = load word[i..i + W]
    c = popcount_bytes(v)            // each byte 0..=8
    c = pairwise_add_widen(c)        // to 16-bit lanes
    c = pairwise_add_widen(c)        // to 32-bit lanes
    c = pairwise_add_widen(c)        // to 64-bit lanes
    total += c
    i += W
result = sum of lanes of total
while i < n: result += popcount(word[i]);  i += 1
```

## volk-045 — Replace divide and square root with hardware estimates where precision allows

### Generic form
Before:
```text
for i in 0..n:
  out[i] = 1 / sqrt(x[i])
```
After:
```text
# x[i] > 0 and normal
for i in 0..n (vector lanes):
  y = reciprocalSqrtEstimate(x[i])       # about 12 bits
  out[i] = y * (1.5 - 0.5 * x[i] * y * y)  # one Newton step
# skip the step when 12 bits are enough
```

### CMSIS-DSP dcf079cb 2019-10-03 · `Source/ComplexMathFunctions/arm_cmplx_mag_f32.c` · `arm_cmplx_mag_f32`
Signal: a loop that computes a sum of squares per element and then calls a scalar square-root function on each result.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/dcf079cb (Apache-2.0)
Before:
```c
blkCnt = numSamples;
while (blkCnt > 0U) {
    real = *pSrc++;
    imag = *pSrc++;
    arm_sqrt_f32((real * real) + (imag * imag), pDst++);
    blkCnt--;
}
```
After:
```c
blkCnt = blockSize >> 2;
while (blkCnt > 0U) {
    vecSrc = vld2q(pSrc); pSrc += 8;
    sum = vmulq(vecSrc.val[0], vecSrc.val[0]);
    sum = vfmaq(sum, vecSrc.val[1], vecSrc.val[1]);
    newtonStartVec = vdupq_n_s32(0x5f3759df) - vshrq((q31x4_t) sum, 1);
    sumHalf = sum * 0.5f;
    /* each step: x = x * (1.5f - xHalf * x * x) */
    INVSQRT_NEWTON_MVE_F32(invSqrt, sumHalf, (f32x4_t) newtonStartVec);
    INVSQRT_NEWTON_MVE_F32(invSqrt, sumHalf, invSqrt);
    INVSQRT_NEWTON_MVE_F32(invSqrt, sumHalf, invSqrt);
    invSqrt = vdupq_m(invSqrt, 0.0f, vcmpltq(invSqrt, 0.0f));
    sum = vmulq(sum, invSqrt);
    vst1q(pDst, sum); pDst += 4;
    blkCnt--;
}
/* scalar tail calls arm_sqrt_f32 */
```

### CMSIS-DSP 5792f80c 2019-04-17 · `Include/arm_math.h` · `__arm_vec_sqrt_f32_neon`
Signal: a loop that calls a scalar square-root function once per element of an array.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/5792f80c (Apache-2.0)
Before:
```c
while (blkCnt > 0U) {
  real = *pSrc++;
  imag = *pSrc++;
  arm_sqrt_f32((real * real) + (imag * imag), pDst++);
  blkCnt--;
}
```
After:
```c
#define FLT_MIN 1E-37
static inline float32x4_t __arm_vec_sqrt_f32_neon(float32x4_t x)
{
  float32x4_t x1 = vmaxq_f32(x, vdupq_n_f32(FLT_MIN));
  float32x4_t e = vrsqrteq_f32(x1);
  e = vmulq_f32(vrsqrtsq_f32(vmulq_f32(x1, e), e), e);
  e = vmulq_f32(vrsqrtsq_f32(vmulq_f32(x1, e), e), e);
  return vmulq_f32(x, e);
}
/* ... */
vst1q_f32(pDst, __arm_vec_sqrt_f32_neon(vMagSqA));
```

### Opus 189acec5 2008-03-26 · `libcelt/pitch.c` · `find_spectral_pitch`
Signal: A per-bin or per-sample expression computing a reciprocal of a square root as two nested function calls.
Source: https://github.com/xiph/opus/commit/189acec5 (BSD-3-Clause)
Before:
```c
for (i=1;i<n2;i++) {
   celt_word16_t n;
   n = ROUND16(celt_rcp(celt_sqrt(EPSILON+curve[i])),16);
   X[2*i] = MULT16_32_Q15(n, ADD32(MULT16_16(X[2*i],Y[2*i]), MULT16_16(X[2*i+1],Y[2*i+1])));
   /* ... */
}
```
After:
```c
static inline celt_word32_t celt_rsqrt(celt_word32_t x)
{
   int k; celt_word16_t n; celt_word32_t rt;
   const celt_word16_t C[5] = {23126, -11496, 9812, -9097, 4100};
   k = celt_ilog2(x)>>1;
   x = VSHR32(x, (k-7)<<1);
   n = x-32768;
   rt = ADD16(C[0], MULT16_16_Q15(n, ADD16(C[1], MULT16_16_Q15(n, ADD16(C[2],
              MULT16_16_Q15(n, ADD16(C[3], MULT16_16_Q15(n, (C[4])))))))));
   return VSHR32(rt,k);
}
for (i=1;i<n2;i++) {
   celt_word16_t n;
   n = celt_rsqrt(EPSILON+curve[i]);
   X[2*i] = MULT16_32_Q15(n, ADD32(MULT16_16(X[2*i],Y[2*i]), MULT16_16(X[2*i+1],Y[2*i+1])));
   /* ... */
}
```

## volk-046 — Compute logarithms from exponent bits plus a mantissa polynomial

### Generic form
Before:
```text
for i in 0..n:
  out[i] = log2(x[i])
```
After:
```text
# x[i] > 0 and normal; absolute error below 0.017
for i in 0..n (vector lanes):
  b = floatBits(x[i])
  e = toFloat((b >> 23) - 127)
  m = bitsToFloat((b & 0x7FFFFF) | 0x3F800000)     # 1 <= m < 2
  p = -0.0821343 * m + 0.649709
  p = p * m - 2.1340706
  p = p * m + 4.0700908
  out[i] = e + (p * m - 2.5035949)
```

## volk-047 — Approximate exp by scaling input straight into float exponent bits

### Generic form
Before:
```text
for i in 0..n:
    out[i] = exp(x[i])
```
After:
```text
# coarse: error of a few percent, x must stay in range
A = 2^23 / ln(2)
B = 127 * 2^23 - 366393          # bias minus error-centring term
for i in 0..n:
    out[i] = int_bits_to_float(to_int32(A * x[i] + B))
```

## volk-049 — Vectorize sine, cosine and tangent with range reduction, polynomial and quadrant masks

### Generic form
Before:
```text
for i in 0..n:
    y[i] = library_sin(x[i])           # call per element
```
After:
```text
for each vector v of x:
    q = round(v * 2/PI)                # integer lanes
    r = v - q * PIO2_HIGH - q * PIO2_LOW
    r2 = r * r
    s = r * poly(r2, SIN_COEF)
    c = poly(r2, COS_COEF)
    t = select((q AND 1) != 0, c, s)
    t = select((q AND 2) != 0, -t, t)
    store(y, t)
```

## volk-050 — Vectorize inverse trigonometry by folding arguments with reciprocals and odd polynomials

### Generic form
Before:
```text
for i in 0..n:
  y[i] = library_acos(x[i])
```
After:
```text
# -1 <= x <= 1; every line works on all lanes
a = abs(x)
big = a > 0.5
z = select(big, (1 - a) / 2, a * a)
s = select(big, sqrt(z), a)
p = 0.0750 + z * (0.0455 + z * (0.0242 + z * 0.0422))
p = s + s * z * (0.16667 + z * p)   # asin(s)
p = select(big, PI / 2 - 2 * p, p)
p = select(x < 0, -p, p)
y = PI / 2 - p
# absolute error below 0.00001 with these rounded constants;
# with 10-digit constants it was 3e-7 in 32-bit floats
```

## volk-052 — Provide unaligned-load twins so misaligned buffers keep the widest vector path

### Generic form
Before:
```text
kernel(dst, src, n):
    for i in 0..n step 16: unaligned_load; process; unaligned_store
```
After:
```text
kernel(dst, src, n):
    if ((address(dst) | address(src)) & 15) == 0: kernel_aligned(dst, src, n)
    else:                                           kernel_unaligned(dst, src, n)
buffers allocated with 32-byte alignment once 256-bit kernels exist
```

## volk-054 — Store the original pointer in a header before an aligned block

### Generic form
Before:
```text
state = allocate(size)                # maybe only 8 or 16 byte aligned
use unaligned vector loads, or crash with aligned ones
free(state)
```
After:
```text
function allocateAligned(size, A):     # A is a power of two, at most 128
    base = allocate(size + A)
    if base is null: return null
    offset = A - (base mod A)          # 1..A, so there is always a byte in front
    memory[base + offset - 1] = offset
    return base + offset

function freeAligned(p):
    if p is null: return
    free(p - memory[p - 1])
```
