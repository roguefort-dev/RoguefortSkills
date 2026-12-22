# Before/after examples for cmsisdsp cards (41 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## cmsisdsp-NNN /{p=1;print;next} /^## /{p=0} p' cmsisdsp.md

## cmsisdsp-001 — Represent a matrix-vector product as a lazy expression fused into its consumer

### Generic form
Before:
```text
t = multiply(matrix, x)                      // a new vector
u = add(t, bias)                             // another one
for i in 0..rows: out[i] = max(u[i], 0)
```
After:
```text
for i in 0..rows:                            // one pass, each row used as soon as it is known
    s = 0
    for j in 0..cols: s += matrix[i][j] * x[j]
    out[i] = max(s + bias[i], 0)
// 2.8-2.9x for 8 x 8, where two allocations dominate; 1.0-1.1x for 64 x 64; 1.0x for 512 x 512
// out must not overlap x
```

### CMSIS-DSP 4401dfc9 2026-08-11 · `dsppp/Include/dsppp/autodiff/operators/matrix_multiply.hpp` · `MatrixMultiplyOperator::backward`
Signal: a loop that computes each element of a matrix-vector product with a separate dot-product call and then adds it into an existing array, or an eager product stored into a temporary before being combined with another vector.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/4401dfc9 (Apache-2.0)
Before:
```cpp
for (std::size_t row = 0; row < record.rows; ++row) {
    const float *output_gradient = record.output_gradient + row * record.columns;
    for (std::size_t inner = 0; inner < record.inner; ++inner) {
        const float *input = record.input_value + inner * record.columns;
        float sum = 0.0F;
        arm_dot_prod_f32(output_gradient, input, record.columns, &sum);
        record.weight_gradient[row * record.inner + inner] += sum;
    }
}
```
After:
```cpp
MatrixView<float,DYNAMIC> input_value(record.input_value, record.inner,
                                      record.columns, record.columns);
for (std::size_t row = 0; row < record.rows; ++row) {
    VectorView<float> output_gradient(record.output_gradient + row * record.columns,
                                      0, record.columns);
    VectorView<float> weight_gradient(record.weight_gradient + row * record.inner,
                                      0, record.inner);
    weight_gradient += matvec(input_value, output_gradient);
}

/* _MatVec::load_block: compute block_size rows into a small cache on demand */
cache_start_ = row - row % block_size;
_matvec_block(cache_, matrix_, vector_, cache_start_, cache_count_, ...);
```

## cmsisdsp-002 — Compute fixed-point square roots with normalize, table lookup and one Newton step

### Generic form
Before:
```text
function root(x):                        // whole part of the square root, x: 32 bits without sign
    r = 0
    for b in 15..=0 step -1:
        if (r + (1 << b)) * (r + (1 << b)) <= x:
            r += 1 << b
    return r
```
After:
```text
ESTIMATE = zeros(256)
for i in 64..256:                        // for numbers whose upper 8 bits are i
    ESTIMATE[i] = floor(sqrt((i + 0.5) * 16777216))
function root(x):
    if x == 0:
        return 0
    half = leading_zeros(x) >> 1
    n = x * (1 << half) * (1 << half)    // now 2^30 <= n < 2^32
    r = ESTIMATE[floor(n / 16777216)]
    r = floor((r + n / r) / 2)           // one Newton step leaves an error of at most 1
    if r * r > n:
        r -= 1
    return r >> half
// timed on arrays of 32-bit numbers: 1.3x faster than bit by bit, 7.5x with wide lanes
// where the processor has a square root for doubles, floor(sqrt(x)) is 1.6 to 4x faster still
```

### CMSIS-DSP dcf079cb 2019-10-03 · `Source/ComplexMathFunctions/arm_cmplx_mag_q15.c` · `arm_cmplx_mag_q15`
Signal: a fixed-point loop that calls a scalar square-root routine once per element on a computed magnitude.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/dcf079cb (Apache-2.0)
Before:
```c
blkCnt = numSamples;
while (blkCnt > 0U) {
    in = read_q15x2_ia((q15_t **) &pSrc);
    acc0 = __SMUAD(in, in);
    arm_sqrt_q15((q15_t) (acc0 >> 17), pDst++);
    blkCnt--;
}
```
After:
```c
/* in FAST_VSQRT_Q15(vecIn): */
vecSignBits = vbicq(vclsq(vecIn), 1);
vecNrm = vshlq(vecIn, vecSignBits);
vecIdx = (vecNrm >> 8) << 1;
vecTmp0 = vldrhq_gather_shifted_offset_s16(sqrtTable_Q15, vecIdx);
vecTmp1 = vldrhq_gather_shifted_offset_s16(sqrtTable_Q15, vecIdx + 1);
vecTmp1 = vqrdmulhq(vecTmp1, vecNrm);
vecTmp0 = vecTmp0 - vecTmp1;
/* Newton refinement, widen, shift by (signBits >> 1) + 10, narrow */

/* in arm_cmplx_mag_q15: */
blkCnt = blockSize >> 3;
while (blkCnt > 0U) {
    vecSrc = vld2q(pSrc); pSrc += 16;
    sum = vqaddq(vmulhq(vecSrc.val[0], vecSrc.val[0]),
                 vmulhq(vecSrc.val[1], vecSrc.val[1]));
    sum = vshrq(sum, 1);
    sum = FAST_VSQRT_Q15(sum);
    vst1q(pDst, sum); pDst += 8;
    blkCnt--;
}
```

## cmsisdsp-003 — Precompute FFT twiddles per stage in the order the vector loop reads them

### Generic form
Before:
```text
for j in 0..m step W:
    for leg in 1..R:
        w = gather(root, [(j + k) * leg * stride for k in 0..W])
        x[leg][j..] = x[leg][j..] * w
```
After:
```text
# set-up: one table per stage, in read order
t = 0
for j in 0..m step W:
    for leg in 1..R:
        table[t] = [root[(j + k) * leg * stride] for k in 0..W]
        t += 1
# run: sequential whole-vector loads
t = 0
for j in 0..m step W:
    for leg in 1..R:
        x[leg][j..] = x[leg][j..] * table[t]; t += 1
```

### CMSIS-DSP 3060b1da 2020-01-08 · `Source/TransformFunctions/arm_cfft_f32.c` · `_arm_radix4_butterfly_f32_mve`
Signal: a radix-4 FFT stage loop that computes three twiddle indices per butterfly group and reads each complex twiddle with a scalar load at a growing stride, then updates one complex value per statement.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/3060b1da (Apache-2.0)
Before:
```c
for (k = fftLen; k > 1U; k >>= 2U) {
  n1 = n2; n2 >>= 2U; ia1 = 0U;
  j = 0;
  do {
    ia2 = ia1 + ia1; ia3 = ia2 + ia1;
    co1 = pCoef[ia1 * 2U]; si1 = pCoef[(ia1 * 2U) + 1U];
    co2 = pCoef[ia2 * 2U]; si2 = pCoef[(ia2 * 2U) + 1U];
    co3 = pCoef[ia3 * 2U]; si3 = pCoef[(ia3 * 2U) + 1U];
    ia1 = ia1 + twidCoefModifier;
    i0 = j;
    do {
      i1 = i0 + n2; i2 = i1 + n2; i3 = i2 + n2;
      r1 = pSrc[2U*i0] + pSrc[2U*i2];
      r2 = pSrc[2U*i0] - pSrc[2U*i2];
      /* ... s1, s2, t1, t2 likewise ... */
      pSrc[2U*i1]      = (r1 * co2) + (s1 * si2);
      pSrc[2U*i1 + 1U] = (s1 * co2) - (r1 * si2);
      /* ... outputs for i2 (co1/si1) and i3 (co3/si3) ... */
      i0 += n1;
    } while (i0 < fftLen);
    j++;
  } while (j <= (n2 - 1U));
  twidCoefModifier <<= 2U;
}
```
After:
```c
for (int k = fftLen / 4u; k > 1; k >>= 2) {
  for (int i = 0; i < iter; i++) {
    const float32_t *pW1 = &S->rearranged_twiddle_stride1[S->rearranged_twiddle_tab_stride1_arr[stage]];
    const float32_t *pW2 = &S->rearranged_twiddle_stride2[S->rearranged_twiddle_tab_stride2_arr[stage]];
    const float32_t *pW3 = &S->rearranged_twiddle_stride3[S->rearranged_twiddle_tab_stride3_arr[stage]];
    float32_t *inA = pSrc + CMPLX_DIM * i * n1, *inB = inA + n2*CMPLX_DIM;
    float32_t *inC = inB + n2*CMPLX_DIM, *inD = inC + n2*CMPLX_DIM;
    blkCnt = n2 / 2;                         /* 2 complex values per vector */
    vecA = vldrwq_f32(inA); vecC = vldrwq_f32(inC);
    while (blkCnt > 0U) {
      vecB = vldrwq_f32(inB); vecD = vldrwq_f32(inD);
      vecSum0 = vecA + vecC; vecDiff0 = vecA - vecC;
      vecSum1 = vecB + vecD; vecDiff1 = vecB - vecD;
      vst1q(inA, vecSum0 + vecSum1); inA += 4;
      vecW = vld1q(pW2); pW2 += 4;
      vst1q(inB, MVE_CMPLX_MULT_FLT_Conj_AxB(vecW, vecSum0 - vecSum1)); inB += 4;
      vecW = vld1q(pW1); pW1 += 4;
      vst1q(inC, MVE_CMPLX_MULT_FLT_Conj_AxB(vecW, MVE_CMPLX_SUB_A_ixB(vecDiff0, vecDiff1))); inC += 4;
      vecW = vld1q(pW3); pW3 += 4;
      vst1q(inD, MVE_CMPLX_MULT_FLT_Conj_AxB(vecW, MVE_CMPLX_ADD_A_ixB(vecDiff0, vecDiff1))); inD += 4;
      vecA = vldrwq_f32(inA); vecC = vldrwq_f32(inC);
      blkCnt--;
    }
  }
  n1 = n2; n2 >>= 2u; iter <<= 2; stage++;
}
```

## cmsisdsp-004 — Dispatch tiny fixed sizes to fully unrolled straight-line kernels

### Generic form
Before:
```text
function multiply(a, b, n):                  // n x n, row by row
    out = array(n * n, 0.0)
    for i in 0..n:
        for j in 0..n:
            for k in 0..n: out[i * n + j] += a[i * n + k] * b[k * n + j]
    return out
```
After:
```text
function multiply_any(a, b, n):
    out = array(n * n, 0.0)
    for i in 0..n:
        for j in 0..n:
            for k in 0..n: out[i * n + j] += a[i * n + k] * b[k * n + j]
    return out
function multiply(a, b, n):                  // the same for 3 and 4
    if n != 2: return multiply_any(a, b, n)
    return [a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3]]
// 2.2x for 2x2, 3.6-4.4x for 3x3, 4.9-6.7x for 4x4, n known only at run time
```

### CMSIS-DSP 98f44f44 2019-10-22 · `Source/MatrixFunctions/arm_mat_mult_f32.c` · `arm_mat_mult_f32`
Signal: A general matrix routine with nested loops and remainder handling that is frequently called with very small fixed dimensions such as 2x2, 3x3 or 4x4.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/98f44f44 (Apache-2.0)
Before:
```c
/* every size goes through the generic nested loops */
do {
  /* ... for each column of B ... */
  colCnt = numColsA;
  while (colCnt > 0U) {
    sum += *pIn1++ * *pIn2;
    pIn2 += numColsB;
    colCnt--;
  }
  /* ... */
} while (row > 0U);
```
After:
```c
if (numRowsA == numColsB && numColsB == numColsA) {
  if (numRowsA == 1) { pOut[0] = pInA[0] * pInB[0]; return ARM_MATH_SUCCESS; }
  else if (numRowsA == 2) return arm_mat_mult_f32_2x2_mve(pSrcA, pSrcB, pDst);
  else if (numRowsA == 3) return arm_mat_mult_f32_3x3_mve(pSrcA, pSrcB, pDst);
  else if (numRowsA == 4) return arm_mat_mult_f32_4x4_mve(pSrcA, pSrcB, pDst);
}
/* ... generic blocked loop ... */

/* 3x3 kernel: no loops, last lane masked off */
mve_pred16_t p0 = vctp32q(3);
vecInB  = vldrwq_z_f32(pSrBVec, p0); pSrBVec += 3;
vecMac0 = vmulq(vecInB, *pInA0++);
vecMac1 = vmulq(vecInB, *pInA1++);
vecMac2 = vmulq(vecInB, *pInA2++);
vecInB  = vldrwq_z_f32(pSrBVec, p0); pSrBVec += 3;
vecMac0 = vfmaq(vecMac0, vecInB, *pInA0++);
/* ... third row of B ... */
vstrwq_p_f32(pOut, vecMac0, p0); pOut += 3;
vstrwq_p_f32(pOut, vecMac1, p0); pOut += 3;
vstrwq_p_f32(pOut, vecMac2, p0);
```

## cmsisdsp-005 — Register-tile matrix multiply so each loaded operand feeds several accumulators

### Generic form
Before:
```text
for i in 0..n:                    // C = A (n x m) * B (m x p), row-major
    for j in 0..p:
        s = 0
        for k in 0..m:  s += A[i][k] * B[k][j]   // strided, two loads per product
        C[i][j] = s
```
After:
```text
for i in 0, 4, 8, ... while i+4 <= n:    // tile: 4 rows by W columns, W = 1-2 vectors
    for j in 0, W, 2W, ... while j+W <= p:
        acc[0..4] = four zero vectors of W lanes
        for k in 0..m:
            row = B[k][j .. j+W]                   // one load feeds 4 accumulators
            for r in 0..4:  acc[r] += A[i+r][k] * row
        for r in 0..4:  C[i+r][j .. j+W] = acc[r]
    use the plain loop for columns j to p-1 of these 4 rows   // j: first column not tiled
use the plain loop for rows i to n-1                          // i: first row not tiled
// the accumulators must fit in registers, or they spill
// 4x4 matrices and products with p < W got slower: keep the plain loop there
```

### CMSIS-DSP 365d9108 2016-09-14 · `Source/MatrixFunctions/arm_mat_mult_fast_q15.c` · `arm_mat_mult_fast_q15`
Signal: a matrix-multiply inner loop that computes one output element at a time with a single accumulator, reloading each row element of A for every column of B.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/365d9108 (Apache-2.0)
Before:
```c
uint16_t col, i = 0u, row = numRowsB, colCnt;
do {                                   /* one output row */
  col = numColsB;
  pInB = pSrcBT;
  do {                                 /* one output element */
    sum = 0;
    pInA = pSrcA->pData + i;
    colCnt = numColsA >> 2;
    while (colCnt > 0u) {
      inA1 = *__SIMD32(pInA)++;
      inB1 = *__SIMD32(pInB)++;
      inA2 = *__SIMD32(pInA)++;
      inB2 = *__SIMD32(pInB)++;
      sum = __SMLAD(inA1, inB1, sum);
      sum = __SMLAD(inA2, inB2, sum);
      colCnt--;
    }
    /* ... odd column samples ... */
    *px++ = (q15_t)(sum >> 15);
    col--;
  } while (col > 0u);
  i += numColsA;
  row--;
} while (row > 0u);
```
After:
```c
uint32_t col, i = 0u, row = numRowsB, colCnt, j;
row = row >> 1;                        /* two output rows per pass */
px2 = px + numColsB;
while (row > 0u) {
  col = numColsB >> 1;                 /* two output columns per pass */
  j = 0;
  while (col > 0u) {
    sum = sum2 = sum3 = sum4 = 0;
    pInA  = pSrcA->pData + i;
    pInB  = pSrcBT + j;
    pInA2 = pInA + numColsA;
    pInB2 = pInB + numRowsB;
    colCnt = numColsA >> 1;
    while (colCnt > 0u) {
      inA1 = *__SIMD32(pInA)++;
      inB1 = *__SIMD32(pInB)++;
      inA2 = *__SIMD32(pInA2)++;
      inB2 = *__SIMD32(pInB2)++;
      sum  = __SMLAD(inA1, inB1, sum);
      sum2 = __SMLAD(inA1, inB2, sum2);
      sum3 = __SMLAD(inA2, inB1, sum3);
      sum4 = __SMLAD(inA2, inB2, sum4);
      colCnt--;
    }
    *px++  = (q15_t)(sum  >> 15);
    *px++  = (q15_t)(sum2 >> 15);
    *px2++ = (q15_t)(sum3 >> 15);
    *px2++ = (q15_t)(sum4 >> 15);
    j += numRowsB * 2;
    col--;
  }
  i += 2 * numColsA;
  px = px2 + (numColsB & 1u);
  px2 = px + numColsB;
  row--;
}
/* ... separate loops for odd last column and odd last row ... */
```

### CMSIS-DSP 98f44f44 2019-10-22 · `Source/MatrixFunctions/arm_mat_mult_f32.c` · `arm_mat_mult_f32`
Signal: A triple-nested matrix multiply whose inner loop computes one output element as a scalar dot product, stepping a pointer into the second matrix by the row stride on every iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/98f44f44 (Apache-2.0)
Before:
```c
do {
  px = pOut + i;
  col = numColsB;
  pIn2 = pSrcB->pData;
  do {
    sum = 0.0f;
    pIn1 = pInA;
    colCnt = numColsA;
    while (colCnt > 0U) {
      sum += *pIn1++ * *pIn2;
      pIn2 += numColsB;
      colCnt--;
    }
    *px++ = sum;
    col--;
    pIn2 = pInB + (numColsB - col);
  } while (col > 0U);
  i = i + numColsB;
  pInA = pInA + numColsA;
  row--;
} while (row > 0U);
```
After:
```c
i = numRowsA >> 2;
while (i > 0U) {               /* 4 rows of A at a time */
  /* pOut0..pOut3 = 4 consecutive output rows; pInB0 = pInB */
  uint32_t k = numColsB >> 2;
  while (k > 0U) {             /* 4 columns of B at a time */
    pInA0 = pInA; pInA1 = pInA0 + numColsA;
    pInA2 = pInA1 + numColsA; pInA3 = pInA2 + numColsA;
    vecMac0 = vecMac1 = vecMac2 = vecMac3 = vdupq_n_f32(0.0f);
    blkCnt = numColsA;
    while (blkCnt > 0U) {
      vecInB = *(f32x4_t *)pInB0;          /* B[k][4n..4n+3] */
      vecMac0 = vfmaq(vecMac0, vecInB, *pInA0++);
      vecMac1 = vfmaq(vecMac1, vecInB, *pInA1++);
      vecMac2 = vfmaq(vecMac2, vecInB, *pInA2++);
      vecMac3 = vfmaq(vecMac3, vecInB, *pInA3++);
      pInB0 = pInB0 + numColsB;
      blkCnt--;
    }
    vst1q(pOut0, vecMac0); pOut0 += 4;
    vst1q(pOut1, vecMac1); pOut1 += 4;
    vst1q(pOut2, vecMac2); pOut2 += 4;
    vst1q(pOut3, vecMac3); pOut3 += 4;
    /* ... advance pInB, k-- */
  }
  /* ... column tail, advance rows */
}
```

## cmsisdsp-006 — Specialize filter kernels per tap-count bucket with coefficients held in registers

### Generic form
Before:
```text
fir(x, c, taps, y)                    // taps known only at run time
    for i in 0..n step 8:
        for k in 0..taps: acc[0..8] += c[k] * x[i+k .. i+k+8]
```
After:
```text
fir_fixed<T>(x, c, y)                 // T is a compile-time constant
    cc[0..T] = c[0..T]                  // coefficients kept in registers
    for i in 0..n step 8:
        for k in 0..T (fully unrolled): acc[0..8] += cc[k] * x[i+k .. i+k+8]
dispatch: if taps <= 8 use fir_fixed<8> (zero-pad c) elif taps <= 32 use fir_fixed<32> else generic
```

