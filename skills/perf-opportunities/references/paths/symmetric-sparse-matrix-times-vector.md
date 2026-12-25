# Symmetric sparse matrix times vector

Problem: Multiply a symmetric sparse matrix by a vector, often and with the same matrix.

Search words: spmv, access pattern, csr, random access

## Versions

- **A**: only one half is stored; each item is used for its own row and for the mirrored one, which is written at a far place
- **B** `eigen-095`: both halves are stored; each row is a sum of its own. Takes more memory.
- **C** `eigen-095`: the same, and 4 threads take a share of the rows each. Needs several free threads. Takes more memory.

## Go straight to

- size: up to 30,000 rows: **C** (`eigen-095`). Gain over A 3.1-8.4x, B 2.8-7.3x.
  - On one thread: **B** (`eigen-095`). Gain over A 1.04-1.24x.
    - If memory is tight: **A**.
- size: 300,000 rows or more: **C** (`eigen-095`). Gain over A 2.7-3.5x, B 3.5-4.0x.
  - On one thread: **A**. Gain over B 1.14-1.29x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sparse-matrix-times-vector` for the loop over the rows itself.
- See the path `product-with-symmetric-matrix` if the matrix is not sparse.
- The threads of C were running and waiting already. Starting threads for each product costs far more than a small product.
- The time to make the second half is not in the times.
- Threads cannot share the work of A without more, since two of them would write to the same place.
- Not exactly the same result: within rounding: the products of a row are added in another order.
