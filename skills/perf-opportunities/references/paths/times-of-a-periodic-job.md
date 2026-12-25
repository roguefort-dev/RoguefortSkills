# Times of a periodic job

Problem: Store the times of the runs of a job that repeats at a fixed interval but comes a little early or late.

Search words: delta of delta, gorilla, time series, compression

## Versions

- **A**: the real times: the differences between the steps, in groups of seven bits; one number if all steps are equal
- **B** `victoriametrics-108`: the planned time is stored in place of the real one as long as both differ by less than a tenth of the interval. Not exact.
- **C** `duckdb-070`: the real times: for every 32 steps the least one, and the rest in as few bits as the largest needs
- **D**: each time is rounded to a tenth of a second first. Not exact.
- **E**: each time is rounded to a whole interval first. Not exact. Not if a time may not be off by half an interval.

## Go straight to

- use: small storage; shape: every run is exactly on time (fewest bytes per time): **A**. Gain over B 1.00x, C 90x, D 1.00x, E 1.00x.
- use: small storage; shape: runs stray by up to 1 in 75 of the interval (fewest bytes per time): **B** (`victoriametrics-108`). Gain over A 667-1229x, C 337-915x, D 1.00-1253x, E 1.00x.
  - If the result must be exact: **C** (`duckdb-070`). Gain over A 1.34-1.98x.
- use: small storage; shape: runs stray by up to a tenth of the interval or more (fewest bytes per time): **E**. Gain over A 3.7-3.8x, B 2.5-3.5x, C 3.1-3.5x, D 3.7-3.8x.
  - If the result must be exact: **C** (`duckdb-070`). Gain over A 1.09-1.19x.
- use: small storage; shape: the clock of the job drifts against the interval (fewest bytes per time): **C** (`duckdb-070`). Gain over A 1.36x, B 1.39x, D 1.77x, E 1.37x.
- use: writing time counts; shape: every run is exactly on time or strays by some milliseconds, also with a clock that drifts: **A**. Gain over B 1.18-3.4x, C 2.3-6.5x, D 0.86-3.6x, E 0.82-3.3x. Slower than D in "jitter 1 ms, write" (compiled with AVX-512), E in "jitter 1 ms, write" (compiled with AVX-512).
- use: reading time counts; shape: every run is exactly on time: **A**. Gain over B 1.00x, C 2.0-8.1x, D 1.00x, E 1.00x.
- use: reading time counts; shape: runs stray by up to 1 in 75 of the interval: **B** (`victoriametrics-108`). Gain over A 3.4-28x, C 1.92-15x, D 1.00-26x, E 1.00x.
  - If the result must be exact: **C** (`duckdb-070`). Gain over A 1.17-3.5x.
- use: reading time counts; shape: runs stray by up to a tenth of the interval or more, or the clock drifts:
  - Compiled for plain x86-64: **C** (`duckdb-070`). Gain over A 1.74-2.8x, B 1.78-3.8x, D 2.2-2.7x, E 1.08-1.75x.
  - Compiled with AVX-512 allowed: **E**. Gain over A 0.99-2.7x, B 1.05-3.9x, C 0.84-1.53x, D 1.24-2.7x. Slower than C in "jitter 5 ms, clock drifts, read" (compiled with AVX-512).
    - If the result must be exact: **C** (`duckdb-070`). Gain over A 1.18-1.77x.
- use: writing time counts; shape: runs stray by about 1 in 75 of the interval: **E**. Gain over A 2.2-3.6x, B 0.99-1.70x, C 2.6-4.2x, D 2.7-3.9x.
  - If the result must be exact: **A**. Gain over C 1.18-1.21x.
- use: writing time counts; shape: runs stray by up to a tenth of the interval or more: **E**. Gain over A 1.17-1.88x, B 2.6-6.3x, C 1.97-2.9x, D 1.67-2.2x.
  - If the result must be exact: **A**. Gain over C 1.53-1.68x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The interval was 15 seconds, and a block held 8,192 times. The largest error of B was 2 to 9 ms with small jitter, 0.4 seconds with 200 ms and 1.5 seconds with more jitter or a clock that drifts; D was off by up to 50 ms, E by up to 7.5 seconds.
- B, D and E lose the real times for good. Do not use them where the exact moment matters, as for bills or for the search for an error.
- If many runs stray by more than the limit of B, or the clock drifts, B saves little or nothing against C.
