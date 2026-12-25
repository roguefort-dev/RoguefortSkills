# Square root as a pair

Problem: Work out the square root of a number that is held as a pair of 64-bit floats, with about 32 digits.

Search words: double-double, newton, fma, precision, karp

## Versions

- **A**: a guess from the bits, then five steps of Newton, all in pairs. Not if the number can be zero, negative, infinite or close to the ends of the range.
- **B** `sleef-024`: a guess from the bits, four steps in plain floats, and only the last one in pairs. Not if the number can be zero, negative, infinite or close to the ends of the range.
- **C** `sleef-024`: the square root instruction, then one correction by the exact remainder. Not if the number can be zero, negative, infinite or close to the ends of the range.
- **D** `sleef-024` + `ffx-019`: a guess for 1 / root from the bits, four plain steps without a division, then the correction by the exact remainder. Not if the number can be zero, negative, infinite or close to the ends of the range.
- **E**: version A in 4 lanes. Needs AVX2. Not if the number can be zero, negative, infinite or close to the ends of the range.
- **F** `sleef-024`: version B in 4 lanes. Needs AVX2. Not if the number can be zero, negative, infinite or close to the ends of the range.
- **G** `sleef-024`: version C in 4 lanes. Needs AVX2. Not if the number can be zero, negative, infinite or close to the ends of the range.
- **H** `sleef-024` + `ffx-019`: version D in 4 lanes. Needs AVX2. Not if the number can be zero, negative, infinite or close to the ends of the range.

## Go straight to

- use: a list of numbers: **G** (`sleef-024`). Gain over A 7.9-45x, B 2.3-11x, C 0.93-2.3x, D 1.15-6.7x, E 15x, F 3.8-4.0x, H 1.86-1.97x.
  - On a processor without AVX2: **C** (`sleef-024`). Gain over A 19x, B 4.6x, D 2.9x.
- use: each number depends on the result before: **C** (`sleef-024`). Gain over A 5.8-6.3x, B 2.3-2.8x, D 1.79-1.85x.

## Notes

- See the path `polynomial-with-twice-the-digits` if a polynomial is worked out, not a root.
- Zero gives NaN in C, because the remainder is divided by the root. Test for it.
- The versions in 4 lanes also use fused multiply-add. The compiler must not reorder float operations in this code.
- Not exactly the same result: within a few units of the last of about 32 digits.
