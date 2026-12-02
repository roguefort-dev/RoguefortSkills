# Before/after examples for ppsspp cards (8 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ppsspp-NNN /{p=1;print;next} /^## /{p=0} p' ppsspp.md

## ppsspp-046 — Make sure the optimizer and fast paths are actually on

### liquid-dsp 641979de2 2025-01-04 · `CMakeLists.txt`
Signal: a build script that calls a directory-scoped "add compile options" command for optimization or ISA flags after the targets it is meant to affect have already been declared.
Source: https://github.com/jgaeddert/liquid-dsp/commit/641979de2 (MIT)
Before:
```cmake
add_compile_options(-Wall -fPIC -O3 ...)
/* ... add_library(dotprod OBJECT) ... add_library(vector OBJECT ...) ... */
if (NEON)
    add_compile_options("-ffast-math")
    target_sources(dotprod PUBLIC ...neon.c)
elseif (AVX)
    add_compile_options("-mavx2")
    target_sources(dotprod PUBLIC ...avx.c)
endif()
```
After:
```cmake
add_compile_options(-Wall -fPIC -O3 ...)
if (NEON)
    add_compile_options("-ffast-math")
elseif (AVX)
    add_compile_options("-mavx2")
elseif (AVX512)
    add_compile_options("-mavx512f")
endif()
/* ... add_library(dotprod OBJECT) ... add_library(vector OBJECT ...) ... */
if (NEON)
    target_sources(dotprod PUBLIC ...neon.c)
elseif (AVX)
    target_sources(dotprod PUBLIC ...avx.c)
endif()
```

### liquid-dsp b3ec3aeb3 2012-03-23 · `makefile.in`
Signal: a build script that detects CPU SIMD capabilities but never adds the corresponding -msse/-mavx flags to the compiler command line (e.g. the substitution is commented out).
Source: https://github.com/jgaeddert/liquid-dsp/commit/b3ec3aeb3 (MIT)
Before:
```c
CONFIG_CFLAGS	= @ARCH_OPTION@ @PROFILE_OPTION@ @DEBUG_OPTION@ # @SIMD_FLAGS@

    AX_EXT
    AC_CHECK_HEADERS(mmintrin.h xmmintrin.h emmintrin.h pmmintrin.h tmmintrin.h smmintrin.h)
    MLIBS_DOTPROD="src/dotprod/src/dotprod_cccf.mmx.o \
                   src/dotprod/src/dotprod_crcf.mmx.o \
                   src/dotprod/src/dotprod_rrrf.mmx.o"
```
After:
```c
CONFIG_CFLAGS	= @ARCH_OPTION@ @PROFILE_OPTION@ @DEBUG_OPTION@ @SIMD_FLAGS@

    AX_EXT
    # need at least SSE2
    if [ test "$ax_cv_have_sse2_ext" = yes && test "$ac_cv_header_emmintrin_h" = yes ]; then
        MLIBS_DOTPROD="src/dotprod/src/dotprod_cccf.mmx.o \
                       src/dotprod/src/dotprod_crcf.mmx.o \
                       src/dotprod/src/dotprod_rrrf.mmx.o"
    else
        MLIBS_DOTPROD="src/dotprod/src/dotprod_cccf.o \
                       src/dotprod/src/dotprod_crcf.o \
                       src/dotprod/src/dotprod_rrrf.o"
    fi
```

### Opus ff31b790 2013-06-17 · `win32/config.h`
Signal: SIMD code guarded by a GCC-style feature macro that one supported compiler never defines.
Source: https://github.com/xiph/opus/commit/ff31b790 (BSD-3-Clause)
Before:
```c
#pragma warning(disable : 4996)
#endif

#include "version.h"
```
After:
```c
#pragma warning(disable : 4996)
#endif

/* Enable SSE functions, if compiled with SSE/SSE2 (note that AMD64 implies SSE2) */
#if defined(_M_X64) || (defined(_M_IX86_FP) && (_M_IX86_FP >= 1))
#define __SSE__               1
#endif

#include "version.h"
```

