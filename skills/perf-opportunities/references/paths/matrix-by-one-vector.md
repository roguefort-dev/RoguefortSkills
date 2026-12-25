# Matrix by one vector

Problem: Multiply a matrix that is stored by rows by one vector.

Search words: gemv, dot product, matrix vector

## Versions

- **A**: one row at a time, one vector of sums
- **B**: one row at a time, four vectors of sums
- **C** `cmsisdsp-020`: four rows in one loop over the columns, then two, then one
- **D** `cmsisdsp-020`: eight rows in one loop first, then four, two and one

## Go straight to

- size: up to a few thousand rows and columns (16 MB): **C** (`cmsisdsp-020`). Gain over A 1.08-2.2x, B 0.95-1.54x, D 0.90-1.16x.
- size: matrices of 100 MB or more: **D** (`cmsisdsp-020`). Gain over A 1.70-1.81x, B 1.59-1.76x, C 1.03-1.07x.
- Anything else: **C** (`cmsisdsp-020`), the best over all measured cases without special needs. Gain over A 1.08-2.2x.

## Notes

- See the path `matrix-by-columns-times-one-vector` if the matrix is stored by columns.
- See the path `product-with-symmetric-matrix` if the matrix is symmetric and only one half of it is stored.
- See the path `output-with-gaps` if the matrix is stored by columns, and the items of the output lie a fixed step apart.
- A general product of matrices first copies its inputs into an order of its own. For a single vector this costs far more than the product: go around it (`faiss-001`).
- Not exactly the same result: within rounding.
