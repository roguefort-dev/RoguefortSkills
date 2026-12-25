# Kernels for two directions

Problem: Predict a block along a slant from the column at its left, when a kernel for the row above exists already.

Search words: intra prediction, transpose, directional

## Versions

- **A**: a plain loop over all samples, with place and weight computed for each
- **B** `svtav1-067`: the kernel for the other direction writes into a temporary block, which is then transposed. Not if the processor has no SSSE3.
- **C** `ffmpeg-163`: a kernel of its own: places and weights of 8 columns are made once, then each row is one load, one byte shuffle and one product. Not if the processor has no SSSE3.

## Go straight to

- size: blocks of 8 x 8: **C** (`ffmpeg-163`). Gain over A 3.4-4.8x, B 0.95-1.27x.
  - If the processor has no SSSE3: **A**.
- size: blocks of 16 x 16 or more: **B** (`svtav1-067`). Gain over A 3.1-14x, C 0.94-1.21x.
  - If the processor has no SSSE3: **A**.
- use: the size of the machine code counts (fewest bytes): **B** (`svtav1-067`). Gain over A 5.6-19x, C 4.1-9.5x.
  - If the processor has no SSSE3: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- C reads up to 14 bytes behind the last sample that it needs. The slants were at most 45 degrees; for steep ones one load of 16 bytes may not hold all neighbours of 8 columns.
