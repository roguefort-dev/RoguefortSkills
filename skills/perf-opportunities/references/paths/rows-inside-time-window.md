# Rows inside time window

Problem: For each row of a sorted time column, find the first row inside a time span.

## Versions

- **A**: walks back from the row each time
- **B**: a binary search over all rows
- **C**: a binary search over the rows from the last start on
- **D** `tigerbeetle-016`: two cursors that only move forward
- **E** `croaring-003`: doubled steps from the last start
- **F** `duckstation-313`: cursors, and rows with the same time handled once

## Go straight to

- windows of about 30 rows or more, times differ: **D** (`tigerbeetle-016`). Faster than A 4.1-6.8x, B 8.4-24x, C 7.4-15x, E 1.72-2.2x, F 1.23-1.5x.
- many rows with the same time: **F** (`duckstation-313`). Faster than A 8.9-18x, B 13-21x, C 6.5-17x, D 1.18-1.54x, E 1.09-1.25x.
- windows of about one row: **A** (as described above). Faster than B 7.5-29x, C 4.3-15x, D 1.08-1.44x, E 1.49-3.2x, F 1.25-2.1x.

## Notes

- One window for each row, so the edges move by about one row. If the output points are far apart, use the path `window-edges-over-sorted-times`.
