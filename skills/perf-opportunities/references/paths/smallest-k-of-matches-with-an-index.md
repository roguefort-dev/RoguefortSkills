# Smallest k of matches with an index

Problem: Return the k rows with the smallest values of a column among the rows that match a filter.

Search words: top-k, order by

## Versions

- **A**: the value of every match is read and compared with the largest one in a heap of k
- **B** `duckdb-032`: the smallest value of a block is compared with this limit first, and a block that cannot win is skipped. Not if the smallest value of each block of 4,096 rows is not stored.
- **C** `duckdb-032`: once the limit has fallen, the sorted list gives the rows below it, and only these are looked up in the matches. Not if there is no sorted list of the values with their rows.
- **D** `sqlite-019`: the sorted list is read from its start, and each row is tested by the filter until k are found. Not if there is no sorted list of the values with their rows. Not if the filter is not there as a bit for each row.

## Go straight to

- rate: one match in 100 rows or more; order: values nearly rise with the row number: **D** (`sqlite-019`). Gain over A 66-9691x, B 22-2468x, C 8.1-200x.
  - If there is no sorted list of the values with their rows: **B** (`duckdb-032`). Gain over A 2.7-3.9x.
    - If the smallest value of each block of 4,096 rows is not stored: **A**.
- rate: one match in 100 rows; order: values nearly rise with the row number; size: k of 1,000: **B** (`duckdb-032`). Gain over A 2.2-2.3x, C 3.6-3.8x, D 2.4-2.5x.
  - If the smallest value of each block of 4,096 rows is not stored: **A**. Gain over C 1.58-1.69x, D 1.07-1.11x.
- rate: every second row matches; order: values at random; size: k of 10: **D** (`sqlite-019`). Gain over A 9326-9762x, B 3085-3129x, C 16906-17642x.
  - If there is no sorted list of the values with their rows: **B** (`duckdb-032`). Gain over A 3.0-3.2x.
    - If the smallest value of each block of 4,096 rows is not stored: **A**.
- rate: one match in 10,000 rows: **A**. Gain over B 0.81-1.41x, C 1.60-5.3x, D 10-75x. Slower than B in "values nearly rising, 1 in 10000 matches, k 10: ns per query" (compiled for plain x86-64).
- rate: one match in 100 rows or more; order: values nearly falling, or at random with a larger k or fewer matches: **D** (`sqlite-019`). Gain over A 2.4-21032x, B 2.7-23590x, C 3.5-35474x.
  - If there is no sorted list of the values with their rows: **A**. Gain over B 1.01-1.23x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `smallest-k-with-row` if there is no filter.
- See the path `first-rows-in-the-order-of-an-index` if many rows pass the filter, or the code sorts all rows that pass.
- D reads about k values divided by the share of rows that match. For rare matches or a large k this is a large part of the list.
- All return the lower row number among equal values.
- The sorted list, the smallest values of the blocks and the bits of the filter were there before. To make them was not timed.
- The parts of the list and the blocks that a query reads were in the cache from the calls before. A first query costs D more than measured here.
