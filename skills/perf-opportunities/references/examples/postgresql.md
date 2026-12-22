# Before/after examples for postgresql cards (3 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## postgresql-NNN /{p=1;print;next} /^## /{p=0} p' postgresql.md

## postgresql-017 — Seek instead of scan: skip scan and skip-ahead intersection

### Generic form
Before:
```text
advance two cursors one element at a time until both inputs end
```
After:
```text
j = 0
for x in the sparse input a:
    step = 1
    while b[j + step - 1] < x: j += step; step *= 2     // bounds checked
    j = lower_bound(b[j .. j+step], x)
    if b[j] == x: emit x
```

## postgresql-021 — Use sublinear, byte-wise and backtrack-free text algorithms

### Generic form
Before:
```text
for i in 0..=len(h)-len(p):
    j = 0
    while j < len(p) and h[i+j] == p[j]: j += 1
    if j == len(p): return i
```
After:
```text
m = len(p); shift[all bytes] = m
for j in 0..m-1: shift[p[j]] = m-1-j
i = 0
while i + m <= len(h):
    c = h[i+m-1]
    if c == p[m-1] and h[i .. i+m] == p: return i
    i += shift[c]                      // skips up to m bytes
// pays for long needles, or a common first byte
```

## postgresql-086 — Shrink static lookup tables: narrower element types, sparse storage

### liquid-dsp 801b0ad9a 2011-07-19 · `src/utility/src/count_bits.c`
Signal: a lookup table of small counts or flags (values under 256) declared with int or wider elements and without const.
Source: https://github.com/jgaeddert/liquid-dsp/commit/801b0ad9a (MIT)
Before:
```c
// number of ones in a byte
unsigned int liquid_c_ones[256] = {
    0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4,
    /* ... */
    4, 5, 5, 6, 5, 6, 6, 7, 5, 6, 6, 7, 6, 7, 7, 8
};
unsigned char liquid_c_ones_mod2[256] = { /* ... */ };
```
After:
```c
// auto-generated file (do not edit)
unsigned const char liquid_c_ones[256] = {
    0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4,
    /* ... */
    4, 5, 5, 6, 5, 6, 6, 7, 5, 6, 6, 7, 6, 7, 7, 8};
unsigned const char liquid_c_ones_mod2[256] = { /* ... */ };
```

### Opus c1ca587d 2010-05-15 · `libcelt/modes.c`
Signal: A large constant array declared as int (or another wide type) whose literal values all fit in 0..255.
Source: https://github.com/xiph/opus/commit/c1ca587d (BSD-3-Clause)
Before:
```c
#define BITALLOC_SIZE 12
static const int band_allocation[BARK_BANDS*BITALLOC_SIZE] =
   {  4,  0,  0,  0,  0,  0,  0,  0,  0,  0, /* ... */
      2,  2,  1,  1,  2,  2,  1,  1,  1,  1, /* ... */
      /* ... all values small ... */
   };
```
After:
```c
#define BITALLOC_SIZE 12
static const unsigned char band_allocation[BARK_BANDS*BITALLOC_SIZE] =
   {  4,  0,  0,  0,  0,  0,  0,  0,  0,  0, /* ... */
      2,  2,  1,  1,  2,  2,  1,  1,  1,  1, /* ... */
      /* ... all values small ... */
   };
```

### Opus 41a5593c 2010-07-08 · `libcelt/kiss_fft.c` · `kiss_fft_alloc_twiddles`
Signal: An index or permutation array, sized by a transform length that is always small, stored with a full machine-word element type.
Source: https://github.com/xiph/opus/commit/41a5593c (BSD-3-Clause)
Before:
```c
struct kiss_fft_state {
    int nfft;
    int factors[2*MAXFACTORS];
    int *bitrev;
    kiss_twiddle_cpx *twiddles;
};
/* ... */
st->bitrev = (int*)KISS_FFT_MALLOC(sizeof(int)*nfft);
compute_bitrev_table(0, st->bitrev, 1, 1, st->factors, st);
```
After:
```c
struct kiss_fft_state {
    int nfft;
    int factors[2*MAXFACTORS];
    celt_int16 *bitrev;
    kiss_twiddle_cpx *twiddles;
};
/* ... */
st->bitrev = (celt_int16*)KISS_FFT_MALLOC(sizeof(celt_int16)*nfft);
compute_bitrev_table(0, st->bitrev, 1, 1, st->factors, st);
```