### CMSIS-DSP c4283d20 2020-11-06 · `Source/FilteringFunctions/arm_fir_q15.c` · `arm_fir_q15`
Signal: a fixed-point FIR whose generic inner loop reloads each coefficient vector per output group for every tap count, plus a scalar fallback path for small block sizes.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/c4283d20 (Apache-2.0)
Before:
```c
if (blockSize >= 12) {
    blkCnt = blockSize >> 2;
    while (blkCnt > 0U) {
        const q15_t *pCoeffsTmp = pCoeffs;
        const q15_t *pSamplesTmp = pSamples;
        acc0 = acc1 = acc2 = acc3 = 0LL;
        i = tapsBlkCnt;
        while (i > 0U) {
            q15x8_t vecCoeffs = *(q15x8_t *) pCoeffsTmp;   /* reloaded every output group */
            vecIn0 = vld1q(pSamplesTmp);     acc0 = vmlaldavaq(acc0, vecIn0, vecCoeffs);
            vecIn0 = vld1q(&pSamplesTmp[1]); acc1 = vmlaldavaq(acc1, vecIn0, vecCoeffs);
            vecIn0 = vld1q(&pSamplesTmp[2]); acc2 = vmlaldavaq(acc2, vecIn0, vecCoeffs);
            vecIn0 = vld1q(&pSamplesTmp[3]); acc3 = vmlaldavaq(acc3, vecIn0, vecCoeffs);
            pSamplesTmp += 8; pCoeffsTmp += 8; i--;
        }
        /* store 4 saturated outputs */
    }
} else {
    /* scalar: acc0 += (q15_t) *px++ * *pb++; per tap, per sample */
}
```
After:
```c
switch ((numTaps + 7) >> 3) {
    case 1: arm_fir_q15_1_8_mve(S, pSrc, pDst, blockSize);   return;
    case 2: arm_fir_q15_9_16_mve(S, pSrc, pDst, blockSize);  return;
    case 3: arm_fir_q15_17_24_mve(S, pSrc, pDst, blockSize); return;
    case 4: arm_fir_q15_25_32_mve(S, pSrc, pDst, blockSize); return;
}
/* inside each kernel, NBTAPS is a compile-time constant: */
q15x8_t vecCoeffs[NBTAPS / 8];
for (int i = 0; i < NBTAPS / 8; i++)
    vecCoeffs[i] = vldrhq_s16(pCoeffs + 8 * i);
blkCnt = blockSize >> 2;
while (blkCnt > 0) {
    for (int j = 0; j < 4; j++) {
        const q15_t *pSmp = &pSamples[j];
        q63_t acc = 0;
        for (int i = 0; i < NBTAPS / 8; i++)
            acc = vmlaldavaq(acc, vld1q(pSmp + 8 * i), vecCoeffs[i]);
        *pOutput++ = (q15_t) MVE_ASRL_SAT16(acc, 15);
    }
    pSamples += 4;
    blkCnt--;
}
```

### CMSIS-DSP a108d676 2020-11-05 · `Source/FilteringFunctions/arm_fir_q31.c` · `arm_fir_q31`
Signal: a filter or convolution kernel with a runtime tap count whose inner loop reloads coefficient vectors for every output and ends with a scalar loop for the leftover taps, even though most real uses have a small tap count.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/a108d676 (Apache-2.0)
Before:
```c
blkCnt = blockSize >> 2;
while (blkCnt > 0U) {
    const q31_t *pCoeffsTmp = pCoeffs;
    const q31_t *pSamplesTmp = pSamples;
    acc0 = acc1 = acc2 = acc3 = 0LL;
    i = numTaps / 4;
    while (i > 0U) {
        vecCoeffs = *(q31x4_t *) pCoeffsTmp;          /* reloaded per output block */
        vecIn0 = vld1q(pSamplesTmp);     acc0 = vrmlaldavhaq(acc0, vecIn0, vecCoeffs);
        vecIn0 = vld1q(&pSamplesTmp[1]); acc1 = vrmlaldavhaq(acc1, vecIn0, vecCoeffs);
        vecIn0 = vld1q(&pSamplesTmp[2]); acc2 = vrmlaldavhaq(acc2, vecIn0, vecCoeffs);
        vecIn0 = vld1q(&pSamplesTmp[3]); acc3 = vrmlaldavhaq(acc3, vecIn0, vecCoeffs);
        pSamplesTmp += 4; pCoeffsTmp += 4; i--;
    }
    i = numTaps & 3;
    while (i > 0U) {                                  /* scalar tap remainder */
        acc0 += ((q63_t) *pSamplesTmp * *pCoeffsTmp) >> 8;
        /* ... acc1..acc3 ... */
        pSamplesTmp++; pCoeffsTmp++; i--;
    }
    /* store asrl(acc, 23) */
}
```
After:
```c
#define NBTAPS 12          /* one kernel per tap range: 8, 12, ..., 28 */
const int32_t nbVecTaps = NBTAPS / 4;
q31x4_t vecCoeffs[nbVecTaps];
for (int i = 0; i < nbVecTaps; i++)
    vecCoeffs[i] = vld1q(pCoeffs + 4 * i);            /* loaded once per call */

blkCnt = blockSize >> 2;
while (blkCnt > 0) {
    vstrwq_s32(pStateCur, vldrwq_s32(pTempSrc));
    pStateCur += 4; pTempSrc += 4;
    for (int j = 0; j < 4; j++) {                     /* fully unrolled at compile time */
        const q31_t *pSmp = &pSamples[j];
        q63_t acc = 0;
        for (int i = 0; i < nbVecTaps; i++)
            acc = vrmlaldavhaq(acc, vld1q(pSmp + 4 * i), vecCoeffs[i]);
        *pOutput++ = (q31_t) asrl(acc, 23);
    }
    pSamples += 4;
    blkCnt--;
}
```

## cmsisdsp-007 — Compute several adjacent outputs per pass so each coefficient load is shared

### Generic form
Before:
```text
for i in 0..n:
    s = 0
    for k in 0..taps: s += c[k] * x[i+k]
    y[i] = s
```
After:
```text
for i in 0..n step 8:
    acc[0..8] = 0
    for k in 0..taps:
        ck = c[k]                      // loaded once for 8 outputs
        for j in 0..8: acc[j] += ck * x[i+k+j]
    y[i..i+8] = acc
handle leftover outputs one at a time
```

### Opus e2374a8e 2013-05-25 · `celt/celt_lpc.c` · `celt_fir`
Signal: an FIR filter that per output runs an inner loop against a state array and then moves every state element down by one.
Source: https://github.com/xiph/opus/commit/e2374a8e (BSD-3-Clause)
Before:
```c
for (i=0;i<N;i++)
{
   opus_val32 sum = SHL32(EXTEND32(x[i]), SIG_SHIFT);
   for (j=0;j<ord;j++)
      sum = MAC16_16(sum,num[j],mem[j]);
   for (j=ord-1;j>=1;j--)
      mem[j]=mem[j-1];
   mem[0] = x[i];
   y[i] = ROUND16(sum, SIG_SHIFT);
}
```
After:
```c
for(i=0;i<ord;i++) rnum[i] = num[ord-i-1];
for(i=0;i<ord;i++) x[i] = mem[ord-i-1];
for (i=0;i<N;i++)  x[i+ord]=_x[i];
for(i=0;i<ord;i++) mem[i] = _x[N-i-1];
for (i=0;i<N-3;i+=4)
{
   opus_val32 sum1=0, sum2=0, sum3=0, sum4=0;
   const opus_val16 *xx = x+i, *z = rnum;
   opus_val16 y_0=*xx++, y_1=*xx++, y_2=*xx++, y_3;
   for (j=0;j<ord-3;j+=4)
   {
      opus_val16 tmp = *z++; y_3=*xx++;
      sum1 = MAC16_16(sum1,tmp,y_0); sum2 = MAC16_16(sum2,tmp,y_1);
      sum3 = MAC16_16(sum3,tmp,y_2); sum4 = MAC16_16(sum4,tmp,y_3);
      /* ... three more rotations ... */
   }
   _y[i  ] = ADD16(_x[i  ], ROUND16(sum1, SIG_SHIFT));
   _y[i+1] = ADD16(_x[i+1], ROUND16(sum2, SIG_SHIFT));
   _y[i+2] = ADD16(_x[i+2], ROUND16(sum3, SIG_SHIFT));
   _y[i+3] = ADD16(_x[i+3], ROUND16(sum4, SIG_SHIFT));
}
```

### Opus 8207ebba 2026-06-04 · `celt/arm/celt_neon_aarch64.S` · `comb_filter_const_neon`
Signal: a scalar loop computing each output as the input plus a few weighted taps read at a fixed large delay, rotating tap values through local variables each iteration.
Source: https://github.com/xiph/opus/commit/8207ebba (BSD-3-Clause)
Before:
```asm
void comb_filter_const_c(opus_val32 *y, opus_val32 *x, int T, int N,
      celt_coef g10, celt_coef g11, celt_coef g12)
{
   opus_val32 x0, x1, x2, x3, x4;
   int i;
   x4 = x[-T-2]; x3 = x[-T-1]; x2 = x[-T]; x1 = x[-T+1];
   for (i=0;i<N;i++)
   {
      x0=x[i-T+2];
      y[i] = x[i] + g10*x2 + g11*(x1+x3) + g12*(x0+x4);
      y[i] = SATURATE(y[i], SIG_SAT);
      x4=x3; x3=x2; x2=x1; x1=x0;
   }
}
```
After:
```asm
        // x4 = x-T, x5 = x-T-2, x6 = x-T-1, x7 = x-T+1; v0..v2 = g0..g2 splat
        ld1     {v3.4s}, [x5], #16
        fmul    v3.4s, v3.4s, v2.4s          // g2*x[i-T-2]
1:      ld1     {v7.4s}, [x5], #16           // x[i-T+2]
        ld1     {v4.4s}, [x6], #16           // x[i-T-1]
        fmla    v3.4s, v7.4s, v2.4s          // += g2*x[i-T+2]
        ld1     {v6.4s}, [x7], #16           // x[i-T+1]
        ld1     {v5.4s}, [x4], #16           // x[i-T]
        fadd    v6.4s, v6.4s, v4.4s
        fmla    v3.4s, v5.4s, v0.4s          // += g0*x[i-T]
        ld1     {v4.4s}, [x1], #16           // x[i..i+3]
        fmla    v3.4s, v6.4s, v1.4s          // += g1*(x[i-T-1]+x[i-T+1])
        fadd    v4.4s, v4.4s, v3.4s
        fmul    v3.4s, v7.4s, v2.4s          // reuse x[i-T+2] as next x[i-T-2]
        st1     {v4.4s}, [x0], #16           // y[i..i+3]
        subs    w3, w3, #4
        b.ge    1b
        // scalar tail for N & 3
```

### CMSIS-DSP 334ed589 2026-02-12 · `Source/FilteringFunctions/arm_fir_f64.c` · `arm_fir_f64`
Signal: a FIR filter loop that produces one output at a time with an inner loop doing `acc += *state++ * *coeff++` over all taps.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/334ed589 (Apache-2.0)
Before:
```c
while (blkCnt > 0U) {
    *pStateCurnt++ = *pSrc++;
    acc0 = 0.;
    px = pState;
    pb = pCoeffs;
    i = numTaps;
    while (i > 0U) {
        acc0 += *px++ * *pb++;
        i--;
    }
    *pDst++ = acc0;
    pState = pState + 1U;
    blkCnt--;
}
```
After:
```c
blkCnt = blockSize >> 3U;
while (blkCnt > 0U) {
    /* copy 8 new samples into state */
    acc0 = acc1 = acc2 = acc3 = acc4 = acc5 = acc6 = acc7 = 0.0;
    px = pState; pb = pCoeffs;
    x0 = *px++; x1 = *px++; x2 = *px++; x3 = *px++;
    x4 = *px++; x5 = *px++; x6 = *px++;
    tapCnt = numTaps >> 3U;
    while (tapCnt > 0U) {
        c0 = *(pb++); x7 = *(px++);
        acc0 += x0 * c0; acc1 += x1 * c0; acc2 += x2 * c0; acc3 += x3 * c0;
        acc4 += x4 * c0; acc5 += x5 * c0; acc6 += x6 * c0; acc7 += x7 * c0;
        c0 = *(pb++); x0 = *(px++);
        acc0 += x1 * c0; acc1 += x2 * c0; /* ... */ acc7 += x0 * c0;
        /* ... 6 more taps with rotated register roles */
        tapCnt--;
    }
    /* remainder taps, store acc0..acc7, pState += 8 */
    blkCnt--;
}
```

### CMSIS-DSP b1af1d47 2019-10-29 · `PrivateInclude/arm_vec_filtering.h` · `arm_correlate_f32`
Signal: A loop over output positions that, for each position, runs a full inner dot product over a fixed-length window, re-reading the same window coefficients for every output.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/b1af1d47 (Apache-2.0)
Before:
```c
while (blkCnt > 0U)
{
  sum = 0.0f;
  k = srcBLen;
  while (k > 0U)
  {
    sum += *px++ * *py++;
    k--;
  }
  *pOut = sum;
  pOut += inc;
  count++;
  px = pIn1 + count;
  py = pIn2;
  blkCnt--;
}
```
After:
```c
acc0Vec = acc1Vec = acc2Vec = acc3Vec = vdupq_n_f32(0.0f);
k = count >> 2;
while (k > 0U)
{
  yVec = vld1q(pSrcY);  pSrcY += 4;      /* loaded once for 4 lags */
  xVec = vldrwq_f32(&pSrcX[1]);
  acc1Vec = vfmaq_f32(acc1Vec, xVec, yVec);
  xVec = vldrwq_f32(&pSrcX[2]);
  acc2Vec = vfmaq_f32(acc2Vec, xVec, yVec);
  xVec = vldrwq_f32(&pSrcX[3]);
  acc3Vec = vfmaq_f32(acc3Vec, xVec, yVec);
  xVec = vld1q(pSrcX);  pSrcX += 4;
  acc0Vec = vfmaq_f32(acc0Vec, xVec, yVec);
  k--;
}
/* ... predicated tail ... */
acc0 = vecAddAcrossF32Mve(acc0Vec);
acc1 = vecAddAcrossF32Mve(acc1Vec);
acc2 = vecAddAcrossF32Mve(acc2Vec);
acc3 = vecAddAcrossF32Mve(acc3Vec);
```

### Opus 559fbe8b 2013-05-24 · `celt/pitch.c` · `pitch_xcorr`
Signal: a nested loop computing a dot product of x against y shifted by each lag i, where the inner loop reloads both arrays for every lag.
Source: https://github.com/xiph/opus/commit/559fbe8b (BSD-3-Clause)
Before:
```c
for (i=0;i<max_pitch>>2;i++)
{
   opus_val32 sum = 0;
   for (j=0;j<len>>2;j++)
      sum = MAC16_16(sum, x_lp4[j],y_lp4[i+j]);
   xcorr[i] = MAX32(-1, sum);
   maxcorr = MAX32(maxcorr, sum);
}
```
After:
```c
for (i=0;i<max_pitch;i+=4)
{
   opus_val32 sum1=0, sum2=0, sum3=0, sum4=0;
   const opus_val16 *y = _y+i;
   const opus_val16 *x = _x;
   opus_val16 y0, y1, y2, y3;
   y0=*y++; y1=*y++; y2=*y++;
   for (j=0;j<len;j+=4)
   {
      opus_val16 tmp;
      tmp = *x++; y3=*y++;
      sum1 = MAC16_16(sum1,tmp,y0); sum2 = MAC16_16(sum2,tmp,y1);
      sum3 = MAC16_16(sum3,tmp,y2); sum4 = MAC16_16(sum4,tmp,y3);
      tmp = *x++; y0=*y++;
      sum1 = MAC16_16(sum1,tmp,y1); sum2 = MAC16_16(sum2,tmp,y2);
      sum3 = MAC16_16(sum3,tmp,y3); sum4 = MAC16_16(sum4,tmp,y0);
      /* ... two more rotations ... */
   }
   xcorr[i]=MAX32(-1, sum1);   xcorr[i+1]=MAX32(-1, sum2);
   xcorr[i+2]=MAX32(-1, sum3); xcorr[i+3]=MAX32(-1, sum4);
}
```

### Opus a092aa8f 2013-06-05 · `celt/x86/pitch_sse.h` · `xcorr_kernel`
Signal: a scalar kernel that updates four accumulators per input sample with the same x value times four adjacent y values.
Source: https://github.com/xiph/opus/commit/a092aa8f (BSD-3-Clause)
Before:
```c
opus_val16 y_0, y_1, y_2, y_3;
y_0=*y++; y_1=*y++; y_2=*y++;
for (j=0;j<len-3;j+=4)
{
   opus_val16 tmp;
   tmp = *x++; y_3=*y++;
   sum[0] = MAC16_16(sum[0],tmp,y_0);
   sum[1] = MAC16_16(sum[1],tmp,y_1);
   sum[2] = MAC16_16(sum[2],tmp,y_2);
   sum[3] = MAC16_16(sum[3],tmp,y_3);
   tmp=*x++; y_0=*y++;
   sum[0] = MAC16_16(sum[0],tmp,y_1);
   /* ... */
}
```
After:
```c
__m128 sum = _mm_loadu_ps(_sum);
x = _mm_loadu_ps(_x);
y = _mm_loadu_ps(_y);
y1 = _mm_loadu_ps(_y+1);
for (j=0;j<len-3;j+=4)
{
   _x+=4; _y+=4;
   y2 = _mm_loadu_ps(_y);
   y3 = _mm_loadu_ps(_y+1);
   tmp = _mm_shuffle_ps(x, x, 0x00);
   sum = _mm_add_ps(sum, _mm_mul_ps(tmp, y));
   tmp = _mm_shuffle_ps(x, x, 0x55);
   sum = _mm_add_ps(sum, _mm_mul_ps(tmp, y1));
   tmp = _mm_shuffle_ps(x, x, 0xaa);
   y = _mm_shuffle_ps(y, y2, 0x4e);
   sum = _mm_add_ps(sum, _mm_mul_ps(tmp, y));
   tmp = _mm_shuffle_ps(x, x, 0xff);
   y = _mm_shuffle_ps(y1, y3, 0x4e);
   sum = _mm_add_ps(sum, _mm_mul_ps(tmp, y));
   x = _mm_loadu_ps(_x);
   y = y2; y1 = y3;
}
_mm_storeu_ps(_sum, sum);
```

## cmsisdsp-008 — Interchange long filter loops so coefficient blocks stay in registers

### Generic form
Before:
```text
for i in 0..n:
    s = 0
    for k in 0..taps: s += c[k] * x[i+k]
    y[i] = s
```
After:
```text
y[0..n] = 0
for k0 in 0..taps step 4:
    c0, c1, c2, c3 = c[k0..k0+4]      // held in registers for whole block
    for i in 0..n:
        y[i] += c0*x[i+k0] + c1*x[i+k0+1] + c2*x[i+k0+2] + c3*x[i+k0+3]
handle leftover taps one at a time
```

