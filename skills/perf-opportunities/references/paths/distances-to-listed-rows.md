# Distances to listed rows

Problem: Compute the squared distances of one vector to the rows of a table whose numbers are in a list.

Search words: euclidean, l2

## Versions

- **A**: row by row, one running sum
- **B** `liquiddsp-058`: row by row, 4 sums side by side
- **C** `liquiddsp-058`: row by row, 16 sums side by side
- **D** `liquiddsp-058`: row by row, 32 sums side by side
- **E** `duckdb-116` + `liquiddsp-058`: 16 sums; before, the first cache line of each listed row is prefetched
- **F** `duckdb-116` + `liquiddsp-058`: 16 sums; before, the first 8 cache lines of each listed row are prefetched
- **G** `x264-065`: four rows in one loop, one sum for each
- **H** `x264-065` + `liquiddsp-058`: four rows in one loop, 8 sums for each

## Go straight to

- size: rows of about 32 numbers; use: the table fits in the cache: **B** (`liquiddsp-058`). Gain over A 1.99-3.4x, C 1.24-1.61x, D 1.88-2.6x, E 1.37-3.7x, F 1.41-3.7x, G 1.56-3.9x, H 1.42-3.7x.
- size: rows of 128 numbers or more; use: the table fits in the cache: **C** (`liquiddsp-058`). Gain over A 3.8-14x, B 1.01-3.3x, D 1.03-1.61x, E 1.01-1.60x, F 1.03-1.60x, G 1.40-13x, H 1.14-10x.
- size: rows of about 32 numbers; use: the table is much larger than the cache: **B** (`liquiddsp-058`). Gain over A 2.1-2.8x, C 1.16-1.44x, D 2.0-2.1x, E 1.04-3.1x, F 0.90-3.1x, G 1.45-3.3x, H 1.31-3.2x. Slower than F in "400 MB, 32 rows of 32 listed, ns per row" (compiled with AVX-512).
- size: rows of 128 numbers or more, 8 or more rows in the list; use: the table is much larger than the cache:
  - Compiled for plain x86-64: **H** (`x264-065` + `liquiddsp-058`). Gain over A 2.4-3.3x, B 1.23-1.42x, C 1.55-1.68x, D 1.59-1.78x, E 1.28-1.47x, F 1.26-1.39x, G 1.25-1.41x.
  - Compiled with AVX-512 allowed: **C** (`liquiddsp-058`). Gain over A 3.1-3.5x, B 1.52-1.57x, D 1.11-1.40x, E 0.89-1.05x, F 0.89-0.99x, G 1.13-1.50x, H 1.02-1.33x. Slower than E in "400 MB, 32 rows of 768 listed, ns per row" (compiled with AVX-512), F in "400 MB, 32 rows of 768 listed, ns per row" (compiled with AVX-512).
- size: rows of hundreds of numbers, one row in the list; use: the table is much larger than the cache: **C** (`liquiddsp-058`). Gain over A 2.2-2.8x, B 1.05-1.31x, D 1.05-1.18x, E 1.07-1.20x, F 1.19-1.21x, G 2.8-3.3x, H 2.1-2.6x.
- Anything else: **C** (`liquiddsp-058`), the best over all measured cases without special needs. Gain over A 1.46-14x.

## Notes

- See the path `distances-to-one-vector` if all rows are read one after the other.
- The row length must be a multiple of the number of sums, or the rest needs a loop of its own.
- G and H as measured fill up a group of fewer than four rows with the last row again. For a list of one row that is the work of four: take such rows one by one.
- Not exactly the same result: within rounding.
