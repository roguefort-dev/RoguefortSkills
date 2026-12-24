# Value for each constant

Problem: Map a column to values by a list of constants (CASE x WHEN a THEN 1 ...).

## Versions

- **A**: a pass over all rows for each constant, with a mask of open rows
- **B**: the same, stopped when no row is open
- **C** `duckdb-049`: a list of the open rows, shorter after each constant
- **D** `datafusion-068`: constants in a hash table, results from an array
- **E** `datafusion-068` + `datafusion-081`: each row compared with all constants in lanes, then the result from an array
- **F**: each row tests the constants in turn
- **G** `duckdb-001`: constants close together: the value less the smallest constant is the index

## Go straight to

- size: up to about 32 constants; hits: no constant takes nearly all rows: **E** (`datafusion-068` + `datafusion-081`). Gain over A 0.86-4.6x, B 1.06-4.8x, C 4.9-12x, D 1.24-11x, F 1.88-8.6x, G 0.97-6.7x. Slower than A in "2 constants close together, half match" (compiled with AVX-512).
- size: hundreds of constants; shape: far apart; hits: no constant takes nearly all rows: **D** (`datafusion-068`). Gain over A 8.1-31x, B 10-32x, C 25x, E 2.1-6.0x, F 9.2-9.4x.
- size: hundreds of constants; shape: close together; hits: no constant takes nearly all rows: **G** (`duckdb-001`). Gain over A 8.0-29x, B 10-30x, C 32-35x, D 1.89-1.92x, E 2.1-5.5x, F 13-14x.
- hits: nearly all rows match the first constant: **F**. Gain over A 0.85-203x, B 0.76-117x, C 2.0-2.1x, D 2.0-2.5x, E 0.98-39x. Slower than A in "2 constants, nearly all match the first" (compiled with AVX-512), B in "2 constants, nearly all match the first" (compiled with AVX-512).
- Anything else: **E** (`datafusion-068` + `datafusion-081`), the best over all measured cases without special needs.

## Notes

- If a constant stands twice in the list, the first one counts, but E and G take the last: leave repeats out.
- NULL equals no constant: test for it apart. For real numbers, D and G need care with -0 and NaN.
