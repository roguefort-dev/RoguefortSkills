# Sum per small code

Problem: Add up a value for each group, where the group is a small whole number (a code below a known limit).

Search words: group by, direct array, aggregate, low cardinality

## Versions

- **A**: the map of the library
- **B** `duckdb-001`: the code is the index into an array of sums
- **C** `duckdb-001` + `duckdb-094` + `duckdb-103`: the same, but the sum stays in a register while the code is the same
- **D** `duckdb-001` + `duckdb-094`: the end of a run of equal codes is found first; then the run is added in eight lanes
- **E** `duckdb-001` + `zstd-119`: several sums for each code, used in turn, at least 64 in all
- **F** `duckdb-001` + `zstd-119`: four arrays of sums, chosen by the number of the row
- **G**: one pass over the rows for each code, with a select (up to 8 codes)

## Go straight to

- order: runs of hundreds of equal codes, as in a sorted column; size: up to 200 codes: **D** (`duckdb-001` + `duckdb-094`). Gain over A 16-49x, B 0.97-21x, C 0.94-5.3x, E 1.36-4.6x, F 0.90-5.3x, G 0.94-34x. Slower than F in "2,000 i64 values, 1 groups, random" (compiled with AVX-512).
- order: random, skewed, or runs of up to about 10; size: up to 200 codes: **F** (`duckdb-001` + `zstd-119`). Gain over A 9.7-22x, B 1.02-3.8x, C 1.39-5.5x, D 1.97-9.6x, E 0.71-2.2x, G 3.1-11x. Slower than E in "200,000 f64 values, 6 groups, skewed" (compiled with AVX-512).
- size: about 60,000 codes; order: some codes are far more frequent: **F** (`duckdb-001` + `zstd-119`). Gain over A 9.9-12x, B 1.68-3.0x, C 1.25-1.43x, D 1.80-2.1x, E 1.87-2.1x.
- size: about 60,000 codes; order: any other: **B** (`duckdb-001`). Gain over A 14-29x, C 1.64-4.1x, D 2.9-5.1x, E 1.45-2.8x, F 0.87-1.52x. Slower than F in "200,000 f64 values, 60,000 groups, runs of 4" (compiled with AVX-512).
- Anything else: **F** (`duckdb-001` + `zstd-119`), the best over all measured cases without special needs. Gain over A 9.2-29x.

## Notes

- See the path `groups-by-two-small-keys` if the group comes from two columns.
- See the path `count-dense-keys-in-threads` if several threads count.
- See the path `totals-by-a-short-key` if the keys are raw values of 2 or 4 bytes without a known limit below that.
- See the path `sum-per-hashed-key` if the keys are not small numbers.
- Every code must be below the size of the array: test this once for the whole block, or a wrong code writes outside.
- For whole numbers in sorted order D was ahead only in the build without AVX2; with AVX-512 D, F and C took the same time. For floats it was far ahead in both.
- The four arrays are joined at the end, which costs one step for each code. With many codes and few rows this can be more than the sums.
- F keeps four sums for each code and E at least 64 sums in all, which are cleared and joined in every call.
- Not exactly the same result: within rounding for floats: C to G add in another order than A and B; whole numbers are the same.
