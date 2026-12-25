# Several totals per group

Problem: Compute several totals (sums, smallest, largest) for each group of a table.

Search words: aggregation, group by, accumulator, columnar

## Versions

- **A**: for each row the group is searched, then each total is updated through a call
- **B** `duckdb-114`: the groups of 256 rows are searched first; then one call for each total goes over the 256 rows
- **C** `duckdb-114` + `highway-034`: as B, but the hashes of the 256 rows are computed first and their slots are prefetched
- **D** `duckdb-114` + `highway-034`: the same, and the memory of the totals is prefetched too

## Go straight to

- size: up to 10,000 groups: **B** (`duckdb-114`). Gain over A 2.0-3.0x, C 1.03-1.40x, D 1.06-1.56x.
- size: a million groups: **B** (`duckdb-114`). Gain over A 1.27-1.99x, C 0.98-0.99x, D 0.89-0.94x. Slower than D in "2000000 rows, 1000000 groups, 4 aggregates" (compiled for plain x86-64).
- Anything else: **B** (`duckdb-114`), the best over all measured cases without special needs. Gain over A 1.27-3.0x.

## Notes

- The totals were whole numbers. Sums of floats are added in the same order in all versions.
- Making and freeing the table is in the times.
- Batches of 4,096 rows in place of 256 took about the same time.
