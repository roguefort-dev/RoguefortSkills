# Smallest k with row

Problem: Find the rows with the k smallest values, in order, and read a wide part of those rows.

Search words: top-k, late materialization, order by

## Versions

- **A**: all rows sorted together with their wide part, the first k taken
- **B** `duckdb-034`: pairs of value and row number sorted, wide part read for the first k only
- **C** `duckdb-034`: pairs of value and row number, a selection puts the k smallest in front, only these are sorted
- **D** `duckdb-034`: a heap of k pairs; a better value takes the top out and is then put in
- **E** `duckdb-034` + `rocksdb-006`: a heap of k pairs; a better value overwrites the top
- **F** `duckdb-034` + `duckdb-006`: the heap, but a batch of 1,024 values is first compared with the worst kept one, only what passes goes to the heap
- **G** `duckdb-034`: values up to the bound go to a buffer of 2k without a branch; when it is full, a selection keeps k and gives a new bound
- **H** `duckdb-034` + `duckdb-032`: the buffer, and blocks of 4,096 rows whose smallest value is above the bound are not read. Not if the smallest value of each block is not stored.
- **I** `duckdb-034` + `duckdb-032` + `datafusion-111`: the same, and the blocks with the smallest values are read first. Not if the smallest value of each block is not stored.

## Go straight to

- order: random; use: k up to about 100: **F** (`duckdb-034` + `duckdb-006`). Gain over A 99-1002x, B 30-251x, C 2.8-62x, D 2.1-23x, E 1.88-23x, G 0.74-9.5x, H 0.75-6.1x, I 0.86-7.2x. Slower than G in "100000 rows, random, k = 100" (compiled with AVX-512), H in "100000 rows, random, k = 100" (compiled with AVX-512), I in "1000000 rows, random, k = 1" (compiled for plain x86-64).
- order: random; use: k in the thousands: **G** (`duckdb-034`). Gain over A 16-22x, B 5.3-5.4x, C 1.26-3.4x, D 4.7-5.5x, E 4.4-4.8x, F 3.5-4.4x, H 0.94-0.99x, I 1.01-1.04x.
- order: values fall (newest or largest first); use: k up to about 100: **I** (`duckdb-034` + `duckdb-032` + `datafusion-111`). Gain over A 138-216x, B 16-773x, C 15-2529x, D 73-8190x, E 13-7354x, F 16-7498x, G 10-988x, H 10-995x.
  - If the smallest value of each block is not stored: **G** (`duckdb-034`). Gain over A 6.0-15x, B 0.69-1.65x, C 0.72-2.6x, D 6.7-11x, E 1.25-9.8x, F 1.60-10x. Slower than B in "100000 rows, falling, k = 100" (compiled for plain x86-64), C in "100000 rows, falling, k = 100" (compiled with AVX-512).
- order: values fall; use: k of about a tenth of the rows: **B** (`duckdb-034`). Gain over A 8.3-8.5x, C 1.89-2.0x, D 23-24x, E 24-25x, F 24-25x, G 3.4-3.6x, H 3.2-3.4x, I 1.23-1.29x.
- order: values rise nearly all the time, or near values lie together; use: k up to about 100: **H** (`duckdb-034` + `duckdb-032`). Gain over A 743-3344x, B 244-5334x, C 18-1331x, D 15-450x, E 14-562x, F 1.16-36x, G 5.6-200x, I 0.97-1.51x.
  - If the smallest value of each block is not stored: **F** (`duckdb-034` + `duckdb-006`). Gain over A 314-1524x, B 105-488x, C 8.3-72x, D 6.1-25x, E 7.2-25x, G 2.5-10x.
- order: values rise nearly all the time, or near values lie together; use: k in the thousands: **I** (`duckdb-034` + `duckdb-032` + `datafusion-111`). Gain over A 27-43x, B 8.6-10x, C 1.47-19x, D 2.5-21x, E 2.6-20x, F 2.0-16x, G 1.34-4.0x, H 1.02-2.2x.
  - If the smallest value of each block is not stored: **G** (`duckdb-034`). Gain over A 13-32x, B 4.1-7.8x, C 0.68-5.8x, D 1.89-7.4x, E 1.89-7.0x, F 0.67-6.9x. Slower than C in "100000 rows, clustered, k = 10000" (compiled with AVX-512), F in "1000000 rows, nearly sorted, k = 10000" (compiled with AVX-512).
- Anything else: **F** (`duckdb-034` + `duckdb-006`), the best over all measured cases without special needs. Gain over A 0.33-1524x. Slower than A in "100000 rows, falling, k = 10000" (compiled with AVX-512).

## Notes

- See the path `best-hits-by-score-and-number` if only numbers are wanted and the best are the largest scores.
- See the path `smallest-k-of-matches-with-an-index` if only rows that match a filter count.
- Compare pairs of value and row number, not only values: else the rows with equal values may differ between the versions.
- A k of 0, or a k larger than the number of rows, needs a test of its own. Real numbers need an order that also has a place for NaN.
