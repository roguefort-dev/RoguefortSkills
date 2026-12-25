# Half of a symmetric product

Problem: Multiply a matrix by its own transpose, or add that product to a result; the result is symmetric.

Search words: syrk, covariance, triangle, micro-kernel, gemm

## Versions

- **A**: every pair of rows is multiplied, also the pairs that were done the other way round
- **B**: only pairs on and below the diagonal, one pair after the other. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **C** `cmsisdsp-005`: the full square in small tiles whose sums stay in registers
- **D** `eigen-004` + `cmsisdsp-005`: the lower half in tiles; squares of 12 on the diagonal go through a small buffer, of which only the half is copied. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **E** `eigen-004` + `cmsisdsp-005`: the same with squares of 48 on the diagonal. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **F** `eigen-004` + `cmsisdsp-005`: the lower half in tiles, and the pairs in the small squares on the diagonal one by one. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **G** `eigen-004` + `cmsisdsp-005`: only the tiles that touch the lower half; a tile across the diagonal goes through a buffer of its own size, and the edges get smaller tiles. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **H** `eigen-004`: the rows are copied to two buffers, one in strips of 4 rows, one in strips as wide as a vector of 256 bits; a tile has 4 by 1 such vectors of sums. Not if the entries above the diagonal are read too and cannot be mirrored afterwards. Takes more memory.
- **I** `eigen-004` + `openblas-017`: the same tiles, but only the wide strips are copied, and both sides read them. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.
- **J** `eigen-004`: as H, but the wide strips and the tiles are two vectors wide. Not if the entries above the diagonal are read too and cannot be mirrored afterwards. Takes more memory.
- **K** `eigen-004` + `openblas-017`: as I, but the strips and the tiles are two vectors wide. Not if the entries above the diagonal are read too and cannot be mirrored afterwards.

## Go straight to

- size: rows of 8 numbers: **I** (`eigen-004` + `openblas-017`). Gain over A 1.45-9.4x, B 0.90-4.8x, C 1.31-8.3x, D 1.91-4.5x, E 2.5-5.0x, F 0.99-4.2x, G 1.39-5.2x, H 0.98-1.30x, J 0.88-2.1x, K 0.88-1.85x. Slower than B in "32-bit floats, 8 rows of 8" (compiled with AVX-512), J in "64-bit floats, 256 rows of 8" (compiled with AVX-512), K in "64-bit floats, 256 rows of 8" (compiled with AVX-512).
  - If the entries above the diagonal are read too and cannot be mirrored afterwards: **C** (`cmsisdsp-005`). Gain over A 0.82-1.65x. Slower than A in "32-bit floats, 256 rows of 8" (compiled for plain x86-64).
- size: rows of about 50 to 128 numbers, 50 rows or more:
  - Compiled for plain x86-64: **I** (`eigen-004` + `openblas-017`). Gain over A 3.4-4.8x, B 1.76-2.4x, C 2.3-2.7x, D 1.15-1.65x, E 1.17-2.5x, F 1.15-1.47x, G 1.15-1.40x, H 1.01-1.15x, J 1.07-1.46x, K 1.07-1.39x.
    - If the entries above the diagonal are read too and cannot be mirrored afterwards: **C** (`cmsisdsp-005`). Gain over A 1.38-1.88x.
  - Compiled with AVX-512 allowed: **K** (`eigen-004` + `openblas-017`). Gain over A 4.4-8.3x, B 2.3-4.1x, C 1.64-2.5x, D 0.97-1.64x, E 1.03-2.6x, F 1.01-1.57x, G 0.93-1.54x, H 1.26-1.55x, I 1.12-1.54x, J 1.00-1.18x.
    - If the entries above the diagonal are read too and cannot be mirrored afterwards: **C** (`cmsisdsp-005`). Gain over A 1.75-3.8x.
- size: rows of 256 numbers or more, or few rows of 64 numbers: **G** (`eigen-004` + `cmsisdsp-005`). Gain over A 2.5-10x, B 1.32-4.9x, C 1.21-2.4x, D 0.91-2.5x, E 0.89-2.8x, F 0.92-3.4x, H 0.90-2.8x, I 0.82-2.4x, J 0.89-6.0x, K 0.96-5.4x. Slower than E in "32-bit floats, 1024 rows of 512" (compiled with AVX-512), H in "64-bit floats, 1024 rows of 512" (compiled for plain x86-64), I in "64-bit floats, 1024 rows of 512" (compiled for plain x86-64), J in "64-bit floats, 1024 rows of 512" (compiled with AVX-512).
  - If the entries above the diagonal are read too and cannot be mirrored afterwards: **C** (`cmsisdsp-005`). Gain over A 1.49-5.2x.
- Anything else: **C** (`cmsisdsp-005`), the best over all measured cases without special needs. Gain over A 0.82-5.2x. Slower than A in "32-bit floats, 256 rows of 8" (compiled for plain x86-64).

## Notes

- See the path `multiply-large-matrices` if the two factors are different matrices.
- B and D to K leave what was above the diagonal as it is. Copying the lower half there afterwards is cheap for long rows.
- The length of the rows decides. Copied strips win with short rows. With long rows the tiles read each row in one go where it stands, and the copy only costs.
- Without AVX2 the sums of the wide tiles J and K do not fit in the registers and go to memory in each step. In C to G take tiles of 2 by 2 sums there; larger ones do the same.
- In I and K the side of 4 rows reads its numbers out of the wider strips, with a step. This is right only while both sides read the same buffer in the order in which it was copied.
- With 1,024 rows of 512 numbers D to G lie close together. The narrow tiles H and I fall far behind there with AVX2, but not without it.
- The copy needs room for the matrix once in I and K, twice in H and J. Rows that are missing in the last strip are filled with zeros.
- Not exactly the same result: within rounding: the products of each sum are added in another order; whole numbers give the same result.
