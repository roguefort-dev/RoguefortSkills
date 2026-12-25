# Range test on stored steps

Problem: Tell for every row of a packed column whether its value lies in a range, and write the answers as bits.

Search words: bit-packed, pushdown, range predicate, frame of reference

## Versions

- **A**: each value is unpacked, brought back to its real size, and tested against both bounds
- **B** `tantivy-105`: the same for a column that is also divided by the common step: unpacked, multiplied, added, tested
- **C** `kfr-026` + `faiss-051`: the bounds are moved once into the numbers as they are stored (lower one rounded up, upper one down), and the unpacked numbers are tested against both
- **D** `kfr-026` + `faiss-051`: the same with one test: the distance from the lower bound against the width of the range
- **E** `kfr-026` + `faiss-051`: the same, but 512 numbers are unpacked into a buffer first
- **F** `duckdb-070` + `faiss-051`: blocks of 512 with a smallest value, a common step and a width of their own; blocks wholly outside or inside the range are not unpacked, for the others the bounds are moved
- **G**: the values are not packed: 8 bytes for each, two tests. Takes more memory.

## Go straight to

- order: values that rise with the row: **F** (`duckdb-070` + `faiss-051`). Gain over A 2.0-25x, B 2.0-25x, C 1.86-21x, D 1.82-17x, E 2.1-21x, G 0.59-15x. Slower than G in "rising times, 0.1% taken, ns per row" (compiled with AVX-512).
- order: any other: **G**. Gain over A 1.74-3.5x, B 1.74-3.5x, C 1.42-3.2x, D 1.18-3.2x, E 1.45-3.7x, F 1.02-3.4x.
  - If memory is tight: **F** (`duckdb-070` + `faiss-051`). Gain over A 1.00-1.79x, B 1.00-1.72x, C 0.93-1.51x, D 0.91-1.24x, E 1.06-1.46x.
- Anything else: **F** (`duckdb-070` + `faiss-051`), the best over all measured cases without special needs. Gain over A 1.00-25x.

## Notes

- See the path `numbers-with-a-common-step-in-few-bits` if single rows are read, or the size of the stored column counts.
- See the path `range-query-over-blocks` if the column is not packed and the matching values are added up.
- See the path `width-of-packed-numbers` if the question is in which form a block takes the fewest bits.
- A range that lies outside of all stored numbers, or between two steps, is empty after the bounds are moved; test this before the loop.
- One load of 8 bytes for each number holds up to 56 bits.
- Measured with a million rows: even the column that is not packed (8 MB) fits into the last cache. Far larger columns were not timed.