### Opus 920ff718 2015-11-20 · `configure.ac`
Signal: a build script that enables SIMD sources based on a host-CPU name pattern that does not include a compatible newer architecture.
Source: https://github.com/xiph/opus/commit/920ff718 (BSD-3-Clause)
Before:
```c
AS_IF([test x"$enable_intrinsics" = x"yes"],[
   AS_CASE([$host_cpu],
   [arm*],
   [ cpu_arm=yes ... ])
```
After:
```c
AS_IF([test x"$enable_intrinsics" = x"yes"],[
   AS_CASE([$host_cpu],
   [arm*|aarch64*],
   [ cpu_arm=yes ... ])
```

### Opus c6f98577 2020-05-18 · `silk/x86/VQ_WMat_EC_sse4_1.c` · `silk_VQ_WMat_EC_sse4_1`
Signal: a hand-vectorized kernel that is compiled out with a "disabled until updated" guard so the scalar implementation is always used.
Source: https://github.com/xiph/opus/commit/c6f98577 (BSD-3-Clause)
Before:
```c
#if 0 /* FIXME: SSE disabled until silk_VQ_WMat_EC_sse4_1() gets updated. */
#  define OVERRIDE_silk_VQ_WMat_EC
/* ... */
#endif

/* scalar path used instead: first row of 5x5 quadratic form */
for( k = 0; k < L; k++ ) {
    sum2_Q24 = silk_MLA( neg_xX_Q24[ 0 ], XX_Q17[  1 ], cb_row_Q7[ 1 ] );
    sum2_Q24 = silk_MLA( sum2_Q24,        XX_Q17[  2 ], cb_row_Q7[ 2 ] );
    sum2_Q24 = silk_MLA( sum2_Q24,        XX_Q17[  3 ], cb_row_Q7[ 3 ] );
    sum2_Q24 = silk_MLA( sum2_Q24,        XX_Q17[  4 ], cb_row_Q7[ 4 ] );
    sum2_Q24 = silk_LSHIFT32( sum2_Q24, 1 );
    sum2_Q24 = silk_MLA( sum2_Q24,        XX_Q17[  0 ], cb_row_Q7[ 0 ] );
    sum1_Q15 = silk_SMLAWB( sum1_Q15,        sum2_Q24,  cb_row_Q7[ 0 ] );
    /* ... remaining rows ... */
    cb_row_Q7 += LTP_ORDER;
}
```
After:
```c
#  define OVERRIDE_silk_VQ_WMat_EC

v_XX_31_Q17 = _mm_loadu_si128( (__m128i *)(&XX_Q17[ 1 ] ) );
v_XX_42_Q17 = _mm_shuffle_epi32( v_XX_31_Q17, _MM_SHUFFLE( 0, 3, 2, 1 ) );
for( k = 0; k < L; k++ ) {
    v_cb_row_31_Q7 = OP_CVTEPI8_EPI32_M32( &cb_row_Q7[ 1 ] );
    v_cb_row_42_Q7 = _mm_shuffle_epi32( v_cb_row_31_Q7, _MM_SHUFFLE( 0, 3, 2, 1 ) );
    v_cb_row_31_Q7 = _mm_mul_epi32( v_XX_31_Q17, v_cb_row_31_Q7 );
    v_cb_row_42_Q7 = _mm_mul_epi32( v_XX_42_Q17, v_cb_row_42_Q7 );
    v_acc1_Q24 = _mm_add_epi64( v_cb_row_31_Q7, v_cb_row_42_Q7 );
    v_acc2_Q24 = _mm_shuffle_epi32( v_acc1_Q24, _MM_SHUFFLE( 1, 0, 3, 2 ) );
    v_acc1_Q24 = _mm_add_epi64( v_acc1_Q24, v_acc2_Q24 );
    sum2_Q24 = _mm_cvtsi128_si32( v_acc1_Q24 );
    sum2_Q24 = silk_ADD32( neg_xX_Q24[ 0 ], sum2_Q24 );
    sum2_Q24 = silk_LSHIFT32( sum2_Q24, 1 );
    sum2_Q24 = silk_MLA( sum2_Q24, XX_Q17[ 0 ], cb_row_Q7[ 0 ] );
    sum1_Q15 = silk_SMLAWB( sum1_Q15, sum2_Q24, cb_row_Q7[ 0 ] );
    /* ... remaining rows ... */
    cb_row_Q7 += LTP_ORDER;
}
```

