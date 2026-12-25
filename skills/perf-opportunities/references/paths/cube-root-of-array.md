# Cube root of array

Problem: Compute the cube root of every float of a list.

Search words: cbrt, newton, bit trick, exponent

## Versions

- **A**: the general power function with the exponent 1/3
- **B** `ffmpeg-119`: the cube root of the library
- **C** `ffx-019`: a first guess from a third of the bits of the float, then two Halley steps, one number at a time. Not if numbers can be zero, negative, infinite, extremely small or extremely large.
- **D** `ffx-019`: the same, 8 numbers at a time. Needs AVX2. Not if numbers can be zero, negative, infinite, extremely small or extremely large.
- **E** `ffx-019`: the guess and two Newton steps, 8 numbers at a time. Not if an error of 16 units in the last place is too large. Needs AVX2. Not if numbers can be zero, negative, infinite, extremely small or extremely large.
- **F** `ffx-019`: the guess and three Newton steps, 8 numbers at a time. Needs AVX2. Not if numbers can be zero, negative, infinite, extremely small or extremely large.
- **G** `volk-046`: a logarithm from the exponent bits and a polynomial, a third of it, then the way back, 8 numbers at a time. Needs AVX2. Not if numbers can be zero, negative, infinite, extremely small or extremely large.
- **H** `ffx-019`: the guess from the bits alone, 8 numbers at a time. Not if an error of several percent is too large. Needs AVX2. Not if numbers can be zero, negative, infinite, extremely small or extremely large.
- **I** `libvips-033`: a table of 4,096 even steps with mixing between two neighbours, 8 numbers at a time. Not if numbers can lie outside of 0 to 1. Needs AVX2. Not exact.

## Go straight to

- size: any; use: the time counts: **H** (`ffx-019`). Gain over A 75-100x, B 123-188x, C 5.6-8.2x, D 3.7-3.9x, E 3.1-3.5x, F 4.4-4.7x, G 4.9-5.2x, I 7.2-7.7x.
  - If an error of several percent is too large: **E** (`ffx-019`). Gain over A 22-31x, B 35-56x, C 1.65-2.6x, D 1.09-1.20x, F 1.32-1.44x, G 1.46-1.61x, I 2.1-2.5x.
    - If an error of 16 units in the last place is too large: **D** (`ffx-019`). Gain over A 20-27x, B 32-50x, C 1.45-2.2x, F 1.20-1.23x, G 1.33-1.36x, I 1.91-2.1x.
      - On a processor without AVX2: **C** (`ffx-019`). Gain over A 9.4-12x, B 16-23x.
        - If numbers can be zero, negative, infinite, extremely small or extremely large: **A**. Gain over B 1.68-1.84x.
- size: any; use: the smallest error counts (fewest units): **B** (`ffmpeg-119`). Gain over A 0.98-3.0x, C 1.77-1.81x, D 1.77-1.81x, E 9.2-9.3x, F 1.02-1.04x, G 1.55-4.5x, H 211782-212553x, I 3915706x.

## Notes

- See the path `cube-root-of-doubles` for 64-bit floats.
- See the path `power-curve-on-floats` if the power is another constant.
- See the path `power-with-a-half-exponent` if you divide by a power of 1.5.
- The versions with AVX2 also use the fused operations (FMA).
- I is far off in the first steps of the table, where the root is steep: use a formula there. The table needs one more entry behind the last step.
- For negative numbers A gives "not a number", B the negative root.
- Not exactly the same result: within 8 units in the last place for all but E (up to 16), H (several percent) and I (up to about 0.024 near zero, closer the larger the number is).
