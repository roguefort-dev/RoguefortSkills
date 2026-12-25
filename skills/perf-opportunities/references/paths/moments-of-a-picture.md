# Moments of a picture

Problem: Add up p * x^a * y^b over all pixels p of a picture of bytes, for the ten pairs a, b with a + b up to 3.

Search words: image moments, centroid, power sums, orientation

## Versions

- **A**: a pass over the picture for each sum, with the power function
- **B** `opencv-079`: one pass; the powers of x and y are multiplied once for each pixel and used for all ten sums, in 64-bit floats
- **C**: four sums for each row (p, p * x, p * x^2, p * x^3) in 64-bit whole numbers; the powers of y are multiplied in after the row
- **D** `opencv-076`: the same for each row, but in pieces of 32 pixels that count x from their own start, in 32 bits; each piece is moved to its place
- **E** `opencv-076`: the same with tiles of 32 x 32 pixels that count x and y from their own corner
- **F**: the same as C, written with vector instructions: every product takes the lower 32 bits of both sides. Not if the code cannot use vector instructions directly.
- **G** `opencv-076`: the same as D, written with vector instructions: one that multiplies 16-bit numbers and adds neighbours. Not if the code cannot use vector instructions directly.
- **H** `opencv-076`: the same as E, with these instructions. Not if the code cannot use vector instructions directly.

## Go straight to

- size: rows of about 20 pixels: **F**. Gain over A 134-232x, B 5.0x, C 1.04-1.97x, D 2.8-3.5x, E 2.7-2.9x, G 1.89-2.4x, H 1.68-2.1x.
  - If the code cannot use vector instructions directly: **C**. Gain over A 68-223x, B 2.6-4.8x, D 1.44-3.3x, E 1.36-2.8x.
- size: 512 x 512 or larger: **G** (`opencv-076`). Gain over A 486-926x, B 18-20x, C 1.52-5.9x, D 2.7-3.8x, E 4.5-5.9x, F 1.61-2.7x, H 1.13-1.40x.
  - If the code cannot use vector instructions directly:
    - Compiled for plain x86-64: **D** (`opencv-076`). Gain over A 130-131x, B 4.9-5.0x, C 1.54x, E 1.54-1.55x.
    - Compiled with AVX-512 allowed: **C**. Gain over A 584-599x, B 12-13x, D 1.72-1.77x, E 2.9-3.0x.
- size: rows of about 100 pixels:
  - Compiled for plain x86-64: **G** (`opencv-076`). Gain over A 231x, B 8.7x, C 2.8x, D 3.0x, E 3.5x, F 1.30x, H 1.08x.
    - If the code cannot use vector instructions directly: **C**. Gain over A 81x, B 3.1x, D 1.06x, E 1.23x.
  - Compiled with AVX-512 allowed: **C**. Gain over A 489x, B 10x, D 2.8x, E 3.4x, F 1.01x, G 1.24x, H 1.58x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 68-599x.

## Notes

- The 64-bit sums of C to H hold for bytes up to about 3,000 x 3,000 pixels. For larger pictures keep the sums with x^3 and y^3 in floats, or in 128 bits.
- F takes rows of up to 4,096 pixels: beyond that p * x^2 does not fit into 32 bits.
- Not exactly the same result: within rounding once a sum passes 2^53, where A and B lose the last digits; the same below.
