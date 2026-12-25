# Updates that only one column needs

Problem: Apply a row of updates to a symmetric matrix, each of which is made from the current state of one column.

Search words: rank update, cholesky, blas, blocking

## Versions

- **A**: each update changes the whole matrix at once
- **B** `eigen-028`: before each step only the column that it reads is brought up to date; all updates are kept and applied together at the end as one matrix product. Not if a step reads more than one or two columns of the matrix.

## Go straight to

- size: 16 rows with 8 updates, or 64 rows with 32 updates: **A**. Gain over B 0.99-1.35x.
- size: 64 rows or more with 8 updates, 400 rows or more with 32 updates: **B** (`eigen-028`). Gain over A 1.08-1.83x.
  - If a step reads more than one or two columns of the matrix: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `difference-of-a-matrix-and-a-product` for the product at the end.
- B keeps the two vectors of every update twice, by rows and by columns: 4 numbers for each update and row.
- Bringing a column up to date costs more the more updates wait. At most 32 waiting updates were measured.
- The matrix product at the end must be a fast one with tiles held in registers; with a plain triple loop the gain was not measured.
- Not exactly the same result: within the rounding: the subtractions come in another order (measured: equal to 1e-9).
