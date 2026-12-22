# Before/after examples for liquiddsp cards (53 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## liquiddsp-NNN /{p=1;print;next} /^## /{p=0} p' liquiddsp.md

## liquiddsp-001 — Remove processing stages that do not change the outcome enough

### Generic form
Before:
```text
function interleave(packet, width):      // spreads a burst of errors over many code words
    a = permute(packet, width)
    b = permute(a, width)                // a second pass over the packet
    return b
```
After:
```text
function interleave(packet, width):      // width near the square root of the length
    return permute(packet, width)        // differs on purpose: another order of the bytes, so change
                                         // sender and receiver together
// timed: 1.7 to 2x faster; one pass spread bursts as well as two in the simulation
// a pass without a permutation (swapping the halves of bytes) cost almost nothing: measure first
```

### liquid-dsp 82778f43d 2009-11-23 · `src/multicarrier/src/ofdmoqamframe64sync.c` · `ofdmoqamframe64sync_execute_plcpshort`
Signal: a per-sample detector that runs two autocorrelators at different lags and thresholds both, where one lag alone is sufficient.
Source: https://github.com/jgaeddert/liquid-dsp/commit/82778f43d (MIT)
Before:
```c
autocorr_cccf_push(_q->autocorr0, _x);
autocorr_cccf_execute(_q->autocorr0, &_q->rxx0);

autocorr_cccf_push(_q->autocorr1, _x);
autocorr_cccf_execute(_q->autocorr1, &_q->rxx1);

float rxx_mag0 = cabsf(_q->rxx0);
float rxx_mag1 = cabsf(_q->rxx1);

if (rxx_mag0 > threshold && rxx_mag1 > threshold) {
    if (rxx_mag0 + rxx_mag1 > _q->rxx_mag_max) {
        _q->rxx_mag_max = rxx_mag0 + rxx_mag1;
        return;
    }
    _q->nu_hat = cargf(_q->rxx0);
    /* ... */
}
```
After:
```c
autocorr_cccf_push(_q->autocorr, _x);
autocorr_cccf_execute(_q->autocorr, &_q->rxx);

float rxx_mag = cabsf(_q->rxx);

if (rxx_mag > threshold) {
    if (rxx_mag > _q->rxx_mag_max) {
        _q->rxx_mag_max = rxx_mag;
        return;
    }
    _q->nu_hat = cargf(_q->rxx);
    /* ... */
}
```

## liquiddsp-002 — Use a minimal circular delay line when only one lagged sample is needed

### Generic form
Before:
```text
function comb(x, lag):                       // y[i] = x[i] + x[i - lag]
    window = array(lag, 0)
    out = []
    for v in x:
        out.append(v + window[0])
        for i in 0..lag - 1: window[i] = window[i + 1]        // shifts everything
        window[lag - 1] = v
    return out
```
After:
```text
function comb(x, lag):
    ring = array(lag, 0)
    at = 0
    out = []
    for v in x:
        out.append(v + ring[at])             // the oldest value, then its place is reused
        ring[at] = v
        at += 1
        if at == lag: at = 0
    return out
// 8x for a lag of 16, 47x for 1,024, against a window that is shifted
// a circular window with a general read pointer is just as fast: this one only saves memory there
```

### liquid-dsp b44638628 2008-12-16 · `src/filter/src/firhilb.c` · `FIRHILB(_decim_execute)`
Signal: code that pushes each sample into a sliding-window buffer and then reads back the whole window just to take one element at a fixed offset.
Source: https://github.com/jgaeddert/liquid-dsp/commit/b44638628 (MIT)
Before:
```c
WINDOW() wi;
/* ... */
f->wi = WINDOW(_create)(2*(f->m)+1);

// compute in-phase component
WINDOW(_push)(_f->wi, _x[1]);
WINDOW(_read)(_f->wi, &r);
yi = r[(_f->m)];
```
After:
```c
T * wi;
unsigned int wi_index;
/* ... */
f->wi = (float*)malloc((f->m+1)*sizeof(float));
for (i=0; i<f->m+1; i++) f->wi[i] = 0;
f->wi_index = 0;

// compute in-phase component
yi = _f->wi[_f->wi_index];
_f->wi[_f->wi_index] = _x[1];
_f->wi_index = (_f->wi_index+1) % (_f->m + 1);
```

## liquiddsp-004 — Compute the nearest point on a regular grid directly instead of searching

### Generic form
Before:
```text
function nearest(angle, points):             // points[i] = i * 2 * pi / len(points)
    best, bd = 0, infinity
    for i in 0..len(points):
        d = abs(angle - points[i])
        d = min(d, 2 * pi - d)
        if d < bd: best, bd = i, d
    return best
```
After:
```text
function nearest(angle, points):             // 0 <= angle < 2 * pi
    n = len(points)
    i = floor(angle * n / (2 * pi) + 0.5)
    return if i == n then 0 else i           // wraps round to the first point
// 1.9-3.0x for 8 points, 15-24x for 64
// an angle exactly half way between two points may go to the other neighbour
```

### liquid-dsp 732050ed7 2009-12-16 · `src/modem/src/modem_demodulate.c` · `modem_demodulate_apsk`
Signal: a loop that tests every point of a regularly spaced constellation or grid to find the nearest one to an input value.
Source: https://github.com/jgaeddert/liquid-dsp/commit/732050ed7 (MIT)
Before:
```c
float theta = cargf(_x);
if (theta < 0.0f) theta += 2.0f*M_PI;
float dphi = 2.0f*M_PI / (float) _mod->apsk_p[p];
float phi = _mod->apsk_phi[p];
float d, d_hat, dmin = 2.0f*M_PI;
unsigned int s_hat=0;
for (i=0; i<_mod->apsk_p[p]; i++) {
    d = theta - phi;
    if (d < -M_PI) d += 2.0f*M_PI;
    if (d >  M_PI) d -= 2.0f*M_PI;
    d_hat = fabsf(d);
    if (d_hat < dmin) {
        dmin = d_hat;
        s_hat = i;
        _mod->phase_error = d * _mod->apsk_r[p];
    }
    phi += dphi;
}
```
After:
```c
float theta = cargf(_x);
if (theta < 0.0f) theta += 2.0f*M_PI;
float dphi = 2.0f*M_PI / (float) _mod->apsk_p[p];
unsigned int s_hat=0;
float i_hat = (theta - _mod->apsk_phi[p]) / dphi;
s_hat = roundf(i_hat);      // compute symbol (closest angle)
s_hat %= _mod->apsk_p[p];   // ensure symbol is in range
```

## liquiddsp-005 — Generate partial-sum based windows with one prefix-sum pass

### Generic form
Before:
```text
function f(base):                    // window from partial sums, e.g. Kaiser-Bessel-derived
    n = length(base) - 1;  w = []
    for i in 0..n:
        part = 0
        for k in 0..i + 1: part += base[k]   // summed from the start for every sample
        w.append(sqrt(part / sum(base)))
    return w
```
After:
```text
function f(base):
    n = length(base) - 1;  w = []
    total = sum(base);  part = 0
    for i in 0..n:
        part += base[i]                    // running prefix sum
        w.append(sqrt(part / total))
    return w
// same order of additions, so the results are identical
// 80x at 1024 samples, no gain at 16
```

### liquid-dsp 88a1b7851 2010-04-22 · `src/math/src/math.c` · `liquid_kbd_window`
Signal: a loop over output indices that calls a per-index function which itself loops over the whole base sequence to compute a partial sum.
Source: https://github.com/jgaeddert/liquid-dsp/commit/88a1b7851 (MIT)
Before:
```c
float liquid_kbd_window(unsigned int _n, unsigned int _N, float _beta)
{
    unsigned int M = _N / 2;
    if (_n >= M)
        return liquid_kbd_window(_N-_n-1,_N,_beta);

    float w0 = 0.0f, w1 = 0.0f, w;
    for (i=0; i<=M; i++) {
        w = kaiser(i,M+1,_beta,0.0f);
        w1 += w;
        if (i <= _n) w0 += w;
    }
    return sqrtf(w0 / w1);
}

/* caller */
for (i=0; i<2*q->num_channels; i++)
    q->w[i] = liquid_kbd_window(i,2*q->num_channels,10.0f);
```
After:
```c
void liquid_kbd_window(unsigned int _n, float _beta, float * _w)
{
    unsigned int M = _n / 2;
    float w_kaiser[M+1];
    for (i=0; i<=M; i++)
        w_kaiser[i] = kaiser(i,M+1,_beta,0.0f);

    float w_sum = 0.0f;
    for (i=0; i<=M; i++)
        w_sum += w_kaiser[i];

    float w_acc = 0.0f;
    for (i=0; i<M; i++) {
        w_acc += w_kaiser[i];
        _w[i] = sqrtf(w_acc / w_sum);
    }
    for (i=0; i<M; i++)
        _w[_n-i-1] = _w[i];
}

/* caller */
liquid_kbd_window(2*q->num_channels,10.0f,q->w);
```

## liquiddsp-006 — Compute DCT and MDCT variants through an FFT instead of the defining sum

### Generic form
Before:
```text
function dct(x):                             // y[k] = sum of x[i] * cos(pi * k * (2 * i + 1) / (2 * n))
    n = len(x)
    out = []
    for k in 0..n:
        s = 0
        for i in 0..n: s += x[i] * cos(pi * k * (2 * i + 1) / (2 * n))
        out.append(s)
    return out
```
After:
```text
function dct(x):                             // len(x): even, a size that fft() handles well
    n = len(x)
    v = array(n, 0)
    for i in 0..n / 2:                       // even places forward, odd places backward
        v[i] = x[2 * i]
        v[n - 1 - i] = x[2 * i + 1]
    f = fft(v)                               // [real, imaginary] per bin, same length
    out = []
    for k in 0..n:
        a = pi * k / (2 * n)                 // take both factors from a table
        out.append(f[k][0] * cos(a) + f[k][1] * sin(a))
    return out
// against the direct sum with its cosines from a table: 1.8-1.9x for 8 points
// 11-12x for 64 points, 133-141x for 1,024
```

### liquid-dsp 932aca29c 2010-04-23 · `src/fft/src/mdct.c` · `mdct`
Signal: a transform evaluated straight from its definition as a nested loop over output and input indices with a cosine of the product of the indices in the inner loop, where the transform is a known variant of a smaller standard transform.
Source: https://github.com/jgaeddert/liquid-dsp/commit/932aca29c (MIT)
Before:
```c
float xw[2*_N];
for (n=0; n<2*_N; n++)
    xw[n] = _x[n] * _w[n];
for (k=0; k<_N; k++)
    _X[k] = 0.0f;

float nn;
float inv_N = 1.0f / (float)_N;
for (k=0; k<_N; k++) {
    for (n=0; n<2*_N; n++) {
        nn = (float)n + 0.5f + (float)_N*0.5f;
        _X[k] += xw[n]*cosf(M_PI*inv_N*(nn)*(0.5f+k));
    }
}
```
After:
```c
float xw[2*_N];
for (n=0; n<2*_N; n++)
    xw[n] = _x[n] * _w[n];

// fold input sequence onto itself (four quarters of length N/2)
unsigned int M = _N/2;
float * a = &xw[0*M];
float * b = &xw[1*M];
float * c = &xw[2*M];
float * d = &xw[3*M];

float x0[_N];
for (i=0; i<M; i++) {
    x0[i]   = -c[M-i-1] - d[i];
    x0[i+M] =  a[i]     - b[M-i-1];
}

// compute regular DCT-IV on result
dct_typeIV(x0,_X,_N);
```

### liquid-dsp 7a99f1aeb 2011-02-17 · `src/fft/src/dct_execute.c` · `FFT(_execute_REDFT10)`
Signal: a cosine transform implemented by zero-padding or mirroring the input into a complex FFT several times its length and keeping only the real part of part of the output.
Source: https://github.com/jgaeddert/liquid-dsp/commit/7a99f1aeb (MIT)
Before:
```c
// plan: xc, yc of length 4*n; internal FFT of size 4*n
for (i=0; i<_p->n; i++) {
    _p->xc[2*i+0]           = 0.0f;
    _p->xc[2*i+1]           = _p->xr[i];
    _p->xc[2*i+0 + 2*_p->n] = 0.0f;
    _p->xc[2*i+1 + 2*_p->n] = _p->xr[_p->n-i-1];
}

FFT(_execute)(_p->internal_plan);

for (i=0; i<_p->n; i++)
    _p->yr[i] = crealf(_p->yc[i]);
```
After:
```c
// plan: xc, yc of length n; internal FFT of size n
unsigned int r = _p->n % 2;
unsigned int L = (_p->n - r)/2;
for (i=0; i<L; i++) {
    _p->xc[i]         = _p->xr[2*i+0];
    _p->xc[_p->n-i-1] = _p->xr[2*i+1];
}
if (r==1)
    _p->xc[L+1] = _p->xr[2*L];

FFT(_execute)(_p->internal_plan);

for (i=0; i<_p->n; i++)
    _p->yr[i] = 2.0f*crealf(_p->yc[i]*cexpf(-_Complex_I*0.5f*M_PI*i/((float)_p->n)));
```

## liquiddsp-007 — Run long FIR filters as FFT overlap-add block convolution

### Generic form
Before:
```text
for i in 0..n:
    out[i] = sum(h[t] * x[i - t] for t in 0..taps)
```
After:
```text
H = fft(pad(h, N)) / N                  # once
hop = N - taps + 1
out = zeros
for p in 0..n step hop:
    y = inverse_fft_unscaled(fft(pad(x[p .. min(p+hop, n)], N)) * H)
    for k in 0..min(N, n - p): out[p + k] += y[k]
# streaming: carry the last taps-1 values into the next call
```

### liquid-dsp dc5b6d4fe 2014-02-09 · `src/filter/src/fftfilt.c` · `FFTFILT(_execute)`
Signal: a long FIR filter run sample-by-sample as a dot product over a sliding window, while samples are available in blocks.
Source: https://github.com/jgaeddert/liquid-dsp/commit/dc5b6d4fe (MIT)
Before:
```c
// direct-form FIR, one dot product of length h_len per output sample
for (i=0; i<n; i++) {
    FIRFILT(_push)(q, x[i]);          // append to sliding window
    TI *r = q->w + q->w_index;
    DOTPROD(_execute)(q->dp, r, &y[i]);
    y[i] *= q->scale;
}
```
After:
```c
// copy input block and zero-pad to 2n
memmove(_q->time_buf, _x, _q->n*sizeof(TI));
for (i=0; i<_q->n; i++)
    _q->time_buf[_q->n + i] = 0;

FFT_EXECUTE(_q->fft);                  // time_buf -> freq_buf

for (i=0; i<2*_q->n; i++)
    _q->freq_buf[i] *= _q->H[i];       // multiply by FFT{h}

FFT_EXECUTE(_q->ifft);                 // inverse transform

for (i=0; i<_q->n; i++)
    _y[i] = (_q->freq_buf[i] + _q->w[i]) * _q->scale;

memmove(_q->w, &_q->freq_buf[_q->n], _q->n*sizeof(TO));  // save overlap
```

## liquiddsp-008 — Restrict maximum-likelihood search to tabulated neighbours of the hard decision

### Generic form
Before:
```text
function decode(soft):                       // soft[i] > 0 means that bit i is probably 1
    best = none
    best_score = -INF
    for w in 0..4096:                        // all codewords of a (24, 12) code
        s = score(CODE[w], soft)             // sum of soft[i] over ones, minus the zeros
        if s > best_score:
            best = CODE[w]
            best_score = s
    return best
```
After:
```text
function decode(soft):
    c0 = CODE[hard_bits(soft)]               // the codeword of the 12 data bits as received
    best = c0
    best_score = score(c0, soft)
    for d in NEAREST:                        // the 759 codewords of weight 8 (linear code)
        s = score(c0 ^ d, soft)
        if s > best_score:
            best = c0 ^ d
            best_score = s
    return best
// 5x; differs: an approximation, wrong when the sent word is no neighbour of c0
// the same results at light noise; measure the error rate at the noise you expect
```

### liquid-dsp 0a5d9b901 2011-07-27 · `src/fec/src/fec_hamming128.c` · `fecsoft_hamming128_decode_n3`
Signal: a maximum-likelihood decoder that loops over every possible message value, encodes it and computes a distance to the received soft values to pick the minimum.
Source: https://github.com/jgaeddert/liquid-dsp/commit/0a5d9b901 (MIT)
Before:
```c
unsigned int s;
for (s=0; s<256; s++) {
    c = fec_hamming128_encode_symbol(s);

    d = 0;
    d += (c & 0x0800) ? 255 - _soft_bits[ 0] : _soft_bits[ 0];
    /* ... 12 terms ... */
    d += (c & 0x0001) ? 255 - _soft_bits[11] : _soft_bits[11];

    if (d < dmin || s == 0) { s_hat = s; dmin = d; }
}
return s_hat;
```
After:
```c
// hard decision from sign bits, then its distance
c = 0;
c |= ((_soft_bits[ 0] >> 7) & 0x01) ? 0x0800 : 0;
/* ... */
d = /* 12-term distance of c */;
s_hat = fec_hamming128_decode_symbol(c);
dmin = d;

// search only the 17 nearest neighbours (Hamming distance 3)
for (i=0; i<17; i++) {
    s = fecsoft_hamming128_n3[s_hat][i];
    c = fec_hamming128_encode_symbol(s);
    d = /* 12-term distance of c */;
    if (d < dmin) { s_hat = s; dmin = d; }
}
return s_hat;
```

## liquiddsp-009 — Minimize expensive 1-D objectives with parabolic interpolation and early exit

### Generic form
Before:
```text
function minimum(f, a, b):                   // golden section: about 1.5 digits per 7 evaluations
    g = 0.6180339887498949
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = f(c), f(d)
    while b - a > 0.000001:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = f(d)
    return a
```
After:
```text
function minimum(f, x, h):                   // start point and first step
    for i in 0..50:
        l, m, u = f(x - h), f(x), f(x + h)
        bend = l - 2 * m + u
        s = if l < u then -h else h
        if bend > 0: s = min(1, max(-1, h * 0.5 * (l - u) / bend))    // vertex of the parabola
        x += s
        if abs(s) < 0.000001: break
        h = min(0.5, max(0.001, abs(s)))
    return x
// 5.4-5.5x for an expensive smooth function with one minimum
// not for noisy functions or several minima; keep a limit on the number of rounds
```

