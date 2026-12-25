# Multiply small matrices

Problem: Multiply small matrices of 32-bit floats whose size is known only at run time.

Search words: gemm, small matrix, micro-kernel

## Versions

- **A**: the general routine: both matrices are copied into panels first, then multiplied
- **B**: three plain loops
- **C** `eigen-002`: the same tiles run on the matrices where they lie, without the copy, if all of it fits the nearest cache
- **D** `cmsisdsp-004`: written-out code for 2 x 2, 3 x 3 and 4 x 4, chosen by a test at the start; the general routine for the rest
- **E** `eigen-002` + `cmsisdsp-004`: written-out code for 2 to 4 and for 8, the routine without the copy for the rest
- **F** `faiss-001`: a loop of its own when the second matrix has one column

## Go straight to

- size: 2 to 4 rows and columns: **D** (`cmsisdsp-004`). Gain over A 6.7-13x, B 2.0-8.6x, C 3.9-9.0x, E 1.25-1.62x.
- size: 8 to 128 rows, a multiple of the vector width: **C** (`eigen-002`). Gain over A 0.99-4.1x, B 6.3-30x, D 1.43-4.3x, E 0.99-1.33x.
- size: 5 to 15 rows, not a multiple of the vector width:
  - Compiled for plain x86-64: **A**. Gain over B 2.7x, C 1.71x, D 0.99x, E 1.79x.
  - Compiled with AVX-512 allowed: **C** (`eigen-002`). Gain over A 2.4x, B 9.2x, D 2.4x, E 0.98x.
- shape: the second matrix is a single column: **F** (`faiss-001`). Gain over A 10-28x, B 2.6-23x, C 3.2-40x.
- Anything else: **C** (`eigen-002`), the best over all measured cases without special needs. Gain over A 0.38-4.6x. Slower than A in "32 x 32 by 32 x 1" (compiled for plain x86-64).

## Notes

- See the path `multiply-large-matrices` if the matrices have more than about 100 rows.
- See the path `product-of-complex-matrices` if the numbers are complex.
- The code without the copy needs a masked load for the columns that do not fill a vector; without one (plain x86-64) it copies them.
- Not exactly the same result: within rounding: the products may be added in another order.