### CMSIS-DSP 6f229b4f 2020-11-04 · `Source/FilteringFunctions/arm_fir_f32.c` · `arm_fir_f32`
Signal: an FIR loop over output vectors whose inner loop reloads all filter coefficients from memory for every output vector, with the tap count large enough that the coefficients cannot stay in registers.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/6f229b4f (Apache-2.0)
Before:
```c
blkCnt = blockSize >> 2;
while (blkCnt > 0U) {
    const float32_t *pCoeffsCur = pCoeffs;
    c0 = *pCoeffsCur++; /* ... */ c7 = *pCoeffsCur++;
    vecIn0 = vld1q(pSamples);      vecAcc0 = vmulq(vecIn0, c0);
    /* ... taps 1..7 ... */
    pSamples += 8;
    numCnt = ((int32_t)numTaps - 8) / 8;
    for (i = 0; i < numCnt; i++) {
        c0 = *pCoeffsCur++; /* ... */ c7 = *pCoeffsCur++;
        vecIn0 = vld1q(pSamples);      vecAcc0 = vfmaq(vecAcc0, vecIn0, c0);
        /* ... */
        vecIn0 = vld1q(&pSamples[7]);  vecAcc0 = vfmaq(vecAcc0, vecIn0, c7);
        pSamples += 8;
    }
    vst1q(pOutput, vecAcc0);
    pOutput += 4;
    pSamples = pSamples - numTaps + 4;
    blkCnt--;
}
```
After:
```c
float32_t *partial_accu_ptr = S->pState;   /* scratch: blockSize floats */
/* first 8 taps: write partial sums */
/* ... */
int localTaps = numTaps - 8, sample_offset = 8;
while (localTaps > 8) {
    c0 = *pCoeffs++; /* ... */ c7 = *pCoeffs++;      /* loaded once per block of taps */
    partial_accu_ptr = S->pState;
    pSamples = pState + sample_offset;
    int cnt = blockSize >> 2;
    while (cnt > 0) {
        vecIn0 = vld1q(pSamples);      vecAcc0 = vmulq(vecIn0, c0);
        /* ... */
        vecIn0 = vld1q(&pSamples[7]);  vecAcc0 = vfmaq(vecAcc0, vecIn0, c7);
        pSamples += 4;
        vecAcc0 += vld1q_f32(partial_accu_ptr);
        vst1q(partial_accu_ptr, vecAcc0);
        partial_accu_ptr += 4;
        cnt--;
    }
    localTaps -= 8;  sample_offset += 8;
}
/* last block adds partial sums and writes pDst */
```

## cmsisdsp-009 — Choose where to predicate based on the target's loop hardware

### Generic form
Before:
```text
function dot(x, y, n):                   // four lanes
    s = [0, 0, 0, 0]
    i = 0
    while i < n:                         // a mask in every step, though only the last one needs it
        m = lanes_below(n - i)
        s = add4(s, mul4(load_masked(x, i, m), load_masked(y, i, m)))
        i += 4
    return s[0] + s[1] + s[2] + s[3]
```
After:
```text
function dot(x, y, n):
    s = [0, 0, 0, 0]
    i = 0
    while i + 4 <= n:                    // whole steps without a mask
        s = add4(s, mul4(load4(x, i), load4(y, i)))
        i += 4
    if i < n:                            // one step for the rest
        m = lanes_below(n - i)
        s = add4(s, mul4(load_masked(x, i, m), load_masked(y, i, m)))
    return s[0] + s[1] + s[2] + s[3]
// timed on x86: 0.9 to 1.8x faster from 16 to 1,000 items, equal below and above
// against a plain loop for the rest: 0.8 to 1.35x with 23 or 100 items, 0.75 to 0.85x with 3
// processors with loops made for masks (Helium, SVE) may prefer the first form: measure there
```

### CMSIS-DSP 56a54033 2019-10-01 · `Source/BasicMathFunctions/arm_dot_prod_f32.c` · `arm_dot_prod_f32`
Signal: a vector loop that computes a remaining-count mask and uses masked loads/arithmetic on every iteration even though only the last iteration can be partial.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/56a54033 (Apache-2.0)
Before:
```c
vecSum = vdupq_n_f32(0.0);
do {
    mve_pred16_t p = vctp32q(blockSize);
    vecA = vldrwq_z_f32(pSrcA, p);
    vecB = vldrwq_z_f32(pSrcB, p);
    vecSum = vfmaq_m(vecSum, vecA, vecB, p);
    post_incr_vec_size(pSrcA);
    post_incr_vec_size(pSrcB);
    blockSize -= VEC_LANES_F32;
} while ((int32_t) blockSize > 0);
*result = vecAddAcrossF32Mve(vecSum);
```
After:
```c
vecSum = vdupq_n_f32(0.0);
blkCnt = blockSize >> 2U;
while (blkCnt > 0U) {
    vecA = vld1q(pSrcA); pSrcA += 4;
    vecB = vld1q(pSrcB); pSrcB += 4;
    vecSum = vfmaq(vecSum, vecA, vecB);
    blkCnt--;
}
blkCnt = blockSize & 3;
if (blkCnt > 0U) {
    mve_pred16_t p0 = vctp32q(blkCnt);
    vecA = vld1q(pSrcA);
    vecB = vld1q(pSrcB);
    vecSum = vfmaq_m(vecSum, vecA, vecB, p0);
}
*result = vecAddAcrossF32Mve(vecSum);
```

### CMSIS-DSP 7bfa537f 2026-01-15 · `Source/MatrixFunctions/arm_mat_add_f32.c` · `arm_mat_add_f32`
Signal: a vector loop over count/width iterations followed by a separate block that handles the remaining count%width elements with a mask or scalar code.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/7bfa537f (Apache-2.0)
Before:
```c
uint32_t blkCnt;
blkCnt = numSamples >> 2;
while (blkCnt > 0U) {
    vecA = vld1q(pSrcAVec); pSrcAVec += 4;
    vecB = vld1q(pSrcBVec); pSrcBVec += 4;
    vecDst = vaddq(vecA, vecB);
    vst1q(pDataDst, vecDst); pDataDst += 4;
    blkCnt--;
}
blkCnt = numSamples & 3;
if (blkCnt > 0U) {
    mve_pred16_t p0 = vctp32q(blkCnt);
    vecA = vld1q(pSrcAVec);
    vecB = vld1q(pSrcBVec);
    vecDst = vaddq_m(vecDst, vecA, vecB, p0);
    vstrwq_p(pDataDst, vecDst, p0);
}
```
After:
```c
int32_t blkCnt;
blkCnt = (int32_t) numSamples;
do {
    mve_pred16_t p0 = vctp32q(blkCnt);
    vecA = vld1q(pSrcAVec);
    vecB = vld1q(pSrcBVec);
    vecDst = vaddq_m(vecDst, vecA, vecB, p0);
    vstrwq_p(pDataDst, vecDst, p0);
    pSrcAVec += 4;
    pSrcBVec += 4;
    pDataDst += 4;
    blkCnt -= 4;
} while (blkCnt > 0);
```

## cmsisdsp-011 — Use arithmetic types and functions that match the working precision

### Generic form
Before:
```text
float y = sin(x) * 0.5          # both double
```
After:
```text
float y = sin_single(x) * 0.5_single
```

### liquid-dsp e72f0a529 2021-09-13 · `src/modem/src/ampmodem.c` · `ampmodem_demod_dsb_pll_carrier`
Signal: a double-precision math library call (no f suffix) applied to a float or float complex value whose result is stored in a float.
Source: https://github.com/jgaeddert/liquid-dsp/commit/e72f0a529 (MIT)
Before:
```c
float complex v0;
nco_crcf_mix_down(_q->mixer, x0, &v0);
float phase_error = carg(v0);
nco_crcf_pll_step(_q->mixer, phase_error);
```
After:
```c
float complex v0;
nco_crcf_mix_down(_q->mixer, x0, &v0);
float phase_error = cargf(v0);
nco_crcf_pll_step(_q->mixer, phase_error);
```

### Opus 8b2ec576 2025-09-02 · `celt/arch.h`
Signal: a single-precision arithmetic expression or macro containing a floating literal without an f suffix.
Source: https://github.com/xiph/opus/commit/8b2ec576 (BSD-3-Clause)
Before:
```c
#define RES2FLOAT(a)    ((1.f/32768.f/256.)*(a))
#define INT24TORES(a)   ((1.f/32768.f/256.)*(a))
```
After:
```c
#define RES2FLOAT(a)    ((1.f/32768.f/256.f)*(a))
#define INT24TORES(a)   ((1.f/32768.f/256.f)*(a))
```

### CMSIS-DSP 8526741f 2019-10-15 · `Source/StatisticsFunctions/arm_entropy_f32.c` · `arm_entropy_f32`
Signal: float-typed code that calls double-precision math functions or mixes unsuffixed floating-point literals into float expressions.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/8526741f (Apache-2.0)
Before:
```c
float32_t accum, p;
accum = 0.0;
while (blkCnt > 0) {
    p = *pIn++;
    accum += p * log(p);
    blkCnt--;
}
return (-accum);
```
After:
```c
float32_t accum, p;
accum = 0.0f;
while (blkCnt > 0) {
    p = *pIn++;
    accum += p * logf(p);
    blkCnt--;
}
return (-accum);
```

### CMSIS-DSP 7c55ae80 2020-08-04 · `Source/ComplexMathFunctions/arm_cmplx_dot_prod_f16.c` · `arm_cmplx_dot_prod_f16`
Signal: half-precision values declared with a storage-only type and used as loop accumulators in arithmetic.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/7c55ae80 (Apache-2.0)
Before:
```c
float16_t real_sum = 0.0f, imag_sum = 0.0f;
float16_t a0, b0, c0, d0;
while (blkCnt > 0U)
{
    a0 = *pSrcA++; b0 = *pSrcA++;
    c0 = *pSrcB++; d0 = *pSrcB++;
    real_sum += a0 * c0;
    imag_sum += a0 * d0;
    real_sum -= b0 * d0;
    imag_sum += b0 * c0;
    blkCnt--;
}
```
After:
```c
_Float16 real_sum = 0.0f, imag_sum = 0.0f;
_Float16 a0, b0, c0, d0;
while (blkCnt > 0U)
{
    a0 = *pSrcA++; b0 = *pSrcA++;
    c0 = *pSrcB++; d0 = *pSrcB++;
    real_sum += a0 * c0;
    imag_sum += a0 * d0;
    real_sum -= b0 * d0;
    imag_sum += b0 * c0;
    blkCnt--;
}
```

## cmsisdsp-012 — Unroll extreme-value searches with a base index plus constant offsets

### Generic form
Before:
```text
best = -1
for i in 0..n:
    a = abs(x[i])
    if a > best: best = a; idx = i
```
After:
```text
best = abs(x[0]); idx = 0; i = 1
while i + 4 <= n:
    a0..a3 = abs(x[i]), abs(x[i+1]), abs(x[i+2]), abs(x[i+3])
    if a0 > best: best = a0; idx = i
    if a1 > best: best = a1; idx = i + 1
    if a2 > best: best = a2; idx = i + 2
    if a3 > best: best = a3; idx = i + 3
    i += 4
scalar tail
```

### CMSIS-DSP b1c55603 2021-04-21 · `Source/StatisticsFunctions/arm_absmax_f32.c` · `arm_absmax_f32`
Signal: a one-element-per-iteration loop that takes the absolute value of each sample via a library call and tracks the extreme value and its index computed from the remaining-count.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/b1c55603 (Apache-2.0)
Before:
```c
outIndex = 0U;
out = fabsf(*pSrc++);
blkCnt = (blockSize - 1U);
while (blkCnt > 0U)
{
  maxVal = fabsf(*pSrc++);
  if (out < maxVal)
  {
    out = maxVal;
    outIndex = blockSize - blkCnt;
  }
  blkCnt--;
}
```
After:
```c
outIndex = 0U;
out = *pSrc++;
out = (out > 0.0f) ? out : -out;
index = 0U;
blkCnt = (blockSize - 1U) >> 2U;
while (blkCnt > 0U)
{
  cur_absmax = *pSrc++;
  cur_absmax = (cur_absmax > 0.0f) ? cur_absmax : -cur_absmax;
  if (cur_absmax > out) { out = cur_absmax; outIndex = index + 1U; }
  cur_absmax = *pSrc++;
  cur_absmax = (cur_absmax > 0.0f) ? cur_absmax : -cur_absmax;
  if (cur_absmax > out) { out = cur_absmax; outIndex = index + 2U; }
  cur_absmax = *pSrc++;
  cur_absmax = (cur_absmax > 0.0f) ? cur_absmax : -cur_absmax;
  if (cur_absmax > out) { out = cur_absmax; outIndex = index + 3U; }
  cur_absmax = *pSrc++;
  cur_absmax = (cur_absmax > 0.0f) ? cur_absmax : -cur_absmax;
  if (cur_absmax > out) { out = cur_absmax; outIndex = index + 4U; }
  index += 4U;
  blkCnt--;
}
/* ... scalar remainder of (blockSize - 1) % 4 ... */
```

## cmsisdsp-013 — Software-pipeline loads and index computation ahead of their use

### Generic form
Before:
```text
for i in 0..n:
    v = read(buffer, address(i))         # wait each time
    process(v)
```
After:
```text
if n > 0: next = read(buffer, address(0))
for i in 0..n:
    cur = next
    if i + 1 < n:
        next = read(buffer, address(i + 1))   # in flight
    process(cur)
```

### CMSIS-DSP 8fff9ebe 2020-11-06 · `Source/ComplexMathFunctions/arm_cmplx_dot_prod_f32.c` · `arm_cmplx_dot_prod_f32`
Signal: a vector dot-product or accumulation loop that loads its operands and immediately consumes them in a dependent multiply-accumulate each iteration, followed by a scalar loop for leftover elements.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/8fff9ebe (Apache-2.0)
Before:
```c
blkCnt = blockSize >> 2U;
while (blkCnt > 0U) {
    vecSrcA = vld1q(pSrcA);
    vecSrcB = vld1q(pSrcB);
    vec_acc = vcmlaq(vec_acc, vecSrcA, vecSrcB);
    vec_acc = vcmlaq_rot90(vec_acc, vecSrcA, vecSrcB);
    pSrcA += 4;  pSrcB += 4;
    blkCnt--;
}
real_sum = vgetq_lane(vec_acc, 0) + vgetq_lane(vec_acc, 2);
imag_sum = vgetq_lane(vec_acc, 1) + vgetq_lane(vec_acc, 3);
blkCnt = (blockSize & 3) >> 1;
while (blkCnt > 0U) {                  /* scalar tail */
    a0 = *pSrcA++; b0 = *pSrcA++; c0 = *pSrcB++; d0 = *pSrcB++;
    real_sum += a0 * c0;  imag_sum += a0 * d0;
    real_sum -= b0 * d0;  imag_sum += b0 * c0;
    blkCnt--;
}
```
After:
```c
vecSrcA = vld1q(pSrcA); vecSrcB = vld1q(pSrcB);
pSrcA += 4; pSrcB += 4;
while (blkCnt > 0) {
    vec_acc = vcmlaq(vec_acc, vecSrcA, vecSrcB);
    vecSrcC = vld1q(pSrcA);  pSrcA += 4;
    vec_acc = vcmlaq_rot90(vec_acc, vecSrcA, vecSrcB);
    vecSrcD = vld1q(pSrcB);  pSrcB += 4;
    vec_acc = vcmlaq(vec_acc, vecSrcC, vecSrcD);
    vecSrcA = vld1q(pSrcA);  pSrcA += 4;
    vec_acc = vcmlaq_rot90(vec_acc, vecSrcC, vecSrcD);
    vecSrcB = vld1q(pSrcB);  pSrcB += 4;
    blkCnt--;
}
/* drain last A/B and C/D outside the loop */
blkCnt = CMPLX_DIM * (numSamples & 3);
while (blkCnt > 0) {
    mve_pred16_t p = vctp32q(blkCnt);
    pSrcA += 4; pSrcB += 4;
    vecSrcA = vldrwq_z_f32(pSrcA, p);
    vecSrcB = vldrwq_z_f32(pSrcB, p);
    vec_acc = vcmlaq_m(vec_acc, vecSrcA, vecSrcB, p);
    vec_acc = vcmlaq_rot90_m(vec_acc, vecSrcA, vecSrcB, p);
    blkCnt -= 4;
}
```

## cmsisdsp-015 — Hoist loop-invariant broadcasts and address arithmetic out of inner loops

### Generic form
Before:
```text
for i in 0..n step W:
    v = broadcast(value)               # rebuilt each time
    store_first(out, i, v, min(W, n - i))
```
After:
```text
v = broadcast(value)
for i in 0..n step W:
    store_first(out, i, v, min(W, n - i))
```

### CMSIS-DSP 168d0552 2021-12-07 · `Source/TransformFunctions/arm_cfft_f32.c` · `_arm_radix4_butterfly_f32_mve`
Signal: an inner loop that recomputes pointers into lookup tables from values that only change in the enclosing loop, and computes a base address as base + index * stride on each iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/168d0552 (Apache-2.0)
Before:
```c
for (int k = fftLen / 4u; k > 1; k >>= 2)
{
    for (int i = 0; i < iter; i++)
    {
        float32_t const *p_tw1 = &S->rearranged_twiddle_stride1[
                                 S->rearranged_twiddle_tab_stride1_arr[stage]];
        float32_t const *p_tw2 = &S->rearranged_twiddle_stride2[
                                 S->rearranged_twiddle_tab_stride2_arr[stage]];
        float32_t const *p_tw3 = &S->rearranged_twiddle_stride3[
                                 S->rearranged_twiddle_tab_stride3_arr[stage]];
        float32_t *inA = pSrc + CMPLX_DIM * i * n1;
        float32_t *inB = inA + n2 * CMPLX_DIM;
        /* ... butterfly loop ... */
    }
    n1 = n2; n2 >>= 2u; iter <<= 2; stage++;
}
```
After:
```c
for (int k = fftLen / 4u; k > 1; k >>= 2)
{
    float32_t const *p_tw1 = &S->rearranged_twiddle_stride1[
                             S->rearranged_twiddle_tab_stride1_arr[stage]];
    float32_t const *p_tw2 = &S->rearranged_twiddle_stride2[
                             S->rearranged_twiddle_tab_stride2_arr[stage]];
    float32_t const *p_tw3 = &S->rearranged_twiddle_stride3[
                             S->rearranged_twiddle_tab_stride3_arr[stage]];
    float32_t *pBase = pSrc;
    for (int i = 0; i < iter; i++)
    {
        float32_t *inA = pBase;
        float32_t *inB = inA + n2 * CMPLX_DIM;
        /* ... butterfly loop ... */
        pBase += CMPLX_DIM * n1;
    }
    n1 = n2; n2 >>= 2u; iter <<= 2; stage++;
}
```

### CMSIS-DSP 29a69f56 2020-09-15 · `Source/MatrixFunctions/arm_mat_scale_f16.c` · `arm_mat_scale_f16`
Signal: a vectorized loop that passes the same scalar operand to a vector-by-scalar intrinsic on every iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/29a69f56 (Apache-2.0)
Before:
```c
f16x8_t vecIn, vecOut;
blkCnt = numSamples >> 3;
while (blkCnt > 0U)
{
    vecIn = vld1q(pInVec);
    pInVec += 8;
    vecOut = vmulq(vecIn, scale);
    vst1q(pOut, vecOut);
    pOut += 8;
    blkCnt--;
}
```
After:
```c
f16x8_t vecIn, vecOut, vecScale;
vecScale = vdupq_n_f16(scale);
blkCnt = numSamples >> 3;
while (blkCnt > 0U)
{
    vecIn = vld1q(pInVec);
    pInVec += 8;
    vecOut = vmulq_f16(vecIn, vecScale);
    vst1q(pOut, vecOut);
    pOut += 8;
    blkCnt--;
}
```

## cmsisdsp-016 — Choose a fixed-point intermediate format that stays in 32-bit registers

### Generic form
Before:
```text
function log2_frac(x):                       // x in [1, 2) as 1.31 in a 64-bit variable
    y = 0; step = 2 ** 31                    // result as 0.32, also 64-bit
    for k in 0..20:
        x = floor(x * x / 2 ** 31)           // 64 x 64-bit product
        if x >= 2 ** 32:
            x = floor(x / 2)
            y += step
        step = step / 2
    return floor(y / 2 ** 6)                 // shift back down to 0.26
```
After:
```text
function log2_frac(x):                       // x in [1, 2) as 2.30: fits in 32 bits, one bit of headroom
    y = 0; step = 2 ** 25                    // result directly as 0.26
    for k in 0..20:
        x = floor(x * x / 2 ** 30)           // 32 x 32 -> high part
        if x >= 2 ** 31:
            x = floor(x / 2)
            y += step
        step = step / 2
    return y
// for CPUs with 32-bit registers. On a 64-bit CPU: 1.14x, and 0.61x where the compiler vectorises both
// the narrower x loses one low bit per step: check the error over the whole input range
```

