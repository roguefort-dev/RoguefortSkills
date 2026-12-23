# Before/after examples for volk cards (43 cards)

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

## volk-004 — Compute sine and cosine together, sharing one argument reduction

### Generic form
Before:
```text
for i in 0..len(a):
    s[i] = sin(a[i])                      // each reduces the angle on its own
    c[i] = cos(a[i])
```
After:
```text
function sin_cos(x):                      // for abs(x) up to some thousand; steps are the same for all lanes
    q = round(x * 0.6366197723675814)     // quarter turns
    y = x - q * 1.5707963267948966        // rest, within a quarter of pi (larger x: subtract in two parts)
    z = y * y
    sy = y + y * z * (-0.16666655 + z * (0.008332161 - z * 0.00019515296))
    cy = 1 - z / 2 + z * z * (0.041666646 + z * (-0.0013887316 + z * 0.000024433157))
    if q & 1: (sy, cy) = swap(sy, cy)     // odd quarter: the two change places
    if q & 2: sy = -sy
    if (q + 1) & 2: cy = -cy
    return [sy, cy]
// 4 lanes, single precision: 6.9-8.4x over two library calls, 2.0x over two vector passes
// about 6 correct digits; for callers that need both values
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

## volk-009 — Stay in full-width registers instead of splitting into halves and reassembling

### Generic form
Before:
```text
function convert(x, k, out, n):              // float to 16-bit integer, n a multiple of 16
    for i in 0..n step 16:
        a = to_int32(scale(load(x, i, 8), k))
        b = to_int32(scale(load(x, i + 8, 8), k))
        store(out, i, pack16(low_half(a), high_half(a)))         // splits each register in two
        store(out, i + 8, pack16(low_half(b), high_half(b)))
```
After:
```text
function convert(x, k, out, n):              // n a multiple of 16
    for i in 0..n step 16:
        a = to_int32(scale(load(x, i, 8), k))
        b = to_int32(scale(load(x, i + 8, 8), k))
        p = pack16_per_half(a, b)            // a_low b_low a_high b_high, in groups of 4
        store(out, i, reorder_quarters(p, 0, 2, 1, 3))
// 1.45x in the L1 cache, 1.0-1.3x for 1 M values, where memory limits
// check the order of the output: wide packs work inside each 128-bit half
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

## volk-015 — Gate each kernel on exactly the instruction-set features it uses

### Generic form
Before:
```text
function choose(cpu):
    if cpu.avx2:                         // the function also uses fused multiply-add: a crash where that is missing
        return "wide"
    if cpu.sse42:                        // needs no more than SSE2
        return "narrow"
    return "plain"
```
After:
```text
USES = {wide: ["avx2", "fma"], narrow: ["sse2"], plain: []}      // exactly what appears in each body
function choose(cpu):
    for name in ["wide", "narrow", "plain"]:     // best first
        ok = true
        for f in USES[name]:
            ok = ok and cpu[f] == true
        if ok:
            return name
// counted over all 8 mixes of AVX2, FMA and SSE4.2: right in 8 instead of 4; 2 would crash, 2 be slow without need
```

## volk-016 — Compile with limited-range complex arithmetic to skip Annex G checks

### Generic form
Before:
```text
function multiply(a, b):                 // complex numbers, as the C standard wants it
    x = a.re * b.re - a.im * b.im
    y = a.re * b.im + a.im * b.re
    if x != x and y != y:                // both not a number: an infinity may have been lost
        return repair(a, b)
    return {re: x, im: y}
```
After:
```text
function multiply(a, b):                 // -fcx-limited-range, or written out by hand
    x = a.re * b.re - a.im * b.im
    y = a.re * b.im + a.im * b.re
    return {re: x, im: y}
// timed: 1.2 to 1.5x faster, because the loop has no test and vectorises well
// different on purpose: infinite factors can give two NaN
```

## volk-017 — Reach new architectures through a portable SIMD layer, then go native for hot kernels

