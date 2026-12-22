# Before/after examples for melonds cards (8 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## melonds-NNN /{p=1;print;next} /^## /{p=0} p' melonds.md

## melonds-004 — Fixed-slot event table with an occupancy bitmask

### Generic form
Before:
```text
each step:
    for every component: if component.due(now): run it
```
After:
```text
deadline[KINDS], active bitmask
schedule(k, t): deadline[k] = t; active |= 1 << k
next(): best = END; m = active
    while m != 0:
        k = lowest_set_bit(m); m = m & (m-1)
        if deadline[k] < best: best = deadline[k]; who = k
// for a few dozen kinds at most
```

## melonds-016 — Multiply by a precomputed reciprocal instead of dividing

### Generic form
Before:
```text
for i in 0..n:
    out[i] = x[i] / d            // d fixed for the loop, known at run time
```
After:
```text
r = floor((2^64 - 1) / d) + 1     // once per divisor, d >= 2
for i in 0..n:
    out[i] = high_64_bits(x[i] * r)   // exact for 32-bit unsigned x
```

## melonds-017 — Split a loop by region so classification happens once per region

### Generic form
Before:
```text
for k in 0..n:                    # 0 <= D <= H
  if k < D: out[k] = x[k] + history[H + k - D]
  else:     out[k] = x[k] + x[k - D]
```
After:
```text
cut = min(D, n)
for k in 0..cut:   out[k] = x[k] + history[H - D + k]
for k in cut..n:   out[k] = x[k] + x[k - D]   # no test, vectorises
```

### Opus bc469b8e 2013-06-15 · `celt/cwrs.c` · `cwrsi`
Signal: a loop that reads a symmetric table as table[min(a,b)][max(a,b)] on every iteration while one index changes monotonically.
Source: https://github.com/xiph/opus/commit/bc469b8e (BSD-3-Clause)
Before:
```c
#define CELT_PVQ_U(_n,_k) (CELT_PVQ_U_ROW[IMIN(_n,_k)][IMAX(_n,_k)])
k0=_k;
for(p=CELT_PVQ_U(_n,_k);p>_i;p=CELT_PVQ_U(_n,_k))_k--;
_i-=p;
```
After:
```c
k0=_k;
p=CELT_PVQ_U(_n,_k);
if(_k>_n){
  const opus_uint32 *row;
  row=CELT_PVQ_U_ROW[_n];
  for(;p>_i&&_k>_n;p=row[_k])_k--;
}
for(;p>_i;p=CELT_PVQ_U_ROW[_k][_n])_k--;
_i-=p;
```

### Opus 533dbe70 2013-06-15 · `celt/cwrs.c` · `cwrsi`
Signal: a linear search loop whose condition includes both a value test and a bound test, where the bound value could be checked once before entering.
Source: https://github.com/xiph/opus/commit/533dbe70 (BSD-3-Clause)
Before:
```c
p=CELT_PVQ_U(_n,_k);
if(_k>_n){
  const opus_uint32 *row;
  row=CELT_PVQ_U_ROW[_n];
  for(;p>_i&&_k>_n;p=row[_k])_k--;
}
for(;p>_i;p=CELT_PVQ_U_ROW[_k][_n])_k--;
```
After:
```c
p=CELT_PVQ_U(_n,_k);
if(_k>_n){
  const opus_uint32 *row;
  opus_uint32        q;
  row=CELT_PVQ_U_ROW[_n];
  q=row[_n];
  if(q>_i){
    p=q;
    _k=_n;
  }
  else for(;p>_i;p=row[_k])_k--;
}
for(;p>_i;p=CELT_PVQ_U_ROW[_k][_n])_k--;
```

## melonds-032 — Replace per-element modulo with a wrapping counter

### Generic form
Before:
```text
for i in 0..n:
    phase = i % N
    use(phase)
```
After:
```text
phase = 0
for i in 0..n:
    use(phase)
    phase += 1
    if phase == N: phase = 0
```

## melonds-050 — Swap buffer pointers instead of copying buffers

### Opus 44c63350 2008-03-25 · `libcelt/vq.c` · `alg_quant`
Signal: a per-iteration block that copies an entire array to a second buffer, modifies one element of the copy, then swaps the buffer pointers.
Source: https://github.com/xiph/opus/commit/44c63350 (BSD-3-Clause)
Before:
```c
for (n=0;n<N;n++)
   ny[n] = y[n];
ny[nbest.pos] += s;
for (n=0;n<N;n++)
   iny[n] = iy[n];
iny[nbest.pos] += is;
xy = nbest.xy; yy = nbest.yy; yp = nbest.yp;
tmp_ny = ny;   ny = y;   y = tmp_ny;
tmp_iny = iny; iny = iy; iy = tmp_iny;
```
After:
```c
is = signx[j]*pulsesAtOnce;
s = SHL16(is, yshift);
xy = xy + MULT16_16(s,X[j]);
yy = yy + 2*MULT16_16(s,y[j]) + MULT16_16(s,s);
yp = yp + MULT16_16(s, P[j]);
y[j] += s;
iy[j] += is;
```

