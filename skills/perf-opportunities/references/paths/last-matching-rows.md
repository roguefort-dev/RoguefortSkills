# Last matching rows

Problem: Find the last few rows that pass a test.

Search words: zone map, late materialization

## Versions

- **A**: all matching rows are collected and the last ones are taken
- **B**: a walk from the front keeps the newest matches in a ring
- **C** `questdb-027`: a walk from the end that stops when enough rows have passed
- **D** `questdb-027`: blocks of rows from the end; the matches of a block are counted without a branch, and only a block with a match is read again

## Go straight to

- hits: one row in a hundred or more passes: **C** (`questdb-027`). Gain over A 1.39-88535x, B 1.49-10693x, D 1.06-1.91x.
- hits: hardly any row passes, or none: **D** (`questdb-027`). Gain over A 1.81-18x, B 3.1-30x, C 1.78-5.5x.
- Anything else: **D** (`questdb-027`), the best over all measured cases without special needs. Gain over A 0.73-72349x. Slower than A in "1000 rows plain, 1 in 100 passes, ns for a query" (compiled with AVX-512).

## Notes

- See the path `last-matching-rows-stored-as-differences` if a row can only be read after the rows before it.
- C and D find the rows in reverse order; turn the list around at the end.