### CMSIS-DSP 99dc566e 2021-09-22 · `Source/FastMathFunctions/arm_vlog_q31.c` · `arm_scalar_log_q31`
Signal: a fixed-point routine that holds loop state and intermediate results in 64-bit variables even though only a single multiply per step actually needs a wide product.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/99dc566e (Apache-2.0)
Before:
```c
uint32_t inc = LOQ_Q31_Q32_HALF;   /* 0.5 in q32 */
uint64_t x;
uint32_t y = 0;                    /* q32 */
int64_t tmp;
for(i = 0; i < LOG_Q31_ACCURACY ; i++)
{
   x = ((x*x) + LOQ_Q31_Q30_HALF) >> (LOG_Q31_ACCURACY - 1);
   if (x >= LOQ_Q31_THRESHOLD) { y += inc; x = x >> 1; }
   inc = inc >> 1;
}
tmp = y - ((int64_t)normalization << (LOG_Q31_ACCURACY + 1));
tmp = (tmp>>LOG_Q31_INTEGER_PART) * (int64_t)LOG_Q31_INVLOG2EXP;
y = tmp >> 32;
```
After:
```c
uint32_t inc = LOQ_Q31_Q32_HALF >> (LOG_Q31_INTEGER_PART + 1);  /* 0.5 in q26 */
uint32_t x;
uint32_t y = 0;                    /* q26 */
int32_t tmp;
for(i = 0; i < LOG_Q31_ACCURACY ; i++)
{
   x = ((int64_t)x*x) >> (LOG_Q31_ACCURACY - 1);
   if (x >= LOQ_Q31_THRESHOLD) { y += inc; x = x >> 1; }
   inc = inc >> 1;
}
tmp = (int32_t)y - (normalization << (LOG_Q31_ACCURACY - LOG_Q31_INTEGER_PART));
y = ((int64_t)tmp * LOG_Q31_INVLOG2EXP) >> 31;
```

## cmsisdsp-017 — Inline single-element calls to block-processing routines as scalar operations

### Generic form
Before:
```text
function step(state, x):
    state.v = x
    negate_block(state, state, 1)            // call, loop set-up and tail handling for one value
    return state.v
```
After:
```text
function step(state, x):
    state.v = if x == -32768 then 32767 else -x       // the same saturating rule, inline
    return state.v
// 5.9x, or 36x where the inline form lets the caller's loop vectorise
```

### CMSIS-DSP da2a055e 2022-07-28 · `Source/FastMathFunctions/arm_atan2_q15.c` · `arm_atan_q15`
Signal: a call to an array-processing helper with a length argument of 1, passing the address of a scalar local as both input and output.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/da2a055e (Apache-2.0)
Before:
```c
if (y<0)
{
  arm_negate_q15(&y,&y,1);
  sign=1-sign;
}
/* ... */
arm_divide_q15(y,x,&ratio,&shift);
arm_shift_q15(&ratio,shift,&ratio,1);
res = arm_atan_limited_q15(ratio);
```
After:
```c
if (y<0)
{
#if defined (ARM_MATH_DSP)
  y = __QSUB16(0, y);
#else
  y = (y == (q15_t) 0x8000) ? (q15_t) 0x7fff : -y;
#endif
  sign=1-sign;
}
/* ... */
arm_divide_q15(y,x,&ratio,&shift);
if (shift >=0)
   ratio = __SSAT(((q31_t) ratio << shift), 16);
else
   ratio = (ratio >> -shift);
res = arm_atan_limited_q15(ratio);
```

## cmsisdsp-018 — Structure constant tables so the linker keeps only the sizes used

### Generic form
Before:
```text
function make_transform(size):
    if size == 64:
        return {size: 64, table: TABLE_64}
    if size == 1024:
        return {size: 1024, table: TABLE_1024}
    if size == 4096:
        return {size: 4096, table: TABLE_4096}   // named here: all tables end up in every program
    return none
```
After:
```text
function make_transform_64():
    return {size: 64, table: TABLE_64}
function make_transform_1024():
    return {size: 1024, table: TABLE_1024}
function make_transform_4096():
    return {size: 4096, table: TABLE_4096}
function make_transform(size):           // only for programs that learn the size while they run
    if size == 64:
        return make_transform_64()
    if size == 1024:
        return make_transform_1024()
    if size == 4096:
        return make_transform_4096()
    return none
// computed for a program that uses 64 points, tables of 8 bytes for each point: 0.5 instead of 41 KB
// the linker must be told to drop what nobody names (a section for each function and table)
```

### CMSIS-DSP 1d9e38ad 2023-03-15 · `Source/TransformFunctions/arm_cfft_init_f32.c` · `arm_cfft_init_f32`
Signal: a single init or factory function that switches on a size or mode argument and assigns pointers to a different large constant table in each case, so all tables are referenced from one function.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/1d9e38ad (Apache-2.0)
Before:
```c
arm_status arm_cfft_init_f32(arm_cfft_instance_f32 *S, uint16_t fftLen)
{
    S->fftLen = fftLen;
    switch (S->fftLen) {
#if !defined(ARM_DSP_CONFIG_TABLES) || defined(ARM_ALL_FFT_TABLES) || (defined(ARM_TABLE_BITREVIDX_FXT_4096) && defined(ARM_TABLE_TWIDDLECOEF_F32_4096))
    case 4096U:
        S->bitRevLength = ARMBITREVINDEXTABLE_FIXED_4096_TABLE_LENGTH;
        S->pBitRevTable = (uint16_t *)armBitRevIndexTable_fixed_4096;
        S->pTwiddle = (float32_t *)twiddleCoef_4096;
        status = arm_cfft_radix4by2_rearrange_twiddles_f32(S, 1);
        break;
#endif
    /* ... one case per size 2048 .. 16, each referencing its tables ... */
    }
    return status;
}
```
After:
```c
#define CFFTINIT_F32(LEN,LENTWIDDLE)                                \
arm_status arm_cfft_init_##LEN##_f32(arm_cfft_instance_f32 *S)      \
{                                                                   \
    S->fftLen = LEN;                                                \
    S->bitRevLength = ARMBITREVINDEXTABLE_FIXED_##LEN##_TABLE_LENGTH;\
    S->pBitRevTable = (uint16_t *)armBitRevIndexTable_fixed_##LEN;  \
    S->pTwiddle = (float32_t *)twiddleCoef_##LEN;                   \
    return arm_cfft_radix4by2_rearrange_twiddles_##LENTWIDDLE##_f32(S); \
}

CFFTINIT_F32(4096,4096);
CFFTINIT_F32(2048,1024);
CFFTINIT_F32(1024,1024);
/* ... one function per size ... */
```

### CMSIS-DSP 080b994d 2019-05-20 · `Source/TransformFunctions/arm_rfft_fast_init_f32.c` · `arm_rfft_fast_init_f32`
Signal: an init or dispatch function whose switch over supported sizes references a large constant table for every size, so all tables are linked in even when one size is used.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/080b994d (Apache-2.0)
Before:
```c
extern const float32_t twiddleCoef_16[32];
/* ... one extern per size, all always defined ... */
extern const float32_t twiddleCoef_4096[8192];

switch (fftLen) {
case 4096U: fptr = arm_rfft_4096_fast_init_f32; break;
case 2048U: fptr = arm_rfft_2048_fast_init_f32; break;
/* ... */
case 32U:   fptr = arm_rfft_32_fast_init_f32;   break;
default: return ARM_MATH_ARGUMENT_ERROR;
}
```
After:
```c
#if !defined(ARM_DSP_CONFIG_TABLES) || defined(ARM_ALL_FFT_TABLES) || defined(ARM_TABLE_TWIDDLECOEF_F32_16)
  extern const float32_t twiddleCoef_16[32];
#endif
/* ... same guard for every table ... */

switch (fftLen) {
#if !defined(ARM_DSP_CONFIG_TABLES) || defined(ARM_ALL_FFT_TABLES) || \
    (defined(ARM_TABLE_TWIDDLECOEF_F32_2048) && defined(ARM_TABLE_BITREVIDX_FLT_2048) && \
     defined(ARM_TABLE_TWIDDLECOEF_RFFT_F32_4096))
case 4096U: fptr = arm_rfft_4096_fast_init_f32; break;
#endif
/* ... each case guarded by the tables it needs ... */
default: return ARM_MATH_ARGUMENT_ERROR;
}
```

## cmsisdsp-020 — Process several matrix rows per pass in a matrix-vector product

### Generic form
Before:
```text
function multiply(m, x, y):                  // row-major, len(x) a multiple of 8
    for r in 0..len(y):
        acc = 8 lanes of 0
        for j in 0..len(x) step 8:
            acc += load 8 lanes of m[r] at j * load 8 lanes of x at j
        y[r] = sum of the lanes of acc
```
After:
```text
function multiply(m, x, y):
    r = 0
    while r + 4 <= len(y):
        a0 = a1 = a2 = a3 = 8 lanes of 0
        for j in 0..len(x) step 8:
            v = load 8 lanes of x at j       // one load for four rows
            a0 += load 8 lanes of m[r] at j * v
            a1 += load 8 lanes of m[r + 1] at j * v
            a2 += load 8 lanes of m[r + 2] at j * v
            a3 += load 8 lanes of m[r + 3] at j * v
        y[r .. r + 4] = lane sums of a0, a1, a2, a3
        r += 4
    finish rows r..len(y) one at a time as before
// 1.2-1.3x for 8 x 64, 1.4x for 64 x 256, 2x for 256 x 2,048
// part of the gain is four independent sums: one row with four accumulators gets that too
```

### CMSIS-DSP 8268b079 2020-07-08 · `Source/MatrixFunctions/arm_mat_vec_mult_f32.c` · `arm_mat_vec_mult_f32`
Signal: a matrix-vector product loop computing one scalar multiply-add per element, re-reading the vector element for each row.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/8268b079 (Apache-2.0)
Before:
```c
while (row > 0) {
    pInVec = pVec;
    float32_t sum1 = 0.0f, sum2 = 0.0f, sum3 = 0.0f, sum4 = 0.0f;
    colCnt = numCols;
    pInA1 = pSrcA + i;
    pInA2 = pInA1 + numCols; pInA3 = pInA2 + numCols; pInA4 = pInA3 + numCols;
    while (colCnt > 0u) {
        vecData = *(pInVec)++;
        sum1 += *(pInA1)++ * vecData;
        sum2 += *(pInA2)++ * vecData;
        sum3 += *(pInA3)++ * vecData;
        sum4 += *(pInA4)++ * vecData;
        colCnt--;
    }
    *px++ = sum1; *px++ = sum2; *px++ = sum3; *px++ = sum4;
    i = i + numCols * 4;
    row--;
}
```
After:
```c
while (row >= 4)
{
    acc0 = acc1 = acc2 = acc3 = vdupq_n_f32(0.0f);
    blkCnt = numCols >> 2;
    while (blkCnt > 0U)
    {
        vecIn = vld1q(pInVec); pInVec += 4;
        vecA = vld1q(pSrcA0Vec); pSrcA0Vec += 4; acc0 = vfmaq(acc0, vecIn, vecA);
        vecA = vld1q(pSrcA1Vec); pSrcA1Vec += 4; acc1 = vfmaq(acc1, vecIn, vecA);
        vecA = vld1q(pSrcA2Vec); pSrcA2Vec += 4; acc2 = vfmaq(acc2, vecIn, vecA);
        vecA = vld1q(pSrcA3Vec); pSrcA3Vec += 4; acc3 = vfmaq(acc3, vecIn, vecA);
        blkCnt--;
    }
    /* predicated tail with vctp32q / vldrwq_z_f32 */
    *px++ = vecAddAcrossF32Mve(acc0);
    *px++ = vecAddAcrossF32Mve(acc1);
    *px++ = vecAddAcrossF32Mve(acc2);
    *px++ = vecAddAcrossF32Mve(acc3);
    pSrcA += numCols * 4;
    row -= 4;
}
```

### CMSIS-DSP b7c214ce 2025-06-12 · `Source/MatrixFunctions/_arm_mat_vec_mult_neon.c` · `arm_mat_vec_mult_f32`
Signal: a matrix-vector multiply that walks four rows in a scalar loop, multiplying one matrix element by one vector element per step into scalar accumulators.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/b7c214ce (Apache-2.0)
Before:
```c
while (row > 0) {
    float32_t sum1 = 0.0f, sum2 = 0.0f, sum3 = 0.0f, sum4 = 0.0f;
    pInVec = pVec;
    pInA1 = pSrcA + i;
    pInA2 = pInA1 + numCols; pInA3 = pInA2 + numCols; pInA4 = pInA3 + numCols;
    colCnt = numCols;
    while (colCnt > 0u) {
        vecData = *(pInVec)++;
        sum1 += *(pInA1)++ * vecData;
        sum2 += *(pInA2)++ * vecData;
        sum3 += *(pInA3)++ * vecData;
        sum4 += *(pInA4)++ * vecData;
        colCnt--;
    }
    *px++ = sum1; *px++ = sum2; *px++ = sum3; *px++ = sum4;
    i = i + numCols * 4;
    row--;
}
```
After:
```c
while (row >= 4) {
    acc0 = acc1 = acc2 = acc3 = vdupq_n_f32(0.0f);
    blkCnt = numCols >> 2;
    while (blkCnt > 0U) {
        vecIn = vld1q_f32(pInVec); pInVec += 4;
        vecA0 = vld1q_f32(pSrcA0); pSrcA0 += 4;
        vecA1 = vld1q_f32(pSrcA1); pSrcA1 += 4;
        vecA2 = vld1q_f32(pSrcA2); pSrcA2 += 4;
        vecA3 = vld1q_f32(pSrcA3); pSrcA3 += 4;
        acc0 = vfmaq_f32(acc0, vecIn, vecA0);
        acc1 = vfmaq_f32(acc1, vecIn, vecA1);
        acc2 = vfmaq_f32(acc2, vecIn, vecA2);
        acc3 = vfmaq_f32(acc3, vecIn, vecA3);
        blkCnt--;
    }
    sum0 = vpadds_f32(vpadd_f32(vget_low_f32(acc0), vget_high_f32(acc0)));
    /* ... sum1..sum3, then scalar tail for numCols & 3 */
    *pDstVec++ = sum0; /* ... */
    pSrcA += numCols * 4;
    row -= 4;
}
```

## cmsisdsp-021 — Vectorize FIR across output samples with broadcast scalar coefficients

### Generic form
Before:
```text
# rev = reversed taps, x starts taps-1 samples early
for i in 0..n:
    out[i] = sum(x[i + t] * rev[t] for t in 0..taps)
```
After:
```text
for i in 0..n step LANES:               # lanes are outputs
    acc = 0
    for t in 0..taps:
        acc += load(x + i + t) * broadcast(rev[t])
    store(out + i, acc)
```

### CMSIS-DSP ecf95257 2019-11-13 · `Source/FilteringFunctions/arm_fir_f32.c` · `arm_fir_f32`
Signal: A FIR loop that computes one output at a time as a scalar dot product of the coefficient array with a sliding window of the delay line.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/ecf95257 (Apache-2.0)
Before:
```c
while (blkCnt > 0U)
{
  *pStateCurnt++ = *pSrc++;
  acc0 = 0.0f;
  px = pState;
  pb = pCoeffs;
  i = numTaps;
  do
  {
    acc0 += *px++ * *pb++;
    i--;
  } while (i > 0U);
  *pDst++ = acc0;
  pState = pState + 1U;
  blkCnt--;
}
```
After:
```c
blkCnt = blockSize >> 2;
while (blkCnt > 0U)                       /* 4 outputs per iteration */
{
  const float32_t *pCoeffsCur = pCoeffs;
  c0 = *pCoeffsCur++; c1 = *pCoeffsCur++; /* ... */ c7 = *pCoeffsCur++;
  vst1q(pStateCur, vld1q(pTempSrc)); pStateCur += 4; pTempSrc += 4;

  vecAcc0 = vmulq(vld1q(pSamples), c0);
  vecAcc0 = vfmaq(vecAcc0, vld1q(&pSamples[1]), c1);
  vecAcc0 = vfmaq(vecAcc0, vld1q(&pSamples[2]), c2);
  /* ... taps 3..6 ... */
  vecAcc0 = vfmaq(vecAcc0, vld1q(&pSamples[7]), c7);
  pSamples += 8;

  numCnt = ((int32_t)numTaps - 8) / 8;
  for (i = 0; i < numCnt; i++) {
    c0 = *pCoeffsCur++; /* ... */ c7 = *pCoeffsCur++;
    vecAcc0 = vfmaq(vecAcc0, vld1q(pSamples), c0);
    /* ... */
    vecAcc0 = vfmaq(vecAcc0, vld1q(&pSamples[7]), c7);
    pSamples += 8;
  }
  /* ... remaining (numTaps - 8) & 7 taps ... */
  vst1q(pOutput, vecAcc0); pOutput += 4;
  pSamples = pSamples - numTaps + 4;
  blkCnt--;
}
```

### CMSIS-DSP 7c55ae80 2020-08-04 · `Source/FilteringFunctions/arm_fir_f16.c` · `arm_fir_f16`
Signal: an FIR loop that computes each output sample with an inner scalar multiply-accumulate over all taps.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/7c55ae80 (Apache-2.0)
Before:
```c
while (blkCnt > 0U)
{
    *pStateCurnt++ = *pSrc++;
    acc0 = 0.0f;
    px = pState;
    pb = pCoeffs;
    i = numTaps;
    while (i > 0U)
    {
        acc0 += *px++ * *pb++;
        i--;
    }
    *pDst++ = acc0;
    pState = pState + 1U;
    blkCnt--;
}
```
After:
```c
blkCnt = blockSize >> 3;
while (blkCnt > 0)
{
    vst1q(pStateCur, vld1q(pTempSrc));     /* append 8 new samples to history */
    pStateCur += 8; pTempSrc += 8;
    vecAcc0 = vdupq_n_f16(0.0f16);
    for (int i = 0; i < NB_TAPS; i++) {
        vecIn0 = vld1q(&pSamples[i]);
        vecAcc0 = vfmaq(vecAcc0, vecIn0, c[i]);
    }
    vst1q(pOutput, vecAcc0);
    pOutput += 8; pSamples += 8;
    blkCnt--;
}
```

## cmsisdsp-022 — Gather strided polyphase coefficients to vectorize interpolating filters

### Generic form
Before:
```text
function interpolate(state, coef, phases, taps, out):     // coef[p + k * phases]
    for p in 0..phases:
        s = 0
        for k in 0..taps: s += state[k] * coef[p + k * phases]    // stride defeats vector loads
        out[p] = s
```
After:
```text
function rearrange(coef, phases, taps):      // once, at construction
    by_phase = []
    for p in 0..phases:
        for k in 0..taps: append(by_phase, coef[p + k * phases])
    return by_phase
function interpolate(state, by_phase, phases, taps, out):  // taps is a multiple of 8
    for p in 0..phases:
        s = fill(8, 0)
        for k in 0..taps step 8:
            s = mul_add(load(state, k, 8), load(by_phase, p * taps + k, 8), s)
        out[p] = sum_lanes(s)
// 3.2x for 8 taps, 7-10x for 16 to 32 taps
// gathering coef[p + k * phases] with an 8-lane gather needs no second table, but gives only 1.3-1.5x
// floating-point sums are added in another order: the last bits differ
```

