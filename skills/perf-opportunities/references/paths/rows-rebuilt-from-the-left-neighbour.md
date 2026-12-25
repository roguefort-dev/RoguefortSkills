# Rows rebuilt from the left neighbour

Problem: Rebuild every sample of a row from the one to its left, for many rows that do not depend on each other.

Search words: png, transpose, predictor

## Versions

- **A**: row by row
- **B**: four rows at once, as four plain chains side by side
- **C** `ffmpeg-190`: eight rows are turned as a whole into a buffer, computed as vectors, and turned back
- **D** `ffmpeg-190`: the same in blocks of 8 x 8 that stay in registers
- **E** `ffmpeg-190`: the same with two such blocks at once, for 16 rows. Needs AVX2.
- **F** `ffmpeg-174`: eight rows at once; the eight samples of a column are loaded and stored one by one. Needs AVX2.
- **G** `ffmpeg-148`: row by row, with the sums inside a register made by shifts and additions. Needs AVX2.

## Go straight to

- size: fewer than 8 rows; use: a plain sum: **G** (`ffmpeg-148`). Gain over A 2.6-2.9x, B 2.6-2.9x, C 2.8-3.0x, D 2.7-2.9x, E 2.7-2.9x, F 2.6-2.9x.
  - On a processor without AVX2: **A**. Gain over B 0.98x, C 1.06x, D 1.02x.
- size: fewer than 8 rows; use: a step with limits or more work: **A**. Gain over B 0.89-1.01x, C 0.97-1.05x, D 0.97-1.01x, E 0.95-1.01x, F 0.97-1.00x. Slower than B in "sum with limits, 64 x 5: ns per sample" (compiled for plain x86-64).
- size: many rows; use: a plain sum, or a sum with limits: **D** (`ffmpeg-190`). Gain over A 2.3-11x, B 2.4-9.7x, C 1.32-1.69x, E 1.05-1.16x, F 2.0-2.6x, G 0.82-1.24x. Slower than G in "plain sum, 64 x 64: ns per sample" (compiled with AVX-512).
- size: many rows; use: a longer step, such as a smoothed sum with limits: **E** (`ffmpeg-190`). Gain over A 12-14x, B 5.7-11x, C 1.79-1.89x, D 1.31-1.35x, F 1.80-1.91x.
  - On a processor without AVX2: **D** (`ffmpeg-190`). Gain over A 9.2-10x, B 8.0-8.5x, C 1.41-1.43x.
- Anything else: **D** (`ffmpeg-190`), the best over all measured cases without special needs. Gain over A 0.98-11x.

## Notes

- G only works for a plain sum that wraps around.
- C, D and F do the rows left over from groups of 8 one by one, E those left over from groups of 16, so with fewer rows they are the same as A. "Many rows" were 64.
- The times hold a copy of the block, which is the same for all.
