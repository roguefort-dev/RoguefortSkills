# Sparse matrix times vector

Problem: Multiply a sparse matrix, stored by rows as lists of column and value, by a vector of 64-bit floats.

Search words: spmv, csr

## Versions

- **A**: an iterator goes over the items of a row; it asks at each step whether the rows are stored with gaps
- **B**: the same iterator behind a table of functions, so each step is several calls
- **C** `duckdb-109`: the storage form is asked once for each row; the loop reads the arrays of columns and values directly and adds up in one sum
- **D** `duckdb-109`: the same with two sums that take turns
- **E** `duckdb-109`: the same with 4 lanes; the items of the vector are fetched with a gather instruction. Needs AVX2.

## Go straight to

- size: any: **D** (`duckdb-109`). Gain over A 0.91-1.92x, B 4.8-17x, C 0.99-1.66x, E 0.83-1.35x. Slower than E in "1000000 rows of 10 at random" (compiled with AVX-512).

## Notes

- See the path `symmetric-sparse-matrix-times-vector` if the matrix is symmetric.
- See the path `sparse-columns-with-equal-rows-times-vector` if neighbouring columns have items in the same rows.
- See the path `energy-in-overlapping-bands` if the weights of each row lie side by side, as in overlapping bands.
- The column numbers are trusted. If a matrix comes from a stranger, test them once when it is loaded.
- With a million rows at random places A, D and E were close together, and C was clearly slower. The runs do not show why.
- Not exactly the same result: within rounding: D and E add the products of a row in another order.
