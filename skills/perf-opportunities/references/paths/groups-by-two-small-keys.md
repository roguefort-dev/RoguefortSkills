# Groups by two small keys

Problem: Group rows by two integer columns and add up a value for each group.

Search words: group by, aggregation, composite key

## Versions

- **A**: both columns are hashed; the table holds group numbers, and both columns are compared with the stored keys
- **B** `clickhouse-058`: both columns are put side by side into one 64-bit key, which is hashed and compared
- **C** `duckdb-094`: the group of the row before is tried first, then the table
- **D** `clickhouse-064`: key and sum lie in the slot of the table itself
- **E** `velox-003`: smallest and largest values are followed from batch to batch; while the product of the ranges is small the keys index an array, else they are hashed as one number
- **F** `duckdb-001`: an array of sums, indexed by both values. Not if the smallest and largest value of both columns are not known in advance.

## Go straight to

- size: the product of both ranges is below about a million: **F** (`duckdb-001`). Gain over A 1.24-7.2x, B 1.18-4.9x, C 1.25-7.8x, D 1.33-4.4x, E 0.84-3.3x. Slower than E in "400 x 400 values: ns per row" (compiled for plain x86-64).
  - If the smallest and largest value of both columns are not known in advance: **E** (`velox-003`). Gain over A 1.19-3.7x, B 1.04-2.6x, C 0.88-4.1x, D 0.78-2.3x. Slower than C in "12 x 30 values, equal rows in runs: ns per row" (compiled for plain x86-64), D in "12 x 30 values, equal rows in runs: ns per row" (compiled for plain x86-64).
- size: ranges of tens of thousands in both columns: **B** (`clickhouse-058`). Gain over A 1.02-1.23x, C 1.07-1.20x, D 0.86-1.62x, E 0.96-1.13x. Slower than D in "30,000 x 30,000 values, 5,000 pairs: ns per row" (compiled for plain x86-64).
- Anything else: **E** (`velox-003`), the best over all measured cases without special needs. Gain over A 0.94-3.7x.

## Notes

- See the path `group-numbers-with-a-text-in-the-key` if one of the key columns holds texts.
- See the path `sum-per-small-code` if the group is one small whole number.
- D marks an empty slot with one value of the key: count the pair that gives this value apart.
- E: if the product of the ranges does not fit in 64 bits, hash both columns instead of one joined number.
- Not exactly the same result: within the numbering of the groups: D and F may number them in another order, the sums are the same.
