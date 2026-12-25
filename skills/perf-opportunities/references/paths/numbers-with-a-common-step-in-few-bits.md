# Numbers with a common step in few bits

Problem: Store a column of 64-bit numbers in as few bits as possible, so that single rows can still be read.

Search words: frame of reference, bit packing, compression, random access

## Versions

- **A**: not packed: 8 bytes for each number
- **B**: the smallest value is taken off and the rest is packed with one width for the whole column
- **C** `tantivy-105`: the smallest value is taken off, the rest is divided by the largest common step, and packed with one width
- **D** `duckdb-070`: blocks of 512 with a smallest value and a width of their own
- **E** `tantivy-105` + `duckdb-070`: divided by the common step, then blocks with a smallest value and a width of their own

## Go straight to

- use: random rows are read: **A**. Gain over B 1.11-2.2x, C 1.00-2.1x, D 4.2-6.1x.
- use: least space; shape: all numbers are multiples of a large step (whole days in milliseconds) (fewest bits per value): **C** (`tantivy-105`). Gain over B 3.2x, D 3.2x, E 1.06x.
- use: least space; shape: numbers that rise with the row, or a few far away from the rest (fewest bits per value): **D** (`duckdb-070`). Gain over B 1.53-4.3x, C 1.53-4.3x, E 1.01x.
- use: least space; shape: random numbers in one range (fewest bits per value): **B**. Gain over C 1.00x, D 1.03x, E 1.04x.

## Notes

- See the path `range-test-on-stored-steps` if all rows are tested against a range.
- See the path `random-read-of-small-integers` if the reads are chained or the table is far larger than the caches.
- See the path `numbers-as-differences-in-blocks` if the whole column is unpacked in order.