### Generic form
Before:
```text
function find_byte(text, c):             // vector code for x86; elsewhere one byte at a time
    for i in 0..length(text):
        if text[i] == c:
            return i
    return -1
```
After:
```text
function find_byte(text, c):             // written for the new processor with its own instructions
    i = 0
    while i + 16 <= length(text):
        hit = equal_lanes(text[i..i + 16], c)
        if largest(hit) != 0:            // cheap here; a mask of 16 bits has to be put together
            return i + first_set(hit)    // so only once, at the end
        i += 16
    while i < length(text):
        if text[i] == c:
            return i
        i += 1
    return -1
// timed on x86 without its mask instruction: translating it by several others gave 5 to 11x over plain
// code, the version above 4 to 16x (better from 256 bytes)
// so translate with a header first, then rewrite only the loops that the profile shows
```

## volk-018 — Map elementwise array operations onto full-width vector instructions with a scalar tail

### Generic form
Before:
```text
function scale_sqrt(a, k, out):
    for i in 0..len(a):
        out[i] = sqrt(a[i] * k)           // k reloaded, one element at a time
```
After:
```text
function scale_sqrt(a, k, out):
    kk = fill(8, k)                       // broadcast once
    i = 0
    while i + 8 <= len(a):
        store(out, i, lane_sqrt(mul(load(a, i, 8), kk)))
        i += 8
    while i < len(a):                     // tail
        out[i] = sqrt(a[i] * k); i += 1
// 1,027 values: 1.9x over what the compiler made for baseline x86-64; 16 values: 1.1x
// built for the native CPU the plain loop is as fast (0.9-1.0x): look at its code first
```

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

## volk-020 — Accumulate sum and sum of squares in one vector pass

### Generic form
Before:
```text
function mean_variance(a):                // len(a) > 0
    sum = 0; dev = 0
    for x in a: sum += x
    mean = sum / len(a)
    for x in a: dev += (x - mean) * (x - mean)     // second pass over the data
    return [mean, dev / len(a)]
```
After:
```text
function mean_variance(a):                // len(a) > 0
    s = fill(8, 0); q = fill(8, 0); i = 0
    while i + 8 <= len(a):                // two or more pairs s, q hide the latency of the add
        v = load(a, i, 8)
        s = add(s, v); q = mul_add(v, v, q)
        i += 8
    sum = sum_lanes(s); sq = sum_lanes(q)
    while i < len(a):
        sum += a[i]; sq += a[i] * a[i]; i += 1
    mean = sum / len(a)
    return [mean, sq / len(a) - mean * mean]
// 1,027 values: 28x; 16 values: 4-7x (strict floating-point order keeps the scalar sums scalar)
// loses digits when the mean is large against the spread: subtract a guess of the mean first
```

## volk-021 — Use plain contiguous loads when lane order does not matter

### Generic form
Before:
```text
function to_float(a, out):                // signed bytes; len(a) a multiple of 16
    for i in 0..len(a) step 16:
        v = load(a, i, 16)
        even = even_lanes(v, []); odd = odd_lanes(v, [])          // a structure load splits the pairs
        v = join(zip_low(even, odd), zip_high(even, odd))         // and this undoes it
        store(out, i, mul(v, fill(16, 1 / 128)))
```
After:
```text
function to_float(a, out):
    for i in 0..len(a) step 16:
        store(out, i, mul(load(a, i, 16), fill(16, 1 / 128)))  // widen to float, scale, same order
// 1,024 values: 2.1-2.2x; 16 values: 1.05-1.1x
// sums and other results that ignore the order need no regrouping either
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

## volk-023 — Fold the complex multiply's addsub into a fused multiply-add-subtract

### Generic form
Before:
```text
// a, b, z: n complex values as re, im, re, im ..; W even
i = 0
while i + W <= 2 * n:
    x = a[i .. i+W];  y = b[i .. i+W]
    p = x * duplicate_even_lanes(y)                  // ar*br, ai*br
    q = swap_pairs(x) * duplicate_odd_lanes(y)       // ai*bi, ar*bi
    z[i .. i+W] = subtract_even_add_odd(p, q)        // even: p - q, odd: p + q
    i += W
finish pairs i/2 .. n with scalar code
```
After:
```text
// needs fused multiply-add; the last bit can differ, as one rounding is gone
i = 0
while i + W <= 2 * n:
    x = a[i .. i+W];  y = b[i .. i+W]
    q = swap_pairs(x) * duplicate_odd_lanes(y)       // ai*bi, ar*bi
    // even lanes: x*d - q, odd lanes: x*d + q, each rounded once
    z[i .. i+W] = fused_mul_sub_even_add_odd(x, duplicate_even_lanes(y), q)
    i += W