### liquid-dsp 4de6005c4 2011-08-17 · `src/filter/src/rkaiser.c` · `design_rkaiser_filter_quadratic`
Signal: a fixed-iteration search loop that evaluates an expensive objective at two new midpoints per iteration to narrow a bracket around a minimum, with no convergence-based early exit.
Source: https://github.com/jgaeddert/liquid-dsp/commit/4de6005c4 (MIT)
Before:
```c
float x0 = 0.5f*rho_hat, x1 = rho_hat, x2 = 1.0f;
float y0 = isi(x0), y1 = isi(x1), y2 = isi(x2);
for (p=0; p<pmax; p++) {
    xa = 0.5f*(x0 + x1);    // bisect [x0,x1]
    xb = 0.5f*(x1 + x2);    // bisect [x1,x2]
    ya = isi(xa);           // two expensive evaluations
    yb = isi(xb);
    if (y1 < ya && y1 < yb) {
        x0 = xa; y0 = ya;  x2 = xb; y2 = yb;
    } else if (ya < yb) {
        x2 = x1; y2 = y1;  x1 = xa; y1 = ya;
    } else {
        x0 = x1; y0 = y1;  x1 = xb; y1 = yb;
    }
    x_hat = x1;
}
```
After:
```c
float x0 = 0.5f*rho_hat, x1, x2 = 1.0f;
float y0 = isi(x0), y1, y2 = isi(x2);
for (p=0; p<pmax; p++) {
    x1 = 0.5f*(x0 + x2);
    y1 = isi(x1);           // one expensive evaluation
    // vertex of parabola through (x0,y0),(x1,y1),(x2,y2)
    double ta = y0*(x1*x1 - x2*x2) + y1*(x2*x2 - x0*x0) + y2*(x0*x0 - x1*x1);
    double tb = y0*(x1 - x2) + y1*(x2 - x0) + y2*(x0 - x1);
    x_hat = 0.5f * ta / tb;
    del = x_hat - x1;
    if (p > 3 && fabsf(del) < tol)
        break;
    if (x_hat > x1) { x0 = x1; y0 = y1; }
    else            { x2 = x1; y2 = y1; }
}
```

## liquiddsp-010 — Skip operations on coefficients known to be zero or one

### Generic form
Before:
```text
function mul(rows, x):                       // rows of zeros and ones
    out = []
    for q in rows:
        s = 0
        for i in 0..len(x): s += q[i] * x[i]
        out.append(s)
    return out
```
After:
```text
function mul(ones, x):                       // ones[k]: where row k has a 1, listed once
    out = []
    for q in ones:
        s = 0
        for i in q: s += x[i]                // neither the zeros nor any multiplication
        out.append(s)
    return out
// 29-30x for 64 by 256 with one place in 16 set
// a filter whose every other tap is zero, walked in steps of two: 2.1-2.4x
```

### liquid-dsp b204880a5 2012-06-29 · `src/matrix/src/smatrixb.c` · `smatrixb_vmulf`
Signal: a sparse multiply loop that multiplies each gathered input by a stored value that, by the matrix type, can only be 1.
Source: https://github.com/jgaeddert/liquid-dsp/commit/b204880a5 (MIT)
Before:
```c
for (i=0; i<_q->M; i++) {
    float p = 0.0f;
    // only compute multiplications on non-zero entries
    for (j=0; j<_q->num_mlist[i]; j++)
        p += _q->mvals[i][j] * _x[ _q->mlist[i][j] ];
    _y[i] = p;
}
```
After:
```c
for (i=0; i<_q->M; i++) {
    _y[i] = 0.0f;
    // only accumulate values on non-zero entries
    for (j=0; j<_q->num_mlist[i]; j++)
        _y[i] += _x[ _q->mlist[i][j] ];
}
```

### liquid-dsp 66f87f566 2012-04-29 · `src/fft/src/fft_dft.c` · `FFT(_execute_dft)`
Signal: a dot product or multiply-accumulate against a coefficient vector whose first (or some known) coefficient is always exactly one.
Source: https://github.com/jgaeddert/liquid-dsp/commit/66f87f566 (MIT)
Before:
```c
for (i=0; i<q->nfft; i++) {
    for (k=0; k<q->nfft; k++)
        q->data.dft.twiddle[k] = cexpf(_Complex_I*d*2*M_PI*(T)(k*i) / (T)(q->nfft));
    q->data.dft.dotprod[i] = DOTPROD(_create)(q->data.dft.twiddle, q->nfft);
}

for (i=0; i<nfft; i++)
    DOTPROD(_execute)(_q->data.dft.dotprod[i], _q->x, &_q->y[i]);
```
After:
```c
for (i=0; i<q->nfft; i++) {
    // no need to compute first twiddle because exp(-j*2*pi*0) = 1
    for (k=1; k<q->nfft; k++)
        q->data.dft.twiddle[k-1] = cexpf(_Complex_I*d*2*M_PI*(T)(k*i) / (T)(q->nfft));
    q->data.dft.dotprod[i] = DOTPROD(_create)(q->data.dft.twiddle, q->nfft-1);
}

for (i=0; i<nfft; i++) {
    DOTPROD(_execute)(_q->data.dft.dotprod[i], &_q->x[1], &_q->y[i]);
    _q->y[i] += _q->x[0];
}
```

## liquiddsp-011 — Compute prime-length FFTs as cyclic convolutions of length N-1

### Generic form
Before:
```text
for k in 0..p:                 # p prime
    X[k] = sum(x[n] * w(n*k mod p) for n in 0..p)
```
After:
```text
# setup: g is a primitive root of p; e[q] = g^q mod p, inv[q] = g^-q mod p
W = fft([w(inv[q]) for q in 0..p-1]) / (p-1)
# run
A = fft([x[e[q]] for q in 0..p-1])
c = inverse_fft_unscaled(A * W)
X[0] = sum(x)
for q in 0..p-1: X[inv[q]] = x[0] + c[q]
```

### liquid-dsp aad54507c 2012-03-01 · `src/fft/src/fft_rader.c` · `FFT(_execute_rader)`
Signal: an FFT dispatcher whose fallback for sizes that cannot be factored (primes) is an O(N^2) direct DFT or a single N-point butterfly.
Source: https://github.com/jgaeddert/liquid-dsp/commit/aad54507c (MIT)
Before:
```c
liquid_fft_method liquid_fft_estimate_method(unsigned int _nfft)
{
    /* ... */
    } else if (fft_is_radix2(_nfft)) {
        return LIQUID_FFT_METHOD_RADIX2;
    }
    // last resort (prime N ends up as one N-point DFT butterfly)
    return LIQUID_FFT_METHOD_MIXED_RADIX;
}
```
After:
```c
liquid_fft_method liquid_fft_estimate_method(unsigned int _nfft)
{
    /* ... */
    } else if (fft_is_radix2(_nfft)) {
        return LIQUID_FFT_METHOD_RADIX2;
    } else if (liquid_is_prime(_nfft)) {
        return LIQUID_FFT_METHOD_RADER;
    }
    return LIQUID_FFT_METHOD_DFT;
}

void FFT(_execute_rader)(FFT(plan) _q)
{
    unsigned int g = liquid_primitive_root_prime(_q->nfft);
    for (i=0; i<_q->nfft-1; i++)
        r[i] = cexpf(_Complex_I*d*2*M_PI*liquid_modpow(g,i+1,_q->nfft)/(float)_q->nfft);
    FFT(_run)(_q->nfft-1, r, R, FFT_FORWARD, 0);
    for (i=0; i<_q->nfft-1; i++)
        xp[i] = _q->x[ liquid_modpow(g,_q->nfft-1-i,_q->nfft) ];
    FFT(_run)(_q->nfft-1, xp, Xp, FFT_FORWARD, 0);
    for (i=0; i<_q->nfft-1; i++)
        Xp[i] *= R[i];
    FFT(_run)(_q->nfft-1, Xp, xp, FFT_REVERSE, 0);
    _q->y[0] = 0.0f;
    for (i=0; i<_q->nfft; i++) _q->y[0] += _q->x[i];
    for (i=1; i<_q->nfft; i++)
        _q->y[ liquid_modpow(g,i,_q->nfft) ] = xp[i-1] / (float)(_q->nfft-1) + _q->x[0];
}
```

## liquiddsp-012 — Let composite transforms recursively plan their sub-problems

### Generic form
Before:
```text
function transform(x, p, q):             // discrete Fourier transform of p * q numbers {re, im}
    out = []
    rows = []
    for r in 0..p:
        append(rows, slow_transform(every(x, r, p)))    // q * q steps in each row
    for k in 0..p * q:
        s = {re: 0, im: 0}
        for r in 0..p:
            s = c_add(s, c_mul(rows[r][k % q], twiddle(r * k, p * q)))
        append(out, s)                   // p steps for each of the p * q results
    return out
```
After:
```text
function plan(n):                        // made once for each size and kept
    if n == 1 or n == 2 or n == 4 or is_prime(n):
        return {n: n, small: small_kernel(n)}    // written out for 2 and 4
    p = 2
    if n % 4 == 0:
        p = 4                            // prefer the factor with the fastest kernel
    while n % p != 0:
        p += 1
    return {n: n, p: p, q: floor(n / p), inner: plan(floor(n / p)), outer: plan(p)}
function run_plan(t, x):
    if t.small != none:
        return t.small(x)
    rows = []
    for r in 0..t.p:
        append(rows, run_plan(t.inner, every(x, r, t.p)))
    out = zeros(t.n)
    for k in 0..t.q:
        column = []
        for r in 0..t.p:
            append(column, c_mul(rows[r][k], twiddle(r * k, t.n)))    // from a table in the plan
        column = run_plan(t.outer, column)
        for r in 0..t.p:
            out[k + r * t.q] = column[r]
    return out
// timed: 4.7x faster for 240 numbers, 8.7x for 1,024
// the results differ in the last bits; a plan costs time and memory, so keep it for repeated sizes
```

### liquid-dsp db432b0cc 2012-04-17 · `src/fft/src/fft_mixed_radix.c` · `FFT(_execute_mixed_radix)`
Signal: an FFT stage loop that, for a radix p, computes each p-point butterfly as an explicit O(p^2) sum with twiddle indices computed modulo N and a temporary buffer allocated per call.
Source: https://github.com/jgaeddert/liquid-dsp/commit/db432b0cc (MIT)
Before:
```c
void FFT(_mixed_radix_bfly)(TC * _x, TC * _twiddle, unsigned int _nfft,
                            unsigned int _stride, unsigned int _m, unsigned int _p)
{
    TC * x_tmp = (TC *) malloc(_p*sizeof(TC));
    for (n=0; n<_m; n++) {
        for (i=0; i<_p; i++)
            x_tmp[i] = _x[n + i*_m];
        unsigned int twiddle_base = n;
        for (i=0; i<_p; i++) {
            TC y = x_tmp[0];
            unsigned int twiddle_index = 0;
            for (k=1; k<_p; k++) {
                twiddle_index = (twiddle_index + _stride*twiddle_base) % _nfft;
                y += x_tmp[k] * _twiddle[twiddle_index];
            }
            twiddle_base += _m;
            _x[n + i*_m] = y;
        }
    }
    free(x_tmp);
}
```
After:
```c
void FFT(_execute_mixed_radix)(FFT(plan) _q)
{
    unsigned int P = _q->data.mixedradix.P;
    unsigned int Q = _q->data.mixedradix.Q;
    TC * t0 = _q->data.mixedradix.t0, * t1 = _q->data.mixedradix.t1;
    TC * x  = _q->data.mixedradix.x;
    memmove(x, _q->x, _q->nfft*sizeof(TC));

    for (i=0; i<Q; i++) {               // Q DFTs of size P
        for (k=0; k<P; k++) t0[k] = x[Q*k+i];
        FFT(_execute)(_q->subplans[0]);
        for (k=0; k<P; k++) x[Q*k+i] = t1[k] * _q->twiddle[i*k];
    }
    for (i=0; i<P; i++) {               // P DFTs of size Q, transpose
        for (k=0; k<Q; k++) t0[k] = x[Q*i+k];
        FFT(_execute)(_q->subplans[1]);
        for (k=0; k<Q; k++) _q->y[k*P+i] = t1[k];
    }
}
```

### liquid-dsp 608188447 2012-04-19 · `src/fft/src/fft_mixed_radix.c` · `FFT(_estimate_mixed_radix)`
Signal: a size-based dispatcher that always routes power-of-two lengths to a generic iterative radix-2 loop even though specialised small-size kernels exist.
Source: https://github.com/jgaeddert/liquid-dsp/commit/608188447 (MIT)
Before:
```c
// liquid_fft_estimate_method()
} else if (fft_is_radix2(_nfft)) {
    return LIQUID_FFT_METHOD_RADIX2;

// FFT(_estimate_mixed_radix)()
if (num_factors_2 > 0) {
    if (num_factors_2 == num_factors) {
        // return Q = 2^(ceil(num_factors_2 / 2))
        /* ... */
    }
    return 1 << num_factors_2;
}
```
After:
```c
// liquid_fft_estimate_method()
} else if (fft_is_radix2(_nfft)) {
    // acutally, prefer Cooley-Tukey algorithm
    return LIQUID_FFT_METHOD_MIXED_RADIX;

// FFT(_estimate_mixed_radix)()
if (num_factors_2 > 0) {
    // use codelets
    if      ( (_nfft%8)==0 ) return 8;
    else if ( (_nfft%4)==0 ) return 4;
    else                     return 2;
}
```

## liquiddsp-013 — Solve linear systems by elimination instead of explicit inversion

### Generic form
Before:
```text
function solve(a, b):
    return mul_matrix_vector(inverse(a), b)  // the inverse solves for n right-hand sides
```
After:
```text
function solve(a, b):                        // a and b are overwritten
    n = len(b)
    for c in 0..n:
        p = row_of_largest(a, c)             // row at or below c with the largest |a[row][c]|
        a[c], a[p] = a[p], a[c]
        b[c], b[p] = b[p], b[c]
        for i in c + 1..n:
            f = a[i][c] / a[c][c]
            for j in c..n: a[i][j] -= f * a[c][j]
            b[i] -= f * b[c]
    for i in n - 1 down to 0:
        for j in i + 1..n: b[i] -= a[i][j] * b[j]
        b[i] = b[i] / a[i][i]
    return b
// 1.6x for 4 unknowns, 2.4x for 32
// for many right-hand sides keep the elimination factors, still not the inverse
```

### liquid-dsp 0af616de1 2012-07-10 · `src/matrix/src/matrix.linsolve.c` · `MATRIX(_linsolve)`
Signal: code that solves a linear system by computing a full matrix inverse and then multiplying it by the right-hand-side vector.
Source: https://github.com/jgaeddert/liquid-dsp/commit/0af616de1 (MIT)
Before:
```c
void MATRIX(_linsolve)(T * _A, unsigned int _n, T * _b, T * _x, void * _opts)
{
    T A_inv[_n*_n];
    memmove(A_inv, _A, _n*_n*sizeof(T));
    MATRIX(_inv)(A_inv,_n,_n);

    MATRIX(_mul)(A_inv, _n, _n,
                 _b,    _n,  1,
                 _x,    _n,  1);
}
```
After:
```c
void MATRIX(_linsolve)(T * _A, unsigned int _n, T * _b, T * _x, void * _opts)
{
    T M[_n*_n + _n];    // augmented matrix [A | b]
    unsigned int m=0, a=0;
    for (r=0; r<_n; r++) {
        for (c=0; c<_n; c++)
            M[m++] = _A[a++];
        M[m++] = _b[r];
    }
    MATRIX(_gjelim)(M, _n, _n+1);
    for (r=0; r<_n; r++)
        _x[r] = M[(_n+1)*(r+1)-1];
}
```

## liquiddsp-015 — Test primality by trial division with 6k plus or minus 1 up to sqrt(n)

### Generic form
Before:
```text
function prime(n):
    if n < 2: return false
    for d in 2..n:
        if n mod d == 0: return false
    return true
```
After:
```text
function prime(n):
    if n < 4: return n >= 2                // 2 and 3
    if n mod 2 == 0 or n mod 3 == 0: return false
    d = 5
    while d * d <= n:                      // d * d must not overflow
        if n mod d == 0 or n mod (d + 2) == 0: return false
        d += 6                             // other candidates divide by 2 or 3
    return true
// 36x near 100, 225x near 10000; stopping at sqrt(n) gives most of it, the 6k +- 1 step 3-4x
// for many n use a sieve, for large n Miller-Rabin
```

### liquid-dsp d1568f7ce 2017-12-31 · `src/math/src/modular_arithmetic.c` · `liquid_is_prime`
Signal: a primality or divisor test loop that tries every integer from 2 up to n.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d1568f7ce (MIT)
Before:
```c
int liquid_is_prime(unsigned int _n)
{
    if (_n < 4) return 1;

    unsigned int i;
    for (i=2; i<_n; i++) {
        if ( (_n % i) == 0)
            return 0;
    }
    return 1;
}
```
After:
```c
int liquid_is_prime(unsigned int _n)
{
    if      ( _n <= 1)  return 0;
    else if ( _n <= 3)  return 1;
    else if (!(_n & 1)) return 0; // divisible by 2
    else if (!(_n % 3)) return 0; // divisible by 3

    unsigned int r=5;
    while ( r*r <= _n ) {
        if ( (_n % r) == 0 || (_n % (r+2)) == 0 )
            return 0;
        r += 6;
    }
    return 1;
}
```

## liquiddsp-016 — Use a denser polyphase bank instead of interpolating between branches

### Generic form
Before:
```text
# bank holds ROWS + 1 rows; 0 <= frac < 1
p = frac * ROWS
r = floor(p);  f = p - r
a = dot(x, bank[r])
b = dot(x, bank[r + 1])
out = a + f * (b - a)
```
After:
```text
# dense holds D + 1 rows with D much larger than ROWS,
# built once from the same prototype filter
r = floor(frac * D + 0.5)         # nearest row, 0..D
out = dot(x, dense[r])
# approximate: the phase is off by at most 1 / (2 * D);
# D = 512 gave a largest error of about 7e-4 of full scale
```

### liquid-dsp 33448b394 2018-06-05 · `src/filter/src/resamp.fixed.c` · `RESAMP(_execute)`
Signal: a resampler loop that evaluates two neighbouring filter phases per output and linearly blends them.
Source: https://github.com/jgaeddert/liquid-dsp/commit/33448b394 (MIT)
Before:
```c
while (_q->b < _q->npfb) {
    switch (_q->state) {
    case RESAMP_STATE_BOUNDARY:
        FIRPFB(_execute)(_q->f, 0, &_q->y1);
        _y[n++] = (1.0f - _q->mu)*_q->y0 + _q->mu*_q->y1;
        RESAMP(_update_timing_state)(_q);
        _q->state = RESAMP_STATE_INTERP;
        break;
    case RESAMP_STATE_INTERP:
        FIRPFB(_execute)(_q->f, _q->b, &_q->y0);
        if (_q->b == _q->npfb-1) {
            _q->state = RESAMP_STATE_BOUNDARY;
            _q->b = _q->npfb;
        } else {
            FIRPFB(_execute)(_q->f, _q->b+1, &_q->y1);
            _y[n++] = (1.0f - _q->mu)*_q->y0 + _q->mu*_q->y1;
            RESAMP(_update_timing_state)(_q);
        }
        break;
    }
}
```
After:
```c
// npfb fixed at 256 filters
while (_q->phase < (1<<24)) {
    unsigned int index = _q->phase >> 16;
    FIRPFB(_execute)(_q->pfb, index, &_y[n++]);
    _q->phase += _q->step;
}
```

