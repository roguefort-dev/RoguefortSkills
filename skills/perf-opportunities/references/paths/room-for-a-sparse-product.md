# Room for a sparse product

Problem: Reserve memory for the result of a product of two sparse matrices before its size is known.

Search words: spgemm, csr, upper bound, symbolic, two pass

## Versions

- **A**: nothing is reserved; the arrays grow while the result is written
- **B** `duckdb-082`: room for as many items as both inputs have together
- **C** `duckdb-082`: room for the number of products if the items lay evenly: the items of the one matrix times the items of the other, divided by the number of rows, as if no two products fell on one place. Takes more memory.
- **D**: the exact number of items is known, for instance from an earlier product with the same places. Not if nobody has counted the items of the result before.

## Go straight to

- size: any: **D**. Gain over A 1.08-1.27x, B 1.02-1.26x, C 0.99-1.02x.
  - If nobody has counted the items of the result before: **C** (`duckdb-082`). Gain over A 1.08-1.26x, B 1.01-1.26x.
    - If memory is tight: **A**. Gain over B 0.90-1.02x.

## Notes

- See the path `product-of-sparse-matrices` if the question is how the rows are added up.
- C is a guess. If many products fall on one place, it reserves many times what is used; give the rest back afterwards if the result is kept. If a few rows hold most of the items it can be too low, and the arrays grow as in A.
- Each call wrote to new memory, so the time holds the first touch of each page.
