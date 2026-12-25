# Larger of two with missing values

Problem: The larger of two floats, pair by pair, where NaN stands for a missing value and the other number is wanted.

Search words: fmax

## Versions

- **A**: two tests for NaN before each comparison
- **B**: the maximum function of the library
- **C** `sleef-036`: the operands stand in such an order that one test is enough
- **D** `highway-112`: a plain comparison without a test. Not if NaN can occur.
- **E**: two tests as masks, 8 lanes. Needs AVX2.
- **F** `sleef-036`: the maximum instruction with the right order of operands and one test, 8 lanes. Needs AVX2.
- **G** `highway-112`: the maximum instruction alone, 8 lanes. Not if NaN can occur. Needs AVX2.

## Go straight to

- size: lists that fit the caches: **F** (`sleef-036`). Gain over A 1.69-5.8x, B 1.20-1.44x, C 1.10-1.48x, D 0.97-1.36x, E 0.96-1.11x, G 0.85-0.90x. Slower than G in "pairs, lists of 1024, no NaN: ns per pair" (compiled with AVX-512).
  - On a processor without AVX2: **B**. Gain over A 1.39-1.57x, C 1.12-1.13x, D 0.81x. Slower than D in "pairs, lists of 1024, no NaN: ns per pair" (compiled for plain x86-64).
- size: lists of a million pairs:
  - Compiled for plain x86-64: **A**. Gain over B 0.99-1.04x, C 0.98-1.07x, D 0.94x, E 0.93-0.96x, F 0.91-0.95x, G 0.83x. Slower than G in "pairs, lists of 1048576, no NaN: ns per pair" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **C** (`sleef-036`). Gain over A 0.97-1.23x, B 1.08-1.15x, D 1.02x, E 1.05-1.29x, F 0.99-1.26x, G 0.96x.
- Anything else: **C** (`sleef-036`), the best over all measured cases without special needs. Gain over A 0.93-5.1x.

## Notes

- See the path `largest-of-a-list-with-missing-values` if the largest number of one list is wanted.
- Of +0 and -0 either one may come out.
