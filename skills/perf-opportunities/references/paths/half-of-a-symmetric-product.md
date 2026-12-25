# Half of a symmetric product

Problem: Multiply a matrix by its own transpose; the result is symmetric.

Search words: syrk, covariance, triangle, micro-kernel, gemm

## Versions

- **A**: every pair of rows is multiplied, also the pairs that were done the other way round
- **B**: only pairs on and below the diagonal, one pair after the other. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **C** `cmsisdsp-005`: the full square in small tiles whose sums stay in registers
- **D** `eigen-004` + `cmsisdsp-005`: the lower half in tiles; squares of 12 on the diagonal go through a small buffer, of which only the half is copied. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **E** `eigen-004` + `cmsisdsp-005`: the same with squares of 48 on the diagonal. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **F** `eigen-004` + `cmsisdsp-005`: the lower half in tiles, and the pairs in the small squares on the diagonal one by one. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **G** `eigen-004` + `cmsisdsp-005`: only the tiles that touch the lower half; a tile across the diagonal goes through a buffer of its own size, and the edges get smaller tiles. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.

## Go straight to

- size: about 8 rows, 8 numbers each: **B**. Gain over A 1.62-1.66x, C 1.43-1.88x, D 2.2-2.4x, E 3.4x, F 1.08-1.15x, G 1.51-1.67x.
  - If the entries above the diagonal are read too and cannot be mirrored afterwards:
    - Compiled for plain x86-64: **A**. Gain over C 1.13x.
    - Compiled with AVX-512 allowed: **C** (`cmsisdsp-005`). Gain over A 1.14x.
- size: 8 to 50 rows, 50 numbers or more each: **G** (`eigen-004` + `cmsisdsp-005`). Gain over A 2.5-8.6x, B 1.32-4.3x, C 1.52-2.2x, D 1.09-2.1x, E 1.72-2.4x, F 1.04-2.7x.
  - If the entries above the diagonal are read too and cannot be mirrored afterwards: **C** (`cmsisdsp-005`). Gain over A 1.41-3.9x.
- size: 200 rows and more: **D** (`eigen-004` + `cmsisdsp-005`). Gain over A 2.8-8.2x, B 1.40-4.1x, C 1.76-2.0x, E 1.01-1.16x, F 0.97-1.06x, G 0.99-1.15x.
  - If the entries above the diagonal are read too and cannot be mirrored afterwards: **C** (`cmsisdsp-005`). Gain over A 1.50-4.3x.
- Anything else: **C** (`cmsisdsp-005`), the best over all measured cases without special needs. Gain over A 0.88-4.3x. Slower than A in "8 rows of 8" (compiled for plain x86-64).

## Notes

- See the path `multiply-large-matrices` if the two factors are different matrices.
- See the path `product-with-its-own-transpose` if strips of the rows are copied to a buffer before the product, and only the lower half is needed.
- B, D, E, F and G leave what was above the diagonal as it is. Copying the lower half there afterwards is cheap for long rows.
- Here all versions add the products of one pair of rows in the same order. With real numbers, a loop that adds them in another order rounds differently.
- The sums of a tile need registers, and so do the rows just loaded. Without AVX2, use tiles of 2 by 2 sums; larger ones go to memory in each step.
