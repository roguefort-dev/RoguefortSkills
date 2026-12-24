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

- shape: windows of about 30 rows or more, few equal times: **D** (`tigerbeetle-016`). Gain over A 4.1-6.8x, B 8.4-24x, C 7.4-15x, E 1.72-2.2x, F 1.23-1.50x.
- shape: windows of about one row, few equal times: **A**. Gain over B 7.5-29x, C 4.3-15x, D 1.08-1.44x, E 1.49-3.2x, F 1.25-2.1x.
- shape: many rows with the same time: **F** (`duckstation-313`). Gain over A 9.0-18x, B 13-21x, C 6.5-17x, D 1.18-1.54x, E 1.09-1.25x.
- Anything else: **D** (`tigerbeetle-016`), the best over all measured cases without special needs.

## Notes

- See the path `window-edges-over-sorted-times` if there is one window for each output point, with many rows between two points.
- See the path `rising-keys-in-a-sorted-list` if the values to look up are not the rows themselves.
- The span must be above zero.
