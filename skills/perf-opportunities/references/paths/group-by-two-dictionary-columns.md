# Group by two dictionary columns

Problem: Number the groups of rows by two text columns that are stored as codes and a dictionary in each block; every block has dictionaries of its own.

Search words: composite key, dictionary encoding

## Versions

- **A**: both texts of each row are joined into one key, which is hashed
- **B** `clickhouse-034`: an array indexed by both codes, emptied for each block; the joined text is hashed only when a pair first appears
- **C** `duckdb-093`: each dictionary entry gets a number that is valid for all blocks, then the pair of numbers is hashed for each row
- **D** `clickhouse-034` + `duckdb-093`: the array by codes, and on a first appearance the pair of numbers is hashed
- **E** `duckdb-001` + `duckdb-093`: an array indexed by the pair of numbers that are valid for all blocks, never emptied. Not if the number of different texts over all blocks has no known limit.

## Go straight to

- size: at least ten rows of a block for each combination of codes: **D** (`clickhouse-034` + `duckdb-093`). Gain over A 19-29x, B 1.09-2.7x, C 1.95-3.2x, E 0.71-1.16x. Slower than E in "65536 rows a block, 50 x 100 texts of 12" (compiled for plain x86-64).
- size: fewer rows in a block than about two for each combination of codes: **E** (`duckdb-001` + `duckdb-093`). Gain over A 7.8-39x, B 8.0-27x, C 1.77-4.2x, D 1.84-5.5x.
  - If the number of different texts over all blocks has no known limit: **C** (`duckdb-093`). Gain over A 3.3-9.8x, B 3.5-6.5x, D 1.02-1.49x.
- Anything else: **D** (`clickhouse-034` + `duckdb-093`), the best over all measured cases without special needs. Gain over A 3.2-29x.

## Notes

- The joined text (A, B) needs a separator that no text can hold, or the length in front; otherwise two different pairs can become equal.