### Opus fe419836 2008-02-12 · `libcelt/vq.c` · `alg_quant`
Signal: a loop that copies whole arrays from a "next" buffer to a "current" buffer (or shifts rows of a 2-D array down a ranked list) element by element on every iteration.
Source: https://github.com/xiph/opus/commit/fe419836 (BSD-3-Clause)
Before:
```c
float y[L][N];   int iy[L][N];
float ny[L][N];  int iny[L][N];
/* ... insert new best at position id ... */
for (k=L-1;k>id;k--)
{
   for (n=0;n<N;n++)
      ny[k][n] = ny[k-1][n];
   for (n=0;n<N;n++)
      iny[k][n] = iny[k-1][n];
}
/* ... end of iteration ... */
for (k=0;k<L;k++)
{
   for (n=0;n<N;n++)
      y[k][n] = ny[k][n];
   for (n=0;n<N;n++)
      iy[k][n] = iny[k][n];
}
```
After:
```c
float _y[L][N], _ny[L][N];  int _iy[L][N], _iny[L][N];
float *(ny[L]), *(y[L]);    int *(iny[L]), *(iy[L]);
for (m=0;m<L;m++) { ny[m]=_ny[m]; iny[m]=_iny[m]; y[m]=_y[m]; iy[m]=_iy[m]; }
/* ... insert new best at position id ... */
tmp_ny = ny[L-1]; tmp_iny = iny[L-1];
for (k=L-1;k>id;k--)
{
   ny[k] = ny[k-1];
   iny[k] = iny[k-1];
}
ny[id] = tmp_ny; iny[id] = tmp_iny;
/* ... end of iteration ... */
for (k=0;k<L;k++)
{
   tmp_ny = ny[k];   ny[k] = y[k];   y[k] = tmp_ny;
   tmp_iny = iny[k]; iny[k] = iy[k]; iy[k] = tmp_iny;
}
```

## melonds-116 — Declare constant tables constexpr

### Opus 79a6f4d2 2012-08-29 · `silk/fixed/apply_sine_window_FIX.c`
Signal: a file-scope or function-static table initialised with constants and never modified, but declared without `const`.
Source: https://github.com/xiph/opus/commit/79a6f4d2 (BSD-3-Clause)
Before:
```c
static opus_int16 freq_table_Q16[ 27 ] = {
   12111,    9804,    8235,    7100,    6239, /* ... */
};

static const char *error_strings[8] = {
   "success", "invalid argument", /* ... */
};
```
After:
```c
static const opus_int16 freq_table_Q16[ 27 ] = {
   12111,    9804,    8235,    7100,    6239, /* ... */
};

static const char * const error_strings[8] = {
   "success", "invalid argument", /* ... */
};
```

## melonds-126 — Build lookup tables at compile time with constexpr

### Opus b76ee706 2008-03-10 · `libcelt/dump_modes.c` · `dump_modes`
Signal: an initialisation routine that computes a table with costly math from constants known at build time and stores it in heap memory on every startup.
Source: https://github.com/xiph/opus/commit/b76ee706 (BSD-3-Clause)
Before:
```c
/* generated static mode */
fprintf(file, "allocVectors%d_%d,\t/* allocVectors */\n", mode->Fs, mode->mdctSize);
fprintf(file, "0,\t/* bits */\n");

/* celt_mode_create(), always */
mdct_init(&mode->mdct, 2*mode->mdctSize);
compute_alloc_cache(mode);
```
After:
```c
/* generated static mode */
for (j=0;j<mode->nbEBands;j++)
{
   fprintf (file, "const int allocCache_band%d[MAX_PULSES] = {\n", j);
   for (k=0;k<MAX_PULSES;k++)
      fprintf (file, "%2d, ", mode->bits[j][k]);
   fprintf (file, "};\n");
}
/* ... allocCache pointer array ... */
fprintf(file, "allocCache%d_%d_%d,\t/* bits */\n", mode->Fs, mode->mdctSize, mode->nbChannels);

/* celt_mode_create() */
#ifndef STATIC_MODES
   compute_alloc_cache(mode);
#endif
mdct_init(&mode->mdct, 2*mode->mdctSize);
```

## melonds-129 — Serialise into a memory buffer, then write once

### Generic form
Before:
```text
for field in fields: write(file, field)
```
After:
```text
buffer = growable bytes
for field in fields: append field to buffer
write(file, buffer)                          // one call
// memory grows with the state; the same buffer serves in-memory snapshots
```
