# Mostly zero bytes times a small matrix

Problem: Multiply a vector that is mostly zero with a small matrix of bytes.

## Versions

- **A**: output after output over all inputs
- **B** `liquiddsp-069`: input after input, so the inner loop runs over neighbouring outputs
- **C** `rocksdb-131`: the same, blocks of zeros skipped a word at a time
- **D**: all blocks of 4 inputs multiplied, none skipped
- **E** `brotli-023`: a branch for each block that is zero
- **F** `croaring-034`: a mask of the blocks that are not zero, a table of positions
- **G** `jpegturbo-079` + `x264-092`: the mask, then a loop over its set bits
- **H** `stockfish-007`: the blocks noted while the inputs are clamped
- **I** `croaring-066`: the mask, then a compress instruction
- **J**: (order of the inputs) as it is
- **K** `stockfish-099`: (order of the inputs) inputs that are zero together put side by side
- **L** `stockfish-099` + `croaring-034`: inputs reordered, then the mask with a table

## Go straight to

- 80% zeros or more: **H** (`stockfish-007`). Faster than A 3.9-52x, B 7.9-24x, C 3.2-20x, D 1.41-4.2x, E 3.1-6.6x, F 1.06-1.27x, G 1.02-1.23x, I 0.95-1.07x.
- half zeros or fewer: **D** (as described above). Faster than A 2.2-15x, B 3.9-47x, C 4.2-46x, E 0.96-1.64x, F 1.02-1.12x, G 0.99-1.18x, H 0.97-1.08x, I 0.99-1.06x.
- zeros come in groups of inputs: **L** (`stockfish-099` + `croaring-034`). Faster than A 6.3-35x, B 11-27x, C 6.3-23x, D 1.72-2.9x, E 5.9-7.4x, F 1.23-1.5x, G 1.26-1.45x, H 1.1-1.38x, I 1.05-1.4x.

## Notes

- Zeros skipped one input at a time are close to C. If the code that makes the inputs cannot be changed, take F in place of H. The figures are for bytes.
- Reordering (`stockfish-099`) stacks with every way to skip blocks.
