# Sums of three by three pixels

Problem: For every position in a picture of bytes or floats, add up the 3 x 3 or 5 x 5 pixels around it; the size is fixed in the code.

Search words: box filter, stencil, separable, blur

## Versions

- **A**: one pass along the rows into a picture between, then one down the columns
- **B** `dav1d-061`: the same, but only the last 3 (or 5) rows between are kept, in a ring
- **C** `kfr-004`: one sum for each column that moves down by a row, then one sum that slides along them
- **D** `libvips-059`: for each row the sums of all columns are made anew, then 3 (or 5) of them are added for each pixel
- **E** `opencv-018`: both passes in one: down a narrow strip of columns, with the last row sums in registers; written with vector instructions. Not if the code cannot use vector instructions directly.
- **F** `opencv-091`: all 9 (or 25) pixels are added for each position
- **G** `opencv-018`: such strips for 3 x 3, two rows at a time, which share the sum of the two rows in the middle. Not if the code cannot use vector instructions directly.
- **H** `libvips-059`: the same as D, written with vector instructions; the last vector of a row overlaps the one before. Not if the code cannot use vector instructions directly.

## Go straight to

- shape: 3 x 3 floats; size: larger than the cache (3840 x 2160 or more): **F** (`opencv-091`). Gain over A 1.34-1.62x, B 1.05-1.17x, C 4.4-5.5x, D 1.01-1.16x, E 1.08-1.70x, G 1.10-1.68x, H 1.02-1.16x.
- shape: 3 x 3 bytes, or 3 x 3 floats in a picture of up to 1920 x 1080: **G** (`opencv-018`). Gain over A 1.34-3.7x, B 1.27-4.2x, C 6.4-16x, D 1.05-3.6x, E 0.99-1.15x, F 1.88-6.3x, H 0.98-3.0x.
  - If the code cannot use vector instructions directly: **D** (`libvips-059`). Gain over A 0.90-2.2x, B 0.96-1.30x, C 4.0-11x, F 1.33-1.87x.
- shape: 5 x 5: **E** (`opencv-018`). Gain over A 1.26-2.0x, B 1.30-2.0x, C 3.8-8.8x, D 1.24-1.56x, F 3.2-4.7x, H 1.24-1.42x.
  - If the code cannot use vector instructions directly: **D** (`libvips-059`). Gain over A 1.01-1.30x, B 1.02-1.29x, C 3.0-6.9x, F 2.5-3.8x.
- Anything else: **D** (`libvips-059`), the best over all measured cases without special needs. Gain over A 0.90-2.2x.

## Notes

- See the path `sums-over-image-windows` if the window is larger or its size is known only at run time.
- See the path `blur-both-ways` if the pixels have weights.
- See the path `three-steps-over-a-picture` if more steps over the picture follow.
- The sums of bytes are kept in 16 bits.
- C moves its sums by adding and subtracting: with floats the errors pile up, and each result waits for the one before.
- Written with plain loops, the strips of E and G took up to 7 times as long for 3 x 3 bytes, and were slower than D. Measure, or write the few vector instructions yourself.
- 5 x 5 was timed in pictures of 640 x 480 only.
- With 3 x 3 floats in pictures larger than the cache F came before D in every run, but by no more than two runs of one version differ. Take the one that is easier to write.
- Not exactly the same result: within rounding for floats, the same for whole numbers.
