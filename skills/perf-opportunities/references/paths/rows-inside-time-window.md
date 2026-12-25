# Rows inside time window

Problem: For each row of a sorted time column, find the first row inside a time span.

Search words: two pointers, sliding window, asof join, galloping

## Versions

- **A**: walks back from the row each time
- **B**: a binary search over all rows
- **C**: a binary search over the rows from the last start on
- **D** `tigerbeetle-016`: two cursors that only move forward
- **E** `croaring-003`: doubled steps from the last start
- **F** `duckstation-313`: cursors, and rows with the same time handled once

## Go straight to

- shape: windows of about 30 rows or more, few equal times: **D** (`tigerbeetle-016`). Gain over A 4.0-6.3x, B 8.6-25x, C 7.5-16x, E 1.71-2.2x, F 1.25-1.56x.
- shape: windows of about one row, few equal times: **A**. Gain over B 7.5-29x, C 4.2-15x, D 1.07-1.63x, E 1.50-3.1x, F 1.26-2.1x.
- shape: many rows with the same time: **F** (`duckstation-313`). Gain over A 8.9-18x, B 12-20x, C 6.6-18x, D 1.18-1.53x, E 1.08-1.25x.
- Anything else: **D** (`tigerbeetle-016`), the best over all measured cases without special needs. Gain over A 0.62-13x. Slower than A in "1000 rows, gaps, span 1" (compiled with AVX-512).

## Notes

- See the path `window-edges-over-sorted-times` if there is one window for each output point, with many rows between two points.
- See the path `rising-keys-in-a-sorted-list` if the values to look up are not the rows themselves.
- The span must be above zero.
