# Logarithm of a factorial

Problem: Compute the logarithm of k! for whole numbers k.

Search words: log gamma, stirling

## Versions

- **A**: a loop adds the logarithms of all numbers up to k
- **B**: a series for large k; a small k is first moved up to 16 with a product
- **C** `jemalloc-057`: a small table for k below 126, the series beyond it
- **D** `duckdb-100`: a table for every k that can occur. Not if the largest k is not known before, or a table of 8 bytes for each k is too large.

## Go straight to

- size: the largest k is about 126 or less: **D** (`duckdb-100`). Gain over A 19-115x, B 3.8-9.2x, C 1.49x.
  - If the largest k is not known before, or a table of 8 bytes for each k is too large: **C** (`jemalloc-057`). Gain over A 13-77x, B 2.6-6.2x.
- size: the largest k is about 1,000 to 100,000: **D** (`duckdb-100`). Gain over A 454-64246x, B 3.2-4.9x, C 2.1-3.2x.
  - If the largest k is not known before, or a table of 8 bytes for each k is too large: **C** (`jemalloc-057`). Gain over A 213-21058x, B 1.13-2.3x.
- Anything else: **C** (`jemalloc-057`), the best over all measured cases without special needs. Gain over A 13-21058x.

## Notes

- Not exactly the same result: within rounding.