finish pairs i/2 .. n with scalar code
```

## volk-024 — Do complex arithmetic on split real and imaginary planes via de-interleaving loads

### Generic form
Before:
```text
function complex_mul(a, b, out):          // re, im, re, im, ...
    for i in 0..len(a) step 2:
        out[i] = a[i] * b[i] - a[i + 1] * b[i + 1]
        out[i + 1] = a[i] * b[i + 1] + a[i + 1] * b[i]
```
After:
```text
function complex_mul(a, b, out):          // len(a) a multiple of 16; the loop above does a tail
    for i in 0..len(a) step 16:
        a0 = load(a, i, 8); a1 = load(a, i + 8, 8)
        b0 = load(b, i, 8); b1 = load(b, i + 8, 8)
        ar = even_lanes(a0, a1); ai = odd_lanes(a0, a1)       // one structure load where there is one
        br = even_lanes(b0, b1); bi = odd_lanes(b0, b1)
        re = sub(mul(ar, br), mul(ai, bi))
        im = add(mul(ar, bi), mul(ai, br))
        store(out, i, zip_low(re, im)); store(out, i + 8, zip_high(re, im))
// 1,027 pairs: 2.2x (native build of the plain loop: 1.24x); 16 pairs: 0.9-1.2x
// x86 has no structure loads: keeping the pairs interleaved is another 0-12% faster there
```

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

## volk-026 — Multiply complex data by real values by duplicating each real into both lanes

### Generic form
Before:
```text
function dot(z, h):                       // z complex and interleaved, h real, len(z) == 2 * len(h)
    re = 0; im = 0
    for i in 0..len(h):
        re += z[2 * i] * h[i]
        im += z[2 * i + 1] * h[i]
    return [re, im]
```
After:
```text
function dot(z, h):
    s0 = fill(8, 0); s1 = fill(8, 0); i = 0
    while i + 8 <= len(h):
        v = load(h, i, 8)
        s0 = mul_add(load(z, 2 * i, 8), zip_low(v, v), s0)        // h0 h0 h1 h1 h2 h2 h3 h3
        s1 = mul_add(load(z, 2 * i + 8, 8), zip_high(v, v), s1)
        i += 8
    s = add(s0, s1)
    re = sum_lanes(even_lanes(s, [])); im = sum_lanes(odd_lanes(s, []))
    while i < len(h):
        re += z[2 * i] * h[i]; im += z[2 * i + 1] * h[i]; i += 1
    return [re, im]
// 1,027 taps: 6.7-6.9x; 16 taps: 1.3-1.4x
// the order of the additions changes, so float results differ in the last digits
```

## volk-027 — Compute complex magnitudes by pairing squared lanes with horizontal add or shuffle

### Generic form
Before:
```text
function magnitudes(z, out):
    for i in 0..len(z) / 2:
        out[i] = sqrt(z[2 * i] * z[2 * i] + z[2 * i + 1] * z[2 * i + 1])
```
After:
```text
function magnitudes(z, out):
    n = len(z) / 2; i = 0
    while i + 8 <= n:
        x = load(z, 2 * i, 8); y = load(z, 2 * i + 8, 8)
        store(out, i, lane_sqrt(pair_sums(mul(x, x), mul(y, y))))     // re^2 + im^2 of each pair
        i += 8
    while i < n:
        out[i] = sqrt(z[2 * i] * z[2 * i] + z[2 * i + 1] * z[2 * i + 1]); i += 1
// 1,027 values: 1.9x against a baseline build; 16 values: 0.72-0.78x
// built for the native CPU the compiler's own version ties (1.00x)
```

## volk-028 — Compute distances from one point to many with a hoisted broadcast

### Generic form
Before:
```text
function distances(p, k, z, out):         // from the point p to each complex z, squared and scaled
    for i in 0..len(z) / 2:
        dx = z[2 * i] - p[0]; dy = z[2 * i + 1] - p[1]
        out[i] = (dx * dx + dy * dy) * k