### CMSIS-DSP c0a597a5 2020-01-16 · `Source/FilteringFunctions/arm_fir_interpolate_f32.c` · `arm_fir_interpolate2_f32_mve`
Signal: an upsampling FIR inner loop that multiplies contiguous state samples by coefficients read through a pointer advanced by the interpolation factor each tap, producing one output phase at a time.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/c0a597a5 (Apache-2.0)
Before:
```c
while (blkCnt > 0U) {
  *pStateCur++ = *pSrc++;
  j = 1U;
  i = S->L;
  while (i > 0U) {
    sum0 = 0.0f;
    ptr1 = pState;
    ptr2 = pCoeffs + (S->L - j);
    tapCnt = phaseLen;
    while (tapCnt > 0U) {
      sum0 += *ptr1++ * *ptr2;
      ptr2 += S->L;           /* skip zero-stuffed taps */
      tapCnt--;
    }
    *pDst++ = sum0;
    j++; i--;
  }
  pState = pState + 1;
  blkCnt--;
}
```
After:
```c
uint32_t   strides[4] = { 0, 1 * 2, 2 * 2, 3 * 2 };
uint32x4_t vec_strides0 = *(uint32x4_t *) strides;
uint32x4_t vec_strides1 = vec_strides0 + 1;
while (blkCnt > 0U) {
    *pStateCurnt++ = *pSrc++;
    ptr1 = pState; ptr2 = pCoeffs;
    acc0 = vdupq_n_f32(0.0f); acc1 = vdupq_n_f32(0.0f);
    tapCnt = phaseLen >> 2;
    while (tapCnt > 0U) {
        f32x4_t vecState = vldrwq_f32(ptr1);
        f32x4_t vecCoef  = vldrwq_gather_shifted_offset_f32(ptr2, vec_strides1);
        acc1 = vfmaq_f32(acc1, vecState, vecCoef);
        vecCoef = vldrwq_gather_shifted_offset_f32(ptr2, vec_strides0);
        acc0 = vfmaq_f32(acc0, vecState, vecCoef);
        ptr2 += 4 * 2; ptr1 += 4;
        tapCnt--;
    }
    /* predicated tail with vctp32q(phaseLen & 3) */
    *pDst++ = vecAddAcrossF32Mve(acc1);
    *pDst++ = vecAddAcrossF32Mve(acc0);
    pState = pState + 1;
    blkCnt--;
}
```

## cmsisdsp-023 — Use widening multiply-accumulate-across-lanes for fixed-point dot products

### Generic form
Before:
```text
function dot(a, b):                          // signed 16-bit inputs, 64-bit sum
    sum = int64(0)
    for i in 0..len(a): sum += int64(a[i]) * b[i]
    return sum
```
After:
```text
function dot(a, b):
    acc = 4 lanes of int64(0)
    i = 0
    while i + 16 <= len(a):
        p = multiply 16 lanes of a and b at i, add neighbours    // 8 lanes of int32
        acc += widen(low 4 lanes of p) + widen(high 4 lanes of p)
        i += 16
    sum = sum of the lanes of acc
    while i < len(a):
        sum += int64(a[i]) * b[i]
        i += 1
    return sum
// 5-11x for 64 to 4,096 values; 1.3-2.2x where the compiler already vectorises with 512-bit registers
// about 15 values: 0.6-1.1x, only the tail runs
// two neighbouring products of -32768 * -32768 overflow the 32-bit lane: exclude -32768 on one side
```

### CMSIS-DSP 56a54033 2019-10-01 · `Source/BasicMathFunctions/arm_dot_prod_q15.c` · `arm_dot_prod_q15`
Signal: a fixed-point dot product loop that accumulates one or two 16-bit products per step into a 64-bit scalar.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/56a54033 (Apache-2.0)
Before:
```c
q63_t sum = 0;
blkCnt = blockSize >> 2U;
while (blkCnt > 0U) {
    sum = __SMLALD(read_q15x2_ia(&pSrcA), read_q15x2_ia(&pSrcB), sum);
    sum = __SMLALD(read_q15x2_ia(&pSrcA), read_q15x2_ia(&pSrcB), sum);
    blkCnt--;
}
blkCnt = blockSize % 0x4U;
while (blkCnt > 0U) {
    sum += (q63_t)((q31_t) *pSrcA++ * *pSrcB++);
    blkCnt--;
}
*result = sum;
```
After:
```c
q63_t sum = 0LL;
blkCnt = blockSize >> 3;
while (blkCnt > 0U) {
    vecA = vld1q(pSrcA);
    vecB = vld1q(pSrcB);
    sum = vmlaldavaq(sum, vecA, vecB);
    blkCnt--;
    pSrcA += 8;
    pSrcB += 8;
}
blkCnt = blockSize & 7;
if (blkCnt > 0U) {
    mve_pred16_t p0 = vctp16q(blkCnt);
    vecA = vld1q(pSrcA);
    vecB = vld1q(pSrcB);
    sum = vmlaldavaq_p(sum, vecA, vecB, p0);
}
*result = sum;
```

## cmsisdsp-025 — Replace the scalar remainder loop with one predicated vector operation

### Generic form
Before:
```text
i = 0; sum = zero_vector()
while i + W <= n:
  sum += load(x, i) * load(c, i);  i += W
s = sum_lanes(sum)
while i < n: s += x[i] * c[i];  i += 1   # up to W - 1 steps
```
After:
```text
i = 0; sum = zero_vector()
while i + W <= n:
  sum += load(x, i) * load(c, i);  i += W
if i < n:
  m = first_lanes(n - i)          # true in the first n - i lanes
  sum += masked_load(x, i, m) * masked_load(c, i, m)
s = sum_lanes(sum)
# lanes that are off load as 0 and must not fault; if the CPU
# has no masked load, x and c need W - 1 readable spare elements
```

### CMSIS-DSP 56a54033 2019-10-01 · `Source/BasicMathFunctions/arm_add_f32.c` · `arm_add_f32`
Signal: an elementwise loop over arrays that is unrolled by hand in scalar code and finished by a separate one-element-at-a-time remainder loop.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/56a54033 (Apache-2.0)
Before:
```c
blkCnt = blockSize >> 2U;
while (blkCnt > 0U) {
    *pDst++ = (*pSrcA++) + (*pSrcB++);
    *pDst++ = (*pSrcA++) + (*pSrcB++);
    *pDst++ = (*pSrcA++) + (*pSrcB++);
    *pDst++ = (*pSrcA++) + (*pSrcB++);
    blkCnt--;
}
blkCnt = blockSize % 0x4U;
while (blkCnt > 0U) {
    *pDst++ = (*pSrcA++) + (*pSrcB++);
    blkCnt--;
}
```
After:
```c
blkCnt = blockSize >> 2U;
while (blkCnt > 0U) {
    vec1 = vld1q(pSrcA);
    vec2 = vld1q(pSrcB);
    res = vaddq(vec1, vec2);
    vst1q(pDst, res);
    pSrcA += 4; pSrcB += 4; pDst += 4;
    blkCnt--;
}
blkCnt = blockSize & 0x3;
if (blkCnt > 0U) {
    mve_pred16_t p0 = vctp32q(blkCnt);
    vec1 = vld1q(pSrcA);
    vec2 = vld1q(pSrcB);
    vstrwq_p(pDst, vaddq(vec1, vec2), p0);
}
```

### CMSIS-DSP 64d43685 2020-02-04 · `Source/BasicMathFunctions/arm_and_u16.c` · `arm_and_u16`
Signal: a loop applying a bitwise operator to corresponding elements of two arrays one element at a time.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/64d43685 (Apache-2.0)
Before:
```c
void arm_and_q15(const q15_t *pSrcA, const q15_t *pSrcB, q15_t *pDst, uint32_t blockSize)
{
    uint32_t blkCnt = blockSize;
    while (blkCnt > 0U)
    {
        *pDst++ = (*pSrcA++) & (*pSrcB++);
        blkCnt--;
    }
}
```
After:
```c
void arm_and_u16(const uint16_t *pSrcA, const uint16_t *pSrcB, uint16_t *pDst, uint32_t blockSize)
{
    q15x8_t vecSrcA, vecSrcB;
    uint32_t blkCnt = blockSize >> 3;
    while (blkCnt > 0U)
    {
        vecSrcA = vld1q(pSrcA);
        vecSrcB = vld1q(pSrcB);
        vst1q(pDst, vandq_u16(vecSrcA, vecSrcB));
        pSrcA += 8; pSrcB += 8; pDst += 8;
        blkCnt--;
    }
    blkCnt = blockSize & 7;
    if (blkCnt > 0U)
    {
        mve_pred16_t p0 = vctp16q(blkCnt);
        vecSrcA = vld1q(pSrcA);
        vecSrcB = vld1q(pSrcB);
        vstrhq_p(pDst, vandq_u16(vecSrcA, vecSrcB), p0);
    }
}
```

## cmsisdsp-027 — Use native complex multiply instructions on interleaved data

### CMSIS-DSP 8fff9ebe 2020-11-06 · `Source/ComplexMathFunctions/arm_cmplx_mult_cmplx_f32.c` · `arm_cmplx_mult_cmplx_f32`
Signal: a complex vector multiply that de-interleaves real and imaginary parts into separate registers, computes ac-bd and ad+bc with four real multiplies, then re-interleaves for the store.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/8fff9ebe (Apache-2.0)
Before:
```c
blkCnt = blockSize >> 2;
while (blkCnt > 0U) {
    vecA = vld2q(pSrcA);          /* de-interleave re/im */
    vecB = vld2q(pSrcB);
    pSrcA += 8;  pSrcB += 8;
    vecDst.val[0] = vmulq(vecA.val[0], vecB.val[0]);
    vecDst.val[0] = vfmsq(vecDst.val[0], vecA.val[1], vecB.val[1]);
    vecDst.val[1] = vmulq(vecA.val[0], vecB.val[1]);
    vecDst.val[1] = vfmaq(vecDst.val[1], vecA.val[1], vecB.val[0]);
    vst2q(pDst, vecDst);
    pDst += 8;
    blkCnt--;
}
/* scalar tail: (a*c - b*d), (a*d + b*c) */
```
After:
```c
vecSrcA = vld1q(pSrcA); vecSrcB = vld1q(pSrcB);
pSrcA += 4; pSrcB += 4;
while (blkCnt > 0) {
    vec_acc = vcmulq(vecSrcA, vecSrcB);
    vecSrcC = vld1q(pSrcA);  pSrcA += 4;
    vec_acc = vcmlaq_rot90(vec_acc, vecSrcA, vecSrcB);
    vecSrcD = vld1q(pSrcB);  pSrcB += 4;
    vst1q(pDst, vec_acc);    pDst += 4;
    vec_acc = vcmulq(vecSrcC, vecSrcD);
    vecSrcA = vld1q(pSrcA);  pSrcA += 4;
    vec_acc = vcmlaq_rot90(vec_acc, vecSrcC, vecSrcD);
    vecSrcB = vld1q(pSrcB);  pSrcB += 4;
    vst1q(pDst, vec_acc);    pDst += 4;
    blkCnt--;
}
/* predicated tail with vcmulq_m / vcmlaq_rot90_m / vstrwq_p_f32 */
```

### CMSIS-DSP f81dccab 2021-02-17 · `Source/QuaternionMathFunctions/arm_quaternion_product_f32.c` · `arm_quaternion_product_f32`
Signal: a loop over an array of quaternions that calls a scalar per-quaternion product routine doing 16 multiplies and 12 additions on individual components.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/f81dccab (Apache-2.0)
Before:
```c
void arm_quaternion_product_f32(const float32_t *qa, const float32_t *qb,
                                float32_t *r, uint32_t nbQuaternions)
{
   for(uint32_t i=0; i < nbQuaternions; i++)
   {
     arm_quaternion_product_single_f32(qa, qb, r);  /* 16 mul + 12 add, scalar */
     qa += 4;
     qb += 4;
     r += 4;
   }
}
```
After:
```c
static uint32_t patternA[4] = { 0, 1, 0, 1 };
static uint32_t patternB[4] = { 3, 2, 3, 2 };
static uint32_t patternC[4] = { 3, 2, 1, 0 };
static float32_t   signA[4] = { -1, -1, 1, 1 };
uint32x4_t vecA = vld1q_u32(patternA), vecB = vld1q_u32(patternB), vecC = vld1q_u32(patternC);
f32x4_t vecSignA = vld1q_f32(signA);

while (nbQuaternions > 0U)
{
    f32x4_t vecTmpA, vecTmpB, vecAcc;
    vecTmpA = vldrwq_gather_shifted_offset_f32(qa, vecA);   /* a1 a2 a1 a2 */
    vecTmpB = vld1q(qb);                                    /* b1 b2 b3 b4 */
    vecAcc = vcmulq(vecTmpA, vecTmpB);
    vecAcc = vcmlaq_rot90(vecAcc, vecTmpA, vecTmpB);

    vecTmpA = vldrwq_gather_shifted_offset_f32(qa, vecB);   /* a4 a3 a4 a3 */
    vecTmpB = vldrwq_gather_shifted_offset_f32(qb, vecC);   /* b4 b3 b2 b1 */
    vecTmpB = vecTmpB * vecSignA;                           /* -b4 -b3 b2 b1 */
    vecAcc = vcmlaq_rot270(vecAcc, vecTmpA, vecTmpB);
    vecAcc = vcmlaq(vecAcc, vecTmpA, vecTmpB);
    vst1q_f32(qr, vecAcc);

    qa += 4; qb += 4; qr += 4;
    nbQuaternions--;
}
```

## cmsisdsp-028 — Vectorize transcendental functions instead of calling them per element

### Generic form
Before:
```text
for i in 0..n:
  table[i] = tonemap(pow(x[i], g))
```
After:
```text
// approximation: polynomial log and exp
for i in 0..n step 4:       // n padded to 4
  v = load4(x + i)
  p = exp2Poly4(g * log2Poly4(v))
  store4(table + i, tonemap4(p))
```

### Opus 7ee79b63 2018-11-29 · `dnn/nnet.c` · `exp8_approx`
Signal: a loop applying exp(), tanh() or a table-based sigmoid to each element of a float array one at a time.
Source: https://github.com/xiph/opus/commit/7ee79b63 (BSD-3-Clause)
Before:
```c
if (activation == ACTIVATION_SIGMOID) {
   for (i=0;i<N;i++)
      output[i] = sigmoid_approx(input[i]);
} else if (activation == ACTIVATION_TANH) {
   for (i=0;i<N;i++)
      output[i] = tansig_approx(input[i]);
} else if (activation == ACTIVATION_SOFTMAX) {
   for (i=0;i<N;i++) {
      output[i] = exp(input[i]);
      sum += output[i];
   }
}
```
After:
```c
static __m256 exp8_approx(__m256 X)
{
   X = _mm256_mul_ps(X, log2_E);
   X = _mm256_max_ps(min_in, _mm256_min_ps(max_in, X));
   XF = _mm256_floor_ps(X);
   I = _mm256_cvtps_epi32(XF);
   X = _mm256_sub_ps(X, XF);
   Y = _mm256_fmadd_ps(_mm256_fmadd_ps(_mm256_fmadd_ps(K3, X, K2), X, K1), X, K0);
   I = _mm256_slli_epi32(I, 23);
   Y = _mm256_castsi256_ps(_mm256_and_si256(mask, _mm256_add_epi32(I, _mm256_castps_si256(Y))));
   return Y;
}
static void vec_sigmoid(float *y, const float *x, int N)
{
    for (i=0;i<N-7;i+=8)
    {
        X = _mm256_loadu_ps(&x[i]);
        Y = exp8_approx(X);
        Y = _mm256_mul_ps(Y, _mm256_rcp_ps(_mm256_add_ps(Y, one)));
        _mm256_storeu_ps(&y[i], Y);
    }
    for (;i<N;i++) { float ex = celt_exp(x[i]); y[i] = ex/(ex+1); }
}
```

### CMSIS-DSP 8526741f 2019-10-15 · `Include/arm_vec_math.h` · `vexpq_f32`
Signal: a loop that calls the library exponential (or logarithm) function on every element of an array.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/8526741f (Apache-2.0)
Before:
```c
while (blkCnt > 0U) {
    *pDst++ = expf(*pSrc++);
    blkCnt--;
}
```
After:
```c
__STATIC_INLINE f32x4_t vexpq_f32(f32x4_t x)
{
    int32x4_t m = vcvtq_s32_f32(vmulq_n_f32(x, 1.4426950408f));
    f32x4_t val = vfmsq_f32(x, vcvtq_f32_s32(m), vdupq_n_f32(0.6931471805f));
    f32x4_t poly = vtaylor_polyq_f32(val, exp_tab);
    poly = (f32x4_t) (vqaddq_s32((q31x4_t) poly, vqshlq_n_s32(m, 23)));
    poly = vdupq_m(poly, 0.0f, vcmpltq_n_s32(m, -126));
    return poly;
}

while (blkCnt > 0U) {
    src = vld1q(pSrc);
    dst = vexpq_f32(src);
    vst1q(pDst, dst);
    pSrc += 4; pDst += 4;
    blkCnt--;
}
```

## cmsisdsp-029 — Convert floats to narrow fixed point with saturating narrowing into vector halves

### Generic form
Before:
```text
function to_fixed(x, out):                   // float to signed 16-bit, 1.0 = 32768
    for i in 0..len(x):
        out[i] = clamp(round_to_even(x[i] * 32768.0), -32768, 32767)
```
After:
```text
function to_fixed(x, out):
    i = 0
    while i + 16 <= len(x):
        lo = to_int32(8 lanes of x at i * 32768.0)          // rounds to even
        hi = to_int32(8 lanes of x at i + 8 * 32768.0)
        store at out[i]: narrow lo and hi to 16 bits, saturating, in order
        i += 16
    finish i..len(x) one value at a time as before
// 11-23x for 64 values, 25-53x for 4,096; 1.0-2.5x for 15, where only the tail runs
// inputs of 65,536.0 and more do not fit the 32-bit step and come out as -32768: limit them first
```

### CMSIS-DSP 8526741f 2019-10-15 · `Source/SupportFunctions/arm_float_to_q15.c` · `arm_float_to_q15`
Signal: a loop that converts each float to a short integer by multiplying by a scale, casting, and saturating one element at a time.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/8526741f (Apache-2.0)
Before:
```c
while (blkCnt > 0U) {
    *pDst++ = (q15_t) __SSAT((q31_t) (*pIn++ * 32768.0f), 16);
    blkCnt--;
}
```
After:
```c
float32_t maxQ = (float32_t) Q15_MAX;
blkCnt = blockSize >> 3;
while (blkCnt > 0U) {
    tmp = vld2q(pSrc);
    tmp.val[0] = vmulq(tmp.val[0], maxQ);
    tmp.val[1] = vmulq(tmp.val[1], maxQ);
    vecDst = vqmovnbq(vecDst, vcvtaq_s32_f32(tmp.val[0]));
    vecDst = vqmovntq(vecDst, vcvtaq_s32_f32(tmp.val[1]));
    vst1q(pDst, vecDst);
    blkCnt--;
    pDst += 8;
    pSrc += 8;
}
```

## cmsisdsp-030 — Vectorize argmax with per-lane running extrema and index vectors

### Generic form
Before:
```text
best = a[0]; at = 0
for i in 1..n:
    if a[i] < best:
        best = a[i]; at = i
```
After:
```text
// B lanes; n > 0 and a multiple of B; no NaN
acc = first B values of a
cur = [0, 1, ..., B-1]           // index type must hold n
idx = cur
for i in B..n step B:
    cur = cur + B                // every lane
    v = load(a + i)
    less = v < acc               // strict: keeps the earliest
    acc = select(less, v, acc)
    idx = select(less, cur, idx)
best = smallest lane of acc
at = smallest idx[k] among lanes with acc[k] == best
```

### CMSIS-DSP 6945b74f 2019-10-09 · `Source/StatisticsFunctions/arm_max_f32.c` · `arm_max_f32`
Signal: a loop that compares each element with a running maximum and conditionally updates both the maximum and its index inside a branch.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/6945b74f (Apache-2.0)
Before:
```c
out = *pSrc++;
outIndex = 0U;
blkCnt = (blockSize - 1U);
while (blkCnt > 0U) {
    maxVal = *pSrc++;
    if (out < maxVal) {
        out = maxVal;
        outIndex = blockSize - blkCnt;
    }
    blkCnt--;
}
*pResult = out;
*pIndex = outIndex;
```
After:
```c
indexVec = vidupq_wb_u32(&curIdx, 1);
curExtremIdxVec = vdupq_n_u32(0);
blkCnt = blockSize >> 2U;
while (blkCnt > 0U) {
    vecSrc = vldrwq_f32(pSrc);
    p0 = vcmpgeq(vecSrc, curExtremValVec);
    curExtremValVec = vpselq(vecSrc, curExtremValVec, p0);
    curExtremIdxVec = vpselq(indexVec, curExtremIdxVec, p0);
    indexVec = vidupq_wb_u32(&curIdx, 1);
    pSrc += 4;
    blkCnt--;
}
maxValue = vmaxnmvq(maxValue, curExtremValVec);
p0 = vcmpgeq(curExtremValVec, maxValue);
indexVec = vpselq(curExtremIdxVec, vdupq_n_u32(blockSize), p0);
idx = vminvq(idx, indexVec);
/* scalar tail loop */
```

