# Few filled cells of a grid

Problem: Keep records for the cells of a grid of which only some hold anything.

Search words: spatial hash, sparse grid, voxel

## Versions

- **A**: a record of 32 bytes in every cell
- **B** `mold-058`: a 4-byte number in every cell, 0 for none; the records stand close together in a list of their own
- **C** `meshopt-084`: one byte in every cell with the place within its row, and a start number for each row. Not if cells are added after the table was made.
- **D** `tantivy-066`: a bit for every cell and a running count for each 64 cells; both together give the place of the record. Not if cells are added after the table was made.
- **E**: a hash map from cell to record

## Go straight to

- use: fill, then visit neighbours; rate: 1 to 2% of the cells filled: **D** (`tantivy-066`). Gain over A 2.4-8.5x, B 0.82-3.2x, C 2.1-3.9x, E 1.45-3.2x. Slower than B in "64 x 64 x 64 cells, about 1% filled: fill, add neighbours" (compiled for plain x86-64).
  - If cells are added after the table was made: **B** (`mold-058`). Gain over A 1.88-4.4x, E 0.61-2.1x. Slower than E in "128 x 128 x 128 cells, about 1% filled: fill, add neighbours" (compiled with AVX-512).
- use: fill, then visit neighbours; rate: 10 to 20% filled: **D** (`tantivy-066`). Gain over A 0.99-1.70x, B 1.02-2.2x, C 0.93-1.58x, E 2.3-3.8x.
  - If cells are added after the table was made: **A**. Gain over B 1.03-1.27x, E 2.0-2.8x.
- use: fill, then visit neighbours; rate: 30% or more filled: **A**. Gain over B 1.28-1.93x, C 1.21-1.44x, D 1.10-1.71x, E 2.9-4.7x.
- use: ask for any cells: **B** (`mold-058`). Gain over A 1.06-5.4x, C 0.85-1.17x, D 0.86-1.43x, E 2.2-4.9x. Slower than C in "64 x 64 x 64 cells, about 1% filled: ask for any cells" (compiled with AVX-512), D in "128 x 128 x 128 cells, about 1% filled: ask for any cells" (compiled with AVX-512).
- use: ask only for filled cells: **A**. Gain over B 1.18-1.76x, C 0.78-1.84x, D 0.81-4.1x, E 1.51-3.0x. Slower than C in "128 x 128 x 128 cells, about 20% filled: ask for filled cells" (compiled with AVX-512), D in "128 x 128 x 128 cells, about 20% filled: ask for filled cells" (compiled with AVX-512).
- use: memory (fewest KB): **D** (`tantivy-066`). Gain over A 2.3-58x, B 1.39-7.9x, C 1.06-2.5x, E 1.16-2.5x.
  - If cells are added after the table was made: **E**. Gain over A 1.56-50x, B 0.64-6.8x. Slower than B in "16 x 16 x 16 cells, about 30% filled" (compiled for plain x86-64).
- Anything else: **B** (`mold-058`), the best over all measured cases without special needs. Gain over A 0.52-5.4x. Slower than A in "64 x 64 x 64 cells, about 60% filled: fill, add neighbours" (compiled with AVX-512).

## Notes

- See the path `equal-records-stored-once` if most cells hold something and many records are equal.
- C holds at most 255 filled cells in a row.
- A cell that is added later moves the records behind it, in C those of its row and all later rows, in D all behind it.
