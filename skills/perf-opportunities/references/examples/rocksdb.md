# Before/after examples for rocksdb cards (2 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## rocksdb-NNN /{p=1;print;next} /^## /{p=0} p' rocksdb.md

## rocksdb-115 — Hoist loop-invariant work out of the inner loop

### Opus 5da938b2 2011-01-21 · `libcelt/bands.c` · `anti_collapse`
Signal: A nested loop over channels then bands whose inner body recomputes transcendental or division-based values that depend only on the band index.
Source: https://github.com/xiph/opus/commit/5da938b2 (BSD-3-Clause)
Before:
```c
c=0; do
{
   for (i=start;i<end;i++)
   {
      N0 = m->eBands[i+1]-m->eBands[i];
      depth = (1+(pulses[i]>>BITRES))/(m->eBands[i+1]-m->eBands[i]<<LM);
      thresh = .3f*celt_exp2(-depth);
      Ediff = MAX16(0, logE[c*m->nbEBands+i]-MIN16(prev1logE[c*m->nbEBands+i],prev2logE[c*m->nbEBands+i]));
      r = 2.f*celt_exp2(-Ediff);
      r = MIN16(thresh, r);
      r = r*celt_rsqrt(N0<<LM);
      /* ... inject noise, renormalise ... */
   }
} while (++c<C);
```
After:
```c
for (i=start;i<end;i++)
{
   N0 = m->eBands[i+1]-m->eBands[i];
   depth = (1+(pulses[i]>>BITRES))/(m->eBands[i+1]-m->eBands[i]<<LM);
   thresh = .3f*celt_exp2(-depth);
   sqrt_1 = celt_rsqrt(N0<<LM);
   c=0; do
   {
      Ediff = MAX16(0, logE[c*m->nbEBands+i]-MIN16(prev1logE[c*m->nbEBands+i],prev2logE[c*m->nbEBands+i]));
      r = 2.f*celt_exp2(-Ediff);
      r = MIN16(thresh, r);
      r = r*sqrt_1;
      /* ... inject noise, renormalise ... */
   } while (++c<C);
}
```

### Opus 43a0de4a 2011-10-24 · `silk/fixed/encode_frame_FIX.c` · `silk_encode_frame_FIX`
Signal: A loop that memcpy's a large state structure into a backup at the start of every iteration and restores from that backup at the end, so the backup is identical each time.
Source: https://github.com/xiph/opus/commit/43a0de4a (BSD-3-Clause)
Before:
```c
for( iter = 0; ; iter++ ) {
    /* Copy part of the input state */
    silk_memcpy( &sRangeEnc_copy, psRangeEnc, sizeof( ec_enc ) );
    silk_memcpy( &sNSQ_copy, &psEnc->sCmn.sNSQ, sizeof( silk_nsq_state ) );
    seed_copy = psEnc->sCmn.indices.Seed;
    /* ... trial encode ... */
    /* Restore part of the input state */
    silk_memcpy( psRangeEnc, &sRangeEnc_copy, sizeof( ec_enc ) );
    silk_memcpy( &psEnc->sCmn.sNSQ, &sNSQ_copy, sizeof( silk_nsq_state ) );
    /* ... */
}
```
After:
```c
/* Copy part of the input state */
silk_memcpy( &sRangeEnc_copy, psRangeEnc, sizeof( ec_enc ) );
silk_memcpy( &sNSQ_copy, &psEnc->sCmn.sNSQ, sizeof( silk_nsq_state ) );
seed_copy = psEnc->sCmn.indices.Seed;
for( iter = 0; ; iter++ ) {
    /* ... trial encode ... */
    /* Restore part of the input state */
    silk_memcpy( psRangeEnc, &sRangeEnc_copy, sizeof( ec_enc ) );
    silk_memcpy( &psEnc->sCmn.sNSQ, &sNSQ_copy, sizeof( silk_nsq_state ) );
    /* ... */
}
```

## rocksdb-119 — Strength-reduce division and modulo

### Opus ec5d01cb 2014-01-20 · `celt/entcode.h` · `celt_udiv`
Signal: an unsigned integer division `n / d` in a hot path where d is known to be small (a few hundred at most) and the target has no fast divide instruction.
Source: https://github.com/xiph/opus/commit/ec5d01cb (BSD-3-Clause)
Before:
```c
unsigned ec_decode(ec_dec *_this,unsigned _ft){
  unsigned s;
  _this->ext=_this->rng/_ft;
  s=(unsigned)(_this->val/_this->ext);
  return _ft-EC_MINI(s+1,_ft);
}
```
After:
```c
/* SMALL_DIV_TABLE[i] = 2^32/(2*i+1) */
static inline opus_uint32 celt_udiv(opus_uint32 n, opus_uint32 d) {
   if (d>256)
      return n/d;
   else {
      opus_uint32 t, q;
      t = EC_ILOG(d&-d);
      q = (opus_uint64)SMALL_DIV_TABLE[d>>t]*(n>>(t-1))>>32;
      return q+(n-q*d >= d);
   }
}
unsigned ec_decode(ec_dec *_this,unsigned _ft){
  unsigned s;
  _this->ext=celt_udiv(_this->rng,_ft);
  s=(unsigned)(_this->val/_this->ext);
  return _ft-EC_MINI(s+1,_ft);
}
```

### Opus ad7b28ff 2014-01-30 · `celt/rate.c` · `interp_bits2pulses`
Signal: an integer division whose divisor is built as `small << k`, on a path where small divisors are much cheaper to divide by.
Source: https://github.com/xiph/opus/commit/ad7b28ff (BSD-3-Clause)
Before:
```c
ebits[j] = IMAX(0, (bits[j] + offset + (den<<(BITRES-1))));
ebits[j] = celt_udiv(ebits[j], den<<BITRES);
/* bands.c */
depth = celt_udiv(1+pulses[i], (m->eBands[i+1]-m->eBands[i])<<LM);
```
After:
```c
ebits[j] = IMAX(0, (bits[j] + offset + (den<<(BITRES-1))));
ebits[j] = celt_udiv(ebits[j], den)>>BITRES;
/* bands.c */
depth = celt_udiv(1+pulses[i], (m->eBands[i+1]-m->eBands[i]))>>LM;
```