### CMSIS-DSP d7e2c0ea 2025-04-16 · `PythonWrapper/build_linux/create.sh`
Signal: a build script that sets optimization flags in a per-configuration variable (e.g. release flags) but never selects that configuration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/d7e2c0ea (Apache-2.0)
Before:
```cmake
cmake -DHOST=YES \
  -DLOOPUNROLL=ON \
  -DWRAPPER=YES \
  -DCMAKE_C_FLAGS_RELEASE="-std=c11 -Ofast -ffast-math -DNDEBUG -Wall -Wextra" \
  -DNEON=YES \
  -G "Unix Makefiles" ..
```
After:
```cmake
cmake -DHOST=YES \
  -DCMAKE_BUILD_TYPE=Release \
  -DLOOPUNROLL=ON \
  -DWRAPPER=YES \
  -DCMAKE_C_FLAGS_RELEASE="-std=c11 -O3 -ffast-math -DNDEBUG -Wall -Wextra" \
  -DNEON=YES \
  -G "Unix Makefiles" ..
```

### CMSIS-DSP e968b3cc 2026-03-23 · `setup.py` · `BuildCMSISDSPExtensions`
Signal: a package build script that configures native code without explicit optimization flags or enables SIMD paths only on some of the platforms that support them.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/e968b3cc (Apache-2.0)
Before:
```python
configure = [ /* ... */
  "-DWRAPPER=YES",
  "-DLOOPUNROLL=ON",
  "-DCMAKE_BUILD_TYPE=Release",
]
if sys.platform == 'darwin' and ARM:
  configure.extend(["-DNEON=YES", "-DCMAKE_OSX_ARCHITECTURES=arm64", ...])
```
After:
```python
configure = [ /* ... */
  "-DWRAPPER=YES",
  "-DLOOPUNROLL=ON",
  "-DCMAKE_BUILD_TYPE=Release",
  '-DCMAKE_C_FLAGS_RELEASE="-std=c11 -O3 -ffast-math -DNDEBUG -Wall -Wextra"',
  '-DCMAKE_CXX_FLAGS_RELEASE="-std=c++11 -O3 -ffast-math -DNDEBUG -Wall -Wextra -Wno-unused-parameter"'
]
if sys.platform == 'darwin' and ARM:
   configure.extend(["-DNEON=YES", "-DCMAKE_OSX_ARCHITECTURES=arm64", ...])
if sys.platform == 'linux' and ARM:
   configure.extend(["-DNEON=YES"])
```

## ppsspp-050 — Turn impossible-case checks on hot accessors into debug asserts

### Opus 711eade6 2011-08-16 · `libcelt/cwrs.c` · `ucwrs2`
Signal: A tiny inline arithmetic helper that begins with a conditional for a special argument value which most of its many call sites can never supply.
Source: https://github.com/xiph/opus/commit/711eade6 (BSD-3-Clause)
Before:
```c
static inline unsigned ucwrs2(unsigned _k){
  return _k?_k+(_k-1):0;
}
static inline opus_uint32 ncwrs2(int _k){
  return _k?4*(opus_uint32)_k:1;
}
/* callers */
p=ucwrs2(_k+1U);          /* never zero */
/* ... */
p=ucwrs2(_k);             /* may be zero */
i+=ucwrs2(k);             /* may be zero */
```
After:
```c
static inline unsigned ucwrs2(unsigned _k){
  celt_assert(_k>0);
  return _k+(_k-1);
}
static inline opus_uint32 ncwrs2(int _k){
  celt_assert(_k>0);
  return 4*(opus_uint32)_k;
}
/* callers */
p=ucwrs2(_k+1U);          /* never zero */
/* ... */
p=_k?ucwrs2(_k):0;
i+=k?ucwrs2(k):0;
```

