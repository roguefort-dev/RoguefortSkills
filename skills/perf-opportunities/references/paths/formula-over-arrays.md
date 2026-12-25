# Formula over arrays

Problem: Compute a formula such as y = (a + b) * c - d for each place of long arrays.

Search words: loop fusion, temporary, expression template

## Versions

- **A**: each operation makes a new array, the last one is copied to y
- **B**: two new arrays, the last operation writes to y. Not if y overlaps an input and does not begin at the same place.
- **C**: the operations run one after the other in one array that is kept. Not if y overlaps an input and does not begin at the same place.
- **D** `kfr-009`: one loop that computes the whole formula for each place. Not if y overlaps an input and does not begin at the same place.
- **E** `kfr-012`: 2,048 places at a time go through all operations, each a function of its own. Not if y overlaps an input and does not begin at the same place.

## Go straight to

- size: any: **D** (`kfr-009`). Gain over A 2.9-24x, B 3.2-20x, C 1.40-4.9x, E 1.03-4.0x.

## Notes

- See the path `matrix-product-plus-a-list` if one part of the formula is a matrix product.
- See the path `many-inputs-mixed-into-one-buffer` if the formula is only the sum of many arrays.
- See the path `several-updates-of-one-triangle` if several rank-2 updates go to one triangle of a matrix.
- See the path `sums-of-several-buffers` if the sum is described only at run time.
- See the path `chain-of-array-operations` if the formula has several constant factors that could be joined.
- E is for operations that exist only as finished functions over arrays.
- If the compiler may join a product and a sum into one operation with one rounding, D can differ from the others in the last bit.
