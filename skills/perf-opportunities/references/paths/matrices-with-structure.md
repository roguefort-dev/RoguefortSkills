# Matrices with structure

Problem: Solve equations whose matrix is a diagonal plus a product of two thin matrices.

Search words: woodbury, low rank, cholesky

## Versions

- **A**: the whole matrix is built and solved
- **B** `eigen-017`: the diagonal is divided out, and only a small system with one unknown for each column of the thin matrices is solved. Not if a number of the diagonal can be zero or nearly zero.

## Go straight to

- shape: the thin matrices have at most half as many columns as rows: **B** (`eigen-017`). Gain over A 1.67-2805x.
  - If a number of the diagonal can be zero or nearly zero: **A**.
- shape: they have as many columns as rows: **A**. Gain over B 0.97-1.42x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `kronecker-product-times-a-vector` if the matrix is a Kronecker product.
- The small system can lose digits where the whole one would not: compare the two for your matrices.
- Not exactly the same result: within rounding.
