# Rotate image by 90 degrees

Problem: Turn an image by 90 degrees.

Search words: transpose, tile, cache blocking, rotation

## Versions

- **A**: line by line, with an inner loop over the bytes of each pixel
- **B** `duckdb-102`: line by line, each pixel copied as one unit of fixed size
- **C** `libvips-043` + `duckdb-102`: in squares of 128 x 128 pixels
- **D** `libvips-043` + `duckdb-102`: in squares of 32 x 32 pixels
- **E** `fftw-029`: each square of 32 x 32 is copied to a small buffer line by line and written from there
- **F** `fftw-005`: the longer side is halved again and again down to 32 pixels
- **G** `cmsisdsp-039`: 4 x 4 pixels are turned in four registers, line by line over the whole image
- **H** `cmsisdsp-039` + `libvips-043`: the same inside squares of 32 x 32 pixels

## Go straight to

- shape: pixels of 4 bytes; size: up to 1,920 x 1,080, sides that are no large power of two: **G** (`cmsisdsp-039`). Gain over A 3.6-18x, B 2.0-3.8x, C 1.99-3.9x, D 2.5-4.1x, E 2.2-4.8x, F 2.2-4.6x, H 1.06-1.52x.
- shape: pixels of 4 bytes; size: 4,096 x 4,096: **H** (`cmsisdsp-039` + `libvips-043`). Gain over A 7.7-8.3x, B 8.8-11x, C 4.7x, D 2.6-3.0x, E 1.17-1.26x, F 2.1-2.8x, G 2.0-2.2x.
- shape: pixels of 1 or 3 bytes; size: 4,096 x 4,096: **E** (`fftw-029`). Gain over A 4.3-15x, B 3.9-16x, C 2.7-9.0x, D 2.2-5.6x, F 2.1-4.8x.
- shape: pixels of 1 byte; size: 1,920 x 1,080:
  - Compiled for plain x86-64: **C** (`libvips-043` + `duckdb-102`). Gain over A 2.9x, B 1.53x, D 1.52x, E 1.33x, F 1.11x.
  - Compiled with AVX-512 allowed: **E** (`fftw-029`). Gain over A 3.7x, B 1.69x, C 1.15x, D 1.29x, F 1.25x.
- shape: pixels of 1 or 3 bytes; size: a small image, or 3 bytes at 1,920 x 1,080: **B** (`duckdb-102`). Gain over A 3.0-5.3x, C 1.20-1.35x, D 1.34-2.1x, E 1.11-1.80x, F 1.11-1.37x.
- Anything else: **E** (`fftw-029`), the best over all measured cases without special needs. Gain over A 1.62-15x.

## Notes

- See the path `bytes-of-numbers-in-streams` if the bytes of each number go to separate streams.
- See the path `transpose-in-place` if a square matrix is turned over its diagonal in its own memory.
- See the path `smooth-pixels-of-a-turned-picture` if the angle is no quarter turn.
- With sides of 4,096 pixels the lines of a column lie a power of two apart and push each other out of the cache; the buffer of E avoids that.
- G and H work on pixels of 4 bytes. The rest of the width and height that does not fill 4 pixels is copied one by one.
- For pixels of 1 byte at 1,920 x 1,080, compiled for plain x86-64, C and F are nearly equal.
