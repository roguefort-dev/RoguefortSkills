# Weights of four corners

Problem: Take a pixel at a place between four pixels of a turned or scaled picture, in whole numbers.

Search words: bilinear interpolation, texture sampling, affine

## Versions

- **A**: for each pixel four products of x, y and their complements; then one weighted sum for each channel
- **B** `libvips-049`: one product x * y; the other three weights come from it by subtraction
- **C** `snes9x-093`: the four weights are read from a table with an entry for each pair of positions
- **D**: for each channel two mixtures along the line, then one down
- **E** `skia-072`: the same three mixtures, each written as a + (b - a) * x
- **F** `ffmpeg-284`: a test whether the pixel is hit exactly; if so, it is copied, else as in A

## Go straight to

- hits: hardly any place lies exactly on a pixel (turned); shape: positions in 1/32 of a pixel, or 3 or 4 channels: **E** (`skia-072`). Gain over A 1.00-1.62x, B 0.95-1.62x, C 0.95-1.56x, D 1.02-1.62x, F 1.04-1.63x.
- hits: every pixel or every fourth lies exactly on one (whole steps, factor 1.5): **F** (`ffmpeg-284`). Gain over A 1.44-4.9x, B 1.44-4.5x, C 1.27-4.6x, D 1.44-4.9x, E 0.89-4.8x. Slower than E in "factor 1.5 along lines, 4 channels, 4096 x 4096" (compiled with AVX-512).
- hits: hardly any place lies exactly on a pixel (turned); shape: positions in 1/256 of a pixel, 1 channel:
  - Compiled for plain x86-64: **E** (`skia-072`). Gain over A 1.38-1.39x, B 1.30-1.31x, C 1.09-1.16x, D 1.38-1.39x.
  - Compiled with AVX-512 allowed: **C** (`snes9x-093`). Gain over A 2.1x, B 1.88-1.90x, D 2.1x, E 1.47-1.48x.
- Anything else: **E** (`skia-072`), the best over all measured cases without special needs. Gain over A 0.98-1.62x.

## Notes

- See the path `smooth-filter-inside-an-average` if each sample comes from 4 x 4 pixels.
- The table of C has 8 KB with 32 x 32 positions and 1 MB with 256 x 256. What the large one costs the rest of a program by filling the cache was not measured.
- A and D took the same time nearly everywhere. The differences in E need a sign.
- F was measured with positions in 1/32 only.
- B keeps the full products. If they are shifted down first, the weights are rounded differently.
- Real numbers differ in the last digits between A, B and E.
