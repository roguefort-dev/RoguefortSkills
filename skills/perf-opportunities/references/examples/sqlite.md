# Before/after examples for sqlite cards (6 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## sqlite-NNN /{p=1;print;next} /^## /{p=0} p' sqlite.md

## sqlite-069 — Make one allocation for an object and its variable-size parts

### Opus 02a3527a 2010-08-27 · `libcelt/celt.c` · `celt_decoder_create`
Signal: A constructor that mallocs a struct and then mallocs several member buffers whose sizes depend only on construction parameters, with a destructor that frees each of them.
Source: https://github.com/xiph/opus/commit/02a3527a (BSD-3-Clause)
Before:
```c
struct CELTDecoder {
   /* ... */
   celt_sig *_decode_mem;
   celt_word16 *oldBandE;
   celt_word16 *lpc;
};
st = celt_alloc(sizeof(CELTDecoder));
st->_decode_mem = (celt_sig*)celt_alloc((DECODE_BUFFER_SIZE+st->overlap)*C*sizeof(celt_sig));
st->oldBandE = (celt_word16*)celt_alloc(C*mode->nbEBands*sizeof(celt_word16));
st->lpc = (celt_word16*)celt_alloc(C*LPC_ORDER*sizeof(celt_word16));
/* destroy: */
celt_free(st->_decode_mem);
celt_free(st->oldBandE);
celt_free(st->lpc);
celt_free(st);
```
After:
```c
struct CELTDecoder {
   /* ... */
   celt_sig _decode_mem[1];
};
int celt_decoder_get_size(const CELTMode *mode, int channels)
{
   return sizeof(struct CELTDecoder)
        + (channels*(DECODE_BUFFER_SIZE+mode->overlap)-1)*sizeof(celt_sig)
        + channels*LPC_ORDER*sizeof(celt_word16)
        + channels*mode->nbEBands*sizeof(celt_word16);
}
st = celt_alloc(celt_decoder_get_size(mode, channels));
/* in decode: */
lpc = (celt_word16*)(st->_decode_mem+(DECODE_BUFFER_SIZE+st->overlap)*C);
oldBandE = lpc+C*LPC_ORDER;
/* destroy: */
celt_free(st);
```

### Opus bcdfe634 2010-08-31 · `src/hybrid_encoder.c` · `hybrid_encoder_create`
Signal: A wrapper constructor that callocs itself and then separately mallocs or creates each owned sub-component, with matching individual frees in the destructor.
Source: https://github.com/xiph/opus/commit/bcdfe634 (BSD-3-Clause)
Before:
```c
st = calloc(sizeof(HybridEncoder), 1);
ret = SKP_Silk_SDK_Get_Encoder_Size(&encSizeBytes);
st->silk_enc = malloc(encSizeBytes);
/* ... */
st->celt_mode = celt_mode_create(Fs, Fs/50, NULL);
st->celt_enc = celt_encoder_create(st->celt_mode, 1, NULL);
/* destroy: */
free(st->silk_enc);
celt_encoder_destroy(st->celt_enc);
celt_mode_destroy(st->celt_mode);
free(st);
```
After:
```c
celtMode = celt_mode_create(Fs, Fs/50, NULL);
ret = SKP_Silk_SDK_Get_Encoder_Size(&silkEncSizeBytes);
celtEncSizeBytes = celt_encoder_get_size(celtMode, 1);
raw_state = calloc(sizeof(HybridEncoder)+silkEncSizeBytes+celtEncSizeBytes, 1);
st = (HybridEncoder*)raw_state;
st->silk_enc = (void*)(raw_state+sizeof(HybridEncoder));
st->celt_enc = (CELTEncoder*)(raw_state+sizeof(HybridEncoder)+silkEncSizeBytes);
/* ... */
st->celt_enc = celt_encoder_init(st->celt_enc, st->celt_mode, 1, NULL);
/* destroy: */
celt_mode_destroy(st->celt_mode);
free(st);
```

## sqlite-073 — Size allocations from actual need, and use all of what the allocator returns

