# Filter rows with borders

Problem: Filter an image along the rows; at the borders the kernel is cut off and divided by the sum of the weights in use.

Search words: convolution, clamp, interior

## Versions

- **A**: a border test for each tap of each pixel
- **B**: the range of taps that lie inside is worked out for each pixel, then a loop without tests
- **C** `highway-029`: one loop; an unsigned comparison tells whether a vector lies inside, else one pixel with tests. Needs AVX2.
- **D** `highway-029`: three loops: checked pixels, vectors without a test, checked pixels. Needs AVX2.
- **E** `ffmpeg-180`: the row is copied into a buffer with zeros at both ends, then vectors without tests; the borders are corrected afterwards. Needs AVX2.

## Go straight to

- size: rows shorter than a vector (about 5 pixels): **B**. Gain over A 0.97-2.5x, C 1.01-2.6x, D 0.96-2.5x, E 1.05-1.36x.
- size: rows of a few vectors, or less than ten times as long as the kernel: **E** (`ffmpeg-180`). Gain over A 3.6-9.3x, B 1.79-5.0x, C 1.42-2.4x, D 1.34-2.4x.
  - On a processor without AVX2: **B**. Gain over A 1.03-1.97x.
- size: rows at least 20 times as long as the kernel: **D** (`highway-029`). Gain over A 10-20x, B 10-20x, C 1.03-1.65x, E 1.10-1.86x.
  - On a processor without AVX2: **B**. Gain over A 1.00-1.78x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.97-2.5x.

## Notes

- See the path `filter-columns-with-borders` if the filter goes across the rows.
- The three loops also work with narrower vectors, or with a plain loop in the middle that the compiler vectorizes.
- Not exactly the same result: within rounding: some versions divide by the sum of the weights, others multiply by its reciprocal.
