# Before/after examples for volk cards (9 cards)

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
