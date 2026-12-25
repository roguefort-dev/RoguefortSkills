# Windows that reach an output

Problem: Windows that overlap each write a piece of the output, and pieces at the same place are added up; for each output, find the windows that reach it.

Search words: overlap-add, transposed convolution, istft, tiles

## Versions

- **A**: every window is tested
- **B**: each place inside a window is tried: the place is subtracted and the remainder by the distance must be zero
- **C** `bevy-017`: the first and the last window are computed with two divisions for each output
- **D** `bevy-017`: the same two borders, moved on from one output to the next
- **E** `libvips-004`: turned round: the windows that touch the tile are computed once, and each adds its part to the outputs

## Go straight to

- size: any: **E** (`libvips-004`). Gain over A 79-105004x, B 1.76-48x, C 0.85-6.5x, D 0.78-4.2x. Slower than C in "1000 windows of 4, every 2 places" (compiled with AVX-512), D in "1000 windows of 4, every 2 places" (compiled with AVX-512).

## Notes

- E needs the outputs of a tile in memory that one thread owns. If each output is computed on its own, as in many kernels, take C.
