# Rows with any partner

Problem: Find the rows of a table that match at least one row of another one, under a condition that no index or hash table serves.

Search words: exists, semi-join, block nested loop

## Versions

- **A**: all pairs are written to memory, tested, and the distinct rows are kept
- **B** `datafusion-088`: one left row at a time is tested against a batch of 1,024 right rows; the pairs that match are collected
- **C** `duckdb-012`: no pairs: the result of each test is joined with OR into a mark for each right row
- **D** `duckdb-012` + `croaring-025`: the same, but a batch is left as soon as all of its rows are marked
- **E** `pebble-015`: for each right row, a loop over the left rows that ends at the first match
- **F** `duckdb-049`: a list of the numbers of the rows that are still open; it is made shorter when half of them are decided
- **G** `duckdb-049`: the same, but the columns of the open rows are copied together, so that the test stays a loop over arrays

## Go straight to

- use: the test is cheap (a few comparisons); hits: up to about 1 pair in 500 matches: **C** (`duckdb-012`). Gain over A 11-36x, B 1.59-3.2x, D 1.00-1.11x, E 1.80-7.0x, F 4.2-15x, G 0.99-1.29x.
- use: the test is cheap (a few comparisons); hits: about 1 pair in 20 or more matches: **G** (`duckdb-049`). Gain over A 45-172x, B 8.5-199x, C 1.76-8.4x, D 1.80-9.2x, E 0.68-4.1x, F 1.80-17x. Slower than E in "200 x 1000 rows, 50% of pairs, 99% of rows match" (compiled for plain x86-64).
- use: the test takes dozens of operations: **E** (`pebble-015`). Gain over A 27-294x, B 1.70-133x, C 1.46-97x, D 1.32-69x, F 1.34-3.8x, G 0.75-9.9x. Slower than G in "200 x 20000 rows, 50% of pairs, 99% of rows match, dear test" (compiled with AVX-512).
- Anything else: **E** (`pebble-015`), the best over all measured cases without special needs. Gain over A 5.0-294x.

## Notes

- See the path `rows-with-a-larger-partner` if the condition is a single < or >.
- See the path `join-two-key-columns` if the condition contains an equality.
- See the path `rows-that-match-any-condition` if the row is tested against a few fixed conditions.
- If a test can fail (a division by zero), D to G may not meet the error: they leave out pairs that no longer count.
- If the matching pairs themselves are wanted, B is the one to take.
