# Value brought back into a range

Problem: Bring a 64-bit float back into a range from lo to hi by adding or subtracting its width as often as needed; mostly the value lies inside.

Search words: wrap, fmod, floor, phase, range reduction

## Versions

- **A**: v - width * floor((v - lo) / width)
- **B** `liquiddsp-036`: the same with 1 / width, computed once and multiplied
- **C** `skia-073` + `liquiddsp-036`: the same, with the floor made by a conversion to a 32-bit number and a correction. Not if a value can be 2^31 or more widths away.
- **D** `liquiddsp-037`: the width times 0 or 1 is subtracted, then added; if the value is still outside, a branch goes to the division
- **E** `zstd-081` + `liquiddsp-037`: the same two steps as selects; if the value is still outside, a branch goes to the division
- **F** `ffmpeg-116`: a test whether the value is inside; only if it is not, the division
- **G**: the width is subtracted or added in a loop until the value is inside. Not if a value can be thousands of widths away or infinite.
- **H**: the two steps as selects, and nothing behind them. Not if a value can be a whole width or more outside.

## Go straight to

- use: many values that do not depend on each other; hits: those outside are less than a width away: **H**. Gain over A 3.0-5.1x, B 1.03-5.1x, C 3.4-12x, D 2.6-12x, E 2.6-8.6x, F 2.1-3.6x, G 1.69-10x.
  - If a value can be a whole width or more outside:
    - Compiled for plain x86-64: **G**. Gain over A 2.0-3.0x, B 2.2-3.0x, C 1.49-2.1x, D 1.10-1.54x, E 1.10-1.54x, F 1.02-1.51x.
      - If a value can be thousands of widths away or infinite: **F** (`ffmpeg-116`). Gain over A 1.44-2.5x, B 1.44-2.5x, C 0.99-1.72x, D 0.73-1.26x, E 0.73-1.27x. Slower than D in "a list, 30% outside" (compiled for plain x86-64), E in "a list, 30% outside" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **B** (`liquiddsp-036`). Gain over A 2.3-3.1x, C 9.0-11x, D 9.2-11x, E 6.6-7.4x, F 2.3-3.1x, G 6.3-7.8x.
- use: many values that do not depend on each other; hits: some are many widths outside:
  - Compiled for plain x86-64: **F** (`ffmpeg-116`). Gain over A 2.2x, B 2.2x, C 1.53x, D 1.36x, E 1.36x, G 1.29x.
  - Compiled with AVX-512 allowed: **B** (`liquiddsp-036`). Gain over A 3.1x, C 11x, D 11x, E 8.7x, F 3.1x, G 10x.
- use: one position that moves on by small steps, each from the last: **G**. Gain over A 5.6-7.7x, B 3.5-4.8x, C 8.4-12x, D 4.5-5.7x, E 2.1-3.4x, F 1.03-1.48x, H 2.1-3.4x.
  - If a value can be thousands of widths away or infinite: **F** (`ffmpeg-116`). Gain over A 5.2-5.4x, B 3.2-3.3x, C 7.9-8.2x, D 3.9-4.3x, E 2.0-2.3x, H 2.0-2.3x.
- Anything else: **F** (`ffmpeg-116`), the best over all measured cases without special needs. Gain over A 0.97-5.4x.

## Notes

- See the path `phase-brought-back-into-its-period` if the value is a phase that is brought back into one period.
- See the path `remainders-of-four-floats` if groups of 32-bit floats are brought below a period, and the result keeps the sign of the value.
- Rounding can give hi itself as a result, also in A, although the range should end before it. It did not happen in 32,768 values of each kind. If the result is an index, test for it.
- NaN stays NaN in all versions. Infinity gives NaN in A, B, D, E and F and stays infinite in C and H; the loop of G never ends with it.
- In lists the best version is not the same in both builds. Measure with your own compiler and target.
- Not exactly the same result: within the last digits: at most 2e-14 of the width for values up to 40 widths away.
