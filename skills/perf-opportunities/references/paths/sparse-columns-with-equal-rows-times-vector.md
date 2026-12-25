# Sparse columns with equal rows times vector

Problem: Multiply a sparse matrix that is stored by columns with a vector; neighbouring columns have their items in the same rows, as in factors of sparse matrices.

Search words: spmv, supernode, csc

## Versions

- **A**: one column after the other: each item is added to its place in the result
- **B** `eigen-094`: the rows of a group are stored once and its values as a dense block; the block is multiplied into a short buffer, which is then added to the places of the result

## Go straight to

- shape: groups of 1 or 2 columns: **A**. Gain over B 0.97-1.47x.
- shape: groups of 8 columns or more: **B** (`eigen-094`). Gain over A 1.80-3.3x.
- Anything else: **B** (`eigen-094`), the best over all measured cases without special needs. Gain over A 0.68-3.3x. Slower than A in "groups of 1 columns with the same 30 rows" (compiled for plain x86-64).

## Notes

- See the path `sparse-matrix-times-vector` if the matrix is stored by rows.
- Finding the groups is not in the times. It is done once for each pattern of items.
- Not exactly the same result: within rounding: the products are added in another order.
