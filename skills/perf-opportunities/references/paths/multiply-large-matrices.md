# Multiply large matrices

Problem: Multiply two large square matrices of floating-point numbers.

Search words: gemm, matrix multiply, blocking, micro-kernel, packing

## Versions

- **A**: three loops; the inner one goes down a column of b
- **B** `liquiddsp-069`: the loops change places: the inner one adds a multiple of a row of b to a row of the result
- **C** `cmsisdsp-043`: b is transposed first, then rows are multiplied with rows
- **D** `cmsisdsp-005`: a small tile of the result stays in registers while the inner loop runs
- **E**: three loops over blocks that fit the caches; the inner one still goes down a column of b
- **F** `cmsisdsp-005`: the blocks and the tiles; the matrices stay where they are
- **G**: blocks of 64, and the block of b is copied to a small array
- **H** `cmsisdsp-005` + `cmsisdsp-044`: blocks and tiles, and both matrices are copied in the order in which the tile reads them
- **I** `cmsisdsp-005` + `cmsisdsp-044` + `ppsspp-028`: the same, and the first pass writes the result instead of adding to zeros
- **J** `rayon-035`: the matrices are stored in quadrants of quadrants, down to 32 x 32; eight smaller products. Needs a storage order of its own.
- **K** `rayon-035`: the same, down to 64 x 64. Needs a storage order of its own.
- **L** `rayon-035`: the same, but the matrices are changed to quadrants first and the result is changed back. Takes more memory.

## Go straight to

- size: about 64 x 64: **D** (`cmsisdsp-005`). Gain over A 4.9-12x, B 1.73-2.2x, C 1.79-3.3x, E 6.3-14x, F 1.02-1.06x, G 1.66-5.1x, H 1.01-1.18x, I 1.00-1.15x, J 1.77-3.5x, K 1.58-2.7x, L 1.67-4.8x.
- size: 256 to about 1,000 rows: **H** (`cmsisdsp-005` + `cmsisdsp-044`). Gain over A 9.0-111x, B 1.79-2.6x, C 1.82-3.1x, D 1.00-1.98x, E 8.4-45x, F 0.99-2.2x, G 1.76-2.6x, I 0.99-1.01x, J 2.1-3.8x, K 1.82-5.1x, L 1.79-2.8x.
- size: 2,000 rows and more: **I** (`cmsisdsp-005` + `cmsisdsp-044` + `ppsspp-028`). Gain over A 70-140x, B 3.3-3.9x, G 2.1-2.8x, J 2.0-3.4x, K 1.84-2.3x, L 1.89-2.5x.
- Anything else: **I** (`cmsisdsp-005` + `cmsisdsp-044` + `ppsspp-028`), the best over all measured cases without special needs. Gain over A 4.9-140x.

## Notes

- See the path `multiply-small-matrices` if the matrices have fewer than about 100 rows.
- See the path `product-of-complex-matrices` if the numbers are complex.
- See the path `interleave-many-columns` if the product is packed already, and the packing itself is slow.
- See the path `half-of-a-symmetric-product` if a matrix is multiplied by its own transpose, so that half of the result is enough.
- The code measured here wants a number of rows that is a multiple of 8, and the quadrants want a power of two; other sizes need code for the edge.
- Before you write this yourself, look for a tested library: it also uses several threads.
- Not exactly the same result: within rounding: the products of each sum are added in another order.
