# Lists of rows from a column in parts

Problem: Fetch the values of one or several lists of rows from a column that lies in parts, with or without joining the parts first.

Search words: chunked array, take, concatenate

## Versions

- **A**: the parts are joined to one piece again for each list of rows
- **B** `duckdb-096`: the parts are joined once, before the loop over the lists
- **C** `netty-008`: nothing is joined; the part of the last row is tried first, then a binary search
- **D** `duckdb-022`: nothing is joined; a list says for every 256 rows in which part they begin. Not if parts are added or removed all the time.

## Go straight to

- use: one list of rows, or lists that ask together for few of the rows: **D** (`duckdb-022`). Gain over A 2.4-105x, B 2.4-5.7x, C 14-15x.
  - If parts are added or removed all the time: **B** (`duckdb-096`). Gain over A 1.00-19x, C 2.4-6.2x.
- use: many long lists, which ask together for a tenth of the rows or more: **B** (`duckdb-096`). Gain over A 4.8-11x, C 6.3-30x, D 1.29-2.4x.
- Anything else: **B** (`duckdb-096`), the best over all measured cases without special needs. Gain over A 1.00-19x.

## Notes

- See the path `rows-gathered-from-parts` if the parts stay as they are, for all ways to find the part of a row.
- See the path `sort-a-column-in-parts` if the rows are to be sorted.
- The joined copy went to memory that was used before. Fresh memory from the system for each copy costs more.
- Joining needs room for a second copy of the column.
- Building the list of D was not timed. It needs two bytes for 256 rows.
