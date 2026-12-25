# Filter columns with borders

Problem: Filter an image across the rows; at the top and bottom the kernel is cut off and divided by the sum of the weights in use.

Search words: clamp, convolution, reciprocal

## Versions

- **A**: a border test for each tap of each pixel
- **B**: the same test, but for groups of 8 pixels. Needs AVX2.
- **C** `astcenc-101`: the range of taps and the factor are worked out once for each row, then 8 pixels at a time through all taps. Needs AVX2.
- **D** `libvips-059`: one tap after the other is added to a block of 256 pixels
- **E** `jpegturbo-065`: a list of pointers to the rows inside the image, then 8 pixels at a time through the list. Needs AVX2.

## Go straight to

- size: rows of up to about 256 pixels, or kernels of about 5 taps: **C** (`astcenc-101`). Gain over A 14-30x, B 1.66-2.7x, D 1.00-3.0x, E 0.89-1.73x. Slower than E in "across the rows, 5 taps, 256 x 64: ns per pixel" (compiled with AVX-512).
  - On a processor without AVX2: **D** (`libvips-059`). Gain over A 6.0-14x.
- size: rows of thousands of pixels and kernels of about 17 taps: **D** (`libvips-059`). Gain over A 34-63x, B 2.9-5.6x, C 1.31-2.4x, E 1.69-3.3x.
- Anything else: **D** (`libvips-059`), the best over all measured cases without special needs. Gain over A 5.1-63x.

## Notes

- See the path `filter-rows-with-borders` if the filter goes along the rows.
- Not exactly the same result: within rounding: some versions divide by the sum of the weights, others multiply by its reciprocal.
