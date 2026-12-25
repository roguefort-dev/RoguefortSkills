# Handlers for rare errors

Problem: Know at an error which handler belongs to the region of code that is running, where regions lie inside each other.

Search words: exception, unwind, zero-cost, exception table

## Versions

- **A**: the handler is pushed on a stack at the start of each region and taken off at its end
- **B** `cpython-034`: a table of regions beside the code, inner ones first; it is read from the front only if an error happens
- **C** `cpython-034`: a table of ranges that do not overlap, searched by halves at an error
- **D** `cpython-034` + `clickhouse-040`: the table of B, read from the front, and the last answers are kept in 64 places by position
- **E**: an array with the number of the handler for each position in the code. Takes more memory.

## Go straight to

- rate: at most one error in 50 operations: **B** (`cpython-034`). Gain over A 1.03-1.20x, C 0.93-1.22x, D 0.99-1.26x, E 0.89-1.04x. Slower than E in "300 regions, error 1 in 50" (compiled with AVX-512).
- rate: one error in 4 operations; size: a few regions: **E**. Gain over A 1.15-1.17x, B 1.18-1.21x, C 1.15-1.21x, D 1.12-1.19x.
  - If memory is tight: **A**. Gain over B 1.02-1.06x, C 0.98-1.06x, D 0.98-1.02x.
- rate: one error in 4 operations; size: hundreds of regions: **E**. Gain over A 1.13-1.19x, B 2.0x, C 1.14-1.20x, D 1.97-1.98x.
  - If memory is tight: **A**. Gain over B 1.72-1.77x, C 1.01x, D 1.66-1.74x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In B to E the position in the code alone must say in which regions the program is.
