# Same filter over unchanged blocks

Problem: Run the same few filters again and again over blocks of rows that never change.

Search words: predicate cache, min/max, zone map, statistics, immutable

## Versions

- **A**: all blocks are read
- **B** `duckdb-026`: the smallest and the largest value of each block are stored; blocks whose range misses the wanted value are skipped
- **C** `clickhouse-036`: for each filter a bit for each block says that it held no match the last time; such blocks are skipped. Not if rows of a block can change without the block getting a new name.
- **D** `clickhouse-036` + `duckdb-026`: both: the ranges for the first run of a filter, the bits for later ones. Not if rows of a block can change without the block getting a new name.

## Go straight to

- use: a filter comes back; hits: most blocks have no match: **C** (`clickhouse-036`). Gain over A 12-745x, B 0.99-52x, D 0.97-1.02x.
  - If rows of a block can change without the block getting a new name: **B** (`duckdb-026`). Gain over A 0.99-372x.
- hits: every block has a match, or each filter is a new one: **A**. Gain over B 0.98-1.01x, C 1.00-1.04x, D 0.97-1.03x.
- Anything else: **B** (`duckdb-026`), the best over all measured cases without special needs. Gain over A 0.99-372x.

## Notes

- See the path `range-query-over-blocks` if a filter is asked once and is a range of values.
- See the path `smallest-and-largest-of-a-sorted-column` if only the ends of a range are wanted.
- See the path `blocks-that-may-hold-a-wanted-key` if one filter asks for many keys at once, and the test against each block takes long.
- The bits belong to one filter with all its settings, and to one version of the block. Leave both in the key.
- The first run of each filter reads what its version always reads. It is not in the times.
- B helps only with a plain comparison on a column that is sorted or nearly so. There it was as fast as C with 100,000 rows, and it helps the first run of a filter too.
- B stays right with changing rows if each write widens the range of its block.
