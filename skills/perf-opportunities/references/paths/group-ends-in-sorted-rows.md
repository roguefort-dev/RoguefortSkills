# Group ends in sorted rows

Problem: Find where each group of equal rows ends in a table that is sorted by several columns of numbers and texts.

Search words: run boundary, group by

## Versions

- **A**: for each group, every column is searched anew for the end of its run, with doubling steps and then a search by halves
- **B** `clickhouse-011`: the end of the current run is kept for each column; a column is searched again only when that end is passed
- **C**: each row is compared with the row before, column after column
- **D** `clickhouse-041`: the same, but the column that differed last time is compared first
- **E**: one byte for each row says whether any column differs from the row before; it is filled column by column for blocks of 4,096 rows, then the set bytes are collected

## Go straight to

- size: groups of about 2 rows; shape: a column of numbers first: **E**. Gain over A 19-24x, B 2.5-3.2x, C 2.2-3.4x, D 2.3-3.1x.
- size: groups of about 2 rows; shape: a column of texts first: **B** (`clickhouse-011`). Gain over A 13-20x, C 1.83-2.7x, D 1.36-2.0x, E 1.26-2.1x.
- size: groups of about 20 rows, up to 65,536 rows; shape: a column of numbers first: **B** (`clickhouse-011`). Gain over A 3.1-10x, C 4.5-5.6x, D 6.3-9.2x, E 1.19-1.92x.
- size: groups of about 20 rows, a million rows; shape: a column of numbers first: **E**. Gain over A 5.1-6.5x, B 1.13-1.40x, C 2.2-2.8x, D 3.6-4.0x.
- size: groups of about 20 rows; shape: a column of texts first: **B** (`clickhouse-011`). Gain over A 12-23x, C 8.0-14x, D 8.6-17x, E 7.1-12x.
- size: groups of about 1,000 rows: **B** (`clickhouse-011`). Gain over A 1.98-27x, C 77-332x, D 116-385x, E 23-273x.
- Anything else: **B** (`clickhouse-011`), the best over all measured cases without special needs. Gain over A 1.98-27x.

## Notes

- See the path `neighbouring-rows-differ` if a mark for each row is needed, or the rows have several key columns.
- A and B are right only if the rows are sorted, and "equal" must mean the same as in the sort. C, D and E need only equal rows side by side.
- Test for an empty table first: as written here, C, D and E report one end for it, A and B none.
