# Last present entries before a row

Problem: Find the last present entry inside a window of rows that ends at each row.

Search words: bit scan, forward fill, last value, window function

## Versions

- **A**: a walk over the whole window
- **B** `pebble-015`: a walk from the row back that stops at the first present entry
- **C** `x264-098`: the marks as words of 64 rows; the highest set bit of each word, from the row back
- **D** `pebble-041` + `x264-098`: the same with a second level that has one bit for each word
- **E** `duckdb-014`: the last present entry is carried along from row to row. Not if the rows are asked in any order.

## Go straight to

- shape: windows of about ten rows, or one entry in a hundred or more present: **E** (`duckdb-014`). Gain over A 6.1-7.1x, B 4.9-65x, C 1.49-2.8x, D 1.58-3.4x.
  - If the rows are asked in any order: **C** (`x264-098`). Gain over A 3.6-4.5x, B 2.7-25x, D 0.91-2.3x.
- shape: large windows, and hardly any entry present: **E** (`duckdb-014`). Gain over B 544-552x, C 7.3-70x, D 3.3-3.6x.
  - If the rows are asked in any order: **D** (`pebble-041` + `x264-098`). Gain over B 162-165x, C 2.2-19x.
- Anything else: **D** (`pebble-041` + `x264-098`), the best over all measured cases without special needs. Gain over A 1.92-4.1x.

## Notes

- See the path `nth-present-entry-before-a-row` if a certain number of present entries must be counted back.
- See the path `nearest-good-cell-on-each-side` if the nearest entry is wanted on all four sides in a grid.
