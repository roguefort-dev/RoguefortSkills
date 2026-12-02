# Before/after examples for haproxy cards (5 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## haproxy-NNN /{p=1;print;next} /^## /{p=0} p' haproxy.md

## haproxy-042 — Pay once at ingest: index, canonicalize and parse a single time

### liquid-dsp 2409e6bc6 2009-02-15 · `src/framing/src/framesync.c` · `FRAMESYNC(_correlate)`
Signal: a loop over a sliding window that recomputes an absolute value or magnitude of every stored element each time one new sample is pushed.
Source: https://github.com/jgaeddert/liquid-dsp/commit/2409e6bc6 (MIT)
Before:
```c
WINDOW(_push)(_fs->sym,  _sym);
WINDOW(_push)(_fs->sym2, _sym*_sym);

TI * r;
WINDOW(_read)(_fs->sym2, &r);
float e=0.0f;
for (i=0; i<_fs->n; i++)
    e += ABS(r[i]) * ABS(r[i]);
e /= _fs->n;
```
After:
```c
WINDOW(_push)(_fs->sym,  _sym);
WINDOW(_push)(_fs->sym2, ABS(_sym)*ABS(_sym));

TI * r2;
WINDOW(_read)(_fs->sym2, &r2);
float e=0.0f;
for (i=0; i<_fs->n; i++)
    e += r2[i];
e /= _fs->n;
```

## haproxy-076 — Create hot-path resources at startup instead of lazily under a lock

### Opus f7cec83c 2008-04-18 · `libcelt/stack_alloc.h`
Signal: A macro or prologue at the top of many hot functions that tests whether a global buffer is null and allocates it if so.
Source: https://github.com/xiph/opus/commit/f7cec83c (BSD-3-Clause)
Before:
```c
#define ALLOC_STACK(stack) (stack = (stack==0) ? celt_alloc_scratch(25000) : stack)
#define SAVE_STACK char *_saved_stack; ALLOC_STACK(global_stack);_saved_stack = global_stack;
/* every processing function: */
SAVE_STACK;
```
After:
```c
#define SAVE_STACK char *_saved_stack = global_stack;
#define ALLOC_STACK (global_stack = (global_stack==0) ? celt_alloc_scratch(25000) : global_stack)
/* celt_mode_create (setup path only): */
ALLOC_STACK;
/* every processing function: */
SAVE_STACK;
```

## haproxy-078 — Resolve static decisions once at load time, not per event

### Opus 4ce9205f 2008-04-23 · `libcelt/quant_bands.c` · `quant_energy_mono`
Signal: A per-frame loop over bands that calls a helper which divides by an expression of the loop index and constant parameters, giving the same result every frame.
Source: https://github.com/xiph/opus/commit/4ce9205f (BSD-3-Clause)
Before:
```c
static int ec_laplace_get_start_freq(int decay)
{
   return (((ec_uint32)32767)*(16384-decay))/(16384+decay);
}
void ec_laplace_encode(ec_enc *enc, int value, int decay)
{
   int fs = ec_laplace_get_start_freq(decay);
   /* ... encode with fs ... */
}
/* per frame, per band */
for (i=0;i<m->nbEBands;i++)
   ec_laplace_encode(enc, qi, 6000-i*200);
```
After:
```c
int *quant_prob_alloc(const CELTMode *m)
{
   int *prob = celt_alloc(2*m->nbEBands*sizeof(int));
   for (i=0;i<m->nbEBands;i++) {
      prob[2*i] = 6000-i*200;
      prob[2*i+1] = ec_laplace_get_start_freq(prob[2*i]);
   }
   return prob;
}
/* per frame, per band */
for (i=0;i<m->nbEBands;i++)
   ec_laplace_encode_start(enc, qi, prob[2*i], prob[2*i+1]);
```

## haproxy-093 — Keep values in locals so the compiler can keep them in registers

### Opus c8ce2ef3 2012-10-25 · `celt/celt.c` · `deemphasis`
Signal: a hot loop that stores through one pointer and reads constants through another pointer parameter on every iteration.
Source: https://github.com/xiph/opus/commit/c8ce2ef3 (BSD-3-Clause)
Before:
```c
static void deemphasis(celt_sig *in[], opus_val16 *pcm, int N, int C,
      int downsample, const opus_val16 *coef, celt_sig *mem, celt_sig *scratch)
{
   /* ... */
   for (j=0;j<N;j++)
   {
      celt_sig tmp = x[j] + m;
      m = MULT16_32_Q15(coef[0], tmp)
        - MULT16_32_Q15(coef[1], x[j]);
      tmp = SHL32(MULT16_32_Q15(coef[3], tmp), 2);
      scratch[j] = tmp;
   }
}
```
After:
```c
static void deemphasis(celt_sig *in[], opus_val16 *pcm, int N, int C,
      int downsample, const opus_val16 *coef, celt_sig *mem, celt_sig *scratch)
{
   opus_val16 coef0 = coef[0], coef1 = coef[1];
   /* ... */
   opus_val16 coef3 = coef[3];
   for (j=0;j<N;j++)
   {
      celt_sig tmp = x[j] + m;
      m = MULT16_32_Q15(coef0, tmp)
        - MULT16_32_Q15(coef1, x[j]);
      tmp = SHL32(MULT16_32_Q15(coef3, tmp), 2);
      scratch[j] = tmp;
   }
}
```

