# Factor positive definite matrix

Problem: Compute the Cholesky factor of a symmetric matrix that is stored by rows.

Search words: factorization, blocking, triangular solve, linear algebra

## Versions

- **A**: column by column; after each column everything to the right of it is corrected
- **B**: row by row; each item is made with one product of two finished rows
- **C** `eigen-089`: a panel of 16 columns is factored alone, then the rest is corrected once for the panel
- **D** `eigen-089`: the same with panels of 48 columns
- **E** `eigen-089`: the same with panels of 96 columns
- **F** `eigen-089`: panels of 48 columns, the last one also takes a narrow rest
- **G** `eigen-089`: the width of the panels is worked out from the size of the matrix
- **H** `openblas-005`: the matrix is split in halves again and again, down to 8 rows
- **I** `openblas-005`: the matrix is split in halves down to 32 rows

## Go straight to

- size: up to a dozen rows: **A**. Gain over B 0.95-1.17x, C 1.12-1.30x, D 1.12-1.29x, E 1.12-1.30x, F 1.13-1.29x, G 1.13-1.30x, H 1.04-1.31x, I 1.06-1.27x.
- size: about 30 rows or more: **H** (`openblas-005`). Gain over A 1.24-12x, B 1.10-2.4x, C 1.12-1.37x, D 1.01-1.44x, E 1.02-1.43x, F 1.01-1.44x, G 1.02-1.44x, I 1.04-1.38x.
- Anything else: **H** (`openblas-005`), the best over all measured cases without special needs. Gain over A 0.76-12x. Slower than A in "12 rows" (compiled with AVX-512).

## Notes

- See the path `equations-with-fixed-unknowns` if some unknowns are held fixed.
- Not exactly the same result: within rounding: the subtractions happen in another order.
