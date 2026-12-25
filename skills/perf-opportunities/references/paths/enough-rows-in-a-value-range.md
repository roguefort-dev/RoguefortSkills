# Enough rows in a value range

Problem: Say whether at least a given number of rows have a value in a range, from an index that is sorted by value and has the smallest and largest value of each block.

Search words: zone map, min/max

## Versions

- **A**: all values are read and counted
- **B** `clickhouse-015`: blocks inside the range count as a whole, blocks outside are left out, and only those on the border are read
- **C** `croaring-022` + `clickhouse-015`: the same, and the count ends as soon as the limit is reached
- **D** `croaring-007` + `clickhouse-015`: the rows outside the range are counted that way and taken from the total

## Go straight to

- hits: the range holds enough rows: **C** (`croaring-022` + `clickhouse-015`). Gain over B 2.1-3.2x, D 2.0-3.2x.
- hits: the range holds too few rows: **B** (`clickhouse-015`). Gain over C 0.95-0.99x, D 0.96-1.14x.
- Anything else: **C** (`croaring-022` + `clickhouse-015`), the best over all measured cases without special needs.

## Notes

- See the path `rows-in-range-through-a-value-tree` if the rows themselves are needed.
- See the path `smallest-and-largest-of-a-sorted-column` if the first and the last matching value are wanted, not a number of rows.
- A was only counted, not timed: it reads all 4 million values, the others at most two blocks of them.
- The number that C returns is not the real count once the limit is reached.
- D needs exactly one value for each row.
