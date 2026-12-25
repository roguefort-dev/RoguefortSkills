# Rows in range through a value tree

Problem: Return the rows whose value lies in a range, as a bitmap, from an index that is sorted by value and has the smallest and largest value of each block.

Search words: bitmap index, selectivity, zone map, sorted index, summary

## Versions

- **A**: all blocks are read, and each value is tested
- **B**: blocks that lie outside the range are left out; all others are read and tested
- **C** `clickhouse-015`: the same, and the rows of a block that lies inside the range are taken without a test
- **D** `lucene-008` + `clickhouse-015`: if more than half of the rows match, the bitmap starts full, and the rows outside are cleared. Not if a row can have no value or several.

## Go straight to

- hits: up to 40% of the rows lie in the range: **C** (`clickhouse-015`). Gain over A 2.8-415x, B 1.04-1.95x, D 1.00-1.03x.
- hits: 90% of the rows or more lie in the range: **D** (`lucene-008` + `clickhouse-015`). Gain over A 15-137x, B 17-154x, C 8.7-80x.
  - If a row can have no value or several: **C** (`clickhouse-015`). Gain over A 1.70-1.99x, B 1.90-2.3x.
- Anything else: **C** (`clickhouse-015`), the best over all measured cases without special needs. Gain over A 1.70-415x.

## Notes

- See the path `enough-rows-in-a-value-range` if only the number of rows matters, or whether it reaches a limit.
- Deleted rows must be taken out of the bitmap at the end in C and D alike.
- 4 million rows were measured, in blocks of 512.