## liquiddsp-017 — Size prototype filters as exact multiples of the polyphase branch count

### Generic form
Before:
```text
function design(m, taps):                // splits a filter into m branches
    n = taps * m + 1                     // 1 too many: every branch is rounded up
    h = window_design(n)
    return split(h, m, ceil(n / m))      // the missing places are filled with 0
```
After:
```text
function design(m, taps):
    n = taps * m                         // each branch has exactly taps values
    h = window_design(n)
    return split(h, m, taps)
// counted, 8 values for each branch: 8 multiplications for an output instead of 9, no zeros among them
// an even length has its middle between two samples: half a sample more or less delay
```

### liquid-dsp bf6531d31 2021-05-19 · `src/filter/src/firinterp.c` · `FIRINTERP(_create_kaiser)`
Signal: a polyphase/interpolator constructor fed an odd-length (2*M*m+1) prototype, so the bank is padded with zeros up to the next multiple of the branch count.
Source: https://github.com/jgaeddert/liquid-dsp/commit/bf6531d31 (MIT)
Before:
```c
unsigned int h_len = 2*_M*_m + 1;
float hf[h_len];
liquid_firdes_kaiser(h_len, fc, _As, 0.0f, hf);
/* ... copy to hc ... */
return FIRINTERP(_create)(_M, hc, h_len);

// in _create: sub-filter length rounded up, end padded with zeros
q->h_sub_len = 0;
while (q->M * q->h_sub_len < _h_len)
    q->h_sub_len++;
```
After:
```c
unsigned int h_len = 2*_M*_m + 1;
float hf[h_len];
liquid_firdes_kaiser(h_len, fc, _As, 0.0f, hf);
/* ... copy to hc ... */
return FIRINTERP(_create)(_M, hc, h_len-1);

// in _create: h_len-1 = 2*M*m is an exact multiple of M,
// so h_sub_len = 2*m with no zero padding
```

## liquiddsp-018 — Prefer closed-form coefficient design over iterative optimal design in constructors

### Generic form
Before:
```text
function new_halver(m, stop_db):
    h = optimal_design(4 * m + 1, 0.25)  // iterates until the error is equal at all its peaks
    return {taps: h, state: zeros(4 * m + 1)}
```
After:
```text
function bessel(x):                      // I0, the sum of its series
    s, t = 1, 1
    for k in 1..60:
        t = t * (x / (2 * k)) * (x / (2 * k))
        s += t
    return s
function new_halver(m, stop_db):         // stop_db: at least 50
    n = 4 * m + 1
    beta = 0.1102 * (stop_db - 8.7)
    h = zeros(n)
    for i in 0..n:
        t = i - 2 * m
        w = bessel(beta * sqrt(1 - (t / (2 * m)) * (t / (2 * m)))) / bessel(beta)
        if t == 0:
            h[i] = 0.5
        else:
            h[i] = sin(PI * t / 2) / (PI * t) * w
    return {taps: h, state: zeros(n)}
// timed: 1 to 5 us instead of 29 to 550 us for 29 to 121 taps
// differs on purpose: about 4 dB less damping, or 4 to 12 more taps for the same; not for a filter that
// is designed once and then runs for hours
```

### liquid-dsp cf84ff082 2026-08-21 · `src/filter/src/resamp2.proto.c` · `resamp2_create`
Signal: a constructor that runs an iterative optimal filter-design routine every time an object is created, where a closed-form windowed design would meet the specification.
Source: https://github.com/jgaeddert/liquid-dsp/commit/cf84ff082 (MIT)
Before:
```c
    float hf[q->h_len];
    liquid_firdespm_halfband_as(q->m, q->as, hf);
    for (i=0; i<q->h_len; i++) {
        float t = (float)i - (float)(q->h_len-1)/2.0f;
        q->h[i] = 2 * hf[i] * cosf(2.0f*M_PI*t*q->f0);
    }
```
After:
```c
    float hf[q->h_len];
    // halfband firdespm design is prohibitively slow on certain machines
    liquid_firdes_kaiser(4*q->m+1, 0.25f, q->as, 0.0f, hf);
    for (i=0; i<q->h_len; i++) {
        float t = (float)i - (float)(q->h_len-1)/2.0f;
        q->h[i] = 1 * hf[i] * cosf(2.0f*M_PI*t*q->f0);
    }
```

## liquiddsp-019 — Skip expensive per-sample stages until the state machine needs them

### Generic form
Before:
```text
function detect(samples, on_metric):         // the result is used every PERIOD samples
    history = array(SIZE)
    timer = PERIOD
    for x in samples:
        push_ring(history, x)
        m = correlate(history)               // SIZE / 2 multiplies per sample
        timer -= 1
        if timer == 0:
            timer = PERIOD
            on_metric(m)
```
After:
```text
function detect(samples, on_metric):
    history = array(SIZE)
    timer = PERIOD
    for x in samples:
        push_ring(history, x)                // the history still gets every sample
        timer -= 1
        if timer == 0:
            timer = PERIOD
            on_metric(correlate(history))
// 15-33x with a 32-tap correlation needed every 64 samples
// nothing to gain in a state that uses the metric of every sample
```

### liquid-dsp 7e93c67ad 2011-10-20 · `src/multicarrier/src/ofdmframesync.c` · `ofdmframesync_execute`
Signal: a per-sample loop that unconditionally runs a correction or mixing step even while a state machine is in an idle/search state that does not use the corrected value.
Source: https://github.com/jgaeddert/liquid-dsp/commit/7e93c67ad (MIT)
Before:
```c
for (i=0; i<_n; i++) {
    x = _x[i];
    // correct for carrier frequency offset
    nco_crcf_mix_down(_q->nco_rx, x, &x);
    nco_crcf_step(_q->nco_rx);
    windowcf_push(_q->input_buffer,x);
    /* ... state machine ... */
}
```
After:
```c
for (i=0; i<_n; i++) {
    x = _x[i];
    // correct for carrier frequency offset
    if (_q->state != OFDMFRAMESYNC_STATE_SEEKPLCP) {
        nco_crcf_mix_down(_q->nco_rx, x, &x);
        nco_crcf_step(_q->nco_rx);
    }
    windowcf_push(_q->input_buffer,x);
    /* ... state machine ... */
}
```

### liquid-dsp d2b71a141 2009-08-04 · `src/multicarrier/src/ofdmframesync.c` · `ofdmframesync_execute`
Signal: a per-sample loop that runs a full sliding-window correlation on every sample, including right after a reset when the window is not yet full of valid data.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d2b71a141 (MIT)
Before:
```c
for (i=0; i<_n; i++) {
    rxy = ofdmframesync_cpcorrelate(_q, _x[i]);   /* push + dotprod */
    if (!_q->cp_detected) {
        if (cabsf(rxy) > _q->rxy_threshold) { /* ... */ }
    } else { /* ... */ }
}
```
After:
```c
for (i=0; i<_n; i++) {
    cfwindow_push(_q->wcp,   conj(_x[i]));
    cfwindow_push(_q->wdelay,     _x[i]*_q->zeta);

    if (_q->cp_timer > 0) {
        // not enough samples gathered to merit running correlator
        _q->cp_timer--;
        continue;
    }

    ofdmframesync_cpcorrelate(_q);              /* dotprod only */
    _q->rxy_magnitude = cabsf(_q->rxy);
    /* ... threshold / peak logic ... */
}
```

## liquiddsp-021 — Precompute per-element correction factors that depend only on configuration

### Generic form
Before:
```text
function correct(z, step):                // for every block of complex values re, im, ...
    for i in 0..len(z) / 2:
        c = cos(step * i); s = sin(step * i)     // same values in every block
        re = z[2 * i] * c - z[2 * i + 1] * s
        z[2 * i + 1] = z[2 * i] * s + z[2 * i + 1] * c
        z[2 * i] = re
```
After:
```text
function prepare(n, step):                // at setup, and again whenever step changes
    t = []
    for i in 0..n: append(t, cos(step * i)); append(t, sin(step * i))
    return t
function correct(z, t):
    for i in 0..len(z) step 2:
        re = z[i] * t[i] - z[i + 1] * t[i + 1]
        z[i + 1] = z[i] * t[i + 1] + z[i + 1] * t[i]
        z[i] = re
// 64 values per block: 10-12x
// put every other constant factor (gain, calibration) into the same table
```

### liquid-dsp 137ce59a8 2009-10-03 · `src/multicarrier/src/ofdmframe64sync.c` · `ofdmframe64sync_execute_rxpayload`
Signal: a per-block loop over frequency bins that evaluates sin/cos of the bin index times a constant that never changes between blocks.
Source: https://github.com/jgaeddert/liquid-dsp/commit/137ce59a8 (MIT)
Before:
```c
// gain correction (equalizer)
float phi = (float)(_q->backoff)*2.0f*M_PI/64.0f;
for (i=0; i<64; i++) {
    _q->X[i] *= _q->G[i]*liquid_crotf_vect(i*phi);
}
```
After:
```c
/* in create */
float phi = (float)(q->backoff)*2.0f*M_PI/64.0f;
for (i=0; i<64; i++)
    q->B[i] = liquid_crotf_vect(i*phi);

// gain correction (equalizer)
for (i=0; i<64; i++) {
    _q->X[i] *= _q->G[i]*_q->B[i];
}
```

### liquid-dsp 77c98a1a4 2011-07-06 · `src/multicarrier/src/ofdmframesync.c` · `ofdmframesync_rxsymbol`
Signal: a per-block loop that multiplies each element by the quotient (or product) of two arrays that are constant across blocks.
Source: https://github.com/jgaeddert/liquid-dsp/commit/77c98a1a4 (MIT)
Before:
```c
void ofdmframesync_rxsymbol(ofdmframesync _q)
{
    // apply gain
    unsigned int i;
    for (i=0; i<_q->M; i++) {
        _q->X[i] *= _q->B[i] / _q->G[i];
    }
    /* ... */
}
```
After:
```c
// once, after channel estimation
for (i=0; i<_q->M; i++)
    _q->R[i] = _q->B[i] / _q->G[i];

void ofdmframesync_rxsymbol(ofdmframesync _q)
{
    // apply gain
    unsigned int i;
    for (i=0; i<_q->M; i++)
        _q->X[i] *= _q->R[i];
    /* ... */
}
```

## liquiddsp-023 — Keep sliding-window reads contiguous with an oversized buffer and rare memmove

### Generic form
Before:
```text
ring[cursor] = sample; cursor = (cursor + 1) mod T
linear = copy of ring in time order      # every sample
out = dot(taps, linear)
```
After:
```text
# buf holds T + slack samples, starts with T zeros, end = T
if end == length(buf):
    move(buf, from = end - (T-1), count = T-1)
    end = T - 1
buf[end] = sample; end += 1
out = dot(taps, buf + end - T)           # always contiguous
```

### liquid-dsp 22c95a0ec 2009-03-29 · `src/buffer/src/window.c` · `WINDOW(_push)`
Signal: a circular buffer whose read function copies elements to produce a contiguous view on every read, and whose write index wraps with a modulo by an arbitrary length.
Source: https://github.com/jgaeddert/liquid-dsp/commit/22c95a0ec (MIT)
Before:
```c
w->N = 2*(w->len) - 1;

void WINDOW(_read)(WINDOW() _w, T ** _v)
{
    if (_w->read_index > 0)
        WINDOW(_linearize)(_w);   /* memcpy of read_index elements */
    *_v = _w->v + _w->read_index;
}

void WINDOW(_push)(WINDOW() _w, T _v)
{
    _w->v[_w->read_index] = _v;
    _w->read_index = (_w->read_index+1) % _w->len;
}
```
After:
```c
w->n    = 1<<(w->m);              /* next power of two >= len */
w->mask = w->n - 1;
w->N    = w->n + w->len - 1;

void WINDOW(_read)(WINDOW() _w, T ** _v)
{
    *_v = _w->v + _w->read_index;
}

void WINDOW(_push)(WINDOW() _w, T _v)
{
    _w->read_index = (_w->read_index + 1) & _w->mask;
    if (_w->read_index == 0)
        memmove(_w->v, _w->v + _w->n, (_w->len)*sizeof(T));
    _w->v[_w->read_index + _w->len - 1] = _v;
}
```

### liquid-dsp 0b5aa1769 2026-10-04 · `src/buffer/src/cbuffer.proto.c` · `cbuffer_read`
Signal: a read path that, whenever data wraps around the end of a circular buffer, copies a fixed maximum-sized block to make it contiguous regardless of how many elements are requested.
Source: https://github.com/jgaeddert/liquid-dsp/commit/0b5aa1769 (MIT)
Before:
```c
    if (_num_requested > (_q->max_size - _q->read_index))
        CBUFFER(_linearize)(_q);
    *_v        = _q->v + _q->read_index;
    *_num_read = _num_requested;

int CBUFFER(_linearize)(CBUFFER() _q)
{
    memmove(_q->v + _q->max_size, _q->v, (_q->max_read-1)*sizeof(T));
    return LIQUID_OK;
}
```
After:
```c
    unsigned int num_before_wrap = _q->max_size - _q->read_index;
    if (_num_requested > num_before_wrap)
        CBUFFER(_linearize)(_q, _num_requested - num_before_wrap);
    *_v        = _q->v + _q->read_index;
    *_num_read = _num_requested;

int CBUFFER(_linearize)(CBUFFER() _q, unsigned int _num_wrap)
{
    memmove(_q->v + _q->max_size, _q->v, _num_wrap*sizeof(T));
    return LIQUID_OK;
}
```

## liquiddsp-024 — Prepare filter coefficients once in a kernel-specific object

### Generic form
Before:
```text
function filter_one(h, x, i):             // called for each output
    r = zeros(len(h))                     // layout for the vector kernel, built again each time
    for k in 0..len(h): r[k] = h[len(h) - 1 - k]
    return dot(r, x, i)
```
After:
```text
function make_filter(h):                  // once: reversed, padded, aligned
    r = zeros(len(h))
    for k in 0..len(h): r[k] = h[len(h) - 1 - k]
    return r
function filter_one(r, x, i):
    return dot(r, x, i)
// 8 taps: 21x; 64 taps: 9-10x (an allocation per output is part of the slow side)
// new coefficients must go through make_filter, or the prepared copy is stale
```

### liquid-dsp 3f9acbe71 2009-12-09 · `src/filter/src/fir_filter.c` · `FIR_FILTER(_execute)`
Signal: a filter that calls a plain scalar dot-product routine with raw coefficient arrays for every output sample, even though the coefficients are fixed for the filter's lifetime.
Source: https://github.com/jgaeddert/liquid-dsp/commit/3f9acbe71 (MIT)
Before:
```c
struct FIR_FILTER(_s) {
    TC * h;
    unsigned int h_len;
    WINDOW() w;
};

void FIR_FILTER(_execute)(FIR_FILTER() _f, TO *_y)
{
    TI *r;
    WINDOW(_read)(_f->w, &r);
    DOTPROD(_run)(_f->h, r, _f->h_len, _y);
}
```
After:
```c
struct FIR_FILTER(_s) {
    TC * h;
    unsigned int h_len;
    WINDOW() w;
    DOTPROD() dp;
};

/* in create */
f->dp = DOTPROD(_create)(f->h, f->h_len);

void FIR_FILTER(_execute)(FIR_FILTER() _f, TO *_y)
{
    TI *r;
    WINDOW(_read)(_f->w, &r);
    DOTPROD(_execute)(_f->dp, r, _y);
}
```

## liquiddsp-025 — Build sub-plans, tables and scratch buffers at plan creation, not per execute

### Generic form
Before:
```text
function process(block):
    tw = make_twiddles(length(block)) # every block
    return portable_fft(block, tw)
for block in blocks: append(out, process(block))
```
After:
```text
# FFT_INIT and FFT_RUN map to the portable code, or to a tuned
# library when the build selects one
plan = FFT_INIT(n)                    # with the owning state
for block in blocks:
    append(out, FFT_RUN(plan, block))
```

