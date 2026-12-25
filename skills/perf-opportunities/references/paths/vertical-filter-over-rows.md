# Vertical filter over rows

Problem: Compute each 8-bit pixel of a line as the weighted sum of the pixels above and below it.

Search words: convolution, deblocking, fixed point

## Versions

- **A**: pixel by pixel: all taps of one pixel, then the next
- **B** `cmsisdsp-007`: eight neighbouring pixels at once, tap by tap
- **C** `libvips-059`: tap by tap over a whole line of sums
- **D** `libvips-059`: tap by tap over a block of 64 pixels, then the next block
- **E** `ffmpeg-176` + `libvips-059`: two lines at a time: their pixels are interleaved, and one instruction multiplies pairs and adds them. Not if a weight does not fit into 16 bits.
- **F** `libvips-060` + `libvips-059`: weights with 6 bits behind the point and sums of 16 bits; a test at the start decides whether they are good enough. Not exact.
- **G** `libvips-059` + `ffmpeg-114`: the same blocks, but the rounding is the start value of the sums and is not added at the end

## Go straight to

- size: 4 or 7 taps, or a line of 250 pixels: **F** (`libvips-060` + `libvips-059`). Gain over A 10-46x, B 2.1-6.1x, C 2.6-5.5x, D 1.53-2.3x, E 1.06-1.25x, G 1.53-2.2x.
  - If the result must be exact: **E** (`ffmpeg-176` + `libvips-059`). Gain over A 8.6-38x, B 1.76-5.1x, C 2.3-4.9x, D 1.31-1.92x, G 1.31-1.81x.
    - If a weight does not fit into 16 bits: **D** (`libvips-059`). Gain over A 6.1-21x, B 1.19-2.8x, C 1.38-2.9x, G 0.94-1.01x.
- size: 16 taps and lines of 4,096 pixels:
  - Compiled for plain x86-64: **D** (`libvips-059`). Gain over A 26-28x, B 3.1-3.4x, C 2.0-2.1x, E 1.43-1.75x, F 1.38-1.62x, G 0.99-1.00x.
  - Compiled with AVX-512 allowed: **F** (`libvips-060` + `libvips-059`). Gain over A 54-105x, B 5.4-10x, C 0.87-2.6x, D 1.29-1.54x, E 0.98-1.04x, G 1.20-1.50x. Slower than C in "16 taps, 4096 wide, in cache" (compiled with AVX-512).
    - If the result must be exact: **E** (`ffmpeg-176` + `libvips-059`). Gain over A 52-108x, B 5.2-10x, C 0.83-2.7x, D 1.24-1.57x, G 1.15-1.53x. Slower than C in "16 taps, 4096 wide, in cache" (compiled with AVX-512).
      - If a weight does not fit into 16 bits: **D** (`libvips-059`). Gain over A 42-68x, B 4.2-6.5x, C 0.67-1.69x, G 0.93-0.97x. Slower than C in "16 taps, 4096 wide, in cache" (compiled with AVX-512).
- Anything else: **D** (`libvips-059`), the best over all measured cases without special needs. Gain over A 6.1-68x.

## Notes

- See the path `short-filter-over-an-array` if the filter goes along the line.
- The last pixels of a line go through a block that overlaps the one before.
- The narrow sums must not run over: the weights without their signs, added up and multiplied by 255, must stay below 32,768.
- The rounding as the start value of the sums gained a little with AVX-512 allowed and nothing in the plain build. Do the work of one tap in a function of its own that gets the sums and the pixels as two references: written straight into the loop, the compiler tested at each tap whether they overlap and kept the sums in memory, which was by far slower.
- Not exactly the same result: within 2 steps for each tap: the version with narrow weights rounds, all others give the same pixels.
