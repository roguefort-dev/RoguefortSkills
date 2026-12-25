# Newest earlier row of a key

Problem: For each row of one table find the newest row of a second table that has the same key and is not later.

Search words: asof join, time series, merge join, galloping

## Versions

- **A**: for each row a binary search by time in the second table, then backward until the key is found
- **B** `questdb-015`: the same, but each search starts at the place of the last one, and the answer is kept for each key together with the range that was searched, so the next scan stops there. Not if the rows of the first table do not come in the order of time.
- **C** `questdb-014`: one scan forward and one backward; the newest row of every key that is passed is noted. Not if the rows of the first table do not come in the order of time.
- **D** `duckdb-013`: one sweep over both tables in the order of time, with the newest row of each key in an array. Not if the rows of the first table do not come in the order of time.
- **E** `duckdb-013` + `abseil-007`: it starts with the scans and changes to the sweep when the scans have read more rows than a sweep would. Not if the rows of the first table do not come in the order of time.
- **F**: the rows of each key are collected in a list of their own first, then a binary search in the list of the key

## Go straight to

- size: as many rows in the first table as in the second: **D** (`duckdb-013`). Gain over A 4.2-37x, B 2.6-36x, C 1.01-1.03x, E 0.98-1.08x, F 1.64-6.8x.
  - If the rows of the first table do not come in the order of time: **F**. Gain over A 1.02-14x.
- size: about 1,000 rows against a million; order: spread over the whole time:
  - Compiled for plain x86-64: **A**. Gain over B 1.60x, C 3.4x, D 3.4x, E 1.51x, F 21x.
  - Compiled with AVX-512 allowed: **B** (`questdb-015`). Gain over A 1.11x, C 4.2x, D 4.2x, E 0.97x, F 26x.
    - If the rows of the first table do not come in the order of time: **A**. Gain over F 23x.
- size: about 1,000 rows against a million; order: only late times: **C** (`questdb-014`). Gain over A 2.4x, B 2.2-2.8x, D 15-18x, E 1.82-2.3x, F 93-95x.
  - If the rows of the first table do not come in the order of time: **A**. Gain over F 39-40x.
- size: about 10 rows against a million: **A**. Gain over B 1.36-1.74x, C 101-108x, D 112-129x, E 1.05-1.17x, F 754-804x.
- size: about 100 rows against a million; hits: the key is rare or absent: **B** (`questdb-015`). Gain over A 4.3-64x, C 1.21-1.66x, D 1.04-1.48x, E 1.41-3.3x, F 6.5-9.2x.
  - If the rows of the first table do not come in the order of time: **F**. Gain over A 0.63-7.4x. Slower than A in "100 rows join 1000000, one rare key" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The second table must be sorted by time. The keys are small numbers here; other keys need a hash table in place of the arrays.