## ppsspp-051 — Split a dispatcher into specialized variants chosen once

### liquid-dsp ff9be9a2d 2011-02-21 · `src/fft/src/fft_create_plan.c` · `FFT(_create_plan_r2r_1d)`
Signal: a plan or setup routine that unconditionally selects one implementation of an algorithm whose fast variant is only faster for certain input sizes.
Source: https://github.com/jgaeddert/liquid-dsp/commit/ff9be9a2d (MIT)
Before:
```c
case FFT_REDFT11:
    // DCT-IV
    p->execute = &FFT(_execute_REDFT11);   // always FFT-based
    p->xc = (TC*) malloc(4*p->n*sizeof(TC));
    p->yc = (TC*) malloc(4*p->n*sizeof(TC));
    p->internal_plan = FFT(_create_plan)(4*p->n, p->xc, p->yc, FFT_FORWARD, _flags);
    break;
```
After:
```c
p->is_radix2 = fft_is_radix2(p->n);
/* ... */
case FFT_REDFT11:
    // DCT-IV
    if (p->is_radix2) {
        p->xc = (TC*) malloc(4*p->n*sizeof(TC));
        p->yc = (TC*) malloc(4*p->n*sizeof(TC));
        p->internal_plan = FFT(_create_plan)(4*p->n, p->xc, p->yc, FFT_FORWARD, _flags);
        p->execute = &FFT(_execute_REDFT11_fft4n);
    } else {
        // compute regular DCT
        p->execute = &FFT(_execute_REDFT11);
    }
    break;
```

## ppsspp-122 — Dedicated fast path for the dominant special case

### Opus f512c920 2023-10-20 · `dnn/nnet.c` · `conv2d_3x3_float`
Signal: A generic convolution with runtime kernel width/height loops nested innermost, while nearly all call sites use one small fixed kernel size.
Source: https://github.com/xiph/opus/commit/f512c920 (BSD-3-Clause)
Before:
```c
/* generic conv2d_float: kernel loops are runtime-sized */
for (i=0;i<out_channels;i++) {
   OPUS_CLEAR(&out[i*hstride], height);
   for (m=0;m<in_channels;m++)
      for (t=0;t<ktime;t++)
         for (h=0;h<kheight;h++)
            for (j=0;j<height;j++)
               out[i*hstride + j] += weights[i*in_channels*ktime*kheight + m*ktime*kheight + t*kheight + h]
                                   * in[t*in_channels*in_stride + m*in_stride + j + h];
}
```
After:
```c
void conv2d_3x3_float(float *out, const float *weights, int in_channels, int out_channels, const float *in, int height, int hstride)
{
   int kheight, ktime;
   kheight = ktime = 3;
   in_stride = height+kheight-1;
   for (i=0;i<out_channels;i++) {
      OPUS_CLEAR(&out[i*hstride], height);
      for (m=0;m<in_channels;m++) {
         for (j=0;j<height;j++) {
            out[i*hstride + j] += weights[i*in_channels*ktime*kheight + m*ktime*kheight + 0*kheight + 0]*in[0*in_channels*in_stride + m*in_stride + j + 0]
                                + weights[i*in_channels*ktime*kheight + m*ktime*kheight + 0*kheight + 1]*in[0*in_channels*in_stride + m*in_stride + j + 1]
                                /* ... all 9 taps ... */
                                + weights[i*in_channels*ktime*kheight + m*ktime*kheight + 2*kheight + 2]*in[2*in_channels*in_stride + m*in_stride + j + 2];
         }
      }
   }
}
/* dispatch */
if (conv->kheight == 3 && conv->ktime == 3)
  conv2d_3x3_float(out, conv->float_weights, conv->in_channels, conv->out_channels, in_buf, height, hstride);
else
  conv2d_float(out, conv->float_weights, conv->in_channels, conv->out_channels, conv->ktime, conv->kheight, in_buf, height, hstride);
```