### Opus 86da2c8b 2011-03-11 · `libcelt/rate.c` · `compute_allocation`
Signal: A loop body that does several read-modify-write steps on a[j] through a pointer while also reading other arrays through pointers that the compiler cannot prove are distinct.
Source: https://github.com/xiph/opus/commit/86da2c8b (BSD-3-Clause)
Before:
```c
for (j=end;j-->start;)
{
   int N = m->eBands[j+1]-m->eBands[j];
   bits1[j] = C*N*m->allocVectors[mid*len+j]<<LM>>2;
   if (bits1[j] > 0)
      bits1[j] = IMAX(0, bits1[j] + trim_offset[j]);
   bits1[j] += offsets[j];
   if (bits1[j] >= thresh[j] || done)
   {
      done = 1;
      psum += IMIN(bits1[j], cap[j]);
   } else {
      if (bits1[j] >= C<<BITRES)
         psum += C<<BITRES;
   }
}
```
After:
```c
for (j=end;j-->start;)
{
   int bitsj;
   int N = m->eBands[j+1]-m->eBands[j];
   bitsj = C*N*m->allocVectors[mid*len+j]<<LM>>2;
   if (bitsj > 0)
      bitsj = IMAX(0, bitsj + trim_offset[j]);
   bitsj += offsets[j];
   if (bitsj >= thresh[j] || done)
   {
      done = 1;
      psum += IMIN(bitsj, cap[j]);
   } else {
      if (bitsj >= C<<BITRES)
         psum += C<<BITRES;
   }
}
```

## haproxy-179 — Microbenchmark primitives in isolation, in units that transfer

### liquid-dsp b9de9d403 2008-10-29 · `src/fft/bench/fft_benchmark.h` · `fft_bench`
Signal: a performance-critical transform with no benchmark that times repeated calls across input sizes.
Source: https://github.com/jgaeddert/liquid-dsp/commit/b9de9d403 (MIT)
Before:
```c
/* no benchmark for the FFT */
BENCHMARKS = \
	src/modem/bench/modem_benchmark.h \
	src/nco/bench/nco_benchmark.h
```
After:
```c
void fft_bench(struct rusage *_start, struct rusage *_finish,
               unsigned long int *_num_iterations,
               unsigned int _n, int _direction)
{
    float complex x[_n], y[_n];
    memset(x, 0, _n*sizeof(float complex));
    fftplan p = fft_create_plan(_n, x, y, _direction);

    unsigned long int i;
    getrusage(RUSAGE_SELF, _start);
    for (i=0; i<(*_num_iterations); i++)
        fft_execute(p);
    getrusage(RUSAGE_SELF, _finish);

    fft_destroy_plan(p);
}

void benchmark_fft_4   FFT_BENCH_API(4,  FFT_FORWARD)
void benchmark_fft_16  FFT_BENCH_API(16, FFT_FORWARD)
void benchmark_fft_10  FFT_BENCH_API(10, FFT_FORWARD)
```

### liquid-dsp 4391bec73 2026-10-04 · `src/buffer/bench/window_push_benchmark.c` · `window_write_bench`
Signal: a buffer bulk-write routine that is performance-sensitive but has only per-element benchmarks or none at all.
Source: https://github.com/jgaeddert/liquid-dsp/commit/4391bec73 (MIT)
Before:
```c
/* no benchmark for windowcf_write() */
```
After:
```c
float window_write_bench(unsigned long num_iterations, unsigned int _n)
{
    windowcf w = windowcf_create(_n);
    float complex * buf = (float complex*)malloc(960*sizeof(float complex));
    memset(buf, 0x00, 960*sizeof(float complex));

    unsigned long int i, n = 1 + (num_iterations / (521 + 761 + 331 + 960));
    liquid_timer timer = liquid_timer_create(LIQUID_TIMER_RUSAGE);
    for (i=0; i<n; i++) {
        windowcf_write(w, buf, 521);
        windowcf_write(w, buf, 761);
        windowcf_write(w, buf, 331);
        windowcf_write(w, buf, 960);
    }
    float extime = liquid_toc(timer);
    free(buf);
    windowcf_destroy(w);
    return extime;
}
```