### Opus b76888dc 2014-01-07 · `src/opus_decoder.c` · `opus_decode_float`
Signal: a wrapper that allocates a temporary buffer sized from the caller-supplied maximum length even though the input determines a much smaller real length.
Source: https://github.com/xiph/opus/commit/b76888dc (BSD-3-Clause)
Before:
```c
if(frame_size<=0)
   return OPUS_BAD_ARG;
ALLOC(out, frame_size*st->channels, opus_int16);
ret = opus_decode_native(st, data, len, out, frame_size, decode_fec, 0, NULL, 0);
```
After:
```c
if(frame_size<=0)
   return OPUS_BAD_ARG;
if (data != NULL && len > 0)
{
   nb_samples = opus_decoder_get_nb_samples(st, data, len);
   if (nb_samples>0)
      frame_size = IMIN(frame_size, nb_samples);
   else
      return OPUS_INVALID_PACKET;
}
ALLOC(out, frame_size*st->channels, opus_int16);
ret = opus_decode_native(st, data, len, out, frame_size, decode_fec, 0, NULL, 0);
```

### Opus 6b9087aa 2013-09-28 · `src/opus_encoder.c` · `opus_encode`
Signal: a conversion loop that copies a full lookahead-sized input into a temporary buffer while the consumer only reads the first frame of it.
Source: https://github.com/xiph/opus/commit/6b9087aa (BSD-3-Clause)
Before:
```c
ALLOC(in, analysis_frame_size*st->channels, float);
for (i=0;i<analysis_frame_size*st->channels;i++)
   in[i] = (1.0f/32768)*pcm[i];
ret = opus_encode_native(st, in, frame_size, data, max_data_bytes, 16, pcm, analysis_frame_size, /* ... */);
```
After:
```c
ALLOC(in, frame_size*st->channels, float);
for (i=0;i<frame_size*st->channels;i++)
   in[i] = (1.0f/32768)*pcm[i];
ret = opus_encode_native(st, in, frame_size, data, max_data_bytes, 16, pcm, analysis_frame_size, /* ... */);
```

## sqlite-103 — Use sentinels and always-valid objects so loops and fast paths need no extra tests

### Opus 7adca0e6 2008-04-18 · `libcelt/quant_pitch.c` · `vq_index`
Signal: An argmin loop that checks "first iteration or smaller than best" and indexes arrays as base[2*j] and base[2*j+1] inside the inner loop.
Source: https://github.com/xiph/opus/commit/7adca0e6 (BSD-3-Clause)
Before:
```c
celt_word32_t min_dist=0;
for (i=0;i<entries;i++) {
   celt_word32_t dist=0;
   for (j=0;j<len>>1;j++) {
      celt_pgain_t tmp1 = SHR16(SUB16(in[2*j],PGAIN_EVEN(codebook, ind)),1);
      celt_pgain_t tmp2 = SHR16(SUB16(in[2*j+1],PGAIN_ODD(codebook, ind)),1);
      ind++;
      dist = MAC16_16(dist, tmp1, tmp1);
      dist = MAC16_16(dist, tmp2, tmp2);
   }
   if (i==0 || dist<min_dist) { min_dist=dist; best_index=i; }
}
```
After:
```c
celt_word32_t min_dist=VERY_LARGE32;
for (i=0;i<entries;i++) {
   celt_word32_t dist=0;
   const celt_pgain_t *inp = in;
   j=0; do {
      celt_pgain_t tmp1 = SHR16(SUB16(*inp++,PGAIN_EVEN(codebook, ind)),1);
      celt_pgain_t tmp2 = SHR16(SUB16(*inp++,PGAIN_ODD(codebook, ind)),1);
      ind++;
      dist = MAC16_16(dist, tmp1, tmp1);
      dist = MAC16_16(dist, tmp2, tmp2);
   } while (++j<len>>1);
   if (dist<min_dist) { min_dist=dist; best_index=i; }
}
```

## sqlite-106 — Hand bulk copying and scanning to optimized library primitives

