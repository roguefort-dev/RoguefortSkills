# Pivots chosen on a sketch

Problem: Choose some columns of a matrix one after another, each time the one with the largest rest after the chosen ones are taken off.

Search words: qr, norm, rank revealing, householder

## Versions

- **A**: the whole matrix is updated after each choice, and the norms are corrected
- **B** `eigen-031`: the matrix stays; only the norms of the columns are corrected after each choice
- **C** `eigen-014`: the matrix is multiplied by a small random one, and the columns are chosen on that small product. Not exact.

## Go straight to

- size: up to about 2000 x 300: **B** (`eigen-031`). Gain over A 1.65-3.2x, C 1.22-1.88x.
- size: about 2000 x 2000 or more: **B** (`eigen-031`). Gain over A 2.4-2.6x, C 0.97-0.99x.
- Anything else: **B** (`eigen-031`), the best over all measured cases without special needs. Gain over A 1.65-3.2x.

## Notes

- A corrected norm loses digits when most of a column is gone: compare it with the first norm and work it out anew below a limit.
- Not exactly the same result: within the choice: C may choose other columns, which leave a little more of the matrix; A and B differ by rounding only.