### CMSIS-DSP f1bd948a 2021-04-22 · `Source/StatisticsFunctions/arm_absmax_f32.c` · `arm_absmax_f32`
Signal: a scalar loop over an array that computes an absolute value per element, compares it to a running maximum and records the element index inside an if-branch.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/f1bd948a (Apache-2.0)
Before:
```c
out = fabsf(*pSrc++);
outIndex = 0U;
blkCnt = (blockSize - 1U);
while (blkCnt > 0U)
{
    maxVal = fabsf(*pSrc++);
    if (out < maxVal)
    {
        out = maxVal;
        outIndex = blockSize - blkCnt;
    }
    blkCnt--;
}
*pResult = out;
*pIndex = outIndex;
```
After:
```c
f32x4_t curExtremValVec = vdupq_n_f32(F32_ABSMIN);
uint32x4_t curExtremIdxVec = vdupq_n_u32(0);
uint32_t curIdx = 0;
uint32x4_t indexVec = vidupq_wb_u32(&curIdx, 1);
do {
    mve_pred16_t p = vctp32q(blkSize);
    vecSrc = vldrwq_z_f32(pSrc, p);
    vecSrc = vabsq_m(vuninitializedq_f32(), vecSrc, p);
    p0 = vcmpgeq_m(vecSrc, curExtremValVec, p);
    curExtremValVec = vpselq(vecSrc, curExtremValVec, p0);
    curExtremIdxVec = vpselq(indexVec, curExtremIdxVec, p0);
    indexVec = vidupq_wb_u32(&curIdx, 1);
    blkSize -= 4; pSrc += 4;
} while (blkSize > 0);
maxValue = vmaxnmvq(maxValue, curExtremValVec);
p0 = vcmpgeq(curExtremValVec, maxValue);
indexVec = vpselq(curExtremIdxVec, vdupq_n_u32(blockSize), p0);
*pIndex = vminvq(blockSize, indexVec);
*pResult = maxValue;
```

## cmsisdsp-031 — Replace branchy clamp and absolute value with saturating or min/max instructions

### Generic form
Before:
```text
for i in 0..n:
    if x[i] < lo:      v = lo
    else if x[i] > hi: v = hi
    else:              v = x[i]
    if v == MIN:       out[i] = MAX   // -MIN does not fit
    else if v < 0:     out[i] = -v
    else:              out[i] = v
```
After:
```text
// signed integers, lo <= hi; every operation is lane-wise
for i in 0..n step LANES:             // the rest: masked or scalar
    v = min(max(load(x + i), lo), hi)
    neg = saturating_subtract(0, v)   // -MIN becomes MAX
    store(out + i, max(v, neg))
```

### CMSIS-DSP 68dd797c 2021-02-18 · `Source/BasicMathFunctions/arm_clip_f32.c` · `arm_clip_f32`
Signal: a per-sample loop that clamps values with an if/else-if chain comparing against an upper and a lower bound.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/68dd797c (Apache-2.0)
Before:
```c
for (uint32_t i = 0; i < numSamples; i++)
{
    if (pSrc[i] > high)
        pDst[i] = high;
    else if (pSrc[i] < low)
        pDst[i] = low;
    else
        pDst[i] = pSrc[i];
}
```
After:
```c
vecLow = vdupq_n_f32(low);
vecHigh = vdupq_n_f32(high);
curVec0 = vld1q(pSrc); pSrc += 4;
blkCnt = numSamples >> 3;
while (blkCnt--)
{
    curVec0 = vmaxnmq(curVec0, vecLow);
    curVec1 = vld1q(pSrc); pSrc += 4;
    curVec0 = vminnmq(curVec0, vecHigh);
    vst1q(pDst, curVec0); pDst += 4;
    curVec1 = vmaxnmq(curVec1, vecLow);
    curVec0 = vld1q(pSrc); pSrc += 4;
    curVec1 = vminnmq(curVec1, vecHigh);
    vst1q(pDst, curVec1); pDst += 4;
}
/* ... one more 4-wide block if needed ... */
if (blkCnt > 0)
{
    mve_pred16_t p0 = vctp32q(blkCnt & 3);
    curVec0 = vmaxnmq(curVec0, vecLow);
    curVec0 = vminnmq(curVec0, vecHigh);
    vstrwq_p(pDst, curVec0, p0);
}
```

### CMSIS-DSP 07a6ef53 2019-10-22 · `Source/BasicMathFunctions/arm_abs_q31.c` · `arm_abs_q31`
Signal: A loop computing the absolute value of each integer sample with a conditional and an explicit special case mapping the minimum integer to the maximum.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/07a6ef53 (Apache-2.0)
Before:
```c
blkCnt = blockSize;
while (blkCnt > 0U)
{
  in = *pSrc++;
  *pDst++ = (in > 0) ? in : ((in == INT32_MIN) ? INT32_MAX : -in);
  blkCnt--;
}
```
After:
```c
int32x4_t vec1, res;
blkCnt = blockSize >> 2U;
while (blkCnt > 0U)
{
  vec1 = vld1q_s32(pSrc);
  res = vqabsq_s32(vec1);
  vst1q_s32(pDst, res);
  pSrc += 4;
  pDst += 4;
  blkCnt--;
}
blkCnt = blockSize & 0x3;
while (blkCnt > 0U)
{
  in = *pSrc++;
  *pDst++ = (in > 0) ? in : ((in == INT32_MIN) ? INT32_MAX : -in);
  blkCnt--;
}
```

## cmsisdsp-032 — Load time-reversed operands with descending-offset gathers

### Generic form
Before:
```text
function convolve_at(x, h, e):               // e >= len(h) - 1
    sum = 0.0
    for k in 0..len(h): sum += x[e - k] * h[k]
    return sum
```
After:
```text
function convolve_at(x, h, e):
    acc = 8 lanes of 0.0
    k = 0
    while k + 8 <= len(h):
        v = reverse the lanes of (load 8 lanes from x at e - k - 7)
        acc += v * load 8 lanes from h at k
        k += 8
    sum = sum of the lanes of acc
    while k < len(h):
        sum += x[e - k] * h[k]
        k += 1
    return sum
// load and reverse: 1.8-2.3x with 8 taps, 4.5-6x with 32, 10x with 256
// a gather with offsets 0, -1 .. -7 instead: 1.0x, 1.5x and 2.2x on this processor
// float sums are added in another order: the last bits can differ
```

### CMSIS-DSP dc5477f8 2021-03-10 · `Source/FilteringFunctions/arm_levinson_durbin_f32.c` · `arm_levinson_durbin_f32`
Signal: a scalar loop accumulating two float sums a[i]*x[p-i] and a[i]*x[i+1] per iteration, one walking backward through the array.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/dc5477f8 (Apache-2.0)
Before:
```c
float32_t suma=0.0f, sumb=0.0f;
for(int i=0; i < p; i++)
{
   suma += a[i] * phi[p - i];
   sumb += a[i] * phi[i + 1];
}
k = (phi[p+1]-suma)/(phi[0] - sumb);
```
After:
```c
static const uint32_t revOffsetArray[4] = {3,2,1,0};
revOffset = vld1q(revOffsetArray);
vecSumA = vdupq_n_f32(0.0f);
vecSumB = vdupq_n_f32(0.0f);
pRevPhi = &phi[p-3]; pPhi = &phi[1]; pA = a;
i = 0;
blkCnt = p >> 2;
while(blkCnt > 0)
{
   vecA = vld1q(pA);      pA += 4;
   vecPhi = vld1q(pPhi);  pPhi += 4;
   vecRevPhi = vldrwq_gather_shifted_offset_f32(pRevPhi, revOffset);
   pRevPhi -= 4;
   vecSumA = vfmaq(vecSumA, vecA, vecRevPhi);
   vecSumB = vfmaq(vecSumB, vecA, vecPhi);
   i += 4; blkCnt--;
}
suma = vecAddAcrossF32Mve(vecSumA);
sumb = vecAddAcrossF32Mve(vecSumB);
blkCnt = p & 3;
while(blkCnt > 0)
{
   suma += a[i] * phi[p - i];
   sumb += a[i] * phi[i + 1];
   i++; blkCnt--;
}
k = (phi[p+1] - suma)/(phi[0] - sumb);
```

### CMSIS-DSP b1af1d47 2019-10-29 · `PrivateInclude/arm_vec_filtering.h` · `arm_conv_f32`
Signal: A convolution inner loop that multiplies a forward-walking pointer by a backward-walking pointer, one scalar product per iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/b1af1d47 (Apache-2.0)
Before:
```c
while (blkCnt > 0U)
{
  sum = 0.0f;
  k = srcBLen;
  while (k > 0U)
  {
    sum += *px++ * *py--;
    k--;
  }
  *pOut++ = sum;
  count++;
  px = pIn1 + count;
  py = pSrc2;
  blkCnt--;
}
```
After:
```c
uint32x4_t decrIdxVec = vddupq_u32(3, 1);      /* {3,2,1,0} */
/* two outputs per pass: acc0 at pX, acc1 at pX+1 */
acc0Vec = vdupq_n_f32(0.0f);
acc1Vec = vdupq_n_f32(0.0f);
k = count >> 2;
while (k > 0U)
{
  yVec = vldrwq_gather_shifted_offset_f32(pY, decrIdxVec);  /* reversed y */
  pY -= 4;
  xVec = vldrwq_f32(&pSrcX[1]);
  acc1Vec = vfmaq_f32(acc1Vec, xVec, yVec);
  xVec = vld1q(pSrcX);  pSrcX += 4;
  acc0Vec = vfmaq_f32(acc0Vec, xVec, yVec);
  k--;
}
/* ... predicated tail with vctp32q / vfmaq_m_f32 ... */
acc0 = vecAddAcrossF32Mve(acc0Vec);
acc1 = vecAddAcrossF32Mve(acc1Vec);
```

## cmsisdsp-033 — Vectorize mirrored-index loops pairing element k with element N-k

### Generic form
Before:
```text
for k in 0..n:                               // a has 2 * n values
    out[k] = (a[k] + a[2 * n - 1 - k]) * w[k]
```
After:
```text
k = 0
while k + 8 <= n:
    front = load(a, k, 8)
    back = reverse(load(a, 2 * n - 8 - k, 8))    // contiguous load, one shuffle
    store(out, k, mul(add(front, back), load(w, k, 8)))
    k += 8
while k < n:
    out[k] = (a[k] + a[2 * n - 1 - k]) * w[k]
    k += 1
// 2-2.2x for 16 pairs, 6.4-6.9x for 1,024. A gather with falling offsets gives only 1.2-1.8x
// in place, stop the vector loop before front and back overlap in the middle
```

### CMSIS-DSP c21c54f8 2020-01-15 · `Source/TransformFunctions/arm_rfft_fast_f32.c` · `merge_rfft_f32`
Signal: a loop with a forward pointer and a backward pointer into a complex spectrum that computes 0.5*(A + conj(B) + tw*(A - conj(B))) with scalar float operations, one complex bin per iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/c21c54f8 (Apache-2.0)
Before:
```c
while (k > 0U) {
   xBI = pB[1]; xBR = pB[0];
   xAR = pA[0]; xAI = pA[1];
   twR = *pCoeff++; twI = *pCoeff++;
   t1a = xAR - xBR;
   t1b = xAI + xBI;
   r = twR * t1a; s = twI * t1b;
   t = twI * t1a; u = twR * t1b;
   *pOut++ = 0.5f * (xAR + xBR - r - s);
   *pOut++ = 0.5f * (xAI - xBI + t - u);
   pA += 2; pB -= 2;
   k--;
}
```
After:
```c
vecStridesFwd  = vidupq_u32(0, 2);
vecStridesBkwd = -vecStridesFwd;
blockCnt = k >> 2;
while (blockCnt > 0) {
   xA = vld2q_f32(pA); pA += 8;
   xB.val[0] = vldrwq_gather_shifted_offset_f32(pB, vecStridesBkwd);
   xB.val[1] = vldrwq_gather_shifted_offset_f32(&pB[1], vecStridesBkwd);
   xB.val[1] = vnegq_f32(xB.val[1]);
   pB -= 8;
   tw = vld2q_f32(pCoeff); tw.val[1] = vnegq_f32(tw.val[1]); pCoeff += 8;
   tmp1.val[0] = vaddq_f32(xA.val[0], xB.val[0]);
   tmp1.val[1] = vaddq_f32(xA.val[1], xB.val[1]);
   tmp2.val[0] = vsubq_f32(xB.val[0], xA.val[0]);
   tmp2.val[1] = vsubq_f32(xB.val[1], xA.val[1]);
   res.val[0] = vfmsq(vmulq(tw.val[0], tmp2.val[0]), tw.val[1], tmp2.val[1]);
   res.val[1] = vfmaq(vmulq(tw.val[0], tmp2.val[1]), tw.val[1], tmp2.val[0]);
   res.val[0] = vmulq_n_f32(vaddq_f32(res.val[0], tmp1.val[0]), 0.5f);
   res.val[1] = vmulq_n_f32(vaddq_f32(res.val[1], tmp1.val[1]), 0.5f);
   vst2q_f32(pOut, res); pOut += 8;
   blockCnt--;
}
blockCnt = k & 3;
while (blockCnt > 0) { /* original scalar body */ }
```

### CMSIS-DSP 4ba79c27 2021-03-10 · `Source/FilteringFunctions/arm_levinson_durbin_f16.c` · `arm_levinson_durbin_f16`
Signal: a loop that walks inward from both ends of an array, computing x = a[j] - k*a[p-1-j] and y = a[p-1-j] - k*a[j] and writing both back, one pair per iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/4ba79c27 (Apache-2.0)
Before:
```c
nb = p >> 1;
j=0;
for(int i =0;i < nb ; i++)
{
    float16_t x,y;
    x=a[j] - k * a[p-1-j];
    y=a[p-1-j] - k * a[j];
    a[j] = x;
    a[p-1-j] = y;
    j++;
}
```
After:
```c
static uint16_t orgOffsetArray[8]={0,1,2,3,-1,-2,-3,-4};
static const uint16_t offsetIncArray[8]={4,4,4,4,-4,-4,-4,-4};
offset = vld1q(orgOffsetArray);
vecTmp = vdupq_n_u16(p);
offset = vaddq_m_u16(offset, offset, vecTmp, LANE4567_MASK); /* back half -> p-1-j... */
offsetInc = vld1q(offsetIncArray);

nb = p >> 3;
j=0;
for(int i = 0; i < nb ; i++)
{
    uint64_t tmpa,tmpb;
    vecA = vldrhq_gather_shifted_offset_f16(a, offset);
    /* swap 64-bit halves to pair each element with its mirror */
    tmpa = vgetq_lane_u64((uint64x2_t)vecA,0);
    tmpb = vgetq_lane_u64((uint64x2_t)vecA,1);
    vecRevA = (f16x8_t) vsetq_lane_u64(tmpb,(uint64x2_t)vecRevA,0);
    vecRevA = (f16x8_t) vsetq_lane_u64(tmpa,(uint64x2_t)vecRevA,1);
    tmp = vsubq(vecA, vmulq_n_f16(vecRevA, k));
    vstrhq_scatter_shifted_offset_f16(a, offset, tmp);
    offset = vaddq(offset, offsetInc);
    j+=4;
}
/* ... scalar pairs for the p & 7 remainder ... */
```

## cmsisdsp-034 — Break IIR recurrences by precomputing look-ahead or cross-stage coefficients

### Generic form
Before:
```text
for i in 0..n:
    y = b0*x[i] + s1
    s1 = s2 + b1*x[i] - a1*y
    s2 = b2*x[i] - a2*y
    out[i] = y
```
After:
```text
# setup: C[j] = the 8 outputs caused by a unit in input j (j < 8),
#        in s1 (j = 8) or in s2 (j = 9)
for i in 0..n step 8:
    y = C[8]*broadcast(s1) + C[9]*broadcast(s2)
    for j in 0..8: y += C[j] * broadcast(x[i + j])
    s1 = b2*x[i+6] - a2*y[6] + b1*x[i+7] - a1*y[7]
    s2 = b2*x[i+7] - a2*y[7]
    store(out + i, y)
```

### CMSIS-DSP ea8a5b28 2019-11-26 · `Source/FilteringFunctions/arm_biquad_cascade_df1_f32.c` · `arm_biquad_cascade_df1_f32`
Signal: An IIR filter loop that produces one output per iteration, where each output depends on the previous one or two outputs through feedback coefficients.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/ea8a5b28 (Apache-2.0)
Before:
```c
while (sample > 0U)
{
  Xn = *pIn++;
  acc = (b0 * Xn) + (b1 * Xn1) + (b2 * Xn2) + (a1 * Yn1) + (a2 * Yn2);
  *pOut++ = acc;
  Xn2 = Xn1;
  Xn1 = Xn;
  Yn2 = Yn1;
  Yn1 = acc;
  sample--;
}
```
After:
```c
/* init: expand recurrence 4 steps ahead, transpose into coeffs[8][4] */
float32_t c[4][8] = { {0,0,0,b0,b1,b2,a1,a2}, {0,0,b0,b1,b2,0,a2,0},
                      {0,b0,b1,b2,0,0,0,0},   {b0,b1,b2,0,0,0,0,0} };
for (int i = 0; i < 8; i++) {
  c[1][i] += a1 * c[0][i];
  c[2][i] += a1 * c[1][i] + a2 * c[0][i];
  c[3][i] += a1 * c[2][i] + a2 * c[1][i];
  /* newCoef->coeffs[i][0..3] = c[0..3][i] */
}

/* filter: 4 outputs per iteration */
while (sample > 0U) {
  X0 = *pIn++; X1 = *pIn++; X2 = *pIn++; X3 = *pIn++;
  accVec = vmulq(vld1q(pCoeffs), X3);
  accVec = vfmaq(accVec, vld1q(&pCoeffs[4]),  X2);
  accVec = vfmaq(accVec, vld1q(&pCoeffs[8]),  X1);
  accVec = vfmaq(accVec, vld1q(&pCoeffs[12]), X0);
  accVec = vfmaq(accVec, vld1q(&pCoeffs[16]), Xn1);
  accVec = vfmaq(accVec, vld1q(&pCoeffs[20]), Xn2);
  accVec = vfmaq(accVec, vld1q(&pCoeffs[24]), Yn1);
  accVec = vfmaq(accVec, vld1q(&pCoeffs[28]), Yn2);
  vst1q(pOut, accVec); pOut += 4;
  Xn1 = X3; Xn2 = X2;
  Yn1 = vgetq_lane(accVec, 3); Yn2 = vgetq_lane(accVec, 2);
  sample--;
}
```

## cmsisdsp-035 — Pack filter delay state into one vector updated by fused multiply-adds

### Generic form
Before:
```text
y = b0*x + s1
s1 = s2 + b1*x - a1*y
s2 = b2*x - a2*y
```
After:
```text
# B = [b0, b1, b2, 0], A = [0, a1, a2, 0], S = [s1, s2, 0, 0]
T = S + B * broadcast(x)
y = T[0]
T = T - A * broadcast(y)
S = shift_lanes_down(T, 1)               # zero enters at the top
```

