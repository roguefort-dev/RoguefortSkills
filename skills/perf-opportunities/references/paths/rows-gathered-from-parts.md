# Rows gathered from parts

Problem: Fetch the values of many rows from a column that lies in parts of uneven size.

Search words: chunked array, take, bisect

## Versions

- **A** `abseil-014`: for each row the lengths of the parts are taken off until the row lies in one
- **B**: a binary search in the list of the first rows of all parts, for each row
- **C**: the same search without a branch
- **D** `netty-008`: the part of the last row is tried first, then the binary search
- **E** `netty-008`: the last part, then the next one, then the binary search
- **F** `duckdb-022`: a list says for every 256 rows in which part they begin; from there a few steps forward. Not if parts are added or removed all the time.
- **G**: the binary searches of eight rows run at once

## Go straight to

- size: about 4 parts; order: at random: **F** (`duckdb-022`). Gain over A 1.52-2.7x, B 2.5-3.4x, C 2.6-3.9x, D 2.2-3.3x, E 2.1-3.2x, G 2.3-3.6x.
  - If parts are added or removed all the time: **A** (`abseil-014`). Gain over B 1.17-1.62x, C 1.39-1.69x, D 1.13-1.43x, E 1.14-1.40x, G 1.31-1.49x.
- size: about 4 parts; order: rising, or runs of neighbours: **A** (`abseil-014`). Gain over B 1.61-1.94x, C 1.85-2.3x, D 1.05-1.26x, E 1.14-1.29x, F 1.08-1.25x, G 1.45-1.72x.
- size: 100 parts or more: **F** (`duckdb-022`). Gain over A 7.6-11x, B 2.7-11x, C 2.9-13x, D 1.00-11x, E 0.77-11x, G 1.71-12x. Slower than E in "200000 rows in 4938 parts, runs of 50" (compiled with AVX-512).
  - If parts are added or removed all the time: **E** (`netty-008`). Gain over A 0.96-9.2x, B 0.98-3.8x, C 1.02-4.5x, D 0.93-1.69x, G 0.85-3.8x. Slower than G in "4000000 rows in 4999 parts, at random" (compiled with AVX-512).
- Anything else: **E** (`netty-008`), the best over all measured cases without special needs. Gain over A 0.72-9.2x. Slower than A in "4000000 rows in 4 parts, at random" (compiled with AVX-512).

## Notes

- See the path `lists-of-rows-from-a-column-in-parts` if joining the parts into one piece is possible.
- Test the row numbers first. For a number behind the last row, A leaves the old value in the output, and the others use an index that is too large.
- The list of F held part numbers of 16 bits, so at most 65,536 parts. If many parts are shorter than 256 rows, it takes more steps.