### liquid-dsp 3617071ec 2026-10-04 · `src/filter/src/iirfilt.proto.c` · `iirfilt_execute_norm`
Signal: a per-sample loop that shifts every element of a state array one slot toward the end, iterating from the last index down to one.
Source: https://github.com/jgaeddert/liquid-dsp/commit/3617071ec (MIT)
Before:
```c
    unsigned int i;
    // advance buffer
    for (i=_q->n-1; i>0; i--)
        _q->v[i] = _q->v[i-1];
    /* ... compute new v[0] and output ... */
```
After:
```c
    unsigned int i;
    // advance buffer
    memmove(_q->v+1, _q->v, (_q->n-1)*sizeof(*_q->v));
    /* ... compute new v[0] and output ... */
```

### liquid-dsp f394199bd 2026-10-04 · `src/matrix/src/matrix.math.proto.c` · `matrix_aug`
Signal: a nested loop copying elements one by one between rows of row-major matrices where each source row segment is contiguous in memory.
Source: https://github.com/jgaeddert/liquid-dsp/commit/f394199bd (MIT)
Before:
```c
    unsigned int r, c, n;
    for (r=0; r<_rz; r++) {
        n=0;
        for (c=0; c<_cx; c++)
            _z[r*_cz + n++] = _x[r*_cx + c];
        for (c=0; c<_cy; c++)
            _z[r*_cz + n++] = _y[r*_cy + c];
    }

    // zeros
    for (k=0; k<_r*_c; k++)
        _x[k] = 0.;
```
After:
```c
    unsigned int r;
    for (r=0; r<_rz; r++) {
        memmove(&_z[r*_cz],       &_x[r*_cx], _cx*sizeof(T));
        memmove(&_z[r*_cz + _cx], &_y[r*_cy], _cy*sizeof(T));
    }

    // zeros
    memset(_x, 0, _r*_c*sizeof(*_x));
```

### Opus ff072009 2013-12-08 · `src/opus_encoder.c` · `opus_encode_native`
Signal: a for loop whose body is only `dst[i] = src[i]` or `dst[i] = 0`, including overlapping shift-down copies of a history buffer.
Source: https://github.com/xiph/opus/commit/ff072009 (BSD-3-Clause)
Before:
```c
for (i=0;i<total_buffer*st->channels;i++)
   pcm_buf[i] = st->delay_buffer[(st->encoder_buffer-total_buffer)*st->channels+i];
/* ... */
for (i=0;i<prefill_offset;i++)
   st->delay_buffer[i]=0;
/* ... */
for (i=0;i<st->channels*(st->encoder_buffer-(frame_size+total_buffer));i++)
   st->delay_buffer[i] = st->delay_buffer[i+st->channels*frame_size];
for (;i<st->encoder_buffer*st->channels;i++)
   st->delay_buffer[i] = pcm_buf[(frame_size+total_buffer-st->encoder_buffer)*st->channels+i];
```
After:
```c
OPUS_COPY(pcm_buf, &st->delay_buffer[(st->encoder_buffer-total_buffer)*st->channels],
          total_buffer*st->channels);
/* ... */
OPUS_CLEAR(st->delay_buffer, prefill_offset);
/* ... */
if (st->channels*(st->encoder_buffer-(frame_size+total_buffer)) > 0)
{
   OPUS_MOVE(st->delay_buffer, &st->delay_buffer[st->channels*frame_size],
             st->channels*(st->encoder_buffer-frame_size-total_buffer));
   OPUS_COPY(&st->delay_buffer[st->channels*(st->encoder_buffer-frame_size-total_buffer)],
             &pcm_buf[0], (frame_size+total_buffer)*st->channels);
} else {
   OPUS_COPY(st->delay_buffer, &pcm_buf[(frame_size+total_buffer-st->encoder_buffer)*st->channels],
             st->encoder_buffer*st->channels);
}
```

## sqlite-115 — Unroll small fixed-work loops, and process full blocks with a separate tail

