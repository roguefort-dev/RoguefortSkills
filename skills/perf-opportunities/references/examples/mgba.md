# Before/after examples for mgba cards (2 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## mgba-NNN /{p=1;print;next} /^## /{p=0} p' mgba.md

## mgba-106 — Reset state without reallocating resources that are still valid

### liquid-dsp fa4b0e033 2011-10-06 · `src/filter/src/resamp2.c` · `RESAMP2(_recreate)`
Signal: a reconfigure/reset function that unconditionally destroys the whole object and allocates a new one, even when the new parameters do not change any buffer sizes.
Source: https://github.com/jgaeddert/liquid-dsp/commit/fa4b0e033 (MIT)
Before:
```c
resamp2 resamp2_recreate(resamp2 _q, unsigned int _m, float _fc, float _As)
{
    // destroy resampler and re-create
    resamp2_destroy(_q);
    return resamp2_create(_m, _fc, _As);
}
```
After:
```c
resamp2 resamp2_recreate(resamp2 _q, unsigned int _m, float _fc, float _As)
{
    if (_m != _q->m) {
        // size changed: destroy and re-create from scratch
        resamp2_destroy(_q);
        _q = resamp2_create(_m, _fc, _As);
    } else {
        // re-design filter prototype into existing buffers
        float beta = kaiser_beta_As(_q->As);
        for (i=0; i<_q->h_len; i++) {
            t = (float)i - (float)(_q->h_len-1)/2.0f;
            _q->h[i] = sincf(t/2.0f) * kaiser(i,_q->h_len,beta,0) * cosf(2.0f*M_PI*t*_q->fc);
        }
        unsigned int j=0;
        for (i=1; i<_q->h_len; i+=2)
            _q->h1[j++] = _q->h[_q->h_len - i - 1];
        _q->dp = dotprod_recreate(_q->dp, _q->h1, 2*_q->m);
    }
    return _q;
}
```

## mgba-143 — Prefer compiler intrinsics to inline assembly

### Opus 1dc14e90 2025-08-17 · `celt/mips/kiss_fft_mipsr1.h` · `C_MUL_fun`
Signal: a sequence of separate volatile inline-assembly statements that communicate through an implicit hard-coded register rather than through C variables.
Source: https://github.com/xiph/opus/commit/1dc14e90 (BSD-3-Clause)
Before:
```c
static inline kiss_fft_cpx C_MUL_fun(kiss_fft_cpx a, kiss_twiddle_cpx b) {
    kiss_fft_cpx m;
    asm volatile("MULT $ac1, %0, %1" : : "r" ((int)a.r), "r" ((int)b.r));
    asm volatile("msub $ac1, %0, %1" : : "r" ((int)a.i), "r" ((int)b.i));
    asm volatile("EXTR.W %0,$ac1, %1" : "=r" (m.r): "i" (15));
    asm volatile("MULT $ac1, %0, %1" : : "r" ((int)a.r), "r" ((int)b.i));
    asm volatile("madd $ac1, %0, %1" : : "r" ((int)a.i), "r" ((int)b.r));
    asm volatile("EXTR.W %0,$ac1, %1" : "=r" (m.i): "i" (15));
    return m;
}
```
After:
```c
static inline kiss_fft_cpx C_MUL_fun(kiss_fft_cpx a, kiss_twiddle_cpx b) {
    kiss_fft_cpx m;
    long long acc1 = __builtin_mips_mult((int)a.r, (int)b.r);
    long long acc2 = __builtin_mips_mult((int)a.r, (int)b.i);
    acc1 = __builtin_mips_msub(acc1, (int)a.i, (int)b.i);
    acc2 = __builtin_mips_madd(acc2, (int)a.i, (int)b.r);
    m.r = __builtin_mips_extr_w(acc1, 15);
    m.i = __builtin_mips_extr_w(acc2, 15);
    return m;
}
```
