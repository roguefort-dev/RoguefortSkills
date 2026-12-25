# Value for each constant

Problem: Map a column to values by a list of constants (CASE x WHEN a THEN 1 ...).

Search words: case when, sql, dictionary

## Versions

- **A**: a pass over all rows for each constant, with a mask of open rows
- **B**: the same, stopped when no row is open
- **C** `duckdb-049`: a list of the open rows, shorter after each constant
- **D** `datafusion-068`: constants in a hash table, results from an array
- **E** `datafusion-068` + `datafusion-081`: each row compared with all constants in lanes, then the result from an array
- **F**: each row tests the constants in turn
- **G** `duckdb-001`: constants close together: the value less the smallest constant is the index

## Go straight to

- size: up to about 32 constants; hits: no constant takes nearly all rows: **E** (`datafusion-068` + `datafusion-081`). Gain over A 0.86-4.8x, B 0.88-4.8x, C 5.0-10x, D 1.23-11x, F 1.89-7.9x, G 0.95-6.8x. Slower than A in "2 constants close together, half match" (compiled with AVX-512), B in "2 constants, all rows match" (compiled with AVX-512).
- size: hundreds of constants; shape: far apart; hits: no constant takes nearly all rows: **D** (`datafusion-068`). Gain over A 9.9-29x, B 8.1-29x, C 23-24x, E 3.2-5.5x, F 8.9-11x.
- size: hundreds of constants; shape: close together; hits: no constant takes nearly all rows: **G** (`duckdb-001`). Gain over A 10-29x, B 8.4-29x, C 32-35x, D 1.89-1.92x, E 3.4-5.5x, F 13-14x.
- hits: nearly all rows match the first constant: **F**. Gain over A 1.03-206x, B 0.64-117x, C 1.98-2.1x, D 2.0-2.5x, E 1.11-39x. Slower than B in "2 constants, nearly all match the first" (compiled with AVX-512).
- Anything else: **E** (`datafusion-068` + `datafusion-081`), the best over all measured cases without special needs. Gain over A 0.86-5.3x. Slower than A in "2 constants close together, half match" (compiled with AVX-512).

## Notes

- If a constant stands twice in the list, the first one counts, but E and G take the last: leave repeats out.
- NULL equals no constant: test for it apart. For real numbers, D and G need care with -0 and NaN.