```
After:
```text
function distances(p, k, z, out):
    pp = repeat_pair(p[0], p[1], 4); kk = fill(8, k)     // both broadcast once
    n = len(z) / 2; i = 0
    while i + 8 <= n:
        x = sub(load(z, 2 * i, 8), pp); y = sub(load(z, 2 * i + 8, 8), pp)
        store(out, i, mul(pair_sums(mul(x, x), mul(y, y)), kk))
        i += 8
    while i < n:
        dx = z[2 * i] - p[0]; dy = z[2 * i + 1] - p[1]
        out[i] = (dx * dx + dy * dy) * k; i += 1
// 1,027 points: 1.7x against a baseline build; 16 points: 1.05x
// slower than the compiler's own version in a native build: 0.76x, and 0.38x for 16 points
```

## volk-029 — Divide complex vectors as conjugate multiply over squared magnitude

### Generic form
Before:
```text
for i in 0..n:
    out[i] = complex_divide(a[i], b[i])   // library call: rescales b, tests for overflow and NaN
```
After:
```text
function divide(a, b, out):               // re, im, re, im, ...
    for i in 0..len(a) step 2:            // no branches: the same steps work on whole registers
        n = b[i] * b[i] + b[i + 1] * b[i + 1]
        re = a[i] * b[i] + a[i + 1] * b[i + 1]        // a times the conjugate of b
        im = a[i + 1] * b[i] - a[i] * b[i + 1]
        out[i] = re / n; out[i + 1] = im / n
// against a scaled library divide: 17-24x for 16 values, 31-55x for 1,027
// b * b overflows or underflows at extreme sizes: only for b known to stay in the middle range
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

## volk-031 — Do small-integer complex multiply in integer SIMD with pairwise multiply-add

### Generic form
Before:
```text
function mul_conj(a, b, out):             // signed bytes re, im, ... to signed 16 bits
    for i in 0..len(a) step 2:
        ar = float(a[i]); ai = float(a[i + 1]); br = float(b[i]); bi = float(b[i + 1])
        out[i] = to_int16(ar * br + ai * bi)
        out[i + 1] = to_int16(ai * br - ar * bi)
```
After:
```text
function mul_conj(a, b, out):             // len(a) a multiple of 16
    for i in 0..len(a) step 16:
        x = widen(load(a, i, 16)); y = widen(load(b, i, 16))      // to 16-bit lanes
        re = pair_sums(mul(x, y), [])                             // one multiply-and-add-pairs instruction
        neg = mul(x, repeat_pair(-1, 1, 8))                       // -ar, ai
        im = pair_sums(mul(neg, swap_pairs(y)), [])               // -ar * bi + ai * br
        store(out, i, saturate16(join(zip_low(re, im), zip_high(re, im))))
// against the way through float: 4-6x for 16 pairs, 17-33x for 1,027
// against a scalar loop in integers: 1.7-4.7x and 2.1-9.3x
```

## volk-034 — Narrow wide integers by shifting out the high byte and packing in-vector

### Generic form
Before:
```text
for i in 0..len(a):
    out[i] = a[i] >> 8                    // signed 16 bits to signed 8
```
After:
```text
function high_bytes(a, out):
    i = 0
    while i + 32 <= len(a):
        x = shift_right(load(a, i, 16), 8)
        y = shift_right(load(a, i + 16, 16), 8)
        store(out, i, join(x, y))        // pack two registers into one; it cannot saturate after the shift
        i += 32
    while i < len(a):
        out[i] = a[i] >> 8; i += 1
// 1,027 values: 1.9x against a baseline build; 1.05x in a native build
// 16 values never reach the vector loop: 0.93x
```

## volk-035 — Deinterleave interleaved samples with byte shuffles and cross-lane permutes

### Generic form
Before:
```text
function split(z, x, y):
    for i in 0..len(z) / 2:
        x[i] = z[2 * i]; y[i] = z[2 * i + 1]
```
After:
```text
function split(z, x, y):
    n = len(z) / 2; i = 0
    while i + 16 <= n:
        p = load(z, 2 * i, 16); q = load(z, 2 * i + 16, 16)
        store(x, i, even_lanes(p, q))     // byte shuffle inside each half, then move the halves
        store(y, i, odd_lanes(p, q))
        i += 16
    while i < n:
        x[i] = z[2 * i]; y[i] = z[2 * i + 1]; i += 1
// 1,027 pairs of 16-bit values: 2.3x against a baseline build; 16 pairs: 1.0x
// slower than the compiler's own version in a native build (0.72-0.78x)
```