### liquid-dsp 05bcd99ae 2012-03-01 · `src/fft/src/fft_rader.c` · `FFT(_execute_rader)`
Signal: an execute/process function that on every call allocates and fills a table (permutation indices, a kernel's FFT) whose contents depend only on configuration fixed at creation time, then frees it.
Source: https://github.com/jgaeddert/liquid-dsp/commit/05bcd99ae (MIT)
Before:
```c
void FFT(_execute_rader)(FFT(plan) _q)
{
    unsigned int g = liquid_primitive_root_prime(_q->nfft);
    unsigned int * s = malloc((_q->nfft-1)*sizeof(unsigned int));
    unsigned int c = g;
    for (i=0; i<_q->nfft-1; i++) { s[i] = c; c = (c * g) % _q->nfft; }

    // compute DFT of sequence { exp(-j*2*pi*g^i/nfft }
    TC * r = malloc((_q->nfft-1)*sizeof(TC));
    TC * R = malloc((_q->nfft-1)*sizeof(TC));
    for (i=0; i<_q->nfft-1; i++)
        r[i] = cexpf(_Complex_I*d*2*M_PI*liquid_modpow(g,i+1,_q->nfft)/(T)_q->nfft);
    FFT(_mixed_radix_cycle)(r, R, _q->twiddle, _q->nfft-1, 0, 1, _q->m_vect, _q->p_vect);

    /* ... permute x by s, FFT, multiply by R, IFFT ... */
    for (i=0; i<_q->nfft-1; i++)
        Xp[i] *= R[i];
    /* ... */
    free(s); free(r); free(R);
}
```
After:
```c
FFT(plan) FFT(_create_plan_rader)(/* ... */)
{
    /* ... */
    q->seq = malloc((q->nfft-1)*sizeof(unsigned int));
    for (i=0; i<q->nfft-1; i++)
        q->seq[i] = liquid_modpow(g, i+1, q->nfft);
    TC * r = malloc((q->nfft-1)*sizeof(TC));
    q->R   = malloc((q->nfft-1)*sizeof(TC));
    for (i=0; i<q->nfft-1; i++)
        r[i] = cexpf(_Complex_I*d*2*M_PI*q->seq[i]/(T)(q->nfft));
    FFT(_run)(q->nfft-1, r, q->R, FFT_FORWARD, 0);
    free(r);
}

void FFT(_execute_rader)(FFT(plan) _q)
{
    /* ... permute x by _q->seq, FFT ... */
    for (i=0; i<_q->nfft-1; i++)
        Xp[i] *= _q->R[i];
    /* ... */
}
```

### liquid-dsp 53a665d8a 2012-04-17 · `src/fft/src/fft_rader2.c` · `FFT(_execute_rader2)`
Signal: a process function that allocates temporary buffers and calls a convenience routine that internally creates and destroys a whole plan/context (twiddles, tables) on each invocation.
Source: https://github.com/jgaeddert/liquid-dsp/commit/53a665d8a (MIT)
Before:
```c
void FFT(_execute_rader_radix2)(FFT(plan) _q)
{
    TC * xp = (TC*)malloc(_q->nfft_prime*sizeof(TC));
    TC * Xp = (TC*)malloc(_q->nfft_prime*sizeof(TC));
    /* ... fill xp with permuted, zero-padded input ... */
    FFT(_run)(_q->nfft_prime, xp, Xp, FFT_FORWARD, 0);
    for (i=0; i<_q->nfft_prime; i++)
        Xp[i] *= _q->R[i];
    FFT(_run)(_q->nfft_prime, Xp, xp, FFT_REVERSE, 0);
    /* ... permute out ... */
    free(xp);
    free(Xp);
}
```
After:
```c
// at plan creation
q->data.rader2.x_prime = (TC*)malloc(nfft_prime*sizeof(TC));
q->data.rader2.X_prime = (TC*)malloc(nfft_prime*sizeof(TC));
q->data.rader2.fft  = FFT(_create_plan)(nfft_prime, x_prime, X_prime, FFT_FORWARD, q->flags);
q->data.rader2.ifft = FFT(_create_plan)(nfft_prime, X_prime, x_prime, FFT_REVERSE, q->flags);

void FFT(_execute_rader2)(FFT(plan) _q)
{
    TC * xp = _q->data.rader2.x_prime;
    TC * Xp = _q->data.rader2.X_prime;
    TC * R  = _q->data.rader2.R;
    /* ... fill xp with permuted, zero-padded input ... */
    FFT(_execute)(_q->data.rader2.fft);
    for (i=0; i<nfft_prime; i++)
        Xp[i] *= R[i];
    FFT(_execute)(_q->data.rader2.ifft);
    /* ... permute out ... */
}
```

## liquiddsp-026 — Replace bit-at-a-time loops with byte-indexed lookup tables

### Generic form
Before:
```text
function reverse32(x):
    r = 0
    repeat 32 times:
        r = (r << 1) | (x & 1)
        x = x >> 1
    return r
```
After:
```text
# once: REV[b] = bit-reversed byte b, 256 entries
function reverse32(x):
    return REV[x & 255] << 24
         | REV[(x >> 8) & 255] << 16
         | REV[(x >> 16) & 255] << 8
         | REV[x >> 24]
```

### liquid-dsp 7e3606d84 2011-07-19 · `src/fec/src/crc.c` · `reverse_uint32`
Signal: a loop that reverses bit order by repeatedly shifting the output left, OR-ing in the input's low bit and shifting the input right, once per bit.
Source: https://github.com/jgaeddert/liquid-dsp/commit/7e3606d84 (MIT)
Before:
```c
unsigned int reverse_uint32(unsigned int _x)
{
    unsigned int i, y=0;
    for (i=0; i<32; i++) {
        y <<= 1;
        y |= _x & 1;
        _x >>= 1;
    }
    return y;
}
```
After:
```c
extern const unsigned char liquid_reverse_byte[256]; // 0x00, 0x80, 0x40, 0xc0, ...

unsigned int reverse_uint32(unsigned int _x)
{
    return (liquid_reverse_byte[(_x      ) & 0xff] << 24) |
           (liquid_reverse_byte[(_x >>  8) & 0xff] << 16) |
           (liquid_reverse_byte[(_x >> 16) & 0xff] <<  8) |
           (liquid_reverse_byte[(_x >> 24) & 0xff]      );
}
```

### liquid-dsp 9714e8ab4 2008-11-02 · `src/utility/src/count_bits.c` · `msb_index`
Signal: a loop that shifts an integer right one bit per iteration until it reaches zero to find its bit length.
Source: https://github.com/jgaeddert/liquid-dsp/commit/9714e8ab4 (MIT)
Before:
```c
unsigned int msb_index(unsigned int _x)
{
    unsigned int bits;
    for (bits = 0; _x != 0 && bits < 32; _x >>= 1, ++bits)
        ;
    return bits;
}
```
After:
```c
extern unsigned int leading_zeros[256];

unsigned int msb_index(unsigned int _x)
{
    unsigned int i, b, bits = 0;
    for (i=0; i<SIZEOF_UNSIGNED_INT; i++) {
        b = (_x >> (SIZEOF_UNSIGNED_INT-i-1)*8) & 0xff;
        bits += leading_zeros[b];
        if ( b )
            return 32-bits;
    }
    return 32-bits;
}
```

## liquiddsp-027 — Count bits or parity only over the bytes a narrow value can occupy

### Generic form
Before:
```text
function parity(x):                  // x is known to fit in 12 bits
    n = 0
    for i in 0..32:
        n += (x >> i) & 1
    return n & 1
```
After:
```text
ODD = [popcount(b) & 1 for b in 0..256]        // constant byte table
function parity(x):                  // two lookups cover bits 0..=15
    return ODD[x & 255] xor ODD[(x >> 8) & 255]
// wrong if any bit above 15 can be set: mask first
// 4.5-11x over the bit loop, 1.8-2x over looking up all four bytes
// loses 8-11x to a hardware population count in a vectorised loop
```

### liquid-dsp aec57f140 2010-06-25 · `src/fec/src/fec_hamming128.c` · `fec_hamming128_encode_symbol`
Signal: a parity or bit-count helper invoked through a generic out-of-line function over a full word when the operands are known to fit in one or two bytes.
Source: https://github.com/jgaeddert/liquid-dsp/commit/aec57f140 (MIT)
Before:
```c
unsigned int count_ones_static(unsigned int _x) {
    unsigned int c=0;
    c += c_ones[  _x      & 0xFF ];
    c += c_ones[ (_x>> 8) & 0xFF ];
    c += c_ones[ (_x>>16) & 0xFF ];
    c += c_ones[ (_x>>24) & 0xFF ];
    return c;
}

// binary dot-product (count ones modulo 2)
#define bdotprod(x,y) (count_ones_static((x)&(y)) & 0x0001)
```
After:
```c
extern unsigned char c_ones_mod2[256];

// binary dot-product (count ones modulo 2), operands are 12 bits
#define bdotprod(x,y) ( (c_ones_mod2[ (x & y & 0x00ff)>>0] +  \
                         c_ones_mod2[ (x & y & 0x0f00)>>8]    \
                        ) & 0x0001)
```

### liquid-dsp b99a7c9b1 2011-10-24 · `src/fec/src/fec_golay2412.c` · `golay2412_matrix_mul`
Signal: a bit-matrix multiply loop that calls a general full-width parity/popcount function on operands known to be at most 24 bits wide.
Source: https://github.com/jgaeddert/liquid-dsp/commit/b99a7c9b1 (MIT)
Before:
```c
unsigned int x = 0;
for (i=0; i<_n; i++) {
    x <<= 1;
    // compute dot product mod 2
    x |= liquid_count_ones_mod2( _A[i] & _v );
}
return x;
```
After:
```c
unsigned int x = 0;
for (i=0; i<_n; i++) {
    x <<= 1;
    // vectors are at most 24 bits long
    unsigned int c = 0;
    unsigned int p = _A[i] & _v;
    c += liquid_c_ones[ p & 0xff ]; p >>= 8;
    c += liquid_c_ones[ p & 0xff ]; p >>= 8;
    c += liquid_c_ones[ p & 0xff ];
    x |= c & 0x0001;    // mod 2
}
return x;
```

## liquiddsp-028 — Precompute transform twiddle factors into a table at plan time

### Generic form
Before:
```text
function dft(x):
    n = len(x)
    out = []
    for k in 0..n:
        re, im = 0, 0
        for i in 0..n:
            a = -2 * pi * (k * i) / n
            re += x[i] * cos(a)              // the same n values, computed n times each
            im += x[i] * sin(a)
        out.append([re, im])
    return out
```
After:
```text
function make_plan(n):                       // once per size
    return [[cos(-2 * pi * i / n), sin(-2 * pi * i / n)] for i in list_to(n)]
function dft(x, turn):
    n = len(x)
    out = []
    for k in 0..n:
        re, im, p = 0, 0, 0                  // p is always (k * i) mod n
        for i in 0..n:
            re += x[i] * turn[p][0]
            im += x[i] * turn[p][1]
            p += k
            if p >= n: p -= n
        out.append([re, im])
    return out
// 16-23x for 16 points, 14-19x for 128
// a direct transform suits small sizes only
```

### liquid-dsp 66af7a986 2012-03-01 · `src/fft/src/fft_dft.c` · `FFT(_execute_dft)`
Signal: a nested loop that calls sin/cos or a complex exponential with an argument proportional to the product of the two loop indices divided by a fixed length.
Source: https://github.com/jgaeddert/liquid-dsp/commit/66af7a986 (MIT)
Before:
```c
void FFT(_execute_dft)(FFT(plan) _q)
{
    unsigned int nfft = _q->nfft;
    T d = (_q->direction==FFT_FORWARD) ? -1 : 1;

    for (i=0; i<nfft; i++) {
        _q->y[i] = 0.0f;
        for (k=0; k<nfft; k++) {
            T phi = 2*M_PI*d*i*k / (float)nfft;
            _q->y[i] += _q->x[k] * cexpf(_Complex_I*phi);
        }
    }
}
```
After:
```c
// at plan creation
q->twiddle = (TC *) malloc(q->nfft * sizeof(TC));
T d = (q->direction == FFT_FORWARD) ? -1.0 : 1.0;
for (i=0; i<q->nfft; i++)
    q->twiddle[i] = cexpf(_Complex_I*d*2*M_PI*(T)i / (T)(q->nfft));

void FFT(_execute_dft)(FFT(plan) _q)
{
    unsigned int nfft = _q->nfft;
    for (i=0; i<nfft; i++) {
        _q->y[i] = 0.0f;
        for (k=0; k<nfft; k++)
            _q->y[i] += _q->x[k] * _q->twiddle[(i*k)%_q->nfft];
    }
}
```

### liquid-dsp 53b348ee3 2008-11-03 · `src/fft/src/fft_execute.c` · `fft_execute_twiddle_table`
Signal: a nested transform loop that evaluates a complex exponential or sine/cosine of a phase that depends only on the two loop indices and the fixed size.
Source: https://github.com/jgaeddert/liquid-dsp/commit/53b348ee3 (MIT)
Before:
```c
void fft_execute(fftplan _p)
{
    unsigned int k, n, N=_p->n;
    float phi, d = (_p->direction==FFT_FORWARD) ? -1 : 1;
    for (k=0; k<N; k++) {
        _p->y[k] = 0.0f;
        for (n=0; n<N; n++) {
            phi = 2*M_PI*d*((float)n)*((float)k) / (float) (N);
            _p->y[k] += _p->x[n] * cexpf(_Complex_I*phi);
        }
    }
}
```
After:
```c
/* at plan creation, for _n <= FFT_SIZE_TWIDDLE */
p->twiddle = (float complex*) malloc(_n*_n*sizeof(float complex));
for (k=0; k<N; k++)
    for (n=0; n<N; n++) {
        phi = 2*M_PI*d*((float)n)*((float)k) / (float) (N);
        p->twiddle[k*N + n] = cexpf(_Complex_I*phi);
    }

void fft_execute_twiddle_table(fftplan _p)
{
    unsigned int k, n, N=_p->n;
    for (k=0; k<N; k++) {
        _p->y[k] = 0.0f;
        for (n=0; n<N; n++)
            _p->y[k] += _p->x[n] * _p->twiddle[k*N + n];
    }
}
```

### Opus b15b30ce 2012-07-04 · `src/analysis.c` · `tonality_analysis`
Signal: a loop over a fixed-length frame that computes a window weight with a cosine of the loop index on every call.
Source: https://github.com/xiph/opus/commit/b15b30ce (BSD-3-Clause)
Before:
```c
for (i=0;i<N2;i++)
{
   float w = .5-.5*cos(M_PI*(i+1)/N2);
   in[i].r = MULT16_16(w, x[i]);
   in[i].i = MULT16_16(w, x[N-N2+i]);
   in[N-i-1].r = MULT16_16(w, x[N-i-1]);
   /* ... */
}
```
After:
```c
float analysis_window[240] = {
      0.000043f, 0.000171f, 0.000385f, /* ... */ 1.000000f,
};
/* ... */
for (i=0;i<N2;i++)
{
   float w = analysis_window[i];
   in[i].r = MULT16_16(w, x[i]);
   in[i].i = MULT16_16(w, x[N-N2+i]);
   in[N-i-1].r = MULT16_16(w, x[N-i-1]);
   /* ... */
}
```

## liquiddsp-031 — Store precomputed syndromes of candidate error patterns in a table

### Generic form
Before:
```text
function parity_bits(word, rows):        // rows: for each check bit the data bits that it covers
    s = 0
    for k in 0..length(rows):
        s = s | ((count_ones(word & rows[k]) & 1) << k)
    return s
function correct(word, check, rows):     // at most one of the 32 data bits is wrong
    s = parity_bits(word, rows) ^ check
    if s == 0:
        return word
    for i in 0..32:
        if parity_bits(1 << i, rows) == s:
            return u32(word ^ (1 << i))
    return none                          // a check bit or several bits are wrong
```
After:
```text
function parity_bits(word, rows):
    s = 0
    for k in 0..length(rows):
        s = s | ((count_ones(word & rows[k]) & 1) << k)
    return s
function make_table(rows):               // once for each code
    t = zeros(32)
    for i in 0..32:
        t[i] = parity_bits(1 << i, rows)
    return t
function correct(word, check, rows, t):
    s = parity_bits(word, rows) ^ check
    if s == 0:
        return word
    for i in 0..32:
        if t[i] == s:
            return u32(word ^ (1 << i))
    return none
// timed: up to 8x faster, no gain where the compiler already moved the work out of the loop
// with up to about 16 check bits a table from s to i is best, 1.3 to 14x faster than this search
```

### liquid-dsp c10b99f49 2011-11-01 · `src/fec/src/fec_secded2216.c` · `fec_secded2216_decode_symbol`
Signal: a loop over candidate error positions that constructs each single-bit error vector and calls a syndrome function on it, all inputs being constant.
Source: https://github.com/jgaeddert/liquid-dsp/commit/c10b99f49 (MIT)
Before:
```c
for (n=0; n<22; n++) {
    unsigned char e_test[3] = {0,0,0};
    div_t d = div(n,8);
    e_test[3-d.quot-1] = 1 << d.rem;
    if (s == fec_secded2216_compute_syndrome(e_test)) {
        e_hat[0] = e_test[0];
        e_hat[1] = e_test[1];
        e_hat[2] = e_test[2];
        syndrome_match = 1;
        break;
    }
}
```
After:
```c
unsigned char secded2216_syndrome_w1[22] = {
    0x07, 0x13, 0x23, 0x31, /* ... */ 0x10, 0x20};

for (n=0; n<22; n++) {
    if (s == secded2216_syndrome_w1[n]) {
        div_t d = div(n,8);
        e_hat[3-d.quot-1] = 1 << d.rem;
        syndrome_match = 1;
        break;
    }
}
```

## liquiddsp-032 — Map small alphabets through a precomputed output table behind the dispatcher

### Generic form
Before:
```text
function modulate(m, s):                  // for each symbol
    return [m.gain * cos(m.step * s), m.gain * sin(m.step * s)]
```
After:
```text
function make_modulator(gain, step, size):       // small fixed alphabet
    t = []
    for s in 0..size: append(t, [gain * cos(step * s), gain * sin(step * s)])
    return t
function modulate(t, s): return t[s]      // the receiver uses the same table for its decision
// 16 points: 13-16x
// parameters that change at run time need a new table
```

### liquid-dsp 1deb7b24f 2011-07-07 · `src/modem/src/modem_modulate.c` · `modem_modulate`
Signal: a dispatcher that always calls a per-variant function pointer to compute an output from a small integer input, with no cached table of all outputs.
Source: https://github.com/jgaeddert/liquid-dsp/commit/1deb7b24f (MIT)
Before:
```c
void modem_modulate(modem _q, unsigned int _symbol_in, float complex *_y)
{
    /* ... validate ... */
    _q->modulate_func(_q, _symbol_in, _y);
}
```
After:
```c
void modem_init_map(modem _q)
{
    unsigned int i;
    for (i=0; i<_q->M; i++)
        _q->modulate_func(_q, i, &_q->symbol_map[i]);
}

void modem_modulate(modem _q, unsigned int _symbol_in, float complex *_y)
{
    /* ... validate ... */
    if (_q->modulate_using_map) {
        *_y = _q->symbol_map[_symbol_in];      // modem_modulate_map()
    } else {
        _q->modulate_func(_q, _symbol_in, _y);
    }
}
```

### liquid-dsp 3163ac3ed 2011-07-07 · `src/modem/src/modem_demodulate.c` · `modem_demodulate_apsk`
Signal: a decision routine that, after picking a symbol index, recomputes the corresponding reference point with trigonometric or search logic even though all points could be tabulated.
Source: https://github.com/jgaeddert/liquid-dsp/commit/3163ac3ed (MIT)
Before:
```c
*_symbol_out = s_prime;

// compute residuals
_mod->state = _x;
modem_modulate_apsk(_mod, s_prime, &_mod->x_hat);
    // -> level search loop, r * cexpf(_Complex_I*phi)

_mod->phase_error = cargf_demod_approx(_x*conjf(_mod->x_hat));
_mod->res = _x - _mod->x_hat;
```
After:
```c
*_symbol_out = s_prime;

// compute residuals
_mod->state = _x;
modem_modulate(_mod, s_prime, &_mod->x_hat);
    // -> *y = _q->symbol_map[s_prime]

_mod->phase_error = cargf_demod_approx(_x*conjf(_mod->x_hat));
_mod->res = _x - _mod->x_hat;
```

## liquiddsp-034 — Inline tiny per-element helpers and remove dead loop work

### Generic form
Before:
```text
function decode(input, out):                 // decode_symbol is a call into another module
    count = 0
    for i in 0..floor(len(input) / 2):
        hi = decode_symbol(input[2 * i]) & 15        // the result is below 16 already
        lo = decode_symbol(input[2 * i + 1]) & 15
        out[i] = (hi << 4) | lo
        count += 1                                   // never read
```
After:
```text
function decode(input, out):                 // decode_symbol's body is visible here and inlined
    for i in 0..floor(len(input) / 2):
        out[i] = (decode_symbol(input[2 * i]) << 4) | decode_symbol(input[2 * i + 1])
// Hamming(7,4): 5.6x, and 56x with wide vectors, because the inlined loop can be vectorised
// a compiler does this alone when the helper is in the same module: check the machine code first
```

### liquid-dsp 3e5a56085 2008-11-12 · `src/fec/src/fec_hamming74.c` · `fec_hamming74_decode`
Signal: a per-element decode loop that calls a one-line non-inline helper and also maintains a counter that is never read.
Source: https://github.com/jgaeddert/liquid-dsp/commit/3e5a56085 (MIT)
Before:
```c
#define bdotprod(x,y) (((c_ones[(x)&(y)]&0xff) % 2) & 0x01)

unsigned char fec_hamming74_decode_symbol(unsigned char _s)
{
    return ((0x10 & _s) >> 1) | ((0x07 & _s) >> 0);
}

unsigned int i, j=0, num_errors=0;
for (i=0; i<_msg_len; i++) {
    /* ... compute syndromes, s0 = fec_hamming74_decode_symbol(...) ... */
    _msg_dec[i] = (s0 << 4) | s1;
    j += 2;
}
```
After:
```c
#define bdotprod(x,y) ((c_ones[(x)&(y)]&0xff) % 2)

#define fec_hamming74_decode_symbol(_s) \
    (((0x10 & _s) >> 1) | ((0x07 & _s) >> 0))

unsigned int i, num_errors=0;
for (i=0; i<_msg_len; i++) {
    /* ... compute syndromes, s0 = fec_hamming74_decode_symbol(...) ... */
    _msg_dec[i] = (s0 << 4) | s1;
}
```

## liquiddsp-035 — Correlate binary sequences as packed bits with XOR and popcount

### Generic form
Before:
```text
function best_lag(signs, pattern):           // entries are 0 or 1
    best = [-1, 0]
    for lag in 0..=len(signs) - len(pattern):
        c = 0
        for i in 0..len(pattern):
            if signs[lag + i] == pattern[i]: c += 1
        if c > best[0]: best = [c, lag]
    return best
```
After:
```text
function best_lag(signs, pattern):           // pattern length n = 64: one 64-bit word
    p = 0
    w = 0
    for i in 0..64:
        p |= pattern[i] << i
        w |= signs[i] << i
    best = [-1, 0]
    for lag in 0..=len(signs) - 64:
        c = 64 - popcount(w ^ p)
        if c > best[0]: best = [c, lag]
        if lag + 64 < len(signs): w = (w >> 1) | (signs[lag + 64] << 63)
    return best
// 3.0x for 64 symbols and 2.6x for 1,024 (12x and 3.5x with wide vectors)
// 8-27x against correlating the unsliced samples in floating point, which detects better in noise
```

### liquid-dsp aa3daa55b 2009-03-25 · `src/framing/src/bsync.c` · `BSYNC(_correlate)`
Signal: a correlation loop that multiplies received samples by a +/-1 reference sequence in floating point, where a sign-only comparison would suffice.
Source: https://github.com/jgaeddert/liquid-dsp/commit/aa3daa55b (MIT)
Before:
```c
void PNSYNC(_correlate)(PNSYNC() _fs, TI _sym, TO *_y)
{
    WINDOW(_push)(_fs->sym,  _sym);
    WINDOW(_push)(_fs->sym2, ABS(_sym)*ABS(_sym));

    TI * r2;
    WINDOW(_read)(_fs->sym2, &r2);
    float e=0.0f;
    for (i=0; i<_fs->n; i++)
        e += r2[i];
    e /= _fs->n;

    TI * r;
    WINDOW(_read)(_fs->sym, &r);
    DOTPROD(_execute)(_fs->dp, r, &(_fs->rxy));
    _fs->rxy /= (sqrtf(e) * _fs->n);
    *_y = _fs->rxy;
}
```
After:
```c
void BSYNC(_correlate)(BSYNC() _fs, TI _sym, TO *_y)
{
    bsequence_push(_fs->sym_i, crealf(_sym)>0);
    _fs->rxy = bsequence_correlate(_fs->sync_i, _fs->sym_i);
    *_y = _fs->rxy / (float)(_fs->n);
}

signed int bsequence_correlate(bsequence _bs1, bsequence _bs2)
{
    signed int rxy = 0;
    for (i=0; i<_bs1->s_len; i++) {
        byte = ~((_bs1->s)[i] ^ (_bs2->s)[i]);
        rxy += 2*c_ones[byte & 0xFF] - 8;
    }
    rxy -= 8 - _bs1->num_bits_msb;
    return rxy;
}
```

## liquiddsp-036 — Store the reciprocal of a fixed divisor and multiply instead

### Generic form
Before:
```text
process(state, x):
  for i in 0..n:
    out[i] = x[i] / state.length
```
After:
```text
set_length(state, length):        # length is not 0
  state.length = length
  state.inv = 1 / length          # update both together
process(state, x):
  for i in 0..n:
    out[i] = x[i] * state.inv
# floats only: the last bit can differ unless length is a
# power of two; truncating to an integer can then be 1 too low
```

### liquid-dsp c3abda82e 2009-03-25 · `src/filter/src/symsync.c` · `SYMSYNC(_execute)`
Signal: a per-sample computation that divides by a struct field which never changes after construction.
Source: https://github.com/jgaeddert/liquid-dsp/commit/c3abda82e (MIT)
Before:
```c
q->k = _k;
/* ... */
if (_q->v >= _q->k) {
    _q->v -= _q->k;
    FIRPFB(_execute)(_q->mf,  _q->b, &mf);
    FIRPFB(_execute)(_q->dmf, _q->b, &dmf);
    _y[ny++] = mf / _q->k;
}
```
After:
```c
q->k = _k;
q->k_inv = 1.0f / (float)(q->k);
/* ... */
if (_q->v >= _q->k) {
    _q->v -= _q->k;
    FIRPFB(_execute)(_q->mf,  _q->b, &mf);
    FIRPFB(_execute)(_q->dmf, _q->b, &dmf);
    _y[ny++] = mf * _q->k_inv;
}
```

### liquid-dsp 5bec94fd8 2012-12-16 · `src/framing/src/detector_cccf.c` · `detector_cccf_correlate`
Signal: a per-sample computation that divides by an integer length or other constant field converted to float on every call.
Source: https://github.com/jgaeddert/liquid-dsp/commit/5bec94fd8 (MIT)
Before:
```c
struct detector_cccf_s {
    unsigned int n;         // sequence length
    float x2_xxx;
    float x2_hat;
};

_q->x2_xxx = _q->x2_xxx + x2_n - x2_0;
_q->x2_hat = 0.9f*_q->x2_hat + 0.1f*(_q->x2_xxx / (float)(_q->n));
/* ... */
float rxy_abs = cabsf(rxy) / ((float)(_q->n)*sqrtf(_q->x2_hat));
```
After:
```c
struct detector_cccf_s {
    unsigned int n;         // sequence length
    float n_inv;            // 1/n (pre-computed for speed)
    float x2_sum;
    float x2_hat;
};

// in create:
q->n_inv = 1.0f / (float)(q->n);

_q->x2_sum = _q->x2_sum + x2_n - x2_0;
_q->x2_hat = _q->x2_sum * _q->n_inv;
/* ... */
float rxy_abs = cabsf(rxy) * _q->n_inv / sqrtf(_q->x2_hat);
```

## liquiddsp-037 — Wrap ring-buffer indexes with compare-and-reset instead of modulo

### Generic form
Before:
```text
index = (index + step) mod size        # division every time
```
After:
```text
# requires 0 <= step <= size
index = index + step
if index >= size: index = index - size
```

### liquid-dsp 0b5aa1769 2026-10-04 · `src/buffer/src/cbuffer.proto.c` · `cbuffer_push`
Signal: a circular buffer whose read/write index is advanced with the modulo operator on every push or pop, with an arbitrary (non power-of-two) size.
Source: https://github.com/jgaeddert/liquid-dsp/commit/0b5aa1769 (MIT)
Before:
```c
    _q->v[_q->write_index] = _v;
    _q->write_index = (_q->write_index+1) % _q->max_size;
    _q->num_elements++;

    // release
    _q->read_index = (_q->read_index + _n) % _q->max_size;
    _q->num_elements -= _n;
```
After:
```c
    _q->v[_q->write_index] = _v;
    _q->write_index++;
    if (_q->write_index == _q->max_size)
        _q->write_index = 0;
    _q->num_elements++;

    // release
    unsigned int num_before_wrap = _q->max_size - _q->read_index;
    if (_n >= num_before_wrap)
        _q->read_index = _n - num_before_wrap;
    else
        _q->read_index += _n;
    _q->num_elements -= _n;
```

## liquiddsp-038 — Build unit phasors with sin and cos instead of a complex exponential

### Generic form
Before:
```text
function phasors(angles):
    out = []
    for a in angles: out.append(complex_exp(0.0, a))  // also evaluates exp of the real part
    return out
```
After:
```text
function phasors(angles):
    out = []
    for a in angles: out.append([cos(a), sin(a)])     // or one combined call
    return out
// 1.25-1.32x for 2,048 random angles
// a tie where the compiler already drops the exp of a zero real part
```

### liquid-dsp 1481ad346 2009-09-15 · `src/nco/src/nco.c` · `nco_mix_up`
Signal: a call to a complex exponential function whose argument is the imaginary unit times a real angle.
Source: https://github.com/jgaeddert/liquid-dsp/commit/1481ad346 (MIT)
Before:
```c
void nco_mix_up(nco _nco, complex float _x, complex float *_y)
{
    *_y = _x * cexpf(_Complex_I*(_nco->theta));
    nco_step(_nco);
}

for (i=0; i<_N; i++) {
    _y[i] = _x[i] * cexpf(I*theta);
    theta += d_theta;
}
```
After:
```c
#define liquid_crotf_vect(THETA) (cosf(THETA) + _Complex_I*sinf(THETA))

void nco_mix_up(nco _nco, complex float _x, complex float *_y)
{
    *_y = _x * liquid_crotf_vect(_nco->theta);
    nco_step(_nco);
}

for (i=0; i<_N; i++) {
    _y[i] = _x[i] * liquid_crotf_vect(theta);
    theta += d_theta;
}
```

## liquiddsp-040 — Track fractional timing with a fixed-point integer phase accumulator

### Generic form
Before:
```text
pos = 0.0
for k in 0..count:
  i = floor(pos)
  row = floor((pos - i) * ROWS)
  out[k] = filter(x, i, bank[row])
  pos += NUM / DEN
```
After:
```text
# ROWS = 2^R, R from 1 to 32; NUM >= 0, DEN > 0
step = floor(NUM * 2^32 / DEN)   # once; wide product
acc = 0                          # 64-bit, 32 fraction bits
for k in 0..count:
  i = acc >> 32
  row = (acc AND (2^32 - 1)) >> (32 - R)
  out[k] = filter(x, i, bank[row])
  acc += step
# approximate: lags by less than k / 2^32 input samples;
# where the exact position is a whole number, i can be 1 too
# low (seen in up to 1.3 % of outputs)
```

### liquid-dsp 33448b394 2018-06-05 · `src/filter/src/resamp.fixed.c` · `RESAMP(_execute)`
Signal: a per-output-sample timing update that accumulates a float phase, multiplies by a table size, and calls floor to get an integer index.
Source: https://github.com/jgaeddert/liquid-dsp/commit/33448b394 (MIT)
Before:
```c
void RESAMP(_update_timing_state)(RESAMP() _q)
{
    _q->tau += _q->del;
    _q->bf  = _q->tau * (float)(_q->npfb);
    _q->b   = (int)floorf(_q->bf);      // base index
    _q->mu  = _q->bf - (float)(_q->b);  // fractional index
}
/* ... */
_q->tau -= 1.0f;
_q->bf  -= (float)(_q->npfb);
_q->b   -= _q->npfb;
```
After:
```c
// set_rate:
_q->step = (uint32_t)round((1<<24)/_q->r);

// execute:
while (_q->phase < (1<<24)) {
    unsigned int index = _q->phase >> 16; // round down
    FIRPFB(_execute)(_q->pfb, index, &_y[n++]);
    _q->phase += _q->step;
}
_q->phase -= (1<<24);
```

## liquiddsp-041 — Compare levels against thresholds in the linear domain, not in decibels

### Generic form
Before:
```text
function above(samples, limit_db):   // complex samples as (re, im)
    n = 0
    for (re, im) in samples:
        if 10.0 * log10(re * re + im * im) > limit_db: n += 1
    return n
```
After:
```text
function above(samples, limit_db):
    limit = pow(10.0, limit_db / 10.0)         // once, or whenever the setting changes
    n = 0
    for (re, im) in samples:
        if re * re + im * im > limit: n += 1
    return n
// 7.6-25x; values within rounding error of the limit may change sides
// zero power needs no special case
```

### liquid-dsp a3bb038d3 2010-04-28 · `src/agc/src/agc.c` · `AGC(_execute_squelch)`
Signal: a per-sample or per-block path that converts a measured power to decibels with a logarithm only to compare it against a constant threshold.
Source: https://github.com/jgaeddert/liquid-dsp/commit/a3bb038d3 (MIT)
Before:
```c
void AGC(_squelch_set_threshold)(AGC() _q, T _threshold)
{
    _q->squelch_threshold      = _threshold;
    _q->squelch_threshold_auto = _q->squelch_threshold;
}

void AGC(_execute_squelch)(AGC() _q)
{
    T rssi = 10*log10f( AGC(_get_signal_level)(_q) );
    if (rssi < _q->squelch_threshold) {
        if (_q->squelch_auto) {
            if (rssi + _q->squelch_headroom < _q->squelch_threshold_auto)
                _q->squelch_threshold_auto = rssi + _q->squelch_headroom;
        }
        /* ... */
    }
}
```
After:
```c
void AGC(_squelch_set_threshold)(AGC() _q, T _threshold)
{
    _q->squelch_threshold      = powf(10.0f,_threshold / 10.0f);
    _q->squelch_threshold_auto = _q->squelch_threshold;
}

void AGC(_execute_squelch)(AGC() _q)
{
    T rssi = AGC(_get_signal_level)(_q);
    if (rssi < _q->squelch_threshold) {
        if (_q->squelch_auto) {
            if (rssi * _q->squelch_headroom < _q->squelch_threshold_auto)
                _q->squelch_threshold_auto = rssi * _q->squelch_headroom;
        }
        /* ... */
    }
}
```

### liquid-dsp 49abd46b6 2009-12-10 · `src/framing/src/flexframesync.c` · `flexframesync_execute`
Signal: a per-sample loop that computes 10*log10 of a power value only to compare it with a constant threshold.
Source: https://github.com/jgaeddert/liquid-dsp/commit/49abd46b6 (MIT)
Before:
```c
fs->squelch_threshold = fs->props.squelch_threshold;   /* dB */

for (i=0; i<_n; i++) {
    agc_execute(_fs->agc_rx, _x[i], &agc_rx_out);
    _fs->rssi = 10*log10(agc_get_signal_level(_fs->agc_rx));
    /* ... compare rssi with squelch_threshold ... */
}
```
After:
```c
fs->squelch_threshold = powf(10.0f,(fs->props.squelch_threshold)/10.0f);

for (i=0; i<_n; i++) {
    agc_execute(_fs->agc_rx, _x[i], &agc_rx_out);
    _fs->rssi = agc_get_signal_level(_fs->agc_rx);
    /* ... compare rssi with squelch_threshold ... */
}
```

## liquiddsp-042 — Use the imaginary part of a conjugate product as a small-angle phase error

### Generic form
Before:
```text
function phase_error(re, im, ref_re, ref_im):  // both of unit size, small angle between
    p = re * ref_re + im * ref_im
    q = im * ref_re - re * ref_im
    return atan2(q, p)
```
After:
```text
function phase_error(re, im, ref_re, ref_im):
    return im * ref_re - re * ref_im           // sine of the angle: close to it when small
// 7-13x
// error is angle^3 / 6: 0.0002 at 0.1 rad, 0.02 at 0.5 rad; scales with both amplitudes
// folds back beyond a quarter turn, so a loop far from lock pulls in more slowly
```

### liquid-dsp f4b7a692a 2009-12-18 · `src/modem/src/modem_demodulate.c` · `modem_demodulate_qam`
Signal: a per-symbol phase-error computation that calls atan2/carg on the product of a sample and a conjugated reference, where only a small-angle error signal is needed.
Source: https://github.com/jgaeddert/liquid-dsp/commit/f4b7a692a (MIT)
Before:
```c
// QAM
float complex x_hat = _x + _demod->res;
_demod->phase_error = cabsf(x_hat)*cargf(x_hat*conjf(_x));

// BPSK / QPSK
_demod->phase_error = cargf(_x*conjf(x_hat));
```
After:
```c
// QAM
float complex x_hat = _x + _demod->res;
_demod->phase_error = cimagf(x_hat*conjf(_x));

// BPSK / QPSK
_demod->phase_error = cimagf(_x*conjf(x_hat));
```

## liquiddsp-043 — Compute soft decisions with min-distance differences instead of transcendental functions

### Generic form
Before:
```text
function soft_bit(x, points, bit):           // points[i] carries the bits of i
    s = [0.0, 0.0]
    for i in 0..len(points):
        d = (x - points[i]) * (x - points[i])
        s[(i >> bit) & 1] += exp(0 - 2 * d)
    return log(s[1]) - log(s[0])
```
After:
```text
function soft_bit(x, points, bit):           // max-log approximation
    near = [infinity, infinity]              // smallest squared distance for bit 0 and bit 1
    for i in 0..len(points):
        d = (x - points[i]) * (x - points[i])
        b = (i >> bit) & 1
        near[b] = min(near[b], d)
    return 2 * (near[0] - near[1])
// 2.4-2.5x for 16 points in the plane with 4 bits each
// the four 8-bit soft values together were off by 0.8 on average and 6 at most
```

### liquid-dsp 42f165c97 2011-07-22 · `src/modem/src/modem_demodulate_soft.c` · `modem_demodulate_soft_bpsk`
Signal: a per-sample soft-output computation that calls tanh, exp or log on a received value to produce a confidence that is then quantized to a small integer.
Source: https://github.com/jgaeddert/liquid-dsp/commit/42f165c97 (MIT)
Before:
```c
void modem_demodulate_soft_bpsk(modem _demod, float complex _x,
                                unsigned int * _s, unsigned char * _soft_bits)
{
    _soft_bits[0] = (unsigned char) ( 255*(0.5 - 0.5*tanhf(crealf(_x))) );
    /* ... */
}
```
After:
```c
void modem_demodulate_soft_bpsk(modem _demod, float complex _x,
                                unsigned int * _s, unsigned char * _soft_bits)
{
    float sig = 0.2f;
    float gamma = 1.0f / (2.0f*sig*sig);

    float complex e0 = _x - 1.0f;
    float complex e1 = _x + 1.0f;
    float d0 = crealf(e0)*crealf(e0) + cimagf(e0)*cimagf(e0);
    float d1 = crealf(e1)*crealf(e1) + cimagf(e1)*cimagf(e1);

    float LLR = (d0-d1) * gamma;
    int soft_bit = LLR*16 + 127;
    if (soft_bit > 255) soft_bit = 255;
    if (soft_bit <   0) soft_bit = 0;
    _soft_bits[0] = (unsigned char) ( soft_bit );
    /* ... */
}
```

## liquiddsp-044 — Write fixed small-size cases as straight-line code with inline constants

### Generic form
Before:
```text
function filter(x, b, a):                    // any order
    v = array(len(b), 0.0)
    out = []
    for s in x:
        for i in len(b) - 1 down to 1: v[i] = v[i - 1]
        t = s
        for i in 1..len(b): t = t - a[i] * v[i]
        v[0] = t
        y = 0.0
        for i in 0..len(b): y += b[i] * v[i]
        out.append(y)
    return out
```
After:
```text
function filter(x, b, a):                    // second order only
    v1 = 0.0
    v2 = 0.0
    out = []
    for s in x:
        t = s - a[1] * v1 - a[2] * v2
        out.append(b[0] * t + b[1] * v1 + b[2] * v2)
        v2 = v1
        v1 = t
    return out
// 2.7-3.0x per sample
```

### liquid-dsp 6d1638322 2010-02-16 · `src/filter/src/iirfiltsos.c` · `IIRFILTSOS(_execute)`
Signal: a cascade of biquad sections each executed through a generic variable-order filter routine with loops over coefficient arrays of length three.
Source: https://github.com/jgaeddert/liquid-dsp/commit/6d1638322 (MIT)
Before:
```c
void IIR_FILTER(_execute_norm)(IIR_FILTER() _f, TI _x, TO *_y)
{
    unsigned int i;
    for (i=_f->n-1; i>0; i--)
        _f->v[i] = _f->v[i-1];

    TI v0 = _x;
    for (i=1; i<_f->na; i++)
        v0 -= _f->a[i] * _f->v[i];
    _f->v[0] = v0;

    TO y0 = 0;
    for (i=0; i<_f->nb; i++)
        y0 += _f->b[i] * _f->v[i];
    *_y = y0;
}
```
After:
```c
struct IIRFILTSOS(_s) {
    TC b[3];         // feedforward coefficients
    TC a[3];         // feedback coefficients
    TI v[3];         // internal filter state
};

void IIRFILTSOS(_execute)(IIRFILTSOS() _q, TI _x, TO * _y)
{
    _q->v[2] = _q->v[1];
    _q->v[1] = _q->v[0];

    _q->v[0] = _x - _q->a[1]*_q->v[1] - _q->a[2]*_q->v[2];

    *_y = _q->b[0]*_q->v[0] +
          _q->b[1]*_q->v[1] +
          _q->b[2]*_q->v[2];
}
```

### liquid-dsp 3b104f143 2012-04-20 · `src/fft/src/fft_dft.c` · `FFT(_execute_dft_7)`
Signal: a generic O(N^2) DFT loop with table-indexed twiddles `(i*k)%N` being used for a small, fixed transform size that is known when the plan is created.
Source: https://github.com/jgaeddert/liquid-dsp/commit/3b104f143 (MIT)
Before:
```c
void FFT(_execute_dft)(FFT(plan) _q)
{
    unsigned int nfft = _q->nfft;
    _q->y[0] = _q->x[0];
    for (i=1; i<nfft; i++)
        _q->y[0] += _q->x[i];
    for (i=1; i<nfft; i++) {
        _q->y[i] = _q->x[0];
        for (k=1; k<nfft; k++)
            _q->y[i] += _q->x[k] * _q->data.dft.twiddle[(i*k)%_q->nfft];
    }
}
```
After:
```c
void FFT(_execute_dft_7)(FFT(plan) _q)
{
    TC * x = _q->x;
    TC * y = _q->y;
    y[0] = x[0] + x[1] + x[2] + x[3] + x[4] + x[5] + x[6];
    TC g1 =  0.623489801858734 - 0.781831482468030 * _Complex_I; // exp(-j*2*pi*1/7)
    TC g2 = -0.222520933956314 - 0.974927912181824 * _Complex_I; // exp(-j*2*pi*2/7)
    TC g3 = -0.900968867902419 - 0.433883739117558 * _Complex_I; // exp(-j*2*pi*3/7)
    if (_q->direction != FFT_FORWARD) { g1 = conjf(g1); g2 = conjf(g2); g3 = conjf(g3); }
    TC g4 = conjf(g3), g5 = conjf(g2), g6 = conjf(g1);

    y[1] = x[0] + x[1]*g1 + x[2]*g2 + x[3]*g3 + x[4]*g4 + x[5]*g5 + x[6]*g6;
    y[2] = x[0] + x[1]*g2 + x[2]*g4 + x[3]*g6 + x[4]*g1 + x[5]*g3 + x[6]*g5;
    /* ... y[3]..y[6] likewise ... */
}
```

## liquiddsp-046 — Compute squared magnitudes from components and simplify the algebra

### Generic form
Before:
```text
function weights(power, n):          // power[i] > 0
    out = []
    for a in power:
        g = 1.0 / sqrt(a / n)
        out.append(g * g)            // the square root cancels
    return out
```
After:
```text
function weights(power, n):
    return [n / a for a in power]
// 3.7-3.95x; the last bits differ
// re * re + im * im instead of z * conj(z) gave nothing: the compiler drops the unused part
```

### liquid-dsp 186ca669a 2011-08-09 · `src/agc/src/agc.c` · `AGC(_estimate_gain_true)`
Signal: a per-sample computation of the real part of a complex value multiplied by its own conjugate, possibly evaluated twice in the same function.
Source: https://github.com/jgaeddert/liquid-dsp/commit/186ca669a (MIT)
Before:
```c
void agc_estimate_gain_true(agc _q, float complex _x)
{
    // compute |_x|^2
    float x2 = creal(_x*conj(_x));
    _q->x2_sum += x2;
    _q->x2_sum -= _q->x2[ _q->ix2 ];
    // push sample into buffer
    _q->x2[_q->ix2] = creal(_x*conj(_x));
    _q->ix2 = (_q->ix2 + 1) % _q->nx2;
    _q->g = _q->sqrt_nx2 / sqrtf(_q->x2_sum + 1e-12f);
}
```
After:
```c
void agc_estimate_gain_true(agc _q, float complex _x)
{
    // compute |_x|^2
    float x2 = creal(_x)*creal(_x) + cimag(_x)*cimag(_x);
    _q->x2_sum += x2;
    _q->x2_sum -= _q->x2[ _q->ix2 ];
    // push sample into buffer
    _q->x2[_q->ix2] = x2;
    _q->ix2 = (_q->ix2 + 1) % _q->nx2;
    _q->g = _q->sqrt_nx2 / sqrtf(_q->x2_sum + 1e-12f);
}
```

### liquid-dsp 7e93c67ad 2011-10-20 · `src/multicarrier/src/ofdmframesync.c` · `ofdmframesync_execute_seekplcp`
Signal: an energy accumulation using the real part of a complex value times its conjugate, followed by a reciprocal square root that is immediately squared.
Source: https://github.com/jgaeddert/liquid-dsp/commit/7e93c67ad (MIT)
Before:
```c
float g = 0.0f;
for (i=_q->cp_len; i<_q->M + _q->cp_len; i++)
    g += crealf( rc[i]*conjf(rc[i]) );
g = 1.0f / sqrtf(g / (float)(_q->M) );
g = g*g;
```
After:
```c
float g = 0.0f;
for (i=_q->cp_len; i<_q->M + _q->cp_len; i++) {
    // compute |rc[i]|^2 efficiently
    g += crealf(rc[i])*crealf(rc[i]) + cimagf(rc[i])*cimagf(rc[i]);
}
g = (float)(_q->M) / g;
```

## liquiddsp-047 — Search for maxima with cheap monotone keys and cache the best key

### Generic form
Before:
```text
for p in candidates:
    d = sqrt(dx*dx + dy*dy)
    update_two_smallest(best, second, d)
return pick(mode, best, second)
```
After:
```text
for p in candidates:
    d2 = dx*dx + dy*dy
    update_two_smallest(best, second, d2)
if metric == EUCLIDEAN and mode >= DISTANCE:
    best = sqrt(best)
    if mode >= SECOND_DISTANCE:
        second = sqrt(second)
return pick(mode, best, second)
```

### liquid-dsp d1078bbed 2025-06-30 · `src/framing/src/qdetector.proto.c` · `QDETECTOR(_execute_seek)`
Signal: a loop that computes the absolute value (with a square root) of every complex sample only to find the largest one.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d1078bbed (MIT)
Before:
```c
for (i=0; i<_q->nfft; i++) {
    float rxy_abs = cabsf(_q->buf_time_1[i]);
    if (rxy_abs > rxy_peak) {
        rxy_peak   = rxy_abs;
        rxy_index  = i;
        rxy_offset = offset;
    }
}
/* ... */
if (rxy_peak > _q->threshold && ...)
```
After:
```c
for (i=0; i<_q->nfft; i++) {
    float vi = crealf(_q->buf_time_1[i]);
    float vq = cimagf(_q->buf_time_1[i]);
    float rxy_abs = vi*vi + vq*vq;
    if (rxy_abs > rxy_peak) {
        rxy_peak   = rxy_abs;
        rxy_index  = i;
        rxy_offset = offset;
    }
}
rxy_peak = sqrtf(rxy_peak);
/* ... */
if (rxy_peak > _q->threshold && ...)
```

### liquid-dsp 1539f8805 2012-12-05 · `src/framing/src/presync.c` · `PRESYNC(_correlate)`
Signal: a max-search loop that compares f(candidate) > f(current_best) where f is an expensive function (magnitude, norm, score) recomputed on the stored best each iteration.
Source: https://github.com/jgaeddert/liquid-dsp/commit/1539f8805 (MIT)
Before:
```c
float complex rxy_max = 0;
float complex rxy0, rxy1;
for (i=0; i<m; i++) {
    PRESYNC(_correlatex)(_q, i, &rxy0, &rxy1);
    if ( ABS(rxy0) > ABS(rxy_max) ) {
        rxy_max  = rxy0;
        dphi_hat = _q->dphi[i];
    }
    if ( ABS(rxy1) > ABS(rxy_max) ) {
        rxy_max  = rxy1;
        dphi_hat = -_q->dphi[i];
    }
}
```
After:
```c
float complex rxy_max = 0;  // maximum cross-correlation
float abs_rxy_max = 0;      // absolute value of rxy_max
float complex rxy0, rxy1;
for (i=0; i<m; i++) {
    PRESYNC(_correlatex)(_q, i, &rxy0, &rxy1);
    if ( ABS(rxy0) > abs_rxy_max ) {
        rxy_max     = rxy0;
        abs_rxy_max = ABS(rxy0);
        dphi_hat    = _q->dphi[i];
    }
    if ( ABS(rxy1) > abs_rxy_max ) {
        rxy_max     = rxy1;
        abs_rxy_max = ABS(rxy1);
        dphi_hat    = -_q->dphi[i];
    }
}
```

## liquiddsp-049 — Replace per-index power computations with an incremental product

### Generic form
Before:
```text
for i in 0..n:
    seq[i] = power_mod(g, i, p)        # a full loop per index
```
After:
```text
value = 1
for i in 0..n:
    seq[i] = value
    value = (value * g) mod p          # wide enough product
# for floating-point factors, restart from an exact
# value every few hundred steps
```

### liquid-dsp 89a5f0e1b 2012-03-01 · `src/fft/src/fft_rader.c` · `FFT(_execute_rader)`
Signal: a loop that calls a power or modular-exponentiation function with an exponent equal to the loop index, so each iteration recomputes from scratch what is the previous result times a constant.
Source: https://github.com/jgaeddert/liquid-dsp/commit/89a5f0e1b (MIT)
Before:
```c
unsigned int g = liquid_primitive_root_prime(_q->nfft);

for (i=0; i<_q->nfft-1; i++) {
    unsigned int k = liquid_modpow(g, _q->nfft-1-i, _q->nfft);
    xp[i] = _q->x[k];
}
/* ... FFT, multiply, IFFT ... */
for (i=1; i<_q->nfft; i++) {
    unsigned int k = liquid_modpow(g, i, _q->nfft);
    _q->y[k] = xp[i-1] / (T)(_q->nfft-1) + _q->x[0];
}
```
After:
```c
unsigned int g = liquid_primitive_root_prime(_q->nfft);
unsigned int * s = (unsigned int *)malloc((_q->nfft-1)*sizeof(unsigned int));
unsigned int c = g;
for (i=0; i<_q->nfft-1; i++) {
    s[i] = c;
    c = (c * g) % (_q->nfft);
}

for (i=0; i<_q->nfft-1; i++) {
    unsigned int k = s[_q->nfft-1-i-1];
    xp[i] = _q->x[k];
}
/* ... FFT, multiply, IFFT ... */
for (i=1; i<_q->nfft; i++) {
    unsigned int k = s[i-1];
    _q->y[k] = xp[i-1] / (T)(_q->nfft-1) + _q->x[0];
}
free(s);
```

## liquiddsp-050 — Hoist repeated expensive subexpressions into a local

### Generic form
Before:
```text
function squash(xs):
    out = []
    for x in xs: out.append((f(x) - 1) / (f(x) + 1) * f(x))      // f is an expensive call
    return out
```
After:
```text
function squash(xs):
    out = []
    for x in xs:
        e = f(x)
        out.append((e - 1) / (e + 1) * e)
    return out
// 2.4x for three uses of an exponential reached through a pointer
// a tie (1.00x) when the compiler knows the function is pure: it merges the calls itself
```

### liquid-dsp fbb8763c9 2013-05-08 · `src/filter/src/group_delay.c` · `iir_group_delay`
Signal: a loop body where the same transcendental call with identical arguments appears in two or more expressions.
Source: https://github.com/jgaeddert/liquid-dsp/commit/fbb8763c9 (MIT)
Before:
```c
float complex t0=0.0f;
float complex t1=0.0f;
for (i=0; i<nc; i++) {
    t0 += c[i] * cexpf(_Complex_I*2*M_PI*_fc*i) * i;
    t1 += c[i] * cexpf(_Complex_I*2*M_PI*_fc*i);
}
```
After:
```c
float complex t0=0.0f;
float complex t1=0.0f;
float complex c0;
for (i=0; i<nc; i++) {
    c0  = c[i] * cexpf(_Complex_I*2*M_PI*_fc*i);
    t0 += c0*i;
    t1 += c0;
}
```

## liquiddsp-051 — Swap buffer pointers instead of copying arrays between iterations

### Generic form
Before:
```text
function relax(start, rounds):
    prev = copy_of(start)
    cur = copy_of(start)
    for k in 0..rounds:
        for i in 1..len(prev) - 1: cur[i] = (prev[i - 1] + prev[i] + prev[i + 1]) / 3
        for i in 0..len(prev): prev[i] = cur[i]
    return prev
```
After:
```text
function relax(start, rounds):
    prev = copy_of(start)
    cur = copy_of(start)
    for k in 0..rounds:
        for i in 1..len(prev) - 1: cur[i] = (prev[i - 1] + prev[i] + prev[i + 1]) / 3
        prev, cur = cur, prev                // exchange the references
    return prev
// 1.5-1.7x for 65,536 cells, 1.2-1.5x for 64
// every cell must be written each round, or be equal in both buffers like the two ends here
```

### liquid-dsp 225d884ca 2026-10-04 · `src/matrix/src/matrix.cgsolve.proto.c` · `matrix_cgsolve`
Signal: a loop that ends each iteration by copying whole "new" arrays into "old" arrays that are then overwritten next iteration.
Source: https://github.com/jgaeddert/liquid-dsp/commit/225d884ca (MIT)
Before:
```c
    T x0[_n], x1[_n];
    T d0[_n], d1[_n];
    T r0[_n], r1[_n];
    while (/* not converged */) {
        /* ... compute x1, d1, r1 from x0, d0, r0 ... */
        memmove(x0, x1, _n*sizeof(T));
        memmove(d0, d1, _n*sizeof(T));
        memmove(r0, r1, _n*sizeof(T));
        delta0 = delta1;
        i++;
    }
```
After:
```c
    T x0_buf[_n], x1_buf[_n];
    T d0_buf[_n], d1_buf[_n];
    T r0_buf[_n], r1_buf[_n];
    T * x0 = x0_buf, * x1 = x1_buf;
    T * d0 = d0_buf, * d1 = d1_buf;
    T * r0 = r0_buf, * r1 = r1_buf;
    T * tmp;
    while (/* not converged */) {
        /* ... compute x1, d1, r1 from x0, d0, r0 ... */
        tmp = x0; x0 = x1; x1 = tmp;
        tmp = d0; d0 = d1; d1 = tmp;
        tmp = r0; r0 = r1; r1 = tmp;
        delta0 = delta1;
        i++;
    }
```

## liquiddsp-052 — Make the build select hand-vectorized kernel sources per target ISA

### liquid-dsp 515da3a00 2025-01-03 · `CMakeLists.txt`
Signal: a build file that always compiles the generic scalar version of a kernel even though optimized per-architecture source files for the same kernel exist in the tree.
Source: https://github.com/jgaeddert/liquid-dsp/commit/515da3a00 (MIT)
Before:
```cmake
add_library(dotprod OBJECT)

target_sources(dotprod PUBLIC
    src/dotprod/src/dotprod_cccf.c
    src/dotprod/src/dotprod_crcf.c
    src/dotprod/src/dotprod_rrrf.c
    src/dotprod/src/sumsq.c)
```
After:
```cmake
add_library(dotprod OBJECT)
/* ... */
if (NEON)
    add_compile_options("-ffast-math")
    target_sources(dotprod PUBLIC
        src/dotprod/src/dotprod_cccf.neon.c
        src/dotprod/src/dotprod_crcf.neon.c
        src/dotprod/src/dotprod_rrrf.neon.c
        src/dotprod/src/sumsq.c)
elseif (AVX)
    add_compile_options("-mavx2")
    target_sources(dotprod PUBLIC
        src/dotprod/src/dotprod_cccf.avx.c
        src/dotprod/src/dotprod_crcf.avx.c
        src/dotprod/src/dotprod_rrrf.avx.c
        src/dotprod/src/sumsq.avx.c)
elseif (AVX512)
    add_compile_options("-mavx512f")
    target_sources(dotprod PUBLIC
        src/dotprod/src/dotprod_cccf.avx512f.c
        /* ... */)
else()
    # portable C version
    target_sources(dotprod PUBLIC
        src/dotprod/src/dotprod_cccf.c
        /* ... */)
endif()
```

### liquid-dsp c821187dd 2021-11-21 · `configure.ac`
Signal: a build or dispatch switch on CPU name where some SIMD-capable target names fall through to the generic scalar branch.
Source: https://github.com/jgaeddert/liquid-dsp/commit/c821187dd (MIT)
Before:
```c
armv7*|armv8*)
    # assume neon instructions are available
    MLIBS_DOTPROD="src/dotprod/src/dotprod_cccf.neon.o \
                   src/dotprod/src/dotprod_crcf.neon.o \
                   src/dotprod/src/dotprod_rrrf.neon.o \
                   src/dotprod/src/sumsq.o"
    ARCH_OPTION="-ffast-math -mcpu=cortex-a7 -mfloat-abi=hard -mfpu=neon-vfpv4";;
*)
    # unknown architecture : use portable C version
```
After:
```c
arm|armv7*|armv8*)
    # assume neon instructions are available
    MLIBS_DOTPROD="src/dotprod/src/dotprod_cccf.neon.o \
                   src/dotprod/src/dotprod_crcf.neon.o \
                   src/dotprod/src/dotprod_rrrf.neon.o \
                   src/dotprod/src/sumsq.o"
    case $target_os in
    darwin*)
        # M1 mac, ARM architecture : use neon extensions
        ARCH_OPTION="-ffast-math";;
    *)
        ARCH_OPTION="-ffast-math -mcpu=cortex-a7 -mfloat-abi=hard -mfpu=neon-vfpv4";;
    esac;;
*)
    # unknown architecture : use portable C version
```

## liquiddsp-053 — Detect SIMD support at configure time with header and compile tests

### Generic form
Before:
```text
if option("enable-vector"): define(USE_VECTOR)
# most packagers never set it
```
After:
```text
found = links_with_current_flags("""
    vec t(float *a, float *b) {
        return vec_add(vec_load(a), vec_load(b));
    }""")
choice = option("vector")             # unset, yes or no
if choice == yes or (choice == unset and found):
    define(USE_VECTOR)
```

### liquid-dsp 6adda17e5 2025-01-12 · `CMakeLists.txt`
Signal: a build configuration where optimized per-ISA code is only built when a user explicitly passes an off-by-default option, with no automatic capability detection.
Source: https://github.com/jgaeddert/liquid-dsp/commit/6adda17e5 (MIT)
Before:
```cmake
elseif (SSE)
    target_sources(dotprod PUBLIC
        src/dotprod/src/dotprod_cccf.sse.c
        src/dotprod/src/dotprod_crcf.sse.c
        src/dotprod/src/dotprod_rrrf.sse.c
        src/dotprod/src/sumsq.sse.c)
```
After:
```cmake
elseif (C_SSE4_FOUND)
    target_sources(dotprod PUBLIC
        src/dotprod/src/dotprod_cccf.sse.c
        src/dotprod/src/dotprod_crcf.sse.c
        src/dotprod/src/dotprod_rrrf.sse.c
        src/dotprod/src/sumsq.sse.c)
    target_compile_options(dotprod PUBLIC -msse4.2)

# cmake/FindSIMD.cmake
CHECK_SIMD(C "SSE4" " ;-msse4.2;/arch:SSE")
```

### liquid-dsp 538d1d66f 2012-01-26 · `src/dotprod/src/dotprod_rrrf.mmx.c` · `dotprod_rrrf_execute_mmx`
Signal: a faster instruction-set code path disabled by a hard-coded preprocessor constant rather than by build-time feature detection.
Source: https://github.com/jgaeddert/liquid-dsp/commit/538d1d66f (MIT)
Before:
```c
#define SSE3 0
#if SSE3
#include <pmmintrin.h>  // SSE3: _mm_hadd_ps
#endif
/* ... */
#if SSE3
    sum.v = _mm_hadd_ps(sum.v, z);
    sum.v = _mm_hadd_ps(sum.v, z);
    float total = sum.w[0];
#else
    float total = sum.w[0] + sum.w[1] + sum.w[2] + sum.w[3];
#endif
```
After:
```c
# configure.ac
AC_CHECK_HEADERS(mmintrin.h xmmintrin.h emmintrin.h pmmintrin.h tmmintrin.h smmintrin.h)

#if HAVE_PMMINTRIN_H
#include <pmmintrin.h>  // SSE3
#endif
/* ... */
#if HAVE_PMMINTRIN_H
    sum.v = _mm_hadd_ps(sum.v, z);
    sum.v = _mm_hadd_ps(sum.v, z);
    float total = sum.w[0];
#else
    float total = sum.w[0] + sum.w[1] + sum.w[2] + sum.w[3];
#endif
```

## liquiddsp-055 — Enable instruction sets per source file when dispatching at runtime

### liquid-dsp 05be016a7 2026-07-13 · `CMakeLists.txt`
Signal: build configuration that adds every SIMD architecture flag to a whole library target even though the code is meant to choose between instruction-set kernels at runtime.
Source: https://github.com/jgaeddert/liquid-dsp/commit/05be016a7 (MIT)
Before:
```cmake
# CMakeLists.txt
if (C_AVX_FOUND AND ENABLE_SIMD)
    target_compile_options(dotprod PUBLIC ${C_AVX_FLAGS})
endif()
if (C_AVX512_FOUND AND ENABLE_SIMD)
    target_compile_options(dotprod PUBLIC ${C_AVX512_FLAGS})
endif()
/* ... same for SSE4.2, NEON, AVX2, AltiVec ... */
```
After:
```cmake
# CMakeLists.txt
# SIMD instruction sets are now controlled via #pragma GCC target in each SIMD source file

/* dotprod_rrrf.avx.c */
#pragma GCC target("avx")
/* dotprod_rrrf.avx512f.c */
#pragma GCC target("avx512f,avx512dq,avx512vl,avx512bw,fma")
/* dotprod_rrrf.sse.c */
#pragma GCC target("sse")
```

## liquiddsp-056 — Keep coefficient copies for every input alignment to allow aligned vector loads

### Generic form
Before:
```text
function dot(x, at, h, n):                   // n a multiple of 8, x + at may have any alignment
    s = fill(8, 0)
    for i in 0..n step 8:
        s = mul_add(load(x, at + i, 8), load(h, i, 8), s)      // unaligned load of x
    return sum_lanes(s)
```
After:
```text
// once: copies[m] = m zeros, h, 8 - m zeros, for m in 0..8. x is readable from the boundary below at
// to the boundary after at + n
function dot(x, at, copies, n):
    m = at % 8                               // distance to the aligned address below
    h = copies[m]
    s = fill(8, 0)
    for i in 0..n + 8 step 8:                // one block more than n
        s = mul_add(load(x, at - m + i, 8), load(h, i, 8), s)  // both aligned
    return sum_lanes(s)
// on a current x86-64 CPU: 0.67-0.72x for 32 taps, 0.90-1.16x for 256: unaligned loads are cheap there
// for CPUs without unaligned vector loads. Eight copies of the coefficients
```

### liquid-dsp 73b44cd65 2009-12-09 · `src/dotprod/src/dotprod_rrrf.av.c` · `dotprod_rrrf_execute`
Signal: a scalar floating-point dot product loop over a fixed coefficient array executed once per output sample.
Source: https://github.com/jgaeddert/liquid-dsp/commit/73b44cd65 (MIT)
Before:
```c
void dotprod_rrrf_run(float *_h, float *_x, unsigned int _n, float * _y)
{
    float r=0;
    unsigned int i;
    for (i=0; i<_n; i++)
        r += _h[i] * _x[i];
    *_y = r;
}
```
After:
```c
/* create: 4 copies of h, copy i shifted by i elements */
for (i=0; i<4; i++) {
    dp->h[i] = calloc(1+(dp->n+i-1)/4, sizeof(vector float));
    for (j=0; j<dp->n; j++)
        dp->h[i][j+i] = _h[j];
}

void dotprod_rrrf_execute(dotprod_rrrf _dp, float * _x, float * _r)
{
    vector float *ar = (vector float*)((int)_x & ~15);
    int al = ((int)_x & 15)/sizeof(float);
    vector float *d = (vector float*)_dp->h[al];
    vector float s0,s1,s2,s3;
    union { vector float v; float w[4]; } s;
    unsigned int nblocks = (_dp->n + al - 1)/4 + 1;

    s0 = s1 = s2 = s3 = (vector float)(0);
    while (nblocks >= 4) {
        s0 = vec_madd(ar[nblocks-1],d[nblocks-1],s0);
        s1 = vec_madd(ar[nblocks-2],d[nblocks-2],s1);
        s2 = vec_madd(ar[nblocks-3],d[nblocks-3],s2);
        s3 = vec_madd(ar[nblocks-4],d[nblocks-4],s3);
        nblocks -= 4;
    }
    /* fold s1..s3 into s0, finish remaining blocks */
    while (nblocks-- > 0)
        s0 = vec_madd(ar[nblocks],d[nblocks],s0);
    s.v = vec_add(s0,(vector float)(0));
    *_r = s.w[0] + s.w[1] + s.w[2] + s.w[3];
}
```

## liquiddsp-058 — Unroll SIMD reductions with independent accumulators and dispatch on length

### Generic form
Before:
```text
acc = 0
for i in 0..n:
    acc = acc + a[i] * b[i]
```
After:
```text
acc[0..W] = 0                       # W = several registers
for i in 0..n step W:
    acc = acc + load(a, i, W) * load(b, i, W)
result = 0
for k in 0..W: result += acc[k]
# leftover elements handled with a narrower vector
```

### liquid-dsp 4d950027e 2012-01-15 · `src/dotprod/src/dotprod_rrrf.mmx.c` · `dotprod_rrrf_execute_mmx4`
Signal: a SIMD loop that handles a single vector width per iteration for arbitrarily long inputs, with no unrolled variant for large sizes.
Source: https://github.com/jgaeddert/liquid-dsp/commit/4d950027e (MIT)
Before:
```c
void dotprod_rrrf_execute(dotprod_rrrf _q, float * _x, float * _y)
{
    for (i=0; i<t; i+=4) {
        v = _mm_loadu_ps(&_x[i]);
        h = _mm_load_ps(&_q->h[i]);
        s.v = _mm_mul_ps(v, h);
        total += s.w[0] + s.w[1] + s.w[2] + s.w[3];
    }
    /* ... cleanup ... */
}
```
After:
```c
void dotprod_rrrf_execute(dotprod_rrrf _q, float * _x, float * _y)
{
    if (_q->n < 16) dotprod_rrrf_execute_mmx(_q, _x, _y);
    else            dotprod_rrrf_execute_mmx4(_q, _x, _y);
}
// in dotprod_rrrf_execute_mmx4:
for (i=0; i<r; i+=4) {
    v0 = _mm_loadu_ps(&_x[4*i+0]);  h0 = _mm_loadu_ps(&_q->h[4*i+0]);
    v1 = _mm_loadu_ps(&_x[4*i+4]);  h1 = _mm_loadu_ps(&_q->h[4*i+4]);
    v2 = _mm_loadu_ps(&_x[4*i+8]);  h2 = _mm_loadu_ps(&_q->h[4*i+8]);
    v3 = _mm_loadu_ps(&_x[4*i+12]); h3 = _mm_loadu_ps(&_q->h[4*i+12]);
    s0.v = _mm_mul_ps(v0, h0);
    s1.v = _mm_mul_ps(v1, h1);
    s2.v = _mm_mul_ps(v2, h2);
    s3.v = _mm_mul_ps(v3, h3);
    total += s0.w[0] + s0.w[1] + s0.w[2] + s0.w[3];
    /* ... same for s1, s2, s3 ... */
}
```

### liquid-dsp 0c8aa65ca 2022-11-19 · `src/dotprod/src/sumsq.avx.c` · `liquid_sumsqf`
Signal: a vectorized reduction over an array that handles exactly one vector register per loop iteration regardless of array length.
Source: https://github.com/jgaeddert/liquid-dsp/commit/0c8aa65ca (MIT)
Before:
```c
float liquid_sumsqf(float * _v, unsigned int _n)
{
    __m256 sum = _mm256_setzero_ps();
    unsigned int t = (_n >> 3) << 3;
    unsigned int i;
    for (i=0; i<t; i+=8) {
        __m256 v = _mm256_loadu_ps(&_v[i]);
        __m256 s = _mm256_mul_ps(v, v);
        sum = _mm256_add_ps(sum, s);
    }
    /* ... horizontal fold to total ... */
    for (; i<_n; i++)
        total += _v[i] * _v[i];
    return total;
}
```
After:
```c
float liquid_sumsqf_avxu(float * _v, unsigned int _n)
{
    __m256 sum = _mm256_setzero_ps();
    unsigned int t = (_n >> 5) << 3;
    unsigned int i;
    for (i=0; i<t; i+=8) {
        v0 = _mm256_loadu_ps(&_v[4*i+ 0]);
        v1 = _mm256_loadu_ps(&_v[4*i+ 8]);
        v2 = _mm256_loadu_ps(&_v[4*i+16]);
        v3 = _mm256_loadu_ps(&_v[4*i+24]);
        s0 = _mm256_mul_ps(v0, v0);  s1 = _mm256_mul_ps(v1, v1);
        s2 = _mm256_mul_ps(v2, v2);  s3 = _mm256_mul_ps(v3, v3);
        sum = _mm256_add_ps(sum, s0);  sum = _mm256_add_ps(sum, s1);
        sum = _mm256_add_ps(sum, s2);  sum = _mm256_add_ps(sum, s3);
    }
    /* ... hadd fold to total ... */
    for (i=4*t; i<_n; i++)
        total += _v[i] * _v[i];
    return total;
}

float liquid_sumsqf(float * _v, unsigned int _n)
{
    if (_n < 32)
        return liquid_sumsqf_avx(_v, _n);
    return liquid_sumsqf_avxu(_v, _n);
}
```

## liquiddsp-060 — Keep SIMD accumulators in registers instead of unions and scalar temporaries

### Generic form
Before:
```text
function total(x, n):                        // n a multiple of 8
    acc = {lanes: fill(8, 0)}                // union of a register and an array: lives in memory
    for i in 0..n step 8:
        acc.lanes = add(acc.lanes, load(x, i, 8))    // load, add, store, each step waits for the store
    s = 0
    for k in 0..8: s += acc.lanes[k]
    return s
```
After:
```text
function total(x, n):
    acc = fill(8, 0)                         // a plain vector variable: stays in a register
    for i in 0..n step 8:
        acc = add(acc, load(x, i, 8))
    return sum_lanes(acc)                    // leaves the register once
// 6x for 1,024 values, 1.3-1.45x for 16, when the compiler really keeps the union in memory
// many compilers promote it to a register: look for a store in the loop first
```

### liquid-dsp 36536b494 2012-01-17 · `src/dotprod/src/dotprod_rrrf.mmx.c` · `dotprod_rrrf_execute_mmx4`
Signal: a SIMD loop that writes each product vector to a union or array and adds its lanes into a scalar total on every iteration.
Source: https://github.com/jgaeddert/liquid-dsp/commit/36536b494 (MIT)
Before:
```c
union { __m128 v; float w[4]; } s0, s1, s2, s3;
float total = 0.0f;
for (i=0; i<r; i+=4) {
    /* ... loads v0..v3, h0..h3 ... */
    s0.v = _mm_mul_ps(v0, h0);
    s1.v = _mm_mul_ps(v1, h1);
    s2.v = _mm_mul_ps(v2, h2);
    s3.v = _mm_mul_ps(v3, h3);
    total += s0.w[0] + s0.w[1] + s0.w[2] + s0.w[3];
    total += s1.w[0] + s1.w[1] + s1.w[2] + s1.w[3];
    total += s2.w[0] + s2.w[1] + s2.w[2] + s2.w[3];
    total += s3.w[0] + s3.w[1] + s3.w[2] + s3.w[3];
}
```
After:
```c
__m128 s0, s1, s2, s3;
__m128 sum0 = _mm_load_ps(zeros), sum1 = sum0, sum2 = sum0, sum3 = sum0;
for (i=0; i<r; i+=4) {
    /* ... loads v0..v3, h0..h3 ... */
    s0 = _mm_mul_ps(v0, h0);
    s1 = _mm_mul_ps(v1, h1);
    s2 = _mm_mul_ps(v2, h2);
    s3 = _mm_mul_ps(v3, h3);
    sum0 = _mm_hadd_ps( sum0, s0 );
    sum1 = _mm_hadd_ps( sum1, s1 );
    sum2 = _mm_hadd_ps( sum2, s2 );
    sum3 = _mm_hadd_ps( sum3, s3 );
}
total.v = _mm_hadd_ps( sum0, sum1);
total.v = _mm_hadd_ps( total.v, sum2 );
total.v = _mm_hadd_ps( total.v, sum3 );
total.v = _mm_hadd_ps( total.v, total.v );
total.v = _mm_hadd_ps( total.v, total.v );
```

### liquid-dsp a1403a996 2012-01-26 · `src/dotprod/src/dotprod_rrrf.mmx.c` · `dotprod_rrrf_execute_mmx`
Signal: a SIMD loop whose accumulator is a union of a vector type and a float array, read through the array member.
Source: https://github.com/jgaeddert/liquid-dsp/commit/a1403a996 (MIT)
Before:
```c
union { __m128 v; float w[4] __attribute__((aligned(16)));} sum;
sum.v = _mm_setzero_ps();
for (i=0; i<t; i+=4) {
    v = _mm_loadu_ps(&_x[i]);
    h = _mm_load_ps(&_q->h[i]);
    s = _mm_mul_ps(v, h);
    sum.v = _mm_add_ps( sum.v, s );
}
__m128 z = _mm_setzero_ps();
sum.v = _mm_hadd_ps(sum.v, z);
sum.v = _mm_hadd_ps(sum.v, z);
float total = sum.w[0];
```
After:
```c
__m128 sum = _mm_setzero_ps();
for (i=0; i<t; i+=4) {
    v = _mm_loadu_ps(&_x[i]);
    h = _mm_load_ps(&_q->h[i]);
    s = _mm_mul_ps(v, h);
    sum = _mm_add_ps( sum, s );
}
float w[4] __attribute__((aligned(16)));
__m128 z = _mm_setzero_ps();
sum = _mm_hadd_ps(sum, z);
sum = _mm_hadd_ps(sum, z);
_mm_store_ss(w, sum);
float total = w[0];
```

## liquiddsp-061 — Lay out complex coefficients duplicated per lane to vectorize complex products

### Generic form
Before:
```text
w = load(table[j])               # (re, im)
wr = duplicate_even(w)
wi = duplicate_odd(w) with alternating signs
out = x * wr + swap(x) * wi
```
After:
```text
wr = load(table2[2 * j])         # (re, re)
wi = load(table2[2 * j + 1])     # (-im, im)
out = x * wr + swap(x) * wi
# use table2 only when it fits in cache
```

### liquid-dsp bf17b8b0d 2014-01-09 · `src/dotprod/src/dotprod_crcf.neon.c` · `dotprod_crcf_execute_neon`
Signal: a loop accumulating complex samples times real coefficients one complex element at a time.
Source: https://github.com/jgaeddert/liquid-dsp/commit/bf17b8b0d (MIT)
Before:
```c
float complex r = 0;
for (i=0; i<_n; i++)
    r += _h[i] * _x[i];     // _h real, _x complex
*_y = r;
```
After:
```c
// create: h = { _h[0], _h[0], _h[1], _h[1], ... }
for (i=0; i<q->n; i++) {
    q->h[2*i+0] = _h[i];
    q->h[2*i+1] = _h[i];
}

// execute
float * x = (float*) _x;
unsigned int n = 2*_q->n;
float32x4_t sum = vld1q_f32(zeros);
unsigned int t = (n >> 2) << 2;
for (i=0; i<t; i+=4) {
    v   = vld1q_f32(&x[i]);
    h   = vld1q_f32(&_q->h[i]);
    sum = vaddq_f32(sum, vmulq_f32(h,v));
}
float w[4];
vst1q_f32(w, sum);
w[0] += w[2];   // real
w[1] += w[3];   // imag
for (; i<n; i+=2) {
    w[0] += x[i  ] * _q->h[i  ];
    w[1] += x[i+1] * _q->h[i+1];
}
*_y = w[0] + _Complex_I*w[1];
```

### liquid-dsp d3f9e4579 2012-01-20 · `src/dotprod/src/dotprod_cccf.mmx.c` · `dotprod_cccf_execute_mmx`
Signal: a scalar loop accumulating products of two complex-float arrays element by element.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d3f9e4579 (MIT)
Before:
```c
float complex r = 0;
unsigned int i;
for (i=0; i<_n; i++)
    r += _h[i] * _x[i];
*_y = r;
```
After:
```c
// hi = {re(h0),re(h0),re(h1),re(h1),...}, hq = {im(h0),im(h0),...}
float * x = (float*) _x;
unsigned int n = 2*_q->n;
sum.v = _mm_load_ps(zeros);
for (i=0; i<t; i+=4) {
    v  = _mm_loadu_ps(&x[i]);           // {x0.re, x0.im, x1.re, x1.im}
    hi = _mm_loadu_ps(&_q->hi[i]);
    hq = _mm_loadu_ps(&_q->hq[i]);
    c0 = _mm_mul_ps(v, hi);
    c1 = _mm_mul_ps(v, hq);
    c1 = _mm_shuffle_ps( c1, c1, _MM_SHUFFLE(2,3,0,1) );
    s  = _mm_addsub_ps( c0, c1 );
    sum.v = _mm_add_ps(sum.v, s);
}
sum.w[0] += sum.w[2];
sum.w[1] += sum.w[3];
```

## liquiddsp-062 — Defer complex recombination shuffles until after the accumulation loop

### Generic form
Before:
```text
function dot(a, b):                          // complex, stored re, im, re, im; 8 floats = 4 numbers
    acc = 8 lanes of 0.0
    for i in 0..len(a) step 8:
        x, y = load 8 lanes from a and b at i
        p = x * (real parts of y, each twice)
        q = swap_pairs(x) * (imaginary parts of y, each twice)
        acc += addsub(p, q)                  // subtracts in even lanes, adds in odd lanes
    return sum over the pairs of acc
```
After:
```text
function dot(a, b):
    p = q = 8 lanes of 0.0
    for i in 0..len(a) step 8:
        x, y = load 8 lanes from a and b at i
        p += x * (real parts of y, each twice)
        q += x * (imaginary parts of y, each twice)
    acc = addsub(p, swap_pairs(q))           // once, after the loop
    return sum over the pairs of acc
// with fused multiply-add and four pairs of sums: 1.4x for 64 numbers, 1.6x for 2,048
// one pair of sums and 2,048 numbers: a tie, or 0.78x with fused multiply-add,
// because the loop then waits for its own last sum: unroll it first
```

### liquid-dsp 066acfa78 2022-11-17 · `src/dotprod/src/dotprod_cccf.avx.c` · `dotprod_cccf_execute_avx4`
Signal: a vector loop that performs a permute and an add-subtract (or other linear recombination) on each iteration's products before adding them to a single accumulator.
Source: https://github.com/jgaeddert/liquid-dsp/commit/066acfa78 (MIT)
Before:
```c
__m256 sum = _mm256_setzero_ps();
for (i=0; i<t; i+=8) {
    v  = _mm256_loadu_ps(&x[i]);
    hi = _mm256_load_ps(&_q->hi[i]);
    hq = _mm256_load_ps(&_q->hq[i]);
    ci = _mm256_mul_ps(v, hi);
    cq = _mm256_mul_ps(v, hq);
    cq = _mm256_shuffle_ps(cq, cq, _MM_SHUFFLE(2,3,0,1));
    s  = _mm256_addsub_ps(ci, cq);
    sum = _mm256_add_ps(sum, s);
}
```
After:
```c
__m256 sumi = _mm256_setzero_ps();
__m256 sumq = _mm256_setzero_ps();
unsigned int r = (n >> 5) << 3;
for (i=0; i<r; i+=8) {
    v0  = _mm256_loadu_ps(&x[4*i+0]);      /* ... v1..v3 at +8,+16,+24 */
    hi0 = _mm256_load_ps(&_q->hi[4*i+0]);  /* ... hi1..hi3 */
    hq0 = _mm256_load_ps(&_q->hq[4*i+0]);  /* ... hq1..hq3 */
    ci0 = _mm256_mul_ps(v0, hi0);  cq0 = _mm256_mul_ps(v0, hq0);
    /* ... ci1..ci3, cq1..cq3 */
    sumi = _mm256_add_ps(sumi, ci0);   sumq = _mm256_add_ps(sumq, cq0);
    /* ... accumulate ci1..ci3, cq1..cq3 */
}
// shuffle once, after the loop
sumq = _mm256_shuffle_ps(sumq, sumq, _MM_SHUFFLE(2,3,0,1));
_mm256_store_ps(wi, sumi);
_mm256_store_ps(wq, sumq);
float complex total =
    ((wi[0]-wq[0]) + (wi[2]-wq[2]) + (wi[4]-wq[4]) + (wi[6]-wq[6])) +
    ((wi[1]+wq[1]) + (wi[3]+wq[3]) + (wi[5]+wq[5]) + (wi[7]+wq[7])) * _Complex_I;
```

## liquiddsp-064 — Provide kernels for wider vector registers when the CPU supports them

### Generic form
Before:
```text
function energy(x):                          // 4 lanes on every CPU
    s = fill(4, 0); i = 0
    while i + 4 <= len(x):
        v = load(x, i, 4)
        s = mul_add(v, v, s)
        i += 4
    return sum_lanes(s) + scalar_energy(x, i)
```
After:
```text
// W: 16 where the CPU has 512-bit vectors, 8 with 256-bit; chosen once at start-up
function energy(x):
    s = fill(W, 0); i = 0
    while i + W <= len(x):
        v = load(x, i, W)
        s = mul_add(v, v, s)
        i += W
    return sum_lanes(s) + scalar_energy(x, i)
// 1,024 values: 8 lanes 2.2-2.45x over 4, 16 lanes 4.5x. 16 values: 0.87-1.4x
// the sum order changes with W, so results differ in the last bits between CPUs
```

### liquid-dsp d547d63ff 2022-10-05 · `src/dotprod/src/sumsq.avx.c` · `liquid_sumsqf`
Signal: a 4-wide SSE multiply-accumulate reduction loop on a platform where 8-wide AVX is available.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d547d63ff (MIT)
Before:
```c
__m128 sum = _mm_setzero_ps();
unsigned int t = (_n >> 2) << 2;
for (i=0; i<t; i+=4) {
    v   = _mm_loadu_ps(&_v[i]);
    s   = _mm_mul_ps(v, v);
    sum = _mm_add_ps(sum, s);
}
__m128 z = _mm_setzero_ps();
sum = _mm_hadd_ps(sum, z);
sum = _mm_hadd_ps(sum, z);
_mm_store_ss(w, sum);
float total = w[0];
for (; i<_n; i++)
    total += _v[i] * _v[i];
return total;
```
After:
```c
__m256 sum = _mm256_setzero_ps();
unsigned int t = (_n >> 3) << 3;
for (i=0; i<t; i+=8) {
    v   = _mm256_loadu_ps(&_v[i]);
    s   = _mm256_mul_ps(v, v);
    sum = _mm256_add_ps(sum, s);
}
float total;
__m256 z = _mm256_setzero_ps();
sum = _mm256_hadd_ps(sum, z);
sum = _mm256_hadd_ps(sum, z);
__m128 ssum = _mm_add_ps(_mm256_extractf128_ps(sum, 0), _mm256_extractf128_ps(sum, 1));
_mm_store_ss(&total, ssum);
for (; i<_n; i++)
    total += _v[i] * _v[i];
return total;
```

### liquid-dsp 0267234b5 2023-03-25 · `src/dotprod/src/dotprod_rrrf.avx512f.c` · `dotprod_rrrf_execute_avx512f`
Signal: a vectorized multiply-accumulate loop using 256-bit registers that is also the code path selected on machines that support 512-bit registers, ending with hadd shuffles and a store-to-array to fold the accumulator.
Source: https://github.com/jgaeddert/liquid-dsp/commit/0267234b5 (MIT)
Before:
```c
__m256 sum = _mm256_setzero_ps();
unsigned int t = (_q->n >> 3) << 3;
for (i=0; i<t; i+=8) {
    v = _mm256_loadu_ps(&_x[i]);
    h = _mm256_load_ps(&_q->h[i]);
    s = _mm256_mul_ps(v, h);
    sum = _mm256_add_ps(sum, s);
}
__m256 z = _mm256_setzero_ps();
sum = _mm256_hadd_ps(sum, z);
sum = _mm256_hadd_ps(sum, z);
float w[8] __attribute__((aligned(32)));
_mm256_store_ps(w, sum);
float total = w[0] + w[4];
for (; i<_q->n; i++)
    total += _x[i] * _q->h[i];
```
After:
```c
__m512 sum = _mm512_setzero_ps();
unsigned int t = (_q->n >> 4) << 4;
for (i=0; i<t; i+=16) {
    v = _mm512_loadu_ps(&_x[i]);
    h = _mm512_load_ps(&_q->h[i]);   // coefficients 64-byte aligned
    s = _mm512_mul_ps(v, h);
    sum = _mm512_add_ps(sum, s);
}
float total = _mm512_reduce_add_ps(sum);
for (; i<_q->n; i++)
    total += _x[i] * _q->h[i];
```

## liquiddsp-065 — Store vector results directly with unaligned stores, not via bounce buffers

### Generic form
Before:
```text
for i in 0..n step 8:                        // out may be unaligned
    v = mul(load(a, i, 8), load(b, i, 8))
    store_aligned(tmp, 0, v)
    copy_block(out, i, tmp, 8)               // second trip through memory, and a call
```
After:
```text
for i in 0..n step 8:
    store(out, i, mul(load(a, i, 8), load(b, i, 8)))    // unaligned store
// 1.25-1.36x for 16 values, 3.4-3.7x for 1,024
// on aligned addresses it costs the same as an aligned store on current CPUs
```

### liquid-dsp 80e6ebbb8 2025-06-27 · `src/vector/src/vectorf_mul.avx.c` · `liquid_vectorf_mul`
Signal: a SIMD loop that stores each result register into an aligned stack array and then copies that array to the output with memcpy/memmove.
Source: https://github.com/jgaeddert/liquid-dsp/commit/80e6ebbb8 (MIT)
Before:
```c
float w[8] __attribute__((aligned(32)));
for (i=0; i<t; i+=8) {
    v0 = _mm256_loadu_ps(&_v0[i]);
    v1 = _mm256_loadu_ps(&_v1[i]);
    y = _mm256_mul_ps(v0, v1);
    _mm256_store_ps(w, y);
    memmove(&_y[i], w, 8*sizeof(float));
}
for (; i<_n; i++)
    _y[i] = _v0[i] * _v1[i];
```
After:
```c
for (i=0; i<t; i+=8) {
    v0 = _mm256_loadu_ps(&_v0[i]);
    v1 = _mm256_loadu_ps(&_v1[i]);
    y = _mm256_mul_ps(v0, v1);
    _mm256_storeu_ps(&_y[i], y);
}
for (; i<_n; i++)
    _y[i] = _v0[i] * _v1[i];
```

## liquiddsp-069 — Order matrix multiply loops so the innermost loop is unit-stride

### Generic form
Before:
```text
for i: for j:
    s = 0
    for k: s += A[i][k] * B[k][j]             // walks a column of B
    C[i][j] = s
```
After:
```text
for i:
    zero(C[i])
    for k:
        x = A[i][k]
        for j: C[i][j] += x * B[k][j]         // contiguous rows only
```

### liquid-dsp 466f6e7cd 2026-10-04 · `src/matrix/src/matrix.math.proto.c` · `matrix_mul`
Signal: a triple-nested matrix multiply whose innermost loop accesses the right-hand matrix down a column (stride equal to row length) in row-major storage.
Source: https://github.com/jgaeddert/liquid-dsp/commit/466f6e7cd (MIT)
Before:
```c
    for (r=0; r<_ZR; r++) {
        for (c=0; c<_ZC; c++) {
            T sum = 0.0f;
            for (i=0; i<_XC; i++)
                sum += _X[r*_XC + i] * _Y[i*_YC + c];
            _Z[r*_ZC + c] = sum;
        }
    }
```
After:
```c
    for (r=0; r<_ZR; r++) {
        T * z = _Z + r*_ZC;
        for (c=0; c<_ZC; c++)
            z[c] = 0.0f;
        for (i=0; i<_XC; i++) {
            T x = _X[r*_XC+i];
            T * y = _Y + i*_YC;
            for (c=0; c<_ZC; c++)
                z[c] += x * y[c];
        }
    }
```

### CMSIS-DSP 2bd52924 2022-07-29 · `Source/MatrixFunctions/arm_mat_qr_f64.c` · `arm_mat_qr_f64`
Signal: a nested loop computing a vector-times-matrix product where the inner loop walks down a column of a row-major matrix by adding the row length to a pointer each step, accumulating into one scalar.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/2bd52924 (Apache-2.0)
Before:
```c
/* v.T A(col:,col:) -> tmpb */
for (j = 0; j < numCols - col; j++)
{
    pa = p + j;
    pv = pTmpA;
    sum = 0.0;
    for (k = 0; k < numRows - col; k++)
    {
        sum += *pv++ * *pa;
        pa += numCols;          /* stride down the column */
    }
    *pdst++ = sum;
}

/* A(col:,col:) - beta v tmpb */
for (j = 0; j < numRows - col; j++)
{
    for (i = 0; i < numCols - col; i++)
    {
        *pa = *pa - beta * pTmpA[j] * pTmpB[i];
        pa++;
    }
    pa += col;
}
```
After:
```c
/* first row initialises tmpb */
for (j = 0; j < numCols - col; j++)
    *pdst++ = *pv * *pa++;
pa += col; pv++; pdst = pTmpB;

pa0 = pa; pa1 = pa0 + numCols; pa2 = pa1 + numCols; pa3 = pa2 + numCols;
blkCnt = (numRows - col - 1) >> 2;
while (blkCnt > 0)              /* 4 rows per pass, contiguous reads */
{
    for (j = 0; j < numCols - col; j++)
    {
        sum = *pdst;
        sum += pv[0] * *pa0++;
        sum += pv[1] * *pa1++;
        sum += pv[2] * *pa2++;
        sum += pv[3] * *pa3++;
        *pdst++ = sum;
    }
    pa0 += col + 3*numCols; /* ... same for pa1..pa3 */
    pv += 4; pdst = pTmpB; blkCnt--;
}
/* ... remaining rows one at a time ... */

for (j = 0; j < numRows - col; j++)
{
    float64_t f = beta * pTmpA[j];   /* hoisted */
    for (i = 0; i < numCols - col; i++)
    {
        *pa = *pa - f * pTmpB[i];
        pa++;
    }
    pa += col;
}
```

## liquiddsp-071 — Implement bulk writes as contiguous block copies, not repeated single pushes

### Generic form
Before:
```text
for x in input:
    if read + N >= size: move the last N samples to the front;  read = 0
    buffer[read + N] = x
    read += 1
```
After:
```text
while input is not empty:
    if read + N >= size: move the last N samples to the front;  read = 0
    k = min(size - read - N, length(input))
    copy k samples from input to buffer[read + N ...]     // one block copy
    read += k
    drop k samples from input
```

### liquid-dsp b1bf3761f 2026-10-04 · `src/buffer/src/window.proto.c` · `window_write`
Signal: a function that writes an array into a buffer by calling the single-element append routine once per element in a loop.
Source: https://github.com/jgaeddert/liquid-dsp/commit/b1bf3761f (MIT)
Before:
```c
int WINDOW(_push)(WINDOW() _q, T _v)
{
    _q->read_index++;
    _q->read_index &= _q->mask;
    if (_q->read_index == 0)
        memmove(_q->v, _q->v + _q->n, (_q->len-1)*sizeof(T));
    _q->v[_q->read_index + _q->len - 1] = _v;
    return LIQUID_OK;
}

int WINDOW(_write)(WINDOW() _q, T * _v, unsigned int _n)
{
    unsigned int i;
    for (i=0; i<_n; i++)
        WINDOW(_push)(_q, _v[i]);
    return LIQUID_OK;
}
```
After:
```c
int WINDOW(_write)(WINDOW() _q, T * _v, unsigned int _n)
{
    unsigned int i = 0;
    while (i < _n) {
        // wrap the read index and compact the window before writing index 0
        if (_q->read_index == _q->mask) {
            memmove(_q->v, _q->v + _q->n, (_q->len-1)*sizeof(T));
            _q->read_index = 0;
            _q->v[_q->len-1] = _v[i++];
            continue;
        }
        // copy all samples up to the next wrap in one operation
        unsigned int count = _q->mask - _q->read_index;
        if (count > _n-i)
            count = _n-i;
        memmove(_q->v + _q->read_index + _q->len, _v+i, count*sizeof(T));
        _q->read_index += count;
        i += count;
    }
    return LIQUID_OK;
}
```
