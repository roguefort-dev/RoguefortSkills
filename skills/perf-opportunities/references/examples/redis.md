# Before/after examples for redis cards (2 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## redis-NNN /{p=1;print;next} /^## /{p=0} p' redis.md

## redis-018 — Merge-join two sorted sequences instead of seeking per element

### liquid-dsp 33a0e8e5f 2012-07-18 · `src/matrix/src/smatrix.c` · `SMATRIX(_mul)`
Signal: two nested loops that compare every element of one sorted index list against every element of another to find matches.
Source: https://github.com/jgaeddert/liquid-dsp/commit/33a0e8e5f (MIT)
Before:
```c
T p = 0;
int set_value = 0;
for (i=0; i<nnz_a_r; i++) {
    for (j=0; j<nnz_b_c; j++) {
        if (_a->mlist[r][i] == _b->nlist[c][j]) {
            p += _a->mvals[r][i] * _b->nvals[c][j];
            set_value = 1;
        }
    }
}
```
After:
```c
T p = 0;
int set_value = 0;
i=0;
j=0;
while (i < nnz_a_row && j < nnz_b_col) {
    unsigned int ca = _a->mlist[r][i];
    unsigned int rb = _b->nlist[c][j];
    if (ca == rb) {
        p += _a->mvals[r][i] * _b->nvals[c][j];
        set_value = 1;
        i++;
        j++;
    } else if (ca < rb)
        i++;
    else
        j++;
}
```

## redis-104 — Compute derived values once per request and pass them along

### Opus 7a56741b 2009-06-13 · `libcelt/celt.c` · `celt_encode_float`
Signal: Two or more functions called on the same array that each apply the same expensive transform (log, sqrt, exp) to every element before using it.
Source: https://github.com/xiph/opus/commit/7a56741b (BSD-3-Clause)
Before:
```c
compute_band_energies(st->mode, freq, bandE);
if (shortBlocks || intra_decision(bandE, st->oldBandE, nbEBands)) /* ... */;
coarse_needed = quant_coarse_energy(st->mode, bandE, /* ... */);
/* intra_decision */
for (i=0;i<len;i++) {
   celt_word16_t d = SUB16(amp2Log(eBands[i]), oldEBands[i]);
   dist = MAC16_16(dist, d,d);
}
/* quant_coarse_energy_mono */
x = amp2Log(eBands[i]);
```
After:
```c
compute_band_energies(st->mode, freq, bandE);
for (i=0;i<st->mode->nbEBands*C;i++)
   bandLogE[i] = amp2Log(bandE[i]);
if (shortBlocks || intra_decision(bandLogE, st->oldBandE, nbEBands)) /* ... */;
coarse_needed = quant_coarse_energy(st->mode, bandLogE, /* ... */);
/* intra_decision */
for (i=0;i<len;i++) {
   celt_word16_t d = SUB16(eBands[i], oldEBands[i]);
   dist = MAC16_16(dist, d,d);
}
/* quant_coarse_energy_mono */
x = eBands[i];
```

### Opus d883670b 2008-04-04 · `libcelt/cwrs.c` · `decode_comb32`
Signal: Two functions called back to back with the same parameters that each allocate and fill an identical lookup table before using it.
Source: https://github.com/xiph/opus/commit/d883670b (BSD-3-Clause)
Before:
```c
celt_uint32_t ncwrs(int _n,int _m){
   ALLOC(nc,_n+1, celt_uint32_t);
   for (i=0;i<_n+1;i++) nc[i] = 1;
   for (i=0;i<_m;i++) next_ncwrs32(nc, _n+1, 0);
   return nc[_n];
}
void cwrsi(int _n,int _m,celt_uint32_t _i,int *_x,int *_s){
   ALLOC(nc,_n+1, celt_uint32_t);
   for (j=0;j<_n+1;j++) nc[j] = 1;
   for (k=0;k<_m-1;k++) next_ncwrs32(nc, _n+1, 0);
   /* ... unrank using nc ... */
}
cwrsi(N, K, ec_dec_uint(dec, ncwrs(N, K)), comb, signs);
```
After:
```c
celt_uint32_t ncwrs_u32(int _n,int _m,celt_uint32_t *_u){
  memset(_u,0,_n*sizeof(*_u));
  for(k=1;k<_m;k++)unext32(_u,_n,2);
  return ncwrs_unext32(_n,_u);   /* leaves column _m in _u */
}
void cwrsi32(int _n,int _m,celt_uint32_t _i,int *_x,int *_s,celt_uint32_t *_u){
  /* ... unrank using _u directly ... */
}
static inline void decode_comb32(int _n,int _m,int *_x,int *_s,ec_dec *_dec){
  ALLOC(u,_n,celt_uint32_t);
  cwrsi32(_n,_m,ec_dec_uint(_dec,ncwrs_u32(_n,_m,u)),_x,_s,u);
}
```
