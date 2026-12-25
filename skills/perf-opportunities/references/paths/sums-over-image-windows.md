# Sums over image windows

Problem: For every position in a picture of 8-bit pixels, add up the pixels of the window around it.

Search words: box filter, integral image, sliding window, box blur

## Versions

- **A**: for each position a loop over all pixels of its window
- **B** `brotli-017`: a table of 32 bits with the sum of all pixels above and to the left; each window from four entries. Takes more memory.
- **C** `x264-021`: sums along each line, added up down each column in 16 bits that may wrap; each window from two entries. Takes more memory.
- **D** `kfr-004`: one sum for each column, moved down by one line; then a sum that slides along them
- **E** `opencv-091`: all pixels of the window are added, but the size stands in the code as a constant, so that the compiler takes many windows at once
- **F** `opencv-018`: both passes in one, with the size in the code: down a narrow strip of columns, with the last line sums in registers; written with vector instructions. Not if the code cannot use vector instructions directly.
- **G** `libvips-059`: the sums of all columns are made anew for each line, then as many of them as the window is wide are added for each position; the size stands in the code

## Go straight to

- size: windows of 16 x 16:
  - Compiled for plain x86-64: **D** (`kfr-004`). Gain over A 68-80x, B 1.62-2.2x, C 1.29-1.44x, E 57-68x, F 1.41-1.63x, G 1.19-1.28x.
  - Compiled with AVX-512 allowed: **F** (`opencv-018`). Gain over A 167-210x, B 3.6-4.8x, C 3.0-3.6x, D 2.3x, E 120-152x, G 1.72-4.6x.
    - If the code cannot use vector instructions directly: **D** (`kfr-004`). Gain over A 72-91x, B 1.55-2.0x, C 1.32-1.54x, E 51-66x, G 0.74-1.96x. Slower than G in "640 x 360, sums of 16 x 16" (compiled with AVX-512).
- size: windows of 3 x 3 to 8 x 8: **F** (`opencv-018`). Gain over A 43-215x, B 2.9-32x, C 2.1-23x, D 1.57-16x, E 2.1-19x, G 0.96-20x.
  - If the code cannot use vector instructions directly: **G** (`libvips-059`). Gain over A 8.4-116x, B 1.32-13x, C 0.86-13x, D 0.68-8.4x, E 0.71-5.0x. Slower than C in "64 x 64, sums of 4 x 4" (compiled with AVX-512), D in "64 x 64, sums of 4 x 4" (compiled with AVX-512), E in "64 x 64, sums of 4 x 4" (compiled with AVX-512).
- Anything else: **G** (`libvips-059`), the best over all measured cases without special needs. Gain over A 8.4-121x.

## Notes

- See the path `mean-and-deviation-over-image-windows` if the squares are needed too.
- See the path `polynomial-fitted-to-each-window` if a curve is fitted to each window.
- See the path `sums-of-three-by-three-pixels` if the window is 3 x 3 or 5 x 5 only, also for floats.
- See the path `sums-of-listed-rectangles` if only some rectangles of different sizes are wanted.
- See the path `windows-made-of-shared-blocks` if a window is described by histograms of its blocks.
- 16 bits hold the sum of up to 257 pixels (a window of 16 x 16); take 32 bits for larger ones.
- With real numbers the errors of a sliding sum pile up: start it again from time to time (`kfr-004`). The tables of B and C lose digits as well.
- E, F and G add each window anew and do not slide, so their errors do not pile up. They need one function for each size.
- Written with plain loops, the strips of F took up to 5 times as long for 3 x 3.
- For windows larger than 16 x 16 nothing was timed. The work of D does not grow with the window, that of E, F and G does: take D there, with 32 bits.
