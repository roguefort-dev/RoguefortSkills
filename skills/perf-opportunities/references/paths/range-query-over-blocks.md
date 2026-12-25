# Range query over blocks

Problem: Count and add up the values of a column that lie between two bounds.

Search words: zone map, range predicate, min/max, sorted

## Versions

- **A**: a loop with a branch for each value
- **B**: a loop without a branch: each test gives a mask for its value
- **C** `duckdb-026`: the smallest and the largest value of each 256 values are kept; blocks that cannot match are skipped, all others tested value by value
- **D** `duckdb-026`: the same with blocks of 4,096
- **E** `duckdb-026` + `clickhouse-015`: blocks of 256; a block that lies wholly between the bounds is added up without a test
- **F** `duckdb-026` + `clickhouse-015`: blocks of 256; a block that lies wholly between the bounds gives its count and its stored sum, and its values are not read. Not if there is no sum stored for each block.
- **G**: a word for each 1,024 values, with a bit for each 64th part of all values that occurs in it; blocks whose word has no bit in common with the query are skipped
- **H**: two binary searches for both ends, then the values between them are added up

## Go straight to

- order: sorted; hits: about 1 in 10,000: **H**. Gain over A 136-31744x, B 114-10500x, C 5.0-219x, D 6.5-26x, E 5.0-217x, F 5.0-217x, G 3.3-191x.
- order: sorted; hits: a tenth: **F** (`duckdb-026` + `clickhouse-015`). Gain over A 22-227x, B 19-75x, C 2.9-8.6x, D 2.4-7.8x, E 1.81-3.5x, G 2.5-9.0x, H 1.13-3.7x.
  - If there is no sum stored for each block: **H**. Gain over A 19-62x, B 16-21x, C 2.3-3.0x, D 1.99-3.2x, E 0.94-1.78x, G 2.2-2.7x.
- order: nearly sorted; hits: about 1 in 10,000; size: up to about 65,000 values: **G**. Gain over A 11-31x, B 9.4-11x, C 0.95-1.17x, D 1.27-1.40x, E 0.94-1.16x, F 0.94-1.16x.
- order: nearly sorted; hits: about 1 in 10,000; size: a million values or more: **D** (`duckdb-026`). Gain over A 109-1480x, B 91-491x, C 1.91-11x, E 1.75-9.4x, F 1.75-9.4x, G 2.4-9.3x.
- order: nearly sorted, or close values together in runs of a few thousand; hits: a tenth: **F** (`duckdb-026` + `clickhouse-015`). Gain over A 5.5-211x, B 4.7-70x, C 1.11-8.1x, D 1.15-9.4x, E 1.04-3.2x, G 1.00-8.4x.
  - If there is no sum stored for each block: **E** (`duckdb-026` + `clickhouse-015`). Gain over A 5.3-66x, B 4.5-22x, C 1.07-2.5x, D 1.10-6.6x, G 0.91-2.6x.
- order: close values together in runs of a few thousand; hits: about 1 in 10,000: **G**. Gain over A 32-134x, B 27-46x, C 2.1-2.9x, D 10-20x, E 1.61-2.2x, F 1.88-2.3x.
- order: random: **B**. Gain over A 1.16-3.0x, C 0.92-1.16x, D 0.99-1.02x, E 0.93-1.16x, F 0.92-1.17x, G 1.01-1.05x.
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 1.13-170x.

## Notes

- See the path `same-filter-over-unchanged-blocks` if the same filters come back again and again.
- The two searches are right only if the column is sorted. The smallest and largest values must be made anew, or only widened, when values change.
