# Sines with rare large angles

Problem: Work out the sine of a list of 32-bit floats, nearly all of them small angles but now and then a very large one.

Search words: range reduction, payne-hanek

## Versions

- **A**: a call of the library for each number
- **B**: a test before each number: a short polynomial for small angles, the library for large ones. Not exact.
- **C**: one test over the whole list first; a single large angle sends the whole list to the library. Not exact.
- **D** `box2d-030`: the short way for all numbers while a mark collects "too large"; if it is set, a second pass repairs those with the library. Not exact.
- **E** `box2d-030` + `cmsisdsp-028`: the same in blocks of 256 numbers. Not exact.
- **F** `box2d-030` + `cmsisdsp-028`: the same blocks, compiled for AVX2. Needs AVX2. Not exact.
- **G** `box2d-030` + `volk-049`: 8 lanes with 32-bit steps; lanes with angles above 8,192 are done again with the library. Needs AVX2. Not exact.
- **H** `sleef-008`: 8 lanes; for all angles the digits of 1 / pi that matter are taken from a table by the exponent. Needs AVX2. Not exact.
- **I** `box2d-030` + `sleef-008`: 8 lanes take the short way, or all 8 the way with the table if one angle is large. Needs AVX2. Not exact.
- **J** `box2d-030` + `sleef-008`: 8 lanes take the short way, and only the lanes with a large angle get the result of the table. Needs AVX2. Not exact.

## Go straight to

- rate: at most one large angle in 1,000: **G** (`box2d-030` + `volk-049`). Gain over A 5.0-30x, B 2.0-9.6x, C 1.12-26x, D 1.14-4.5x, E 1.28-4.0x, F 1.28-2.1x, H 1.76-6.3x, I 1.06-1.71x, J 1.04-1.74x.
  - On a processor without AVX2: **D** (`box2d-030`). Gain over A 4.1-7.1x, B 1.64-2.3x, C 0.99-5.7x, E 0.83-1.09x. Slower than E in "100000 numbers, 0.001% outside the range" (compiled for plain x86-64).
    - If the result must be exact: **A**.
- rate: 5 large angles in 100, and more:
  - Compiled for plain x86-64: **H** (`sleef-008`). Gain over A 6.4-6.7x, B 2.6-6.9x, C 6.6-6.7x, D 1.79-6.4x, E 1.88-6.6x, F 1.36-6.4x, G 0.95-4.7x, I 0.88-1.08x, J 0.95-1.31x. Slower than I in "100000 numbers, 5% outside the range" (compiled for plain x86-64).
    - On a processor without AVX2: **D** (`box2d-030`). Gain over A 1.04-3.7x, B 1.07-1.43x, C 1.04-3.7x, E 1.02-1.05x.
      - If the result must be exact: **A**.
  - Compiled with AVX-512 allowed: **I** (`box2d-030` + `sleef-008`). Gain over A 4.0-7.9x, B 2.9-4.0x, C 4.0-7.8x, D 1.43-3.8x, E 1.58-4.5x, F 1.56-4.4x, G 1.12-3.1x, H 0.93-1.24x, J 0.96-1.11x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sine-and-cosine-of-small-angles` if sine and cosine are needed, in 64-bit floats.
- The error is absolute. Next to a multiple of pi, where the sine is nearly zero, fewer digits are right.
- The versions for AVX2 also use fused multiply-add.
- The range without repair ends earlier in G than in the others, which use 64-bit steps.
- D to G read the numbers again for the repair, after results were written. Input and output must not be the same array.
- Not exactly the same result: within a small absolute error of the library function; NaN for infinite and missing numbers in all versions.
