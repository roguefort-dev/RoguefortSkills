# Nth present entry before a row

Problem: Find for each row the entry that lies a fixed number of present entries back.

Search words: lag, select, rank, window function

## Versions

- **A**: a list of the places of all present entries and a binary search for the row
- **B** `datafusion-027`: a ring holds the last present entries while the rows go by. Not if the rows are asked in any order.
- **C**: a list of the places of all present entries, and a count that moves along with the row. Not if the rows are asked in any order.
- **D** `pebble-041`: the list, and for each word of 64 rows the number of present entries before it

## Go straight to

- size: any: **B** (`datafusion-027`). Gain over A 3.1-8.0x, C 0.98-1.61x, D 1.09-3.0x.
  - If the rows are asked in any order: **D** (`pebble-041`). Gain over A 1.18-4.7x.

## Notes

- See the path `last-present-entries-before-a-row` if the last present entry inside a window is wanted.
- The versions with a list need it to be made again when an entry changes.
