# Filter several conditions

Problem: Keep the rows that pass three tests on three columns.

Search words: conjunction, selection vector, predicate, short circuit

## Versions

- **A**: row by row; the next test runs only if the one before passed
- **B**: all three tests on each row; the row number is stored each time, and the end moves on by the result. Not if a test may only run on rows that passed the tests before it (a division, a cast that can fail).
- **C** `duckdb-049`: blocks of 1,024 rows; each test makes the list of row numbers shorter
- **D** `duckdb-049` + `duckdb-045`: the same, but the first 256 rows show which test drops the most for its cost; it runs first. Not if a test may only run on rows that passed the tests before it (a division, a cast that can fail).
- **E** `duckdb-049`: the first two tests make a mask for 64 rows; the third test runs on the set bits. Not if a test may only run on rows that passed the tests before it (a division, a cast that can fail).
- **F**: row by row, but with the third test in front. Not if a test may only run on rows that passed the tests before it (a division, a cast that can fail).
- **G** `duckdb-049`: each test runs on the rows that are left if they are at most a fifth, else on the whole block. Not if a test may only run on rows that passed the tests before it (a division, a cast that can fail).

## Go straight to

- hits: one of the first two tests drops nearly all rows: **E** (`duckdb-049`). Gain over A 0.88-3.0x, B 2.3-24x, C 1.46-4.2x, D 1.60-8.1x, F 2.1-23x, G 2.2-6.3x. Slower than A in "1048576 rows, pass [1, 95, 95]%" (compiled with AVX-512).
  - If a test may only run on rows that passed the tests before it (a division, a cast that can fail): **A**. Gain over C 1.11-1.88x.
- hits: each test drops about half of the rows, in no order: **E** (`duckdb-049`). Gain over A 1.95-6.0x, B 1.21-3.3x, C 1.08-1.36x, D 1.26-2.5x, F 3.5-5.9x, G 1.13-3.1x.
  - If a test may only run on rows that passed the tests before it (a division, a cast that can fail): **C** (`duckdb-049`). Gain over A 1.80-4.5x.
- hits: only the third test drops many rows, and it is cheap: **F**. Gain over A 1.63-3.5x, B 1.89-2.6x, C 3.5-4.1x, D 2.2-3.1x, E 1.59-2.1x, G 1.74-2.5x.
  - If a test may only run on rows that passed the tests before it (a division, a cast that can fail): **A**. Gain over C 1.08-2.1x.
- hits: nearly all rows pass all three tests, which are cheap: **G** (`duckdb-049`). Gain over A 1.21-1.41x, B 0.96-1.04x, C 1.43-1.61x, D 1.78-2.3x, E 1.06-1.44x, F 1.29-1.46x.
  - If a test may only run on rows that passed the tests before it (a division, a cast that can fail): **A**. Gain over C 1.13-1.21x.
- hits: the first two tests drop nearly nothing, and the third one is dear: **A**. Gain over B 1.06-1.18x, C 1.04-1.16x, D 1.14-1.47x, E 0.98-1.03x, F 0.99-1.10x, G 0.99-1.09x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `rows-that-match-any-condition` if one matching condition is enough.
- See the path `several-filters-one-after-another` if the filters are functions on whole items.
- See the path `order-of-conditions-learned` if the best order is not known before, or some conditions are slow.
- See the path `inputs-that-mostly-fail-a-test` if each condition is a sum of many small tests.
- F is a fixed order: it is right only as long as the third test is the one that drops the most.
