# Power curve on floats

Problem: Raise every 32-bit float of a picture, between 1/16384 and 1, to the same power.

Search words: powf, gamma, tone mapping, exp2, log2

## Versions

- **A**: the power function of the library
- **B** `libvips-034`: a table with 64 pieces for each power of two, found from the bits of the float; each piece is a parabola. Takes more memory.
- **C** `libvips-033`: a table with 4,096 even steps and a straight line between two entries. Not exact. Takes more memory.
- **D** `opus-053`: exp(k * ln(x)) with the functions of the library
- **E** `volk-046` + `volk-047`: the logarithm from the exponent bits and a polynomial, the exponential written into the bits of a float. Not exact.
- **F** `filament-028`: the bits of the float as a whole number, scaled by the power around the bits of one. Not exact.
- **G** `ffmpeg-119`: the cube root function of the library
- **H** `dolphin-048`: the square root
- **I** `filament-028`: x * x times the scaled bits for the rest of the power. Not exact.
- **J** `ffx-020`: the bits are shifted right by 3, and a constant is added. Not exact.

## Go straight to

- shape: a power below 1 without a root of its own, such as 0.45, or 1/3: **F** (`filament-028`). Gain over A 6.9-9.0x, B 1.64-1.69x, C 1.30-1.48x, D 6.0-6.9x, E 1.60-2.1x, G 7.8-9.0x.
  - If the result must be exact: **B** (`libvips-034`). Gain over A 4.1-5.4x, D 3.6-4.2x, G 4.6-5.5x.
    - If memory is tight: **D** (`opus-053`). Gain over A 1.13-1.36x, G 1.29-1.51x.
- shape: the power 1/2: **H** (`dolphin-048`). Gain over A 18-41x, B 4.2-8.0x, C 3.4-7.0x, D 16-32x, E 5.4-8.0x, F 2.5-4.7x.
- shape: the power 2.2: **I** (`filament-028`). Gain over A 6.4-7.1x, B 1.34-1.66x, C 1.17-1.28x, D 4.8-5.9x, E 1.33-2.1x.
  - If the result must be exact: **B** (`libvips-034`). Gain over A 3.9-4.8x, D 3.6x.
    - If memory is tight: **D** (`opus-053`). Gain over A 1.11-1.34x.
- shape: the power 1/8: **J** (`ffx-020`). Gain over A 57-117x, B 12-24x, C 10-21x, D 42-88x, E 11-27x, F 7.4-15x.
  - If the result must be exact: **B** (`libvips-034`). Gain over A 4.1-5.0x, D 3.6x.
    - If memory is tight: **D** (`opus-053`). Gain over A 1.14-1.37x.
- Anything else: **D** (`opus-053`), the best over all measured cases without special needs. Gain over A 1.11-1.37x.

## Notes

- See the path `power-with-a-half-exponent` if the power is 1.5 or 1/4.
- See the path `light-to-display-bytes` if the result is a byte on the curve of a display.
- See the path `cube-root-of-array` for the cube root.
- See the path `steep-function-from-a-small-table` if the function is costly, rises without limit towards zero and is no plain power.
- See the path `power-of-numbers-near-one` if all values lie between a half and two.
- See the path `tone-curve-on-small-integers` if the pixels are whole numbers of 8, 12 or 16 bits.
- Largest errors: the scaled bits about 6% of the value, the shifted bits 5%, the logarithm and exponential from the bits 3 to 5%, the table with even steps 1%, or 14% for the power 2.2, and for values below its first step up to several times the value. The table by float bits is off by about one unit in the last place.
- The time to make a table for the power is not measured.
- Zero, negative numbers and numbers above 1 need a test of their own: the tables cut them to their range, and the versions on the bits give nonsense.
- Not exactly the same result: within a few millionths of the value, apart from the versions marked as approximate.