### liquid-dsp 1763681da 2012-07-23 · `src/dotprod/src/sumsq.c` · `liquid_sumsqf`
Signal: a simple reduction loop that accumulates one product per iteration into a scalar.
Source: https://github.com/jgaeddert/liquid-dsp/commit/1763681da (MIT)
Before:
```c
float r=0;
unsigned int i;
for (i=0; i<_n; i++)
    r += _v[i] * _v[i];
return r;
```
After:
```c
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
```

### liquid-dsp 84bfad917 2012-04-29 · `src/fft/src/fft_radix2.c` · `FFT(_execute_radix2)`
Signal: a tight loop that performs a single indexed gather copy `out[i] = in[idx[i]]` per iteration over a power-of-two length.
Source: https://github.com/jgaeddert/liquid-dsp/commit/84bfad917 (MIT)
Before:
```c
unsigned int i;
for (i=0; i<_q->nfft; i++)
    _q->y[i] = _q->x[ _q->data.radix2.index_rev[i] ];
```
After:
```c
unsigned int i;
unsigned int nfft4 = (_q->nfft>>2)<<2;  // floor(_nfft/4)
for (i=0; i<nfft4; i+=4) {
    _q->y[i  ] = _q->x[ _q->data.radix2.index_rev[i  ] ];
    _q->y[i+1] = _q->x[ _q->data.radix2.index_rev[i+1] ];
    _q->y[i+2] = _q->x[ _q->data.radix2.index_rev[i+2] ];
    _q->y[i+3] = _q->x[ _q->data.radix2.index_rev[i+3] ];
}
```

### Opus 81fc1497 2025-08-22 · `celt/mips/pitch_mipsr1.h` · `xcorr_kernel_mips`
Signal: an unrolled accumulation loop followed by a sequence of "if (j++ < len)" blocks that each process one leftover element.
Source: https://github.com/xiph/opus/commit/81fc1497 (BSD-3-Clause)
Before:
```c
for (j=0;j<len-3;j+=4) { /* 4 steps of 4 MACs, rotating y_0..y_3 */ }
if (j++<len)
{
   opus_val16 tmp = *x++;
   y_3=*y++;
   sum_0 = __builtin_mips_madd(sum_0, tmp, y_0);
   sum_1 = __builtin_mips_madd(sum_1, tmp, y_1);
   sum_2 = __builtin_mips_madd(sum_2, tmp, y_2);
   sum_3 = __builtin_mips_madd(sum_3, tmp, y_3);
}
if (j++<len) { /* next element */ }
if (j<len)   { /* next element */ }
```
After:
```c
for (j=0;j<len-3;j+=4) { /* 4 steps of 4 MACs, rotating y_0..y_3 */ }
switch (len & 3) {
case 3:
   sum_0 = MIPS_MAC(sum_0, x[2], y_2);  /* ... */
   sum_0 = MIPS_MAC(sum_0, x[1], y_1);  /* ... */
   sum_0 = MIPS_MAC(sum_0, x[0], y_0);  /* ... */
   break;
case 2: /* x[1], x[0] */ break;
case 1:
   sum_0 = MIPS_MAC(sum_0, x[0], y_0);
   sum_1 = MIPS_MAC(sum_1, x[0], y_1);
   sum_2 = MIPS_MAC(sum_2, x[0], y_2);
   sum_3 = MIPS_MAC(sum_3, x[0], y[0]);
   break;
case 0: break;
}
```