### CMSIS-DSP 3d5fb837 2022-08-10 · `Source/FilteringFunctions/arm_biquad_cascade_df2T_f64.c` · `arm_biquad_cascade_df2T_f64`
Signal: a per-sample IIR loop that updates two scalar delay variables with separate multiply-adds of input and output against pairs of coefficients.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/3d5fb837 (Apache-2.0)
Before:
```c
while (sample > 0U)
{
    Xn1 = *pIn++;
    acc1 = b0 * Xn1 + d1;
    d1 = b1 * Xn1 + d2;
    d1 += a1 * acc1;
    d2 = b2 * Xn1;
    d2 += a2 * acc1;
    *pOut++ = acc1;
    sample--;
}
```
After:
```c
b0 = *pCurCoeffs++;
b0Coeffs = vld1q_f64(pCurCoeffs); pCurCoeffs += 2;   /* {b1,b2} */
a0Coeffs = vld1q_f64(pCurCoeffs); pCurCoeffs += 2;   /* {a1,a2} */
state = vld1q_f64(pState);                           /* {d1,d2} */
while (sample > 0U)
{
    Xn0 = *pIn++;
    acc0 = b0 * Xn0 + vgetq_lane_f64(state, 0);
    state = vextq_f64(state, zeroV, 1);              /* {d2,0} */
    state = vfmaq_n_f64(state, b0Coeffs, Xn0);
    state = vfmaq_n_f64(state, a0Coeffs, acc0);
    *pOut++ = acc0;
    sample--;
}
```

### CMSIS-DSP ea8a5b28 2019-11-26 · `Source/FilteringFunctions/arm_biquad_cascade_df2T_f32.c` · `arm_biquad_cascade_df2T_f32`
Signal: A per-sample IIR loop updating two or three scalar state variables with separate multiply-adds against a small fixed set of coefficients.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/ea8a5b28 (Apache-2.0)
Before:
```c
while (sample > 0U) {
  Xn1 = *pIn++;
  acc1 = b0 * Xn1 + d1;
  d1 = b1 * Xn1 + d2;
  d1 += a1 * acc1;
  d2 = b2 * Xn1;
  d2 += a2 * acc1;
  *pOut++ = acc1;
  sample--;
}
```
After:
```c
b0Coeffs = vld1q(pCurCoeffs); pCurCoeffs += 2;   /* {b0, b1, b2, x} */
a0Coeffs = vld1q(pCurCoeffs); pCurCoeffs += 3;   /* { x, a1, a2, x} */
state = *(f32x4_t *) pState;                     /* {d1, d2, 0, 0} */
state = vsetq_lane(0.0f, state, 2);
state = vsetq_lane(0.0f, state, 3);
b1Coeffs = vshlcq_s32(b0Coeffs, &tmp, 32);       /* lanes shifted by one */
a1Coeffs = vshlcq_s32(a0Coeffs, &tmp, 32);
sample = blockSize / 2;
while (sample > 0U) {
  Xn0 = *pIn++; Xn1 = *pIn++;
  state = vfmaq(state, b0Coeffs, Xn0);
  acc0 = vgetq_lane(state, 0);
  state = vfmaq(state, a0Coeffs, acc0);
  state = vsetq_lane(0.0f, state, 3);
  state = vfmaq(state, b1Coeffs, Xn1);
  acc1 = vgetq_lane(state, 1);
  state = vfmaq(state, a1Coeffs, acc1);
  state = vsetq_lane(vgetq_lane(state, 2), state, 0);
  state = vsetq_lane(vgetq_lane(state, 3), state, 1);
  state = vsetq_lane(0.0f, state, 2);
  *pOut++ = acc0;
  *pOut++ = acc1;
  sample--;
}
```

## cmsisdsp-036 — Fold fixed-point FFT stage scaling into halving add and subtract

### Generic form
Before:
```text
for i in 0..n:                               // 16-bit values
    s = to_int32(a[i]) + b[i]
    d = to_int32(a[i]) - b[i]
    a[i] = s >> 1                            // widened to keep the carry, then narrowed
    b[i] = d >> 1
```
After:
```text
for i in 0..n:                               // stays in 16-bit lanes: twice as many per register
    x = a[i]; y = b[i]
    half = (x ^ y) >> 1
    a[i] = (x & y) + half                    // (x + y) >> 1 without the carry bit
    b[i] = half - (~x & y)                   // (x - y) >> 1
// 2.7x for 1,024 values with 128-bit vectors; 1.0x for 16 values, or with wide vectors and memory limits
// a CPU with halving add and subtract instructions needs one instruction for each line
```

### CMSIS-DSP f5c31e6a 2020-01-10 · `Source/TransformFunctions/arm_cfft_q31.c` · `_arm_radix4_butterfly_q31_mve`
Signal: a fixed-point FFT butterfly that adds pairs of scalar samples, shifts each sum right to rescale, and multiplies by twiddles through 64-bit products shifted back to 32 bits, one component per statement.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/f5c31e6a (Apache-2.0)
Before:
```c
for (j = 0U; j <= (n2 - 1U); j++) {
  ia2 = ia1 + ia1; ia3 = ia2 + ia1;
  co2 = pCoef[(ia2 * 2U)]; si2 = pCoef[(ia2 * 2U) + 1U];
  /* ... co1/si1, co3/si3 ... */
  ia1 = ia1 + twidCoefModifier;
  for (i0 = j; i0 < fftLen; i0 += n1) {
    i1 = i0 + n2; i2 = i1 + n2; i3 = i2 + n2;
    r1 = pSrc[2U*i0] + pSrc[2U*i2];
    s1 = pSrc[(2U*i0)+1U] + pSrc[(2U*i2)+1U];
    t1 = pSrc[2U*i1] + pSrc[2U*i3];
    pSrc[2U*i0] = (r1 + t1) >> 2U;
    r1 = r1 - t1;
    /* ... */
    pSrc[2U*i1] = (((int32_t)(((q63_t) r1 * co2) >> 32)) +
                   ((int32_t)(((q63_t) s1 * si2) >> 32))) >> 1U;
    /* ... remaining outputs ... */
  }
}
```
After:
```c
blkCnt = n2 / 2;
vecA = vldrwq_s32(inA); vecC = vldrwq_s32(inC);
while (blkCnt > 0U) {
    vecB = vldrwq_s32(inB); vecD = vldrwq_s32(inD);
    vecSum0  = vhaddq(vecA, vecC);  vecDiff0 = vhsubq(vecA, vecC);
    vecSum1  = vhaddq(vecB, vecD);  vecDiff1 = vhsubq(vecB, vecD);
    vst1q(inA, vhaddq(vecSum0, vecSum1)); inA += 4;
    vecW = vld1q(pW2); pW2 += 4;
    vst1q(inB, MVE_CMPLX_MULT_FX_AxB(vecW, vhsubq(vecSum0, vecSum1))); inB += 4;
    vecW = vld1q(pW1); pW1 += 4;
    vst1q(inC, MVE_CMPLX_MULT_FX_AxB(vecW, MVE_CMPLX_SUB_FX_A_ixB(vecDiff0, vecDiff1))); inC += 4;
    vecW = vld1q(pW3); pW3 += 4;
    vst1q(inD, MVE_CMPLX_MULT_FX_AxB(vecW, MVE_CMPLX_ADD_FX_A_ixB(vecDiff0, vecDiff1))); inD += 4;
    vecA = vldrwq_s32(inA); vecC = vldrwq_s32(inC);
    blkCnt--;
}
```

## cmsisdsp-037 — Compute several independent FFT butterflies per iteration in SIMD lanes

### Generic form
Before:
```text
for j in 0..m:                 # one butterfly at a time
    a, b, c, d = x[j], x[j+m], x[j+2*m], x[j+3*m]
    x[j], x[j+m], x[j+2*m], x[j+3*m] = radix4(a, b, c, d, tw[j])
```
After:
```text
# re and im in separate vectors; lane k is butterfly j + k
for j in 0..m step LANES:      # m >= LANES
    a, b, c, d = load(x + j), load(x + j+m), load(x + j+2*m), load(x + j+3*m)
    a, b, c, d = radix4_vector(a, b, c, d, load(tw + j))
    store(x + j, a); store(x + j+m, b); store(x + j+2*m, c); store(x + j+3*m, d)
# stages with m < LANES: same, plus a register transpose around the butterfly
```

### CMSIS-DSP 4404d3e6 2024-12-09 · `Ne10/NE10_fft_float32.neonintrinsic.c` · `ne10_radix8x4_neon`
Signal: an FFT butterfly loop that indexes interleaved complex arrays as data[2*i] and data[2*i+1] and computes one butterfly per iteration with scalar adds and multiplies.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/4404d3e6 (Apache-2.0)
Before:
```c
do
{
    i2 = i1 + n2; i3 = i2 + n2; i4 = i3 + n2;
    i5 = i4 + n2; i6 = i5 + n2; i7 = i6 + n2; i8 = i7 + n2;
    r1 = pSrc[2 * i1] + pSrc[2 * i5];
    r5 = pSrc[2 * i1] - pSrc[2 * i5];
    r2 = pSrc[2 * i2] + pSrc[2 * i6];
    r6 = pSrc[2 * i2] - pSrc[2 * i6];
    r3 = pSrc[2 * i3] + pSrc[2 * i7];
    r7 = pSrc[2 * i3] - pSrc[2 * i7];
    r4 = pSrc[2 * i4] + pSrc[2 * i8];
    r8 = pSrc[2 * i4] - pSrc[2 * i8];
    t1 = r1 - r3;
    r1 = r1 + r3;
    r3 = r2 - r4;
    r2 = r2 + r4;
    pSrc[2 * i1] = r1 + r2;
    pSrc[2 * i5] = r1 - r2;
    /* ... same for imaginary parts, then twiddle multiplies ... */
    i1 += n1;
} while (i1 < fftLen);
```
After:
```c
for (f_count = 0; f_count < stride; f_count += 4)   /* 4 butterflies at once */
{
    q2_in0 = vld2q_f32(p_src); p_src += src_step;    /* val[0]=re, val[1]=im */
    q2_in2 = vld2q_f32(p_src); p_src += src_step;
    /* ... q2_in4, q2_in6, q2_in1, q2_in3, q2_in5, q2_in7 ... */

    q_sin0_r = vaddq_f32(q2_in0.val[0], q2_in1.val[0]);
    q_sin0_i = vaddq_f32(q2_in0.val[1], q2_in1.val[1]);
    q_sin1_r = vsubq_f32(q2_in0.val[0], q2_in1.val[0]);
    q_sin1_i = vsubq_f32(q2_in0.val[1], q2_in1.val[1]);
    /* ... remaining sums/differences ... */
    q_s3_r = vmulq_f32(vaddq_f32(q_sin3_r, q_sin3_i), vdupq_n_f32(TW_81));
    /* ... combine into q_out0..q_out7 ... */

    q2_tmp0 = vtrnq_f32(q_out0_r, q_out1_r);         /* transpose for contiguous store */
    q2_out0.val[0] = vcombine_f32(vget_low_f32(q2_tmp0.val[0]), vget_low_f32(q2_tmp2.val[0]));
    /* ... vst2q_f32(p_dst, q2_out0); ... */
}
```

## cmsisdsp-038 — Vectorize table-driven permutation swaps with gather and scatter

### Generic form
Before:
```text
for (i, j) in swaps:                         // re and im are 32-bit values
    t = data[2 * i]; data[2 * i] = data[2 * j]; data[2 * j] = t
    t = data[2 * i + 1]; data[2 * i + 1] = data[2 * j + 1]; data[2 * j + 1] = t
```
After:
```text
// view: the same memory as one 64-bit element per complex value; swaps has a multiple of 4 pairs
for g in 0..len(swaps) step 4:               // no index may occur twice in a group
    i = first_items(swaps, g, 4)
    j = second_items(swaps, g, 4)
    x = gather(view, i)
    y = gather(view, j)
    scatter(view, i, y)
    scatter(view, j, x)
// bit reversal of 65,536 values: 1.5-1.7x. 256 values in the L1 cache: 0.38x, keep the scalar loop
// scalar swaps of whole 64-bit elements were no faster than two 32-bit swaps (0.94-1.04x)
```

### CMSIS-DSP 3060b1da 2020-01-08 · `Source/TransformFunctions/arm_cfft_f32.c` · `arm_bitreversal_32_inpl_mve`
Signal: a loop over a precomputed table of index pairs that swaps array elements one scalar component at a time through a temporary.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/3060b1da (Apache-2.0)
Before:
```c
void arm_bitreversal_32(uint32_t *pSrc, const uint16_t bitRevLen, const uint16_t *pBitRevTab)
{
  uint32_t a, b, i, tmp;
  for (i = 0; i < bitRevLen; ) {
     a = pBitRevTab[i    ] >> 2;
     b = pBitRevTab[i + 1] >> 2;
     tmp = pSrc[a];   pSrc[a]   = pSrc[b];   pSrc[b]   = tmp;   /* real */
     tmp = pSrc[a+1]; pSrc[a+1] = pSrc[b+1]; pSrc[b+1] = tmp;   /* imag */
     i += 2;
  }
}
```
After:
```c
uint64_t  *src = (uint64_t *) pSrc;
uint32x4_t one = vdupq_n_u32(1);
blkCnt = (bitRevLen / 2) / 2;
while (blkCnt > 0U) {
    uint32x4_t bitRevTabOff = vldrhq_u32(pBitRevTab);
    pBitRevTab += 4;
    uint64x2_t bitRevOff1 = vmullbq_int_u32(bitRevTabOff, one);   /* even entries */
    uint64x2_t bitRevOff2 = vmulltq_int_u32(bitRevTabOff, one);   /* odd entries */
    uint64x2_t in1 = vldrdq_gather_offset_u64(src, bitRevOff1);
    uint64x2_t in2 = vldrdq_gather_offset_u64(src, bitRevOff2);
    vstrdq_scatter_offset_u64(src, bitRevOff1, in2);
    vstrdq_scatter_offset_u64(src, bitRevOff2, in1);
    blkCnt--;
}
```

## cmsisdsp-039 — Transpose matrices in tiles instead of element-at-a-time strided stores

### Generic form
Before:
```text
for r in 0..rows:
    for c in 0..cols:
        out[c*rows + r] = in[r*cols + c]
```
After:
```text
for r in 0..rows step 4:
    for c in 0..cols step 4:
        v0..v3 = load 4 elements from in rows r..r+3 at column c
        v0..v3 = transpose_4x4(v0..v3)       # in registers
        store v0..v3 to out rows c..c+3 at column r
# leftover rows and columns: element by element
```

### CMSIS-DSP b7c214ce 2025-06-12 · `Source/MatrixFunctions/_arm_mat_trans_neon.c` · `arm_mat_trans_q15`
Signal: a matrix transpose that copies one element at a time from a row into a destination pointer advanced by the number of rows after every store.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/b7c214ce (Apache-2.0)
Before:
```c
do {
    pOut = pDst->pData + i;
    col = nCols;
    while (col > 0U) {
        *pOut = *pIn++;
        pOut += nRows;
        col--;
    }
    i++;
    row--;
} while (row > 0U);
```
After:
```c
/* 8 rows x 8 columns of q15 per iteration */
while (blkCnt > 0U) {
    for (int i=0;i<8;i++) {
        rowV[i] = vld1q_u16(pIn[i]);
        pIn[i] += 8;
    }
    tmpa[0]=vuzpq_u16(rowV[0],rowV[1]);  /* ... tmpa[1..3] */
    tmpb[0]=vuzpq_u16(tmpa[0].val[0],tmpa[1].val[0]); /* ... */
    tmpa[0]=vuzpq_u16(tmpb[0].val[0],tmpb[1].val[0]); /* ... */
    vst1q_u16(pCol,tmpa[0].val[0]); pCol += nRows;
    vst1q_u16(pCol,tmpa[1].val[0]); pCol += nRows;
    /* ... 8 stores, one per output row */
    blkCnt--;
}
```

### CMSIS-DSP 3d5fb837 2022-08-10 · `Source/MatrixFunctions/arm_mat_trans_f64.c` · `arm_mat_trans_f64`
Signal: a transpose loop that reads a row sequentially and writes each element to the output with a stride of the row count, one element per store.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/3d5fb837 (Apache-2.0)
Before:
```c
do
{
    px = pOut + i;
    col = nCols;
    while (col > 0U)
    {
        *px = *pIn++;
        px += nRows;
        col--;
    }
    i++;
} while (--row > 0U);
```
After:
```c
rowCnt = nRows >> 1;
while (rowCnt > 0U)
{
    float64x2x4_t raV;
    blkCnt = nColumns >> 2;
    px = pOut + i;
    while (blkCnt > 0U)
    {
        row0 = pIn;
        row1 = pIn + nColumns;
        pIn += 4;
        raV = vld4q_lane_f64(row0, raV, 0);
        raV = vld4q_lane_f64(row1, raV, 1);
        vst1q_f64(px, raV.val[0]); px += nRows;
        vst1q_f64(px, raV.val[1]); px += nRows;
        vst1q_f64(px, raV.val[2]); px += nRows;
        vst1q_f64(px, raV.val[3]); px += nRows;
        blkCnt--;
    }
    /* ... scalar tail for nColumns % 4 ... */
    i += 2;
    pIn += nColumns;
    rowCnt--;
}
```

## cmsisdsp-040 — Call vectorized library kernels instead of hand-written scalar loops

### Generic form
Before:
```text
function process(src, offset, dst, gain):    // offset may be none
    for i in 0..len(src):
        v = src[i] * gain
        if offset != none:                   // tested again for every element
            v += offset[i]
        dst[i] = min(max(v, -1), 1)
```
After:
```text
function process(src, offset, dst, gain):
    if offset == none:
        scale_clamp(dst, src, gain, -1, 1)   // library kernels, vectorised
        return
    scale_add_clamp(dst, src, gain, offset, -1, 1)
// one fused kernel; three separate library passes over memory can be slower than the plain loop
// 10-13x for 4,096 values, 4-5x for 8, where a call through a library boundary costs more
```

### CMSIS-DSP 43f79ca9 2020-12-07 · `Source/TransformFunctions/arm_rfft_q31.c` · `arm_rfft_q31`
Signal: a plain scalar loop applying the same shift or scale to every element of an output buffer right after a vectorized transform, while a vectorized library helper for that operation exists.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/43f79ca9 (Apache-2.0)
Before:
```c
arm_cfft_q31(S_CFFT, pDst, S->ifftFlagR, S->bitReverseFlagR);
for (i = 0; i < S->fftLenReal; i++)
{
    pDst[i] = pDst[i] << 1U;
}
```
After:
```c
arm_cfft_q31(S_CFFT, pDst, S->ifftFlagR, S->bitReverseFlagR);
arm_shift_q31(pDst, 1, pDst, S->fftLenReal);
```

### CMSIS-DSP 49c5edc7 2026-08-11 · `dsppp/Include/dsppp/autodiff/operators/add.hpp` · `AddOperator::backward`
Signal: elementwise array loops (zeroing, adding, scaling, max(x,0)) that test optional pointers inside the loop body and do one scalar operation per element.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/49c5edc7 (Apache-2.0)
Before:
```cpp
static void reset(detail::Node &node) noexcept {
    for (std::size_t i = 0; i < record.length; ++i) {
        record.output_gradient[i] = 0.0F;
        if (record.left_gradient != nullptr) record.left_gradient[i] = 0.0F;
        if (record.right_gradient != nullptr) record.right_gradient[i] = 0.0F;
    }
}
static void backward(detail::Node &node) noexcept {
    for (std::size_t i = 0; i < record.length; ++i) {
        if (record.left_gradient != nullptr)
            record.left_gradient[i] += record.output_gradient[i];
        if (record.right_gradient != nullptr)
            record.right_gradient[i] += record.output_gradient[i];
    }
}
/* relu forward */
for (std::size_t i = 0; i < n; ++i)
    out[i] = in[i] > 0.0F ? in[i] : 0.0F;
```
After:
```cpp
static void reset(detail::Node &node) noexcept {
    arm_fill_f32(0.0F, record.output_gradient, record.length);
    if (record.left_gradient != nullptr)
        arm_fill_f32(0.0F, record.left_gradient, record.length);
    if (record.right_gradient != nullptr)
        arm_fill_f32(0.0F, record.right_gradient, record.length);
}
static void backward(detail::Node &node) noexcept {
    if (record.left_gradient != nullptr)
        arm_add_f32(record.left_gradient, record.output_gradient,
                    record.left_gradient, record.length);
    if (record.right_gradient != nullptr)
        arm_add_f32(record.right_gradient, record.output_gradient,
                    record.right_gradient, record.length);
}
/* relu forward */
arm_clip_f32(in, out, 0.0F, std::numeric_limits<float>::max(), n);
```

