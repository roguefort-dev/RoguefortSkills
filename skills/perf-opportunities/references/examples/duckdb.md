# Before/after examples for duckdb cards (1 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## duckdb-NNN /{p=1;print;next} /^## /{p=0} p' duckdb.md

## duckdb-014 — Update state incrementally as a window slides instead of recomputing it

### liquid-dsp d5f541a9b 2011-02-10 · `src/filter/src/autocorr.c` · `AUTOCORR(_get_energy)`
Signal: a function that reads an entire sliding window and sums all elements every time a total is needed, while elements are pushed one at a time.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d5f541a9b (MIT)
Before:
```c
void AUTOCORR(_push)(AUTOCORR() _q, TI _x)
{
    /* ... */
    windowf_push(_q->we2, crealf( _x*conjf(_x) ));
}

float AUTOCORR(_get_energy)(AUTOCORR() _q)
{
    // normalize by energy (slow method)
    unsigned int i;
    float e2 = 0.0f;
    float * r;
    windowf_read(_q->we2, &r);
    for (i=0; i<_q->window_size; i++)
        e2 += r[i];
    return e2;
}
```
After:
```c
void AUTOCORR(_push)(AUTOCORR() _q, TI _x)
{
    /* ... */
    float e2 = creal( _x*conj(_x) );
    _q->e2_sum -= _q->we2[ _q->ie2 ];
    _q->e2_sum += e2;
    _q->we2[ _q->ie2 ] = e2;
    _q->ie2 = (_q->ie2+1) % _q->window_size;
}

float AUTOCORR(_get_energy)(AUTOCORR() _q)
{
    return _q->e2_sum;
}
```

### liquid-dsp 71ffde866 2012-12-18 · `src/equalization/src/eqlms.c` · `EQLMS(_step)`
Signal: a loop that sums all elements of a fixed-length sliding window every time a new sample arrives or a result is needed.
Source: https://github.com/jgaeddert/liquid-dsp/commit/71ffde866 (MIT)
Before:
```c
// push: store |x|^2 in a window
windowf_push(_eq->ex2_buffer, crealf(_x*conj(_x)));

// step: re-sum the window every time
float *x2, ex2=0.0f;
windowf_read(_eq->ex2_buffer, &x2);
for (i=0; i<p; i++)
    ex2 += x2[i];

for (i=0; i<p; i++)
    _eq->w1[i] = _eq->w0[i] + (_eq->mu)*conj(alpha)*r[i]/ex2;
```
After:
```c
// push: update running sum in O(1)
float x2_n = crealf(_x * conjf(_x));    // newest |x|^2
float x2_0;                             // oldest |x|^2
wdelayf_read(_eq->x2, &x2_0);
wdelayf_push(_eq->x2, x2_n);
_eq->x2_sum = _eq->x2_sum + x2_n - x2_0;

// step: use the maintained sum directly
for (i=0; i<p; i++)
    _eq->w1[i] = _eq->w0[i] + (_eq->mu)*conj(alpha)*r[i]/_eq->x2_sum;
```

### Opus 64ba502e 2013-05-25 · `celt/pitch.c` · `remove_doubling`
Signal: a loop over candidate offsets that, for each offset, recomputes the sum of squares of an N-sample window shifted by that offset.
Source: https://github.com/xiph/opus/commit/64ba502e (BSD-3-Clause)
Before:
```c
for (k=2;k<=15;k++)
{
   /* ... compute T1, T1b ... */
   xy=yy=0;
   for (i=0;i<N;i++)
   {
      xy = MAC16_16(xy, x[i], x[i-T1]);
      yy = MAC16_16(yy, x[i-T1], x[i-T1]);
      xy = MAC16_16(xy, x[i], x[i-T1b]);
      yy = MAC16_16(yy, x[i-T1b], x[i-T1b]);
   }
   /* ... */
}
```
After:
```c
ALLOC(yy_lookup, maxperiod+1, opus_val32);
yy_lookup[0] = xx;
yy=xx;
for (i=1;i<=maxperiod;i++)
{
   yy = yy+MULT16_16(x[-i],x[-i])-MULT16_16(x[N-i],x[N-i]);
   yy_lookup[i] = MAX32(0, yy);
}
for (k=2;k<=15;k++)
{
   /* ... compute T1, T1b ... */
   xy=0;
   for (i=0;i<N;i++)
   {
      xy = MAC16_16(xy, x[i], x[i-T1]);
      xy = MAC16_16(xy, x[i], x[i-T1b]);
   }
   yy = yy_lookup[T1] + yy_lookup[T1b];
   /* ... */
}
```
