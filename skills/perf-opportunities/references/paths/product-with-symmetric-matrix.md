# Product with symmetric matrix

Problem: Multiply a symmetric matrix, of which only the lower half is stored, by a vector.

Search words: matrix vector, dot product, symv, triangular

## Versions

- **A**: for each item a look whether it is stored or stands at its mirrored place
- **B**: two passes over the stored half: one by rows, one by columns
- **C** `eigen-003`: each stored item is used for both of its rows in one pass, one row at a time
- **D** `eigen-003`: the same, two rows at a time
- **E** `eigen-003`: the same, four rows at a time
- **F** `ppsspp-210`: four rows at a time are copied with their missing half filled in, then multiplied as full rows
- **G**: the full matrix is made anew in each call, then multiplied
- **H** `eigen-095`: both halves are stored, plain rows. Takes more memory.

## Go straight to

- size: about 16 rows: **H** (`eigen-095`). Gain over A 4.4-6.0x, B 2.6-2.7x, C 2.0-2.1x, D 1.75x, E 1.67x, F 5.1-6.4x, G 3.6x.
  - If memory is tight: **E** (`eigen-003`). Gain over A 2.7-3.6x, B 1.54-1.64x, C 1.23-1.26x, D 1.05x, F 3.1-3.8x, G 2.1-2.2x.
- size: 100 rows or more: **E** (`eigen-003`). Gain over A 12-26x, B 1.76-3.2x, C 1.28-1.92x, D 1.05-1.32x, F 7.3-14x, G 5.9-25x, H 1.06-2.4x.
- Anything else: **E** (`eigen-003`), the best over all measured cases without special needs. Gain over A 2.7-26x.

## Notes

- See the path `symmetric-sparse-matrix-times-vector` if most items of the matrix are zero.
- See the path `matrix-by-one-vector` if all items of the matrix are stored.
- With several threads the version that writes to two places (`eigen-003`) needs an output for each thread; full rows (`eigen-095`) do not.
- Not exactly the same result: within rounding: the products are added in another order.