### Opus ab9082c0 2025-08-23 · `celt/mips/kiss_fft_mipsr1.h` · `fft_downshift`
Signal: a loop over complex samples doing one or two shifts per element with no unrolling.
Source: https://github.com/xiph/opus/commit/ab9082c0 (BSD-3-Clause)
Before:
```c
if (shift == 1) {
   for (i=0;i<N;i++) {
      x[i].r = SHR32(x[i].r, 1);
      x[i].i = SHR32(x[i].i, 1);
   }
} else if (shift>0) {
   for (i=0;i<N;i++) {
      x[i].r = PSHR32(x[i].r, shift);
      x[i].i = PSHR32(x[i].i, shift);
   }
}
```
After:
```c
if (shift == 1) {
    for (i = 0; i < N - 1; i += 2) {
        x[i].r   = SHR32(x[i].r,   1);
        x[i].i   = SHR32(x[i].i,   1);
        x[i+1].r = SHR32(x[i+1].r, 1);
        x[i+1].i = SHR32(x[i+1].i, 1);
    }
    if (N & 1) { x[i].r = SHR32(x[i].r, 1); x[i].i = SHR32(x[i].i, 1); }
} else if (shift > 0) {
    for (i = 0; i < N - 3; i += 4) {
        x[i].r   = PSHR32(x[i].r,   shift);  x[i].i   = PSHR32(x[i].i,   shift);
        x[i+1].r = PSHR32(x[i+1].r, shift);  x[i+1].i = PSHR32(x[i+1].i, shift);
        x[i+2].r = PSHR32(x[i+2].r, shift);  x[i+2].i = PSHR32(x[i+2].i, shift);
        x[i+3].r = PSHR32(x[i+3].r, shift);  x[i+3].i = PSHR32(x[i+3].i, shift);
    }
    switch (N & 3) { /* 3, 2, 1 leftover elements */ }
}
```

## sqlite-119 — Use hardware instructions through intrinsics: byte swap, count leading zeros, wide multiply

### CMSIS-DSP 9e4b2a93 2020-06-25 · `Source/TransformFunctions/arm_cfft_radix4_q15.c` · `arm_radix4_butterfly_q15`
Signal: an expression that merges two 32-bit values by masking one with 0xFFFF0000 and the other with 0x0000FFFF and OR-ing them together.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/9e4b2a93 (Apache-2.0)
Before:
```c
out1 = __SMUAD(C2, R) >> 16U;
out2 = __SMUSDX(C2, R);
write_q15x2_ia(&pSi1, (q31_t)((out2) & 0xFFFF0000) | (out1 & 0x0000FFFF));
/* ... */
write_q15x2_ia(&pSi2, ((out2) & 0xFFFF0000) | ((out1) & 0x0000FFFF));
```
After:
```c
out1 = __SMUAD(C2, R) >> 16U;
out2 = __SMUSDX(C2, R);
write_q15x2_ia(&pSi1, (q31_t)__PKHBT(out1, out2, 0));
/* ... */
write_q15x2_ia(&pSi2, __PKHBT(out1, out2, 0));
```

### CMSIS-DSP 365d9108 2016-09-14 · `Source/MatrixFunctions/arm_mat_mult_fast_q31.c` · `arm_mat_mult_fast_q31`
Signal: an inner loop that shifts a 32-bit accumulator into a 64-bit value, adds a 64-bit product, and shifts back down by 32 on every iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/365d9108 (Apache-2.0)
Before:
```c
while (colCnt > 0u) {
  inB1 = *pIn2; pIn2 += numColsB;
  inA1 = pIn1[0];
  inA2 = pIn1[1];
  inB2 = *pIn2; pIn2 += numColsB;
  sum = (q31_t)((((q63_t)sum << 32) + ((q63_t)inA1 * inB1)) >> 32);
  sum = (q31_t)((((q63_t)sum << 32) + ((q63_t)inA2 * inB2)) >> 32);
  /* ... two more terms ... */
  pIn1 += 4u;
  colCnt--;
}
```
After:
```c
/* fallback for cores without the instruction */
static inline int32_t __SMMLA(int32_t x, int32_t y, int32_t sum)
{
  return (sum + (int32_t)(((int64_t)x * y) >> 32));
}

while (colCnt > 0u) {
  inA1 = *pInA++;
  inB1 = pInB[0];
  inA2 = *pInA2++;
  inB2 = pInB[1];
  pInB += numColsB;
  sum  = __SMMLA(inA1, inB1, sum);
  sum2 = __SMMLA(inA1, inB2, sum2);
  sum3 = __SMMLA(inA2, inB1, sum3);
  sum4 = __SMMLA(inA2, inB2, sum4);
  colCnt--;
}
```
