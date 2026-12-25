# Glide along a parabola

Problem: Give each sample of a control that glides along a parabola to its target.

Search words: ramp, smoothing, forward difference, automation

## Versions

- **A**: the formula from the number of the sample, in double precision
- **B**: the same formula in single precision. Not exact.
- **C** `jpegturbo-044` + `ffmpeg-001`: two additions for each sample, in double precision
- **D** `jpegturbo-044` + `ffmpeg-001`: two additions in single precision. Not exact.
- **E** `kfr-027`: eight lanes, each with two additions over eight samples, in double precision
- **F** `kfr-027`: the same in single precision. Not exact.
- **G** `kfr-027`: the same, set anew from the formula every 64 samples. Not exact.
- **H** `kfr-027`: the same, set anew every 1,024 samples. Not exact.

## Go straight to

- size: segments of about 64 samples: **B**. Gain over A 1.48-1.82x, C 2.9-4.2x, D 2.7-3.9x, E 1.43-2.0x, F 0.93-1.20x, G 1.58-2.6x, H 1.58-2.6x.
  - If the result must be exact:
    - Compiled for plain x86-64: **E** (`kfr-027`). Gain over A 1.27x, C 2.1x.
    - Compiled with AVX-512 allowed: **A**. Gain over C 2.8x, E 1.36x.
- size: segments of thousands of samples:
  - Compiled for plain x86-64: **F** (`kfr-027`). Gain over A 5.0-5.2x, B 2.4-2.5x, C 8.9-9.2x, D 9.1-11x, E 2.4x, G 3.2x, H 1.16x.
    - If the result must be exact: **E** (`kfr-027`). Gain over A 2.1x, C 3.7-3.8x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 3.0x, C 9.0-9.2x, D 9.4-9.6x, E 1.63-1.74x, F 1.20-1.26x, G 4.8-4.9x, H 1.35-1.38x.
    - If the result must be exact: **E** (`kfr-027`). Gain over A 1.73-1.85x, C 5.3-5.5x.
- Anything else: **E** (`kfr-027`), the best over all measured cases without special needs. Gain over A 0.74-2.1x. Slower than A in "segments of 64" (compiled with AVX-512).

## Notes

- See the path `smoother-of-a-control-value` if each step goes a fixed share of the way to the target.
- See the path `smoother-with-a-constant-gain` if each step goes a fixed share of the way to the target, and the output is multiplied by a constant.
- For segments of many thousands of samples take B, or H instead of F: their error hardly grows with the length.
- Set the last sample to the target itself if it has to be exact.
- In C and D each addition waits for the one before, while the formula runs in lanes. They are only a little faster than a formula that cannot run in lanes, for instance because each sample goes straight into other work.
- Not exactly the same result: within rounding for C and E; the versions in single precision drift, D and F the more the longer the segment.
