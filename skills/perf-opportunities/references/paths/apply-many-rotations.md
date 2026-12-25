# Apply many rotations

Problem: Apply a long list of plane rotations, each to two neighbouring rows of a matrix that is stored column by column, to all columns.

Search words: sweep, givens, qr, eigenvalue

## Versions

- **A**: one rotation after another; each goes along its two rows over all columns
- **B** `kfr-012`: all rotations on one column, then on the next column
- **C** `eigen-009`: the rotations are first multiplied into a small square matrix, which is then applied column by column with dot products
- **D** `eigen-009`: the same small matrix, applied with a tiled matrix product to 48 columns at a time

## Go straight to

- rate: about as many rotations as rows, or up to twice as many: **A**. Gain over B 1.30-4.5x, C 1.10-6.6x, D 0.79-4.4x. Slower than D in "31 rotations in 32 rows, 4000 columns" (compiled with AVX-512).
- rate: many times more rotations than rows; size: about 64 columns: **A**. Gain over B 3.1-5.5x, C 0.86-1.67x, D 0.76-1.60x. Slower than C in "620 rotations in 32 rows, 64 columns" (compiled for plain x86-64), D in "620 rotations in 32 rows, 64 columns" (compiled for plain x86-64).
- rate: many times more rotations than rows; size: about 1,000 columns or more: **D** (`eigen-009`). Gain over A 5.8-24x, B 15-32x, C 1.26-1.92x.
- Anything else: **D** (`eigen-009`), the best over all measured cases without special needs. Gain over A 0.22-24x. Slower than A in "31 rotations in 32 rows, 64 columns" (compiled for plain x86-64).

## Notes

- The small matrix pays only if many rotations fall on the same rows: collect them before you apply them.
- C and D spread a NaN or an infinity to all rows of the small matrix in that column; A and B only to the rows whose rotations touch it.
- Not exactly the same result: within rounding: A and B give the same, C and D multiply in another order.
