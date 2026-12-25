# Windows made of shared blocks

Problem: Give every window of a picture a score that is made from the histograms of its overlapping blocks.

Search words: hog, sliding window, histogram of gradients, block cache

## Versions

- **A**: each window makes the histograms of all its blocks
- **B** `opencv-039`: a block is made when it is first asked for and kept in a ring of as many rows of blocks as a window is high; each window copies its blocks together
- **C** `opencv-039`: the same ring, and the blocks are read where they are
- **D**: all blocks of the picture are made first
- **E**: histograms of the small cells that the blocks share are made first, and four of them are added for each block. Not if a pixel counts differently in each block, by its place in the block.

## Go straight to

- shape: windows that share blocks: **E**. Gain over A 5.2-42x, B 1.83-3.2x, C 1.77-3.2x, D 1.85-3.3x.
  - If a pixel counts differently in each block, by its place in the block: **C** (`opencv-039`). Gain over A 1.71-21x, B 1.01-1.09x, D 1.00-1.08x.
- shape: windows so far apart that they share no block: **E**. Gain over A 1.24-1.26x, B 1.25-1.28x, C 1.23-1.25x, D 3.4-3.5x.
  - If a pixel counts differently in each block, by its place in the block: **A**. Gain over B 1.01x, C 0.99-1.00x, D 2.7-2.8x.
- Anything else: **C** (`opencv-039`), the best over all measured cases without special needs. Gain over A 1.00-21x.

## Notes

- See the path `sums-over-image-windows` if the score is a plain sum over the window.
- Measured with windows of 4 x 8 blocks, blocks of 16 x 16 pixels that lie 8 pixels apart, and cells of 8 x 8 pixels.
- All steps must be whole multiples of the cell. With weights by the place in the block, or shares given to neighbouring cells, E gives another result.
- On several threads each one needs its own ring.
- Not exactly the same result: within rounding: E adds in another order; the same if the sizes of the gradients are whole numbers.