## ppsspp-141 — Precompute a full lookup table for a pure function of a small key

### liquid-dsp a2f64ec33 2011-01-12 · `src/fec/src/fec_hamming74.c` · `fec_hamming74_decode`
Signal: a decoder loop that computes a syndrome via parity dot products for each small codeword, branches on a nonzero syndrome to flip a bit, then shifts out the data bits.
Source: https://github.com/jgaeddert/liquid-dsp/commit/a2f64ec33 (MIT)
Before:
```c
for (i=0; i<_dec_msg_len; i++) {
    r0 = _msg_enc[2*i+0];
    r1 = _msg_enc[2*i+1];

    // compute syndromes
    z0 = (liquid_bdotprod_uint8(r0,0x55) << 0) |
         (liquid_bdotprod_uint8(r0,0x33) << 1) |
         (liquid_bdotprod_uint8(r0,0x0f) << 2);
    z1 = fec_hamming74_compute_syndrome(r1);

    if (z0) r0 ^= hamming74_bflip[z0];
    if (z1) r1 ^= hamming74_bflip[z1];

    s0 = (((0x10 & r0) >> 1) | ((0x07 & r0) >> 0));
    s1 = (((0x10 & r1) >> 1) | ((0x07 & r1) >> 0));

    _msg_dec[i] = (s0 << 4) | s1;
}
```
After:
```c
unsigned char hamming74_dec_gentab[128] = { 0x00, 0x00, 0x00, 0x03, /* ... */ };

for (i=0; i<_dec_msg_len; i++) {
    r0 = _msg_enc[2*i+0] & 0x7f;
    r1 = _msg_enc[2*i+1] & 0x7f;

    s0 = hamming74_dec_gentab[r0];
    s1 = hamming74_dec_gentab[r1];

    _msg_dec[i] = (s0 << 4) | s1;
}
```

### liquid-dsp c2e34500e 2011-07-27 · `src/fec/src/fec_hamming128.c` · `fec_hamming128_encode`
Signal: a function mapping a byte to a codeword by computing several parity bits with popcount/dot products and shuffling them into place, called per byte or inside a search loop.
Source: https://github.com/jgaeddert/liquid-dsp/commit/c2e34500e (MIT)
Before:
```c
unsigned int fec_hamming128_encode_symbol(unsigned int _sym_dec)
{
    if (_sym_dec >= (1<<8)) { /* error */ }
    unsigned int p1 = liquid_bdotprod_uint16(_sym_dec, HAMMING128_M1);
    unsigned int p2 = liquid_bdotprod_uint16(_sym_dec, HAMMING128_M2);
    unsigned int p4 = liquid_bdotprod_uint16(_sym_dec, HAMMING128_M4);
    unsigned int p8 = liquid_bdotprod_uint16(_sym_dec, HAMMING128_M8);
    return ((_sym_dec & 0x000f) << 0) | ((_sym_dec & 0x0070) << 1) |
           ((_sym_dec & 0x0080) << 2) |
           (p1 << 11) | (p2 << 10) | (p4 << 8) | (p8 << 4);
}

m0 = fec_hamming128_encode_symbol(s0);
m1 = fec_hamming128_encode_symbol(s1);
```
After:
```c
unsigned short int hamming128_enc_gentab[256] = {
    0x0000, 0x0111, 0x0c12, 0x0d03, 0x0414, 0x0505, 0x0806, 0x0917,
    /* ... */ };

m0 = hamming128_enc_gentab[s0];
m1 = hamming128_enc_gentab[s1];
```

## ppsspp-145 — Move tiny hot methods into the header so they inline

