# Matrix by one vector

Problem: Multiply a matrix that is stored by rows by one vector.

Search words: gemv, dot product, matrix vector

## Versions

- **A**: one row at a time, one vector of sums
- **B**: one row at a time, four vectors of sums
- **C** `cmsisdsp-020`: four rows in one loop over the columns, then two, then one
- **D** `cmsisdsp-020`: eight rows in one loop first, then four, two and one

## Go straight to

- size: up to a few thousand rows and columns (16 MB): **C** (`cmsisdsp-020`). Gain over A 1.06-2.2x, B 0.79-1.59x, D 0.91-1.15x. Slower than B in "2048 x 2048 stored by rows" (compiled with AVX-512).
- size: matrices of 100 MB or more: **D** (`cmsisdsp-020`). Gain over A 1.67-1.83x, B 1.61-1.80x, C 0.99-1.08x.
- Anything else: **C** (`cmsisdsp-020`), the best over all measured cases without special needs. Gain over A 1.06-2.2x.

## Notes

- See the path `matrix-by-columns-times-one-vector` if the matrix is stored by columns.
- See the path `product-with-symmetric-matrix` if the matrix is symmetric and only one half of it is stored.
- See the path `output-with-gaps` if the matrix is stored by columns, and the items of the output lie a fixed step apart.
- A general product of matrices first copies its inputs into an order of its own. For a single vector this costs far more than the product: go around it (`faiss-001`).
- Not exactly the same result: within rounding.
