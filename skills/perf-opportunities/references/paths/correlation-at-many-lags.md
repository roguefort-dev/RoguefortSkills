# Correlation at many lags

Problem: The sums of products of a signal with another one, or with itself, at many neighbouring lags.

Search words: cross-correlation, autocorrelation, convolution, fft, lpc

## Versions

- **A**: a loop over the samples for each lag
- **B** `opus-008`: one shared kernel that computes four neighbouring lags in one pass
- **C** `cmsisdsp-007`: one pass over the samples with a loop over all lags inside
- **D** `cmsisdsp-007` + `cmsisdsp-006`: the same, with the number of lags a constant of the compiler (rounded up to the next size that was built). Not if the largest number of lags is not known when the program is built.

## Go straight to

- use: search over 17 or more lags in short pieces (up to about 1,000 samples): **B** (`opus-008`). Gain over A 1.54-4.0x.
- use: a whole block of sound; size: 9 to 13 lags: **D** (`cmsisdsp-007` + `cmsisdsp-006`). Gain over A 2.3-11x, B 0.79-3.4x, C 1.05-4.3x. Slower than B in "block of sound, 4096 samples, 9 lags" (compiled for plain x86-64).
  - If the largest number of lags is not known when the program is built: **B** (`opus-008`). Gain over A 3.0-3.3x, C 1.09-1.45x.
- use: a whole block of sound; size: about 33 lags:
  - Compiled for plain x86-64: **C** (`cmsisdsp-007`). Gain over A 6.7x, B 1.86x, D 2.5x.
  - Compiled with AVX-512 allowed: **D** (`cmsisdsp-007` + `cmsisdsp-006`). Gain over A 13x, B 3.7x, C 1.97x.
    - If the largest number of lags is not known when the program is built: **C** (`cmsisdsp-007`). Gain over A 6.7x, B 1.85x.
- Anything else: **B** (`opus-008`), the best over all measured cases without special needs. Gain over A 1.54-4.0x.

## Notes

- The timings are for whole numbers. With floats the order of the sums, and so the last digits, changes.
