# Smallest and largest of a sorted column

Problem: Find the smallest and the largest time among the rows that pass a filter, in a table that is stored in the order of the times.

Search words: zone map, min/max, metadata

## Versions

- **A**: all rows are read, with a branch for each
- **B**: all rows are read; a row that does not pass counts as a neutral value
- **C** `duckdb-026`: blocks whose smallest filter value rules them out are skipped, all others are read as a whole. Not if the smallest filter value of each block of 1,024 rows is not stored, or changes make it wrong.
- **D** `questdb-026`: the first row that passes is searched from the start, the last one from the end
- **E** `questdb-026`: the same, but 256 rows are tested together without a branch for each
- **F** `questdb-026` + `duckdb-026`: from both ends, and blocks that are ruled out are skipped. Not if the smallest filter value of each block of 1,024 rows is not stored, or changes make it wrong.

## Go straight to

- rate: one row in 10 or more passes: **D** (`questdb-026`). Gain over A 14-665919x, B 14-1062780x, C 15-1062332x, E 2.2-17x, F 1.08-1.54x.
- rate: at most one row in 10,000 passes; size: 100,000 rows or more: **F** (`questdb-026` + `duckdb-026`). Gain over A 32-3145x, B 32-10073x, C 0.61-1237x, D 13-449x, E 2.2-486x. Slower than C in "100000 rows, one row in the middle pass, ns for a query" (compiled with AVX-512).
  - If the smallest filter value of each block of 1,024 rows is not stored, or changes make it wrong: **E** (`questdb-026`). Gain over A 0.92-1081x, B 1.98-1604x, D 0.92-6.8x.
- rate: one row or none passes; size: 1,000 rows:
  - Compiled for plain x86-64: **F** (`questdb-026` + `duckdb-026`). Gain over A 0.96-92x, B 3.0-295x, C 1.42-3.0x, D 0.99-93x, E 0.75-29x. Slower than E in "1000 rows, one row in the middle pass, ns for a query" (compiled for plain x86-64).
    - If the smallest filter value of each block of 1,024 rows is not stored, or changes make it wrong: **E** (`questdb-026`). Gain over A 1.27-3.2x, B 4.0-10x, D 1.31-3.2x.
  - Compiled with AVX-512 allowed: **C** (`duckdb-026`). Gain over A 0.95-31x, B 0.98-32x, D 1.97-61x, E 1.29-9.8x, F 0.65-1.98x. Slower than F in "1000 rows, no row pass, ns for a query" (compiled with AVX-512).
    - If the smallest filter value of each block of 1,024 rows is not stored, or changes make it wrong: **E** (`questdb-026`). Gain over A 0.73-3.1x, B 0.76-3.2x, D 1.52-6.2x. Slower than A in "1000 rows, one row in the middle pass, ns for a query" (compiled with AVX-512), B in "1000 rows, one row in the middle pass, ns for a query" (compiled with AVX-512).
- Anything else: **D** (`questdb-026`), the best over all measured cases without special needs. Gain over A 0.45-665919x. Slower than A in "100000 rows, one row in the middle pass, ns for a query" (compiled with AVX-512).

## Notes

- See the path `enough-rows-in-a-value-range` if the question is whether there are enough rows in a range.
- D, E and F hold only if every row is in its place, also rows that came late.
- The values of the filter were in no order. If all rows of a block can match by its summary, nothing is skipped.
- Shares of rows between 1 in 10 and 1 in 10,000 were not measured.