## volk-037 — Interleave planar arrays with unpack low/high and one lane permute

### Generic form
Before:
```text
function join(x, y, out):
    for i in 0..len(x):
        out[2 * i] = x[i]; out[2 * i + 1] = y[i]
```
After:
```text
function join(x, y, out):
    i = 0
    while i + 8 <= len(x):
        a = load(x, i, 8); b = load(y, i, 8)
        store(out, 2 * i, zip_low(a, b))         // x86: unpack low and high, then swap the middle halves
        store(out, 2 * i + 8, zip_high(a, b))
        i += 8
    while i < len(x):
        out[2 * i] = x[i]; out[2 * i + 1] = y[i]; i += 1
// 1,027 pairs: 2.0x against a baseline build, 1.3x in a native build
// 16 pairs: 0.8-0.93x
```

## volk-038 — Convert between float and double with packed widening and narrowing converts

### Generic form
Before:
```text
function add_mixed(a, b, tmp, out):       // a double, b single precision
    for i in 0..len(b): tmp[i] = to_double(b[i])        // a pass of its own, through memory
    for i in 0..len(a): out[i] = a[i] + tmp[i]
```
After:
```text
function add_mixed(a, b, tmp, out):       // tmp is no longer used
    i = 0
    while i + 4 <= len(a):
        store(out, i, add(load(a, i, 4), widen(load(b, i, 4))))    // 4 singles become 4 doubles
        i += 4
    while i < len(a):
        out[i] = a[i] + to_double(b[i]); i += 1
// against two passes: 1.9-2.8x for 1,027 values, 1.2-1.5x for 16
// against one scalar pass: 1.8-1.9x and 1.5x
```

## volk-041 — Vectorize XOR butterfly stages with byte shifts, masks and shuffles

### Generic form
Before:
```text
function stage(a, out):                   // bytes; pairs a, b become a ^ b and b, in two halves
    h = len(a) / 2
    for i in 0..h:
        out[i] = a[2 * i] ^ a[2 * i + 1]
        out[h + i] = a[2 * i + 1]
```
After:
```text
function stage(a, out):
    h = len(a) / 2; i = 0
    while i + 8 <= h:
        v = load(a, 2 * i, 16)
        partner = bit_and(shift_lanes_down(v, 1), repeat_pair(255, 0, 8))   // keep even lanes
        r = bit_xor(v, partner)
        store(out, i, even_lanes(r, []))         // one byte shuffle groups both halves
        store(out, h + i, odd_lanes(r, []))
        i += 8
    while i < h:
        out[i] = a[2 * i] ^ a[2 * i + 1]; out[h + i] = a[2 * i + 1]; i += 1
// 1,027 pairs: 7.6x against a baseline build; 16 pairs: 2.3-2.6x
// a native build of the plain loop used 64-byte registers and beat this 16-byte version 3x
```

## volk-042 — Compute sign-times-min-of-magnitudes branch-free with sign-bit XOR and min

### Generic form
Before:
```text
function check_node(a, b, out):
    for i in 0..len(a):
        m = abs(a[i])
        if abs(b[i]) < m: m = abs(b[i])
        if (a[i] < 0) != (b[i] < 0): m = -m
        out[i] = m
```
After:
```text
function check_node(a, b, out):           // len(a) a multiple of 8
    for i in 0..len(a) step 8:
        x = load(a, i, 8); y = load(b, i, 8)
        m = lane_min(lane_abs(x), lane_abs(y))             // clear the sign bit, then minimum
        s = bit_xor(sign_bit(x), sign_bit(y))
        store(out, i, negate_where(m, s))                  // OR the sign bit back in
// 1,027 values: 3.3x against a baseline build, 1.17x in a native build; 16 values: 1.6-2.2x
// a zero input may give -0 where the branch gives 0
```

## volk-043 — Run trellis add-compare-select for all states at once with saturating bytes

