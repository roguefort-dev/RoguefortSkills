# Mask with many zeros

Problem: Filter a picture of 8-bit pixels with a mask of whole weights, many of which are zero.

Search words: convolution, sparse, kernel

## Versions

- **A**: for each pixel two loops over all places of the mask
- **B** `duckstation-155`: for each pixel a loop over a list of the weights that are not zero
- **C** `duckstation-155`: the same list, four weights at a time in separate sums
- **D** `libvips-059`: the loop over the places of the mask is outside, a block of 64 pixels inside; zeros are not left out
- **E** `duckstation-155` + `libvips-059`: the loop over the weights that are not zero is outside, a block of 64 pixels inside

## Go straight to

- shape: a third or more of the weights are zero: **E** (`duckstation-155` + `libvips-059`). Gain over A 4.9-136x, B 4.5-24x, C 3.7-22x, D 1.43-5.6x.
- shape: no weight is zero: **D** (`libvips-059`). Gain over A 10-32x, B 5.7-15x, C 4.4-13x, E 1.00x.
- Anything else: **E** (`duckstation-155` + `libvips-059`), the best over all measured cases without special needs. Gain over A 4.9-136x.

## Notes

- In D and E the weights must fit 16 bits, in all versions the sums 32 bits.
