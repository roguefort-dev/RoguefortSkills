# Before/after examples for snes9x cards (7 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## snes9x-NNN /{p=1;print;next} /^## /{p=0} p' snes9x.md

## snes9x-007 — Rebuild derived data at the writer, not with a check in the reader

### Generic form
Before:
```text
on write(v):
    input = v; dirty = true
for each item in hot loop:
    if dirty: rebuild(table, input); dirty = false   // test per item
    use(table[item])
```
After:
```text
on write(v):
    input = v
    rebuild(table, input)
for each item in hot loop:
    use(table[item])               // no flag test
// use a dirty flag instead when several writes happen between reads
```

## snes9x-009 — Clear large tables row by row, on first use

### Generic form
Before:
```text
at start of each pass:
    zero(table)                               // all rows
write(row, col, v): table[row][col] = v
```
After:
```text
at start of each pass:
    zero(row_touched)                         // one flag per row
write(row, col, v):
    if not row_touched[row]:
        row_touched[row] = true;  zero(table[row])
    table[row][col] = v
// when most cells get written, the plain full clear is as fast or faster
```

## snes9x-032 — Fold a clamp into a small lookup table

### Generic form
Before:
```text
for i in 0..n:
    t = src[i] + bias
    if t < 0: t = 0
    else if t > ceiling: t = ceiling
    out[i] = t
```
After:
```text
# rebuilt only when bias or ceiling changes
for s in MIN_INPUT..=MAX_INPUT:
    table[s - MIN_INPUT] = clamp(s + bias, 0, ceiling)
for i in 0..n:
    out[i] = table[src[i] - MIN_INPUT]
```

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

## snes9x-151 — Branch-free clamp to a signed 16-bit range

### Generic form
Before:
```text
if v > 32767: v = 32767
elif v < -32768: v = -32768
out = v as int16
```
After:
```text
if (v as int16) as int32 != v:           // one compare in the common case
    v = (v >> 31) xor 0x7FFF               // 0x7FFF or 0x8000 from the sign
out = v as int16
```

## snes9x-154 — Wraparound ring buffer with split block copies

### Generic form
Before:
```text
for x in out:
    x = ring[read]
    read = (read + 1) mod size
```
After:
```text
// caller checked that length(out) items are available
n = length(out)
first = min(n, size - read)
copy ring[read .. read+first] to out[0 .. first]
copy ring[0 .. n-first] to out[first .. n]
read += n
if read >= size: read -= size
```

## snes9x-159 — Blend packed colour channels with masked multiplies

### Generic form
Before:
```text
r = ((a>>11 & 31)*wa + (b>>11 & 31)*wb) >> 4
g = ((a>>5 & 63)*wa + (b>>5 & 63)*wb) >> 4
bl = ((a & 31)*wa + (b & 31)*wb) >> 4
out = r<<11 | g<<5 | bl
```
After:
```text
rb = (((a & 0xF81F)*wa + (b & 0xF81F)*wb) >> 4) & 0xF81F   // red+blue in one multiply
g  = (((a & 0x07E0)*wa + (b & 0x07E0)*wb) >> 4) & 0x07E0
out = rb | g
// valid while weights sum to <= 2^shift so blue cannot carry into red
```
