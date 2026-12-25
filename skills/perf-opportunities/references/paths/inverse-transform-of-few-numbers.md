# Inverse transform of few numbers

Problem: Run the inverse cosine transform of blocks when the place of the last number that is not zero is known, and most blocks hold only a few.

Search words: idct, dc only, end of block, sparse, dav1d

## Versions

- **A**: both passes over the whole block
- **B** `ffmpeg-277`: a block with only the corner number is filled with one value, all others get the whole transform
- **C** `ffmpeg-289`: both passes stop behind the last row and column that can hold a number
- **D** `ffmpeg-277` + `ffmpeg-289`: the fill for a corner number, short passes for the others
- **E** `ffmpeg-277` + `ffmpeg-289`: the same, but only three sizes of passes, a quarter, a half and all, each a kernel with constant loop counts
- **F** `jpegturbo-082`: each row is tested for zeros before its products
- **G** `jpegturbo-052` + `ffmpeg-289`: few numbers: each adds its share to the output of the first pass; many numbers: short passes

## Go straight to

- shape: only the corner number: **B** (`ffmpeg-277`). Gain over A 11-168x, C 3.6-19x, D 0.95-1.34x, E 1.00-1.73x, F 13-25x, G 3.6-9.7x.
- shape: up to 4 numbers, or a tenth of the block; size: 8 x 8: **E** (`ffmpeg-277` + `ffmpeg-289`). Gain over A 2.7-3.5x, B 2.3-2.8x, C 1.35-2.0x, D 1.27-1.63x, F 1.71-4.1x, G 1.10-1.34x.
- shape: up to 4 numbers, or a tenth of the block; size: 16 x 16 or 32 x 32: **G** (`jpegturbo-052` + `ffmpeg-289`). Gain over A 2.0-14x, B 1.95-11x, C 1.30-2.0x, D 1.27-1.59x, E 0.99-3.2x, F 1.25-3.3x.
- shape: numbers anywhere in the block: **C** (`ffmpeg-289`). Gain over A 0.95-1.20x, B 0.93-1.24x, D 0.93-1.04x, E 0.89-1.09x, F 0.98-2.2x, G 0.90-1.02x. Slower than E in "8 x 8, anything: ns per block" (compiled for plain x86-64), G in "32 x 32, anything: ns per block" (compiled for plain x86-64).
- shape: a mixture as in a video, half of the blocks with a corner number only: **E** (`ffmpeg-277` + `ffmpeg-289`). Gain over A 3.3-3.6x, B 1.52-1.61x, C 1.03-2.3x, D 0.86-1.25x, F 1.06-4.2x, G 0.84-1.54x. Slower than D in "32 x 32, a mix: ns per block" (compiled for plain x86-64), G in "32 x 32, a mix: ns per block" (compiled for plain x86-64).
- Anything else: **E** (`ffmpeg-277` + `ffmpeg-289`), the best over all measured cases without special needs. Gain over A 1.07-168x.

## Notes

- See the path `factor-for-each-coefficient` for the step before, which multiplies each number with its factor.
- See the path `map-of-a-sparse-block` if the block becomes a map of absolute values, a sum or a copy, without a transform.
- The fill must round twice, as the two passes do, or it differs by one in some blocks.
- The given place must lie at or behind the last number that is not zero. If it is too small, B to E and G drop numbers; A and F do not use it.
