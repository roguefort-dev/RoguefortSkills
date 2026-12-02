# Before/after examples for snes9x cards (1 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## snes9x-NNN /{p=1;print;next} /^## /{p=0} p' snes9x.md

## snes9x-148 — Fixed-point trig from quantized angle tables

### liquid-dsp 53bfc4c11 2009-09-21 · `src/nco/src/nco.c` · `nco_compute_sincos`
Signal: an oscillator that calls sin and cos on its phase accumulator for every output sample where table precision would be acceptable.
Source: https://github.com/jgaeddert/liquid-dsp/commit/53bfc4c11 (MIT)
Before:
```c
struct nco_s {
    float theta;
    float d_theta;
};

void nco_sincos(nco _nco, float* _s, float* _c)
{
    *_s = sinf(_nco->theta);
    *_c = cosf(_nco->theta);
}
```
After:
```c
struct nco_s {
    float theta;
    float d_theta;
    float sintab[256];
    unsigned int index;
    float sine, cosine;
};

/* in nco_create */
for (i=0; i<256; i++)
    p->sintab[i] = sinf(2.0f*M_PI*(float)(i)/256.0f);

void nco_compute_sincos(nco _nco)
{
    // 40.743665 ~ 256 / (2*pi); +512 keeps it positive, +0.5 rounds
    _nco->index = ((unsigned int)((_nco->theta)*40.743665f + 512.0f + 0.5f))&0xff;
    _nco->sine   = _nco->sintab[_nco->index];
    _nco->cosine = _nco->sintab[(_nco->index+64)&0xff];
}

void nco_sincos(nco _nco, float* _s, float* _c)
{
    nco_compute_sincos(_nco);
    *_s = _nco->sine;
    *_c = _nco->cosine;
}
```

### liquid-dsp c22e6d0c6 2014-04-19 · `src/modem/src/freqmod.c` · `FREQMOD(_modulate)`
Signal: a per-sample loop that integrates a floating-point phase and calls a complex exponential or sin/cos pair on it.
Source: https://github.com/jgaeddert/liquid-dsp/commit/c22e6d0c6 (MIT)
Before:
```c
struct freqmod_s {
    float kf;
    float theta_prime;      // phase integral
};

void freqmod_modulate(freqmod _q, float _m, float complex * _s)
{
    _q->theta_prime += 2 * M_PI * _q->kf * _m;
    *_s = cexpf(_Complex_I*_q->theta_prime);
}
```
After:
```c
struct freqmod_s {
    float          kf;
    float          ref;                 // kf*2^16
    uint16_t       sincos_table_phase;  // 16-bit phase
    float complex *sincos_table;        // 1024 entries
};

// create:
q->ref = q->kf * (1<<16);
for (i=0; i<1024; i++)
    q->sincos_table[i] = cexpf(_Complex_I*2*M_PI*(float)i / 1024.0f);

void freqmod_modulate(freqmod _q, float _m, float complex * _s)
{
    _q->sincos_table_phase =
        (_q->sincos_table_phase + (1<<16) + (int)roundf(_q->ref*_m)) & 0xffff;
    unsigned int index = ((_q->sincos_table_phase + 0x0020) >> 6) & 0x03ff;
    *_s = _q->sincos_table[index];
}
```
