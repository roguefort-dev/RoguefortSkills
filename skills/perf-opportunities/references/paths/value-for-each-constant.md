# Value for each constant

Problem: Map a column to values by a list of constants (CASE x WHEN a THEN 1 ...).

## Versions

- **A**: a pass over all rows for each constant, with a mask of open rows
- **B**: the same, stopped when no row is open
- **C** `duckdb-049`: a list of the open rows, shorter after each constant
- **D** `datafusion-068`: constants in a hash table, results from an array
- **E** `datafusion-068` + `datafusion-081`: each row compared with all constants in lanes, then the result from an array
- **F**: each row tests the constants in turn
- **G** `duckdb-001`: the value itself is the index

## Go straight to

- up to about 32 constants: **E** (`datafusion-068` + `datafusion-081`). Faster than A 0.86-4.6x, B 1.06-4.8x, C 4.9-12x, D 1.24-11x, F 1.88-8.6x, G 0.97-6.7x. Slower in some cases than A (most in "2 constants close together, half match", all instructions).
- hundreds of constants, far apart: **D** (`datafusion-068`). Faster than A 8.1-31x, B 10-32x, C 25x, E 2.1-6.0x, F 9.2-9.4x.
- hundreds of constants, close together: **G** (`duckdb-001`). Faster than A 8.0-29x, B 10-30x, C 32-35x, D 1.89-1.92x, E 2.1-5.5x, F 13-14x.
- nearly all rows match the first constant, 8 constants or more: **F** (as described above). Faster than A 2.4-203x, B 1.72-117x, C 2.0-2.1x, D 2.0-2.5x, E 1.51-39x.