### Opus fd8fda99 2008-03-27 · `libcelt/entcode.h` · `ec_byte_bytes`
Signal: One-statement getter or reset functions defined in a .c file and declared in a header, called from other compilation units.
Source: https://github.com/xiph/opus/commit/fd8fda99 (BSD-3-Clause)
Before:
```c
/* entcode.h */
void ec_byte_reset(ec_byte_buffer *_b);
long ec_byte_bytes(ec_byte_buffer *_b);
/* entcode.c */
void ec_byte_reset(ec_byte_buffer *_b){
  _b->ptr=_b->buf;
}
long ec_byte_bytes(ec_byte_buffer *_b){
  return _b->ptr-_b->buf;
}
```
After:
```c
/* entcode.h */
static inline void ec_byte_reset(ec_byte_buffer *_b){
   _b->ptr=_b->buf;
}
static inline long ec_byte_bytes(ec_byte_buffer *_b){
   return _b->ptr-_b->buf;
}
```

## ppsspp-171 — Vector accumulate, then a cheap horizontal reduce

### liquid-dsp 5e11c7b56 2012-01-17 · `src/dotprod/src/dotprod_rrrf.mmx.c` · `dotprod_rrrf_execute_mmx`
Signal: a SIMD loop that extracts all lanes of each product vector and adds them to a scalar total on every iteration.
Source: https://github.com/jgaeddert/liquid-dsp/commit/5e11c7b56 (MIT)
Before:
```c
union { __m128 v; float w[4]; } s;
float total = 0.0f;
for (i=0; i<t; i+=4) {
    v = _mm_loadu_ps(&_x[i]);
    h = _mm_loadu_ps(&_q->h[i]);
    s.v = _mm_mul_ps(v, h);
    total += s.w[0] + s.w[1] + s.w[2] + s.w[3];
}
```
After:
```c
__m128 s;
union { __m128 v; float w[4]; } sum;
sum.v = _mm_load_ps(zeros);
for (i=0; i<t; i+=4) {
    v = _mm_loadu_ps(&_x[i]);
    h = _mm_loadu_ps(&_q->h[i]);
    s = _mm_mul_ps(v, h);
    sum.v = _mm_hadd_ps( sum.v, s );
}
__m128 z = _mm_load_ps(zeros);
sum.v = _mm_hadd_ps(sum.v, z);
sum.v = _mm_hadd_ps(sum.v, z);
float total = sum.w[0];
```

### liquid-dsp 0c8aa65ca 2022-11-19 · `src/dotprod/src/dotprod_rrrf.avx.c` · `dotprod_rrrf_execute_avx`
Signal: a vectorized reduction loop that calls a horizontal dot-product intrinsic (dpps/_mm_dp_ps/_mm256_dp_ps) on each iteration and adds the result to an accumulator.
Source: https://github.com/jgaeddert/liquid-dsp/commit/0c8aa65ca (MIT)
Before:
```c
__m256 sum = _mm256_setzero_ps();
unsigned int t = (_q->n >> 3) << 3;
for (i=0; i<t; i+=8) {
    v = _mm256_loadu_ps(&_x[i]);
    h = _mm256_load_ps(&_q->h[i]);
    s = _mm256_dp_ps(v, h, 0xff);
    sum = _mm256_add_ps(sum, s);
}
float w[8] __attribute__((aligned(32)));
_mm256_store_ps(w, sum);
float total = w[0] + w[4];
```
After:
```c
__m256 sum = _mm256_setzero_ps();
unsigned int t = (_q->n >> 3) << 3;
for (i=0; i<t; i+=8) {
    v = _mm256_loadu_ps(&_x[i]);
    h = _mm256_load_ps(&_q->h[i]);
    s = _mm256_mul_ps(v, h);
    sum = _mm256_add_ps(sum, s);
}
// fold down into single value
__m256 z = _mm256_setzero_ps();
sum = _mm256_hadd_ps(sum, z);
sum = _mm256_hadd_ps(sum, z);
float w[8] __attribute__((aligned(32)));
_mm256_store_ps(w, sum);
float total = w[0] + w[4];
```

