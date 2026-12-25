# Weights for any fraction

Problem: Read a signal between its samples: a sum of 16 or 32 samples whose weights depend on the fraction, for example to change the rate.

Search words: sinc, resample, polyphase, fir, interpolation

## Versions

- **A**: sine and window are worked out for every weight of every output
- **B** `liquiddsp-016`: thousands of stored rows of weights; the nearest one is taken. Takes more memory.
- **C** `libvips-033`: stored rows; each weight is a mix of the two rows beside the fraction, made in the loop of the sum
- **D** `libvips-033` + `ffmpeg-276`: the same rows; one sum with each of the two, then the two sums are mixed
- **E** `speexdsp-018`: few rows; one sum with each of the four around the fraction, then a cubic through the four sums
- **F** `r8brain-011`: few rows of three numbers for each weight, a parabola; a, b and c of a weight lie side by side
- **G** `r8brain-011` + `ffmpeg-071`: the same parabolas, stored for two weights at a time: two a, two b, two c
- **H** `r8brain-011` + `ffmpeg-071`: the same, stored for four weights at a time
- **I** `r8brain-011` + `ffmpeg-071`: the same, stored for eight weights at a time
- **J** `r8brain-011` + `ffmpeg-276`: three sums, one with all a, one with all b, one with all c; then the parabola
- **K** `kfr-056` + `speexdsp-018`: one stored row for each fraction that occurs; only for a ratio of small whole numbers, here 160 rows

## Go straight to

- use: any ratio; size: error up to 1e-5: **B** (`liquiddsp-016`). Gain over A 215-495x, C 1.36-1.75x, D 1.54-2.8x, E 2.8-4.6x, F 1.65-2.4x, G 1.28-1.91x, H 1.31-1.98x, I 1.15-2.0x, J 1.80-2.5x.
  - If memory is tight:
    - Compiled for plain x86-64: **C** (`libvips-033`). Gain over A 123-158x, D 1.08-1.23x, E 1.94-2.1x, F 1.16-1.26x, G 0.90-1.05x, H 0.92-1.13x, I 0.95-1.16x, J 1.26-1.44x. Slower than G in "32 taps, any ratio, error up to 1e-5 (ns)" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **I** (`r8brain-011` + `ffmpeg-071`). Gain over A 262-418x, C 1.15-1.18x, D 1.71-2.4x, E 3.2-3.9x, F 1.74-2.0x, G 1.20-1.61x, H 1.30-1.40x, J 1.71-1.93x.
- use: any ratio; size: error up to 1e-7 or 1e-9:
  - Compiled for plain x86-64: **C** (`libvips-033`). Gain over A 110-139x, D 1.10-1.30x, E 1.34-1.95x, F 0.93-1.33x, G 0.76-1.05x, H 0.76-1.12x, I 0.77-1.13x, J 1.01-1.48x. Slower than G in "32 taps, any ratio, error up to 1e-9 (ns)" (compiled for plain x86-64), H in "32 taps, any ratio, error up to 1e-9 (ns)" (compiled for plain x86-64), I in "32 taps, any ratio, error up to 1e-9 (ns)" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **I** (`r8brain-011` + `ffmpeg-071`). Gain over A 217-346x, C 1.10-1.31x, D 1.53-2.5x, E 2.8-3.4x, F 1.59-1.89x, G 1.19-1.58x, H 1.28-1.33x, J 1.62-1.92x.
- use: 147 to 160, so only 160 fractions occur: **K** (`kfr-056` + `speexdsp-018`). Gain over A 304-778x, B 1.44-2.2x, C 1.90-3.0x, D 2.1-5.1x, E 3.5-8.0x, F 2.2-4.3x, G 1.73-3.5x, H 1.78-3.2x, I 1.84-3.3x, J 2.4-4.6x.
- Anything else: **C** (`libvips-033`), the best over all measured cases without special needs. Gain over A 110-363x.

## Notes

- See the path `rate-raised-by-a-broken-factor` if a whole signal changes its rate, in one step or in several.
- See the path `row-made-longer-with-mirrored-weights` if the factor is 2, 4 or 8, so that few fractions occur.
- Sums of 64-bit real numbers. The nearest row needs 16 to 32 MB for an error of 1e-5 and was not tried below that.
- Memory of the rows for 1e-5, 1e-7 and 1e-9 with 16 weights: C and D 32 KB, 0.5 MB, 4 MB; E 4, 8 and 32 KB; F to J 12, 48 and 192 KB; K 20 KB at any error.
- Not exactly the same result: within a largest error of 1e-5, 1e-7 or 1e-9; each version has as many rows as it needs for this.
