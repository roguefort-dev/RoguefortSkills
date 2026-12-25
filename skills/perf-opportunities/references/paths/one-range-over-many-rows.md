# One range over many rows

Problem: Rows are sent in order of their keys together with ranges that delete older rows; the reader finds out which rows are left.

Search words: range tombstone, sweep, delete range, lsm, interval

## Versions

- **A**: before each row a piece of every range that covers it is sent, from the row to the end of the range
- **B**: each range is sent once, when it begins; the reader keeps all that are active and looks at them for each row
- **C** `pebble-006` + `rocksdb-024`: the ranges are cut into pieces that do not overlap, and a piece also ends at the next row
- **D** `pebble-006` + `rocksdb-024`: the ranges are cut once into pieces that do not overlap, each with the newest range; each piece is sent once

## Go straight to

- size: about ten rows under one range: **B**. Gain over A 1.67-2.1x, C 2.2-2.3x, D 1.95-2.0x.
- size: a hundred rows or more: **D** (`pebble-006` + `rocksdb-024`). Gain over A 5.0-403x, B 0.87-3.0x, C 1.12-1.63x. Slower than B in "100 rows, 10 ranges, in one go" (compiled with AVX-512).
- Anything else: **D** (`pebble-006` + `rocksdb-024`), the best over all measured cases without special needs. Gain over A 0.86-403x. Slower than A in "10 rows, 1 ranges, in one go" (compiled for plain x86-64).

## Notes

- The rows that are left are the same; the streams differ, so writer and reader must agree on the form.
- C and D tell the reader only the newest range at each place. If it needs the older ones too, as for reads of an older state, keep them in the pieces.
- After a page break, the piece that is active must be sent again.