### CMSIS-DSP 4b4d5322 2020-09-16 · `Source/SVMFunctions/arm_svm_linear_predict_f32.c` · `arm_svm_linear_predict_f32`
Signal: several vector accumulators each reduced horizontally to a scalar, then each multiplied by a different scalar weight and added together.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/4b4d5322 (Apache-2.0)
Before:
```c
sum += *pDualCoef++ * vecAddAcrossF32Mve(acc0);
sum += *pDualCoef++ * vecAddAcrossF32Mve(acc1);
sum += *pDualCoef++ * vecAddAcrossF32Mve(acc2);
sum += *pDualCoef++ * vecAddAcrossF32Mve(acc3);
pSrcA += numCols * 4;
```
After:
```c
acc0 = vmulq_n_f32(acc0, *pDualCoef++);
acc0 = vfmaq_n_f32(acc0, acc1, *pDualCoef++);
acc0 = vfmaq_n_f32(acc0, acc2, *pDualCoef++);
acc0 = vfmaq_n_f32(acc0, acc3, *pDualCoef++);
sum += vecAddAcrossF32Mve(acc0);
pSrcA += numCols * 4;
```

### CMSIS-DSP 3d5fb837 2022-08-10 · `Source/BasicMathFunctions/arm_dot_prod_f64.c` · `arm_dot_prod_f64`
Signal: a scalar loop accumulating products of two double arrays into a single sum, one element per iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/3d5fb837 (Apache-2.0)
Before:
```c
float64_t sum = 0.;
blkCnt = blockSize;
while (blkCnt > 0U)
{
    sum += (*pSrcA++) * (*pSrcB++);
    blkCnt--;
}
*result = sum;
```
After:
```c
float64_t sum = 0.;
float64x2_t sumV = vdupq_n_f64(0.0);
blkCnt = blockSize >> 1U;
while (blkCnt > 0U)
{
    float64x2_t a = vld1q_f64(pSrcA);
    float64x2_t b = vld1q_f64(pSrcB);
    sumV = vmlaq_f64(sumV, a, b);
    pSrcA += 2;
    pSrcB += 2;
    blkCnt--;
}
sum = vaddvq_f64(sumV);
blkCnt = blockSize & 1;
while (blkCnt > 0U)
{
    sum += (*pSrcA++) * (*pSrcB++);
    blkCnt--;
}
*result = sum;
```

## ppsspp-240 — Vectorize across independent items, not within one

### Opus 735c4070 2023-11-17 · `silk/x86/NSQ_del_dec_avx2.c` · `silk_noise_shape_quantizer_del_dec_avx2`
Signal: A per-sample loop that iterates over a small fixed number of independent candidate states, each running identical fixed-point filter arithmetic on its own copy of the state.
Source: https://github.com/xiph/opus/commit/735c4070 (BSD-3-Clause)
Before:
```c
typedef struct { opus_int32 sLPC_Q14[...]; opus_int32 sAR2_Q14[...]; /* ... */ } NSQ_del_dec_struct;
for( k = 0; k < nStatesDelayedDecision; k++ ) {
    psDD = &psDelDec[ k ];
    psLPC_Q14 = &psDD->sLPC_Q14[ NSQ_LPC_BUF_LENGTH - 1 + i ];
    /* short-term prediction, one state */
    out = silk_RSHIFT( order, 1 );
    out = silk_SMLAWB( out, psLPC_Q14[  0 ], a_Q12[ 0 ] );
    out = silk_SMLAWB( out, psLPC_Q14[ -1 ], a_Q12[ 1 ] );
    /* ... up to order taps ... */
    /* noise shaping, RD cost, etc. per state */
}
```
After:
```c
typedef struct { __m128i sLPC_Q14[...]; __m128i sAR2_Q14[...]; /* one lane per state */ } NSQ_del_dec_struct;
static OPUS_INLINE __m128i short_prediction_x4(const __m128i *buf32, const opus_int16 *coef16, opus_int order)
{
    __m256i out = _mm256_set1_epi32(order >> 1);
    out = _mm256_add_epi32(out, _mm256_mul_epi32(_mm256_cvtepi32_epi64(buf32[-0]), _mm256_set1_epi32(coef16[0] << 16)));
    out = _mm256_add_epi32(out, _mm256_mul_epi32(_mm256_cvtepi32_epi64(buf32[-1]), _mm256_set1_epi32(coef16[1] << 16)));
    /* ... up to order taps ... */
    return silk_cvtepi64_epi32_high(out);
}
/* per sample, all states at once: */
LPC_pred_Q14 = short_prediction_x4(&psDelDec->sLPC_Q14[NSQ_LPC_BUF_LENGTH - 1 + i], a_Q12, predictLPCOrder);
```

