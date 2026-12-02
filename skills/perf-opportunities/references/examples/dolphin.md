# Before/after examples for dolphin cards (3 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## dolphin-NNN /{p=1;print;next} /^## /{p=0} p' dolphin.md

## dolphin-129 — Order struct fields to remove padding

### Opus 86dd9840 2011-08-12 · `libcelt/modes.h`
Signal: A struct definition that alternates int-sized fields with pointer fields or pointer-containing sub-structs, leaving alignment holes on 64-bit platforms.
Source: https://github.com/xiph/opus/commit/86dd9840 (BSD-3-Clause)
Before:
```c
struct CELTMode {
   int          effEBands;
   opus_val16   preemph[4];
   const opus_int16 *eBands;
   int          nbAllocVectors;
   const unsigned char *allocVectors;
   mdct_lookup  mdct;
   const opus_val16 *window;
   int          maxLM;
   int          nbShortMdcts;
   int          shortMdctSize;
   const opus_int16 *logN;
   PulseCache   cache;
};
```
After:
```c
struct CELTMode {
   int          effEBands;
   opus_val16   preemph[4];
   const opus_int16 *eBands;
   int          maxLM;
   int          nbShortMdcts;
   int          shortMdctSize;
   int          nbAllocVectors;
   const unsigned char *allocVectors;
   const opus_int16 *logN;
   const opus_val16 *window;
   mdct_lookup  mdct;
   PulseCache   cache;
};
```

## dolphin-166 — Break a serial dependency chain with independent accumulators

### Opus 88c8b307 2023-10-20 · `dnn/vec_neon.h` · `cgemv8x4`
Signal: A SIMD dot-product loop where every iteration accumulates into the same one or two vector registers.
Source: https://github.com/xiph/opus/commit/88c8b307 (BSD-3-Clause)
Before:
```c
int32x4_t acc0, acc1;
acc0 = vdupq_n_s32(0);
acc1 = vdupq_n_s32(0);
for (j=0;j<cols;j+=4)
{
   int8x16_t vw0, vw1, vx;
   vx = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j]);
   vw0 = vld1q_s8(w);
   vw1 = vld1q_s8(&w[16]);
   acc0 = vdotprod(acc0, vw0, vx);
   acc1 = vdotprod(acc1, vw1, vx);
   w += 32;
}
```
After:
```c
int32x4_t acc0, acc1, acc2, acc3;   /* all zero */
j=0;
for (;j<cols-4;j+=8)
{
   int8x16_t vw0, vw1, vw2, vw3, vx0, vx1;
   vx0 = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j]);
   vw0 = vld1q_s8(w);
   vw1 = vld1q_s8(&w[16]);
   acc0 = vdotprod(acc0, vw0, vx0);
   acc1 = vdotprod(acc1, vw1, vx0);
   vx1 = (int8x16_t)vld1q_dup_s32((int*)(void*)&x[j+4]);
   vw2 = vld1q_s8(&w[32]);
   vw3 = vld1q_s8(&w[48]);
   acc2 = vdotprod(acc2, vw2, vx1);
   acc3 = vdotprod(acc3, vw3, vx1);
   w += 64;
}
acc0 = vaddq_s32(acc0, acc2);
acc1 = vaddq_s32(acc1, acc3);
for (;j<cols;j+=4) { /* original single-step loop */ }
```

## dolphin-190 — Retire hand-tuned routines once the platform library is better

### Opus 9c50c6bc 2008-03-28 · `libcelt/fixed_c5x.h`
Signal: Architecture-specific macro overrides that map simple arithmetic such as abs, min or max onto vendor intrinsics without a measurement showing a gain.
Source: https://github.com/xiph/opus/commit/9c50c6bc (BSD-3-Clause)
Before:
```c
#include "dsplib.h"
#undef ABS16
#define ABS16(x) _abss(x)
#undef ABS32
#define ABS32(x) _labss(x)
#undef MAX16
#define MAX16(a,b) _max(a,b)
```
After:
```c
#include "dsplib.h"
#undef MAX16
#define MAX16(a,b) _max(a,b)
```
