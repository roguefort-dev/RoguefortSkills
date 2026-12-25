# Transformed difference of blocks

Problem: Add up the absolute values of the transformed difference (sums and differences in both directions) of one 8 x 8 block of bytes and another.

Search words: satd, hadamard, motion estimation, butterfly, encoder

## Versions

- **A**: the difference is stored, transformed along the rows and the columns with one number at a time, and then the absolute values are added
- **B** `x264-066`: two 16-bit numbers are carried in one 32-bit word through all sums and differences. Not if the blocks can differ by nearly the full range of a byte in most pixels.
- **C**: eight 16-bit lanes; the difference is stored in an array first and then loaded for the transform
- **D** `ffmpeg-108`: eight 16-bit lanes; the difference is made in registers, right before the first sums
- **E** `x264-053`: as C, but the last stage is not computed: twice the larger absolute value of each pair is added
- **F** `ffmpeg-108` + `x264-053`: both: the difference stays in registers, and the last stage is replaced by the larger absolute value

## Go straight to

- size: any: **F** (`ffmpeg-108` + `x264-053`). Gain over A 2.1-2.6x, B 1.63-1.81x, C 1.19-1.27x, D 1.08-1.17x, E 1.10-1.11x.

## Notes

- See the path `one-block-against-simple-guesses` if one block is compared with guesses that are flat, or equal in each row or column.
- See the path `transformed-differences-of-two-sizes` if the sums for 4 x 4 and for 8 x 8 are both needed.
- See the path `sum-over-a-sparse-block` if the block holds finished numbers, most of them zero.
- C to F use vector instructions of 16 bytes, which every x86-64 processor has. B needs none.
- In B the sums can run over 16 bits when the blocks are very different. The others were checked with blocks of only 0 and 255.
- F is right because |a + b| + |a - b| is twice the larger of |a| and |b|.
