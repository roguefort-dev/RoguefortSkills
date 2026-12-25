# Cube root of doubles

Problem: The cube root of every positive 64-bit float of a list, to nearly all digits.

Search words: cbrt, newton, halley

## Versions

- **A**: the power function with 1/3
- **B** `ffmpeg-119`: the cube root of the library
- **C**: seven steps of Newton with a division each, from a power of two
- **D**: the same, 4 lanes. Needs AVX2.
- **E** `ffx-019`: a first guess from the bits of the number (about a third of them), then three steps of Halley with a division
- **F** `ffx-019`: the same, 4 lanes. Needs AVX2.
- **G** `ffx-019`: the guess from the bits, then four steps of Newton with a division
- **H** `ffx-019`: the same, 4 lanes. Needs AVX2.
- **I** `sleef-025`: the exponent divided by three, the mantissa by steps toward 1 / cube root without a division. Not if an error of 4 units in the last place is too large.
- **J** `sleef-025`: the same, 4 lanes. Not if an error of 4 units in the last place is too large. Needs AVX2.
- **K** `sleef-025`: the same as I with one more step at the end
- **L** `sleef-025`: the same as K, 4 lanes. Needs AVX2.
- **M** `ffx-019` + `sleef-025`: the guess from the bits, then steps without a division
- **N** `ffx-019` + `sleef-025`: the same as M, 4 lanes. Needs AVX2.

## Go straight to

- shape: a list of numbers:
  - Compiled for plain x86-64: **J** (`sleef-025`). Gain over A 11-12x, B 14-17x, C 6.2-6.3x, D 3.0-3.1x, E 2.6x, F 1.29-1.30x, G 2.5x, H 1.23-1.25x, I 3.0x, K 3.9x, L 1.36-1.45x, M 3.8-4.1x, N 1.37-1.56x.
    - If an error of 4 units in the last place is too large: **H** (`ffx-019`). Gain over A 9.2-9.3x, B 11-13x, C 5.0-5.1x, D 2.4-2.5x, E 2.1x, F 1.04-1.05x, G 2.0x, K 3.1-3.2x, L 1.09-1.17x, M 3.0-3.3x, N 1.10-1.26x.
      - On a processor without AVX2: **G** (`ffx-019`). Gain over A 4.6-4.7x, B 5.6-6.7x, C 2.5x, E 1.04-1.05x, K 1.57-1.60x, M 1.52-1.66x.
  - Compiled with AVX-512 allowed: **I** (`sleef-025`). Gain over A 16-17x, B 19-24x, C 3.0-3.1x, D 4.2-4.3x, E 1.31-1.33x, F 1.78-1.80x, G 1.66-1.67x, H 1.73-1.75x, J 1.41-1.42x, K 1.27-1.30x, L 1.77-1.98x, M 1.35-2.4x, N 1.89-2.3x.
    - If an error of 4 units in the last place is too large: **K** (`sleef-025`). Gain over A 13x, B 15-19x, C 2.3-2.4x, D 3.3x, E 1.02-1.04x, F 1.38-1.40x, G 1.28-1.31x, H 1.34-1.36x, L 1.40-1.54x, M 1.06-1.85x, N 1.48-1.77x.
- shape: each number depends on the result before: **I** (`sleef-025`). Gain over A 1.30-1.67x, B 1.55-2.1x, C 2.1-2.7x, E 1.22-1.47x, G 1.21-1.55x, K 1.16-1.24x, M 1.26-1.39x.
  - If an error of 4 units in the last place is too large: **K** (`sleef-025`). Gain over A 1.07-1.36x, B 1.33-1.74x, C 1.78-2.2x, E 0.99-1.20x, G 1.01-1.27x, M 1.06-1.13x.
- Anything else: **E** (`ffx-019`), the best over all measured cases without special needs. Gain over A 1.06-13x.

## Notes

- See the path `cube-root-of-array` for 32-bit floats.
- See the path `undo-a-lens-curve` if the cube root is part of the closed formula for x + k * x^3 = y.
- M and N, the guess from the bits with steps without a division, are off by less than 1 unit in the last place; the function of the library is off by more.
- Not exactly the same result: within a few units in the last place: I and J are off by up to 4, E and F by up to 3, M and N by less than 1; the power function (A) loses two digits for very large and very small numbers.
