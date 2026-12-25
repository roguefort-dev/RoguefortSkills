# Solve triangular system

Problem: Solve a lower triangular system of equations for one right side; the matrix is stored by rows in 64-bit floats.

Search words: forward substitution, trsv, dot product, blocking

## Versions

- **A**: row by row; the products of a row are added up in one sum
- **B**: row by row; the sum is kept in several lanes, which are joined at the end of the row
- **C** `eigen-010`: the unknowns are solved in blocks of 16; after each block its effect on all later rows is subtracted as a plain product, four rows at a time
- **D** `eigen-010`: the same with blocks of 64

## Go straight to

- size: up to 16 unknowns: **A**. Gain over B 1.07-1.43x.
- size: 64 unknowns or more: **B**. Gain over A 1.81-6.2x, C 1.16-2.1x, D 0.96-1.28x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.70-6.2x. Slower than A in "4 unknowns, 1 right side" (compiled with AVX-512).

## Notes

- See the path `solve-triangular-system-for-many-right-sides` if the same matrix is solved for many right sides.
- No version looks for a zero on the diagonal. A zero there gives infinite or missing numbers.
- The compiler does not make B out of A by itself, since that changes the rounding.
- Not exactly the same result: within rounding: the products of a row are added in another order.