### Generic form
Before:
```text
function step(old, cost, new_, from):     // 64 path metrics; cost[j] in 0..=63
    for j in 0..32:                       // states j and j + 32 lead to 2j and 2j + 1
        c = cost[j]; e = 63 - c
        a = min(old[j] + c, 255); b = min(old[j + 32] + e, 255)
        new_[2 * j] = min(a, b); from[2 * j] = b < a
        a = min(old[j] + e, 255); b = min(old[j + 32] + c, 255)
        new_[2 * j + 1] = min(a, b); from[2 * j + 1] = b < a
    m = smallest(new_)
    for j in 0..64: new_[j] -= m          // keeps the metrics inside a byte
```
After:
```text
function step(old, cost, new_, from):     // the same for 16 states per instruction
    low = fill(16, 255)
    for j in 0..32 step 16:
        p = load(old, j, 16); q = load(old, j + 32, 16)
        c = load(cost, j, 16); e = sub(fill(16, 63), c)
        a0 = add_saturating(p, c); s0 = lane_min(a0, add_saturating(q, e))
        a1 = add_saturating(p, e); s1 = lane_min(a1, add_saturating(q, c))
        d0 = equal(s0, a0); d1 = equal(s1, a1)                       // true: the first path won
        store(new_, 2 * j, zip_low(s0, s1)); store(new_, 2 * j + 16, zip_high(s0, s1))
        won = join(zip_low(d0, d1), zip_high(d0, d1))               // taken out as a 32-bit mask
        for k in 0..32: from[2 * j + k] = not won[k]
        low = lane_min(low, lane_min(s0, s1))
    m = min_lane(low)
    for j in 0..64 step 16: store(new_, j, sub(load(new_, j, 16), fill(16, m)))
// 9.6x against a baseline build, 3.8x in a native build
// the byte metrics saturate unless the minimum is subtracted often enough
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

## volk-051 — Use vector-length-agnostic strip-mined loops so one loop covers the tail

### Generic form
Before:
```text
fn scale(out, x, k) {                    // fixed width of 8, then a loop for the rest
    let i = 0
    while i + 8 <= x.length {
        store(out, i, mul(load(x, i, 8), k))
        i += 8
    }
    while i < x.length { out[i] = x[i] * k; i += 1 }
}
```
After:
```text
fn scale(out, x, k) {                    // needs a vector unit with variable length
    let i = 0
    while i < x.length {
        let n = vector_length(x.length - i)  // 1..=rest, chosen by the hardware
        store(out, i, mul(load(x, i, n), k)) // k stays a scalar operand, no broadcast
        i += n
    }
}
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

## volk-058 — Build fallback routines from a pipeline of already-dispatched vector primitives

### Generic form
Before:
```text
function power_spectrum(out, a, scale):  // library logarithm for each number
    for i in 0..length(out):
        p = a[2 * i] * a[2 * i] + a[2 * i + 1] * a[2 * i + 1]
        out[i] = 10 * log2(p * scale) * LOG10_2
LOG10_2 = 0.30102999566398120
```
After:
```text
function power_spectrum(out, a, scale):  // passes of kernels that exist for each vector unit
    for at in 0..length(out) step 4096:  // blocks stay in the cache
        n = min(4096, length(out) - at)
        square_magnitude(out, at, a, 2 * at, n)
        multiply_all(out, at, scale, n)
        log2_all(out, at, n)
        multiply_all(out, at, 10 * LOG10_2, n)
LOG10_2 = 0.30102999566398120
// timed: 4.9 to 12x faster than the loop with the library's logarithm
// the gain comes from the vector logarithm: one loop with the same formula was as fast or faster (0.66 to 1.2 times the time)
```

## volk-059 — Warm the CPU to steady frequency once before timing candidates

### Generic form
Before:
```text
function compare(candidates):
    out = []
    for c in candidates:
        append(out, time_of(c))          // the first ones run while the processor is still slow
    return out
```
After:
```text
function compare(candidates):
    t = clock()
    while clock() - t < 500:             // milliseconds, once for the whole session
        candidates[0]()
    best = filled(length(candidates), 1e300)
    for turn in 0..5:                    // take turns: a slow moment meets all of them
        for i in 0..length(candidates):
            best[i] = min(best[i], time_of(candidates[i]))
    return best
// simulated for three equal functions and a clock that reaches full speed after 100 ms:
// they differ by 0 instead of up to 81 %
```