## cmsisdsp-041 — Iterate over runs of constant parameters and hand each run to a vector kernel

### Generic form
Before:
```text
function quantize(x, scale, zero, run, out): // run = values per channel
    for i in 0..len(x):
        c = i / run
        out[i] = clamp(int32(round_to_even(x[i] / scale[c])) + zero[c], -128, 127)
```
After:
```text
function quantize(x, scale, zero, run, out):
    for c in 0..ceil(len(x) / run):
        inv = 1.0 / scale[c]
        z = zero[c]
        for i in c * run .. min((c + 1) * run, len(x)):     // no lookup, no division: vectorises
            t = bits(x[i] * inv + 12582912.0) - 0x4B400000  // rounds to even in 32-bit floats
            out[i] = clamp(t + z, -128, 127)
// 22-44x with runs of 64 to 4,096, 1.4-2.1x with runs of 4; part of it is the faster rounding
// the rounding step needs |x / scale| below 4,194,304
// x * (1 / scale) equals x / scale only when scale is a power of two; otherwise ties can round differently
```

### CMSIS-DSP a99f0cbb 2026-08-14 · `dsppp/Include/dsppp/autodiff/operators/quantize.hpp` · `QuantizeOperator::forward`
Signal: a per-element loop that looks up a scale/offset parameter by index on every iteration, divides the element by the scale, rounds, adds an offset and clamps with two if-statements, even though the parameter only changes every N contiguous elements.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/a99f0cbb (Apache-2.0)
Before:
```cpp
for (std::size_t i = 0; i < length(output); ++i)
{
    const std::size_t p = quantization.parameter_index(i);
    const float scale_value = static_cast<float>(scale[p]);
    const float zero = quantization.asymmetric() ? rounded(zero_point[p]) : 0.0F;
    float code = rounded(static_cast<float>(input[i]) / scale_value) + zero;
    if (code < static_cast<float>(quantization.quant_min()))
        code = static_cast<float>(quantization.quant_min());
    if (code > static_cast<float>(quantization.quant_max()))
        code = static_cast<float>(quantization.quant_max());
    output[i] = static_cast<T>(code);
}
```
After:
```cpp
for (std::size_t offset = 0; offset < output_length;)
{
    const std::size_t p = quantization.parameter_index(offset);
    const std::size_t length = block_length(quantization, output_length - offset);
    const float inverse_scale = 1.0F / static_cast<float>(scale[p]);
    const float zero = quantization.asymmetric() ? rounded(zero_point[p]) : 0.0F;
    VectorView<T> input_block(input + offset, 0, length);
    VectorView<T> output_block(output + offset, 0, length);
    round_scaled_to_nearest_clipped(output_block, input_block, inverse_scale,
        zero, quant_min, quant_max);
    offset += length;
}

/* Helium kernel */
for (index_t i = 0; i < length; i += lanes)
{
    auto value = source.vector_op_tail(i, length - i);
    value = vrndnq_f32(vmulq_n_f32(value, multiplier));
    value = vaddq_n_f32(value, offset);
    value = vmaxnmq(value, vdupq_n_f32(minimum));
    value = vminnmq(value, vdupq_n_f32(maximum));
    destination.vector_store_tail(i, length - i, value);
}
```

## cmsisdsp-042 — Replace per-element skip branches with predicated multi-reduction in one pass

### Generic form
Before:
```text
function stats(x, lo, hi):                   // sum, sum of squares and count of the values in lo..=hi
    s = q = 0.0
    n = 0
    for v in x:
        if v < lo or v > hi: continue
        s += v
        q += v * v
        n += 1
    return (s, q, n)
```
After:
```text
function stats(x, lo, hi):
    s = q = 8 lanes of 0.0
    n = 0
    i = 0
    while i + 8 <= len(x):
        v = load 8 lanes from x at i
        keep = (v >= lo) and (v <= hi)       // all ones or all zeros per lane
        w = v and keep                       // skipped values become 0.0
        s += w
        q += w * w
        n += count of set lanes in keep
        i += 8
    s, q = sum of the lanes of each
    add x[i..] one value at a time as before
    return (s, q, n)
// 6x for 4,096 values whether half or all are kept, 1.8-2.2x for 16
// a NaN is skipped here but added by the version above; float sums can differ in the last bits
```

### CMSIS-DSP a99f0cbb 2026-08-14 · `dsppp/Include/dsppp/autodiff/operators/quantize.hpp` · `QuantizeOperator::backward`
Signal: a scalar loop that recomputes a rounded, offset value per element, `continue`s when it falls outside a range, and otherwise divides by a loop-invariant value and adds into two or three separate accumulators.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/a99f0cbb (Apache-2.0)
Before:
```cpp
for (std::size_t i = 0; i < record.length; ++i)
{
    const std::size_t p = quantization.parameter_index(i);
    const float scale = static_cast<float>(scale_value[p]);
    const float input = static_cast<float>(input_value[i]);
    const float raw_code = rounded(input / scale) + zero_point;
    if (raw_code < quant_min || raw_code > quant_max)
        continue;
    const float gradient = static_cast<float>(output_gradient[i]);
    if (input_gradient != nullptr)
        add(input_gradient[i], gradient / scale);
    add(scale_gradient[p], -gradient * input / (scale * scale));
    add(zero_point_gradient[p], gradient);
}
```
After:
```cpp
/* per block of elements sharing parameter p */
const float inverse_scale = 1.0F / scale;
const float inverse_scale_squared = inverse_scale * inverse_scale;
const auto selected = nearest_even_range_mask(input_value, inverse_scale,
    zero_point, quant_min, quant_max);
masked_scale_add(input_gradient, output_gradient, selected, inverse_scale);
const auto reductions = masked_dot_sum(output_gradient, input_value, selected);
add(scale_gradient[p], -reductions.dot * inverse_scale_squared);
add(zero_point_gradient[p], reductions.sum);

/* Helium masked_dot_sum core */
for (index_t i = 0; i < length; i += lanes)
{
    auto v = vrndnq_f32(vmulq_n_f32(values.vector_op_tail(i, length - i), multiplier));
    v = vaddq_m(v, offset, tail);
    mve_pred16_t sel = vcmpgeq_m(v, minimum, tail);
    sel = vcmpleq_m(v, maximum, sel);
    const auto first = a.vector_op_tail(i, length - i);
    dot = vmacc(dot, first, b.vector_op_tail(i, length - i), sel);
    sum = vaddq_m(sum, sum, first, sel);
}
return MaskedDotSum<T>{vreduce(dot), vreduce(sum)};
```

## cmsisdsp-043 — Transpose the right-hand matrix into scratch so dot products read contiguous rows

### Generic form
Before:
```text
for i: for j:
    C[i][j] = sum over k of A[i][k] * B[k][j]   // strided column
```
After:
```text
T = transpose(B)                              // O(n^2), once
for i: for j:
    C[i][j] = dot(row i of A, row j of T)       // two contiguous rows, vectorised
```

### CMSIS-DSP cfc30c12 2021-11-08 · `Source/MatrixFunctions/arm_mat_mult_q31.c` · `arm_mat_mult_q31`
Signal: a matrix multiply whose inner loop reads a column of the right-hand matrix with a strided or gather load and computes one output (or a 1xN strip) per dot product.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/cfc30c12 (Apache-2.0)
Before:
```c
vecColBOffs = vidupq_u32((uint32_t)0, 1);
vecColBOffs = vecColBOffs * (uint32_t) (numColsB);
/* per output column, 4 rows of A at once */
vecOffs = vecColBOffs;
blkCnt = numColsA >> 2;
while (blkCnt > 0U)
{
    vecB = vldrwq_gather_shifted_offset(pInB, vecOffs);
    vecOffs = vecOffs + (uint32_t) (numColsB * 4);
    vecA = vld1q(pSrcA0Vec);  pSrcA0Vec += 4;
    acc0 = vrmlaldavhaq(acc0, vecA, vecB);
    vecA = vld1q(pSrcA1Vec);  pSrcA1Vec += 4;
    acc1 = vrmlaldavhaq(acc1, vecA, vecB);
    /* ... rows 2 and 3 ... */
    blkCnt--;
}
```
After:
```c
q31_t State[numRowsB * numColsB];
BT.numRows = numColsB; BT.numCols = numRowsB; BT.pData = State;
arm_mat_trans_q31(pSrcB, &BT);
/* per 2x2 output block: rows of A and rows of B^T are contiguous */
pInA = pSrcA->pData + i;  pInA2 = pInA + numColsA;
pInB = pSrcBT + j;        pInB2 = pInB + numRowsB;
vecA = vld1q(pSrcAVec); pSrcAVec += 4;
blkCnt = (numColsA / 4);
while (blkCnt > 0U) {
    vecB = vld1q(pSrcBVec);   pSrcBVec += 4;
    acc0 = vrmlaldavhaq(acc0, vecA, vecB);
    vecA2 = vld1q(pSrcA2Vec); pSrcA2Vec += 4;
    acc1 = vrmlaldavhaq(acc1, vecA2, vecB);
    vecB2 = vld1q(pSrcB2Vec); pSrcB2Vec += 4;
    acc2 = vrmlaldavhaq(acc2, vecA, vecB2);
    vecA = vld1q(pSrcAVec);   pSrcAVec += 4;
    acc3 = vrmlaldavhaq(acc3, vecA2, vecB2);
    blkCnt--;
}
```

### CMSIS-DSP 8268b079 2020-07-08 · `Source/MatrixFunctions/arm_mat_mult_q7.c` · `arm_mat_mult_q7`
Signal: a triple-loop matrix multiply whose inner loop advances the right-hand matrix pointer by its column count each step, computing one output element at a time.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/8268b079 (Apache-2.0)
Before:
```c
do {
    px = pOut + i;
    col = numColsB;
    pIn2 = pSrcB->pData;
    do {
        sum = 0;
        pIn1 = pInA;
        colCnt = numColsA;
        while (colCnt > 0U) {
            sum += (q31_t)*pIn1++ * *pIn2;
            pIn2 += numColsB;
            colCnt--;
        }
        *px++ = (q7_t)__SSAT((sum >> 7), 8);
        col--;
        pIn2 = pInB + (numColsB - col);
    } while (col > 0U);
    i = i + numColsB;
    pInA = pInA + numColsA;
    row--;
} while (row > 0U);
```
After:
```c
arm_mat_trans_q7(pSrcB, &BT);              /* BT in pState scratch */
/* for each pair of rows of A and pair of columns of B: */
acc0 = acc1 = acc2 = acc3 = 0;
vecA = vld1q(pSrcAVec); pSrcAVec += 16;
blkCnt = numColsA >> 4;
while (blkCnt > 0U)
{
    vecB  = vld1q(pSrcBVec);  pSrcBVec += 16;
    acc0  = vmladavaq(acc0, vecA, vecB);
    vecA2 = vld1q(pSrcA2Vec); pSrcA2Vec += 16;
    acc1  = vmladavaq(acc1, vecA2, vecB);
    vecB2 = vld1q(pSrcB2Vec); pSrcB2Vec += 16;
    acc2  = vmladavaq(acc2, vecA, vecB2);
    vecA  = vld1q(pSrcAVec);  pSrcAVec += 16;
    acc3  = vmladavaq(acc3, vecA2, vecB2);
    blkCnt--;
}
/* predicated tail with vmladavaq_p, then */
*px++  = (q7_t)__SSAT(acc0 >> 7, 8);
*px++  = (q7_t)__SSAT(acc2 >> 7, 8);
*px2++ = (q7_t)__SSAT(acc1 >> 7, 8);
*px2++ = (q7_t)__SSAT(acc3 >> 7, 8);
```

## cmsisdsp-044 — Block and pack matrix multiply operands to fit cache levels

### Generic form
Before:
```text
for i: for j: for k:
    C[i][j] += A[i][k] * B[k][j]
```
After:
```text
for each block of k that fits the cache:
    PB = pack B[k block] into contiguous panels NR columns wide
    for each block of rows i that fits the cache:
        PA = pack A[i block][k block] into panels MR rows tall
        for each panel pair (a in PA, b in PB):
            acc[MR][NR] = 0                     // kept in registers
            for k in block: acc += outer(a[k], b[k])
            add acc to the matching MR x NR tile of C
```

### CMSIS-DSP 17440e5e 2025-03-17 · `Source/MatrixFunctions/_arm_mat_mult_neon.c` · `arm_mat_mult_f32`
Signal: a matrix multiply whose inner loop gathers one element per row of the second matrix with a stride equal to its row length (lane-insert of column values) and runs over the full matrix dimensions without any cache blocking.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/17440e5e (Apache-2.0)
Before:
```c
/* 8 rows of A at a time, dot product with one column of B */
for (each group of 8 rows) {
  for (j = 0; j < numColsB; j++) {
    acc0..acc7 = vdupq_n_f32(0.0);
    pIn2 = pSrcB->pData + j;
    colCnt = numColsA >> 2U;
    while (colCnt > 0U) {
      a0V = vld1q_f32(pIn1); /* ... a7V from pIn1B..pIn1H */
      pIn1 += 4; /* ... */
      temp = vsetq_lane_f32(*pIn2,temp,0); pIn2 += numColsB;
      temp = vsetq_lane_f32(*pIn2,temp,1); pIn2 += numColsB;
      temp = vsetq_lane_f32(*pIn2,temp,2); pIn2 += numColsB;
      temp = vsetq_lane_f32(*pIn2,temp,3); pIn2 += numColsB;
      acc0 = vmlaq_f32(acc0,a0V,temp);
      /* ... acc1..acc7 */
      colCnt--;
    }
    accum = vpadd_f32(vget_low_f32(acc0), vget_high_f32(acc0));
    sum0 += vget_lane_f32(accum, 0) + vget_lane_f32(accum, 1);
    /* ... */
    *px++ = sum0; /* ... */
  }
}
```
After:
```c
#define INNER_BLOCK ((((ARM_MATH_L1_CACHE_SIZE>>2) >> 1)/DC+DC-1) & ~(DC-1))
#define ROWS_BLOCK  ((((ARM_MATH_L2_CACHE_SIZE>>2) >> 0) / INNER_BLOCK + DR - 1) & ~(DR-1))
#define COLS_BLOCK  (((ARM_MATH_L3_CACHE_SIZE>>2) / INNER_BLOCK + DC - 1) & ~(DC-1))
static __ALIGNED(16) char PACKEDB[4*INNER_BLOCK*DC];
static __ALIGNED(16) char PACKEDA[4*ROWS_BLOCK*INNER_BLOCK];

for (block_col = 0; block_col < cols; block_col += COLS_BLOCK)
 for (block_row = 0; block_row < rows; block_row += ROWS_BLOCK)
  for (block_inner = 0; block_inner < inners; block_inner += INNER_BLOCK) {
    PACK(a,PACKEDA,inners,rows,max_rows,max_inner,block_row,block_inner);
    for (col = 0; col <= max_cols-(4*LANE); col += 4*LANE) {
      PACK(b,PACKEDB,cols,inners,max_inner,4*LANE,block_inner,block_col+col);
      for (row = 0; row <= max_rows-4; row += 4)
        kernel_4rx4cv(packedc,col,max_cols,row,max_inner);
    }
  }

/* kernel_4rx4cv: 16 vector accumulators t00..t33 */
for (int k=0; k < r; k++) {
  alpha0 = *pAlpha0++; /* ... alpha3 */
  tmp00 = vld1q_f32(pB0); tmp01 = vld1q_f32(pB0+4);
  tmp02 = vld1q_f32(pB0+8); tmp03 = vld1q_f32(pB0+12); pB0 += 16;
  t00 = vfmaq_n_f32(t00,tmp00,alpha0); t10 = vfmaq_n_f32(t10,tmp00,alpha1);
  /* ... all 16 combinations of 4 rows x 4 B vectors */
}
```

## cmsisdsp-047 — Subtract calibrated harness overhead and keep setup out of timed regions

### Generic form
Before:
```text
for frame in 0..frames:
    run(kernel, size = 1024 * 1024)       # overhead mixed in
report(pixels / elapsed)
```
After:
```text
for k in [constant_kernel, kernel_a, kernel_b]:
    for frame in 0..frames:
        run(k, size = 4096 * 4096)
    t[k] = elapsed / pixels
report(t[kernel_a] - t[constant_kernel])
```

### CMSIS-DSP 69f0f0f7 2019-08-09 · `Testing/FrameworkSource/IORunner.cpp` · `IORunner::run`
Signal: a benchmark loop that records raw cycle counts around an indirect call and performs buffer lookups inside the timed region, with no overhead subtraction.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/69f0f0f7 (Apache-2.0)
Before:
```cpp
void BasicMathsBenchmarksF32::vec_mult_f32()
{
  float32_t *inp1 = input1.ptr();
  float32_t *inp2 = input2.ptr();
  float32_t *outp = output.ptr();
  arm_mult_f32(inp1, inp2, outp, this->nb);
}
/* runner */
cycleMeasurementStart();
(s->*t)();
cycles = getCycles();
cycleMeasurementStop();
```
After:
```cpp
/* calibration at startup */
Calibrate c((Testing::testID_t)0);
Client::Suite *s = (Client::Suite *)&c;
Client::test t = (Client::test)&Calibrate::empty;
cycleMeasurementStart();
for (int i = 0; i < 20; i++)
  (s->*t)();
calibration = getCycles() / 20;
cycleMeasurementStop();

/* pointers fetched once in setUp */
void BasicMathsBenchmarksF32::vec_mult_f32()
{
  arm_mult_f32(this->inp1, this->inp2, this->outp, this->nb);
}
/* runner */
cycleMeasurementStart();
(s->*t)();
cycles = getCycles() - calibration;
cycleMeasurementStop();
```

## cmsisdsp-048 — Encode long generated call sequences as a table-driven dispatch loop

### Generic form
Before:
```text
function run(nodes):                     // written by a generator: one line for each step of the plan
    nodes[0].run()
    nodes[1].run()
    nodes[1].run()
    nodes[2].run()
    nodes[1].run()
    nodes[2].run()
```
After:
```text
PLAN = [0, 1, 1, 2, 1, 2]                // a byte for each step
function run(nodes):
    for i in PLAN:
        nodes[i].run()
// computed: 1 byte instead of one call instruction with its arguments for each step
// measured, 64 steps: 0.96-1.00x with 32 numbers per step, 0.67-1.03x with one; steps that do almost nothing take
// 3.4-4.1 instead of 0.8-1.2 ns. With few kinds of nodes a choice in the loop avoids the pointers: 0.7-1.1 ns
```

### CMSIS-DSP 72483e7c 2021-10-19 · `SDFTools/sdf/templates/codeArray.cpp` · `scheduler`
Signal: generated or hand-written code containing a long repetitive sequence of calls to a small set of objects in a fixed order, each followed by the same error check.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/72483e7c (Apache-2.0)
Before:
```cpp
while(sdfError==0)
{
   sdfError = source.run();
   CHECKERROR;
   sdfError = source.run();
   CHECKERROR;
   sdfError = filter.run();
   CHECKERROR;
   sdfError = sink.run();
   CHECKERROR;
   sdfError = source.run();
   CHECKERROR;
   /* ... dozens more calls ... */
   nbSchedule++;
}
```
After:
```cpp
class NodeBase { public: virtual int run()=0; };
static NodeBase *nodeArray[NB_NODES]={0};
static unsigned int schedule[SCHED_LEN]= { 2,2,0,1,2,0,1, /* ... */ };
/* ... */
nodeArray[0]=(NodeBase*)&filter;
nodeArray[1]=(NodeBase*)&sink;
nodeArray[2]=(NodeBase*)&source;
while(sdfError==0)
{
    for(unsigned long id=0 ; id < SCHED_LEN; id++)
    {
        unsigned int nodeId = schedule[id];
        sdfError = nodeArray[nodeId]->run();
        CHECKERROR;
    }
    nbSchedule++;
}
```