### Opus 43db5622 2016-09-01 · `silk/arm/biquad_alt_neon_intr.c` · `silk_biquad_alt_stride2_neon`
Signal: a scalar loop that updates S[0..3] for two interleaved channels with paired multiply-shift-accumulate statements and saturates each output separately to 16 bits.
Source: https://github.com/xiph/opus/commit/43db5622 (BSD-3-Clause)
Before:
```c
for( k = 0; k < len; k++ ) {
    out32_Q14[ 0 ] = silk_LSHIFT( silk_SMLAWB( S[ 0 ], B_Q28[ 0 ], in[ 2 * k + 0 ] ), 2 );
    out32_Q14[ 1 ] = silk_LSHIFT( silk_SMLAWB( S[ 2 ], B_Q28[ 0 ], in[ 2 * k + 1 ] ), 2 );
    S[ 0 ] = S[ 1 ] + silk_RSHIFT_ROUND( silk_SMULWB( out32_Q14[ 0 ], A0_L_Q28 ), 14 );
    S[ 2 ] = S[ 3 ] + silk_RSHIFT_ROUND( silk_SMULWB( out32_Q14[ 1 ], A0_L_Q28 ), 14 );
    S[ 0 ] = silk_SMLAWB( S[ 0 ], out32_Q14[ 0 ], A0_U_Q28 );
    S[ 2 ] = silk_SMLAWB( S[ 2 ], out32_Q14[ 1 ], A0_U_Q28 );
    /* ... S[1], S[3] similarly ... */
    out[ 2 * k + 0 ] = (opus_int16)silk_SAT16( silk_RSHIFT( out32_Q14[ 0 ] + (1<<14) - 1, 14 ) );
    out[ 2 * k + 1 ] = (opus_int16)silk_SAT16( silk_RSHIFT( out32_Q14[ 1 ] + (1<<14) - 1, 14 ) );
}
```
After:
```c
/* kernel: S_s32x4 holds {S0,S1 for ch0/ch1, S2,S3} */
*out32_Q14_s32x2 = vadd_s32( vget_low_s32( *S_s32x4 ), t_s32x2 );
*S_s32x4         = vcombine_s32( vget_high_s32( *S_s32x4 ), vdup_n_s32( 0 ) );
*out32_Q14_s32x2 = vshl_n_s32( *out32_Q14_s32x2, 2 );
out32_Q14_s32x4  = vcombine_s32( *out32_Q14_s32x2, *out32_Q14_s32x2 );
t_s32x4          = vqdmulhq_s32( out32_Q14_s32x4, A_L_s32x4 );
*S_s32x4         = vrsraq_n_s32( *S_s32x4, t_s32x4, 14 );
t_s32x4          = vqdmulhq_s32( out32_Q14_s32x4, A_U_s32x4 );
*S_s32x4         = vaddq_s32( *S_s32x4, t_s32x4 );
t_s32x4          = vqdmulhq_s32( in_s32x4, B_Q28_s32x4 );
*S_s32x4         = vaddq_s32( *S_s32x4, t_s32x4 );
/* main loop: two sample pairs per iteration, then */
out_s16x4 = vqshrn_n_s32( vaddq_s32( out32_Q14_s32x4, offset_s32x4 ), 14 );
vst1_s16( &out[ 2 * k ], out_s16x4 );
```
