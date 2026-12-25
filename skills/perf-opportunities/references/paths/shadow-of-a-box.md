# Shadow of a box

Problem: Draw the soft shadow of a box: a filled box of one colour, blurred by the mean over a window of 2r + 1 pixels each way.

Search words: box blur, rounded rectangle, nine-patch, separable

## Versions

- **A** `ffmpeg-015`: the box is filled into an empty picture, then one pass along the rows and one along the columns add up the whole window for each pixel
- **B** `x264-021`: the same two passes, each with a running sum: add the pixel that enters the window, subtract the one that leaves
- **C** `skia-013`: no picture is blurred: one profile for each axis, and each pixel is a product of two profile values
- **D** `skia-013` + `pcsx2-235`: the same, but rows that are equal are copied from the first of them
- **E** `skia-039`: a shadow of the smallest box that has all corners is made, then its corners are copied and its edges and middle stretched
- **F** `skia-039`: the same, but the small shadow is kept for the next box with this radius. Not if the radius changes from one box to the next.

## Go straight to

- shape: a box narrower than 2r + 1 pixels and much higher: **D** (`skia-013` + `pcsx2-235`). Gain over A 49-81x, B 7.7-11x, C 1.11-2.3x, E 7.7-11x, F 7.7-11x.
- shape: a box of 2r + 1 pixels or more each way; size: up to 60 x 50 pixels: **F** (`skia-039`). Gain over A 21-88x, B 7.9-13x, C 1.05-4.3x, D 1.19-3.8x, E 3.0-10x.
  - If the radius changes from one box to the next:
    - Compiled for plain x86-64: **D** (`skia-013` + `pcsx2-235`). Gain over A 11-23x, B 3.4-3.9x, C 1.13-1.33x, E 1.52-2.6x.
    - Compiled with AVX-512 allowed: **C** (`skia-013`). Gain over A 27-67x, B 8.0-9.1x, D 0.94-1.13x, E 2.9-6.9x.
- shape: a box of 2r + 1 pixels or more each way; size: 400 x 300 pixels and more: **F** (`skia-039`). Gain over A 123-743x, B 35-73x, C 3.1-24x, D 1.36-5.0x, E 1.14-2.3x.
  - If the radius changes from one box to the next: **E** (`skia-039`). Gain over A 108-327x, B 25-36x, C 2.2-12x, D 0.85-2.2x. Slower than D in "box of 700 x 500, r 20, ns per pixel" (compiled with AVX-512).
- Anything else: **D** (`skia-013` + `pcsx2-235`), the best over all measured cases without special needs. Gain over A 11-256x.

## Notes

- C to F hold only for a full box of one colour that is parallel to the axes. A and B blur any picture.
- E and F take the way of B if the box is narrower or lower than 2r + 1 pixels. There D is the way to go for a high box, in which most rows are equal; a low and wide box has few equal rows, so D should be hardly faster than C (not measured).
- A, B, C and D divide by the size of the window. Compilers use no wide registers for a division by a number known at run time: multiply by its inverse and check all sums once.
- In F the first box with a new radius still costs as much as in E.
