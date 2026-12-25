# Layers switched off inside windows

Problem: Draw a picture row by row from four layers; two rectangles and the area outside them say which layers may be seen.

Search words: scanline, compositing, clip, tile renderer, sprite

## Versions

- **A**: the loop of each layer asks for each pixel in which rectangle it lies, and stores behind the test
- **B**: the same question, but the pixel is chosen and always stored
- **C** `melonds-030`: once for each row a byte for each pixel is made, with a bit for each layer; the loops test the bit
- **D** `snes9x-128`: the row is cut at the edges of the rectangles into at most five runs; each layer asks once for each run, not for each pixel, whether it may be seen

## Go straight to

- size: rows of a single pixel: **A**. Gain over B 0.89-1.13x, C 1.20-1.55x, D 1.57-2.6x. Slower than B in "rows of 1 pixels, 10% transparent, no windows" (compiled for plain x86-64).
- size: rows of 256 pixels or more; use: no rectangle is switched on: **D** (`snes9x-128`). Gain over A 0.93-51x, B 0.90-44x, C 0.99-1.52x.
- size: rows of about 256 pixels; use: layers are drawn inside and outside the rectangles: **C** (`melonds-030`). Gain over A 2.6-16x, B 2.8-18x, D 1.21-4.8x.
- size: rows of about 1,920 pixels; use: layers are drawn inside and outside the rectangles:
  - Compiled for plain x86-64: **D** (`snes9x-128`). Gain over A 17-34x, B 18-40x, C 1.35-1.50x.
  - Compiled with AVX-512 allowed: **C** (`melonds-030`). Gain over A 4.9-8.7x, B 5.9-11x, D 1.53-2.2x.
- size: rows of about 256 pixels; use: nothing is drawn outside the rectangles:
  - Compiled for plain x86-64: **D** (`snes9x-128`). Gain over A 4.8-6.8x, B 9.5-19x, C 1.30-1.51x.
  - Compiled with AVX-512 allowed: **C** (`melonds-030`). Gain over A 2.2-2.9x, B 2.9-4.8x, D 1.13-1.76x.
- size: rows of about 1,920 pixels; use: nothing is drawn outside the rectangles: **D** (`snes9x-128`). Gain over A 7.1-26x, B 9.8-81x, C 1.28-3.8x.
- Anything else: **C** (`melonds-030`), the best over all measured cases without special needs. Gain over A 0.64-34x. Slower than A in "rows of 1 pixels, 10% transparent, two windows, all layers off outside" (compiled for plain x86-64).

## Notes

- See the path `inner-loop-with-modes` if the settings are the same for the whole row.
- In all versions a pixel with the value 0 is transparent, and the layer drawn last wins.
- C and D: cut the rectangles to the width of the row first. A and B take any edges.
- The runs of D have few pixels if the rectangles are small. C does the same work for each pixel wherever the edges lie.
