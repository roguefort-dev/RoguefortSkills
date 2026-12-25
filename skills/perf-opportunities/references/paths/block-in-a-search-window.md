# Block in a search window

Problem: Find the first position with the smallest sum of absolute differences for a block of 16 x 16 samples in a search window.

Search words: motion estimation, sad, block matching

## Versions

- **A**: one position at a time, all 16 rows, each row by one instruction
- **B**: the same, with a test against the best after 8 rows
- **C** `x264-001`: the difference of the two block sums is tested first; if it is not below the best, the position is skipped. Not if the sums of all boxes of the reference picture are not stored.
- **D** `x264-001`: the same with the sums of the four quarters. Not if the sums of all boxes of the reference picture are not stored.
- **E** `x264-065`: four neighbouring positions for each load of a row of the block
- **F**: sums for 8 neighbouring positions at once, then a test for each of them. Needs AVX2.
- **G** `eigen-080`: 8 positions at once, the smallest of them by one instruction; its place is looked for only if it is better. Needs AVX2.
- **H** `x264-038` + `x264-067`: 8 positions at once, all complete; cost and position are joined in one number and only minima are kept. Needs AVX2.
- **I** `svtav1-049`: 8 positions at once; after 8 rows the group is dropped if its smallest sum is not below the best. Needs AVX2.
- **J** `x264-001`: difference of the block sums for 8 positions at once; the group is skipped if none is below the best. Not if the sums of all boxes of the reference picture are not stored. Needs AVX2.
- **K** `x264-001`: the same with the sums of the four quarters. Not if the sums of all boxes of the reference picture are not stored. Needs AVX2.

## Go straight to

- shape: a flat or a very noisy picture: **J** (`x264-001`). Gain over A 1.67-3.5x, B 1.96-4.0x, C 2.3-2.6x, D 2.7-3.5x, E 1.50-4.2x, F 1.18-2.4x, G 1.04-1.97x, H 1.03-2.1x, I 1.00-2.0x, K 0.91-1.09x.
  - If the sums of all boxes of the reference picture are not stored: **G** (`eigen-080`). Gain over A 1.54-1.78x, B 1.89-2.3x, E 1.41-2.1x, F 1.10-1.20x, H 0.97-1.06x, I 0.92-1.07x.
    - On a processor without AVX2: **A**. Gain over B 1.11-1.32x, E 1.15-1.24x.
- shape: a smooth picture or one with clear detail: **K** (`x264-001`). Gain over A 2.8-8.0x, B 2.7-5.1x, C 2.7-4.8x, D 2.9-4.7x, E 2.6-9.3x, F 1.96-5.5x, G 1.79-4.4x, H 1.82-4.7x, I 1.42-2.8x, J 1.39-2.3x.
  - If the sums of all boxes of the reference picture are not stored: **I** (`svtav1-049`). Gain over A 1.89-3.0x, B 1.65-1.91x, E 1.86-3.4x, F 1.33-1.96x, G 1.19-1.69x, H 1.24-1.76x.
    - On a processor without AVX2: **B**. Gain over A 1.19-1.74x, E 1.32-2.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `search-windows-that-overlap` if there are several windows that overlap.
- See the path `last-columns-of-a-wide-search` if the positions are settled and only the columns behind the last full vector are slow.
- The sums of all boxes are made once for each reference picture: they pay if many blocks are looked for in it.
- Start with the cost at a predicted place as the limit: every version with a test gains from it.
- Sums of 16 x 16 bytes just fit into 16 bits: larger blocks or wider samples need wider lanes.
- H keeps the position in 16 bits: the window may have up to 65,536 positions.
- The versions with 8 positions at once read one byte more in each row than the blocks need: leave room at the right edge. The number of positions in a row must be a multiple of 8, and of 4 for E.
