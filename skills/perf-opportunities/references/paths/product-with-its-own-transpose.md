# Product with its own transpose

Problem: Add the product of a matrix and its own transpose to a result, of which only the lower half is needed.

Search words: syrk, triangle, symmetric, gemm, covariance

## Versions

- **A** `eigen-004`: tiles of 4 by 4 results; the strips of 4 rows are copied to a buffer twice, once for each side; tiles on the diagonal go through a small square
- **B** `eigen-004` + `openblas-017`: the same tiles, but the strips are copied once, and both sides read the same buffer
- **C** `eigen-004`: tiles of 4 by 8 results, with strips of 4 rows for one side and strips of 8 rows for the other

## Go straight to

- size: 16 rows, or 64 rows of 8 numbers: **B** (`eigen-004` + `openblas-017`). Gain over A 1.11-1.40x, C 1.20-1.64x.
- size: 64 rows of 64 numbers or more: **B** (`eigen-004` + `openblas-017`). Gain over A 1.12-1.16x, C 0.87-1.38x. Slower than C in "64 rows of 256" (compiled with AVX-512).
- size: 256 rows or more:
  - Compiled for plain x86-64: **A** (`eigen-004`). Gain over B 0.96-0.99x, C 1.13-1.22x.
  - Compiled with AVX-512 allowed: **C** (`eigen-004`). Gain over A 1.09-1.61x, B 1.03-1.58x.
- Anything else: **B** (`eigen-004` + `openblas-017`), the best over all measured cases without special needs. Gain over A 1.01-1.40x.

## Notes

- See the path `half-of-a-symmetric-product` if the rows are multiplied where they stand, or the entries above the diagonal are read too.
- Only the lower half is written. The upper half keeps its old values, so readers must not use it.
- One buffer for both sides is right only while both sides want strips of the same width and order.
- The numbers of rows were multiples of 8. Smaller tiles are needed for the rest of other sizes.
