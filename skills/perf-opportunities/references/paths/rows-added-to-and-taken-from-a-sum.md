# Rows added to and taken from a sum

Problem: Copy a long vector of 16-bit sums, take some rows of a table from it and add others.

Search words: nnue, accumulator, incremental update, neural network

## Versions

- **A**: row after row, each with a load and a store of all sums
- **B** `eigen-008`: one loop for the frequent shapes, one or two rows out and one in, that reads all rows at once; else as A
- **C** `cmsisdsp-005` + `duckdb-103`: blocks of 128 sums are held in a local array while all rows are applied, then stored
- **D** `cmsisdsp-005` + `duckdb-103` + `xxhash-024`: the same blocks, written out by hand with registers
- **E** `eigen-008` + `cmsisdsp-005`: the loops of B for the frequent shapes, the blocks of D for all others

## Go straight to

- shape: always one or two rows out and one in: **B** (`eigen-008`). Gain over A 1.34-2.0x, C 0.97-1.23x, D 1.00-1.53x, E 0.99-1.03x.
- shape: mostly one out and one in, sometimes more: **E** (`eigen-008` + `cmsisdsp-005`). Gain over A 1.47-1.73x, B 1.07-1.19x, C 0.95-1.17x, D 0.96-1.34x.
- shape: several rows out and in, or many rows in: **C** (`cmsisdsp-005` + `duckdb-103`). Gain over A 0.77-1.73x, B 0.77-1.75x, D 0.93-1.42x, E 0.93-1.42x. Slower than A in "3072 numbers, 30 in, rows of 80 MB" (compiled for plain x86-64), B in "3072 numbers, 30 in, rows of 80 MB" (compiled for plain x86-64).
- Anything else: **E** (`eigen-008` + `cmsisdsp-005`), the best over all measured cases without special needs. Gain over A 0.79-2.0x. Slower than A in "3072 numbers, 30 in, rows of 80 MB" (compiled for plain x86-64).

## Notes

- See the path `two-updates-of-a-sum-in-a-row` if several updates follow each other before the sum is read.
- See the path `sums-along-a-walk-through-a-tree` if the question is which states get a sum at all.
- See the path `sum-of-two-parts-of-which-one-changes` if a change of the table makes one part of the sum invalid.
- C, D and E need a length that is a multiple of 128.
- The sums wrap around at 16 bits in all versions, so the order of the rows does not matter.
