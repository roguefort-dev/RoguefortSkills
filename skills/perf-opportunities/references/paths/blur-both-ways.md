# Blur both ways

Problem: Blur a picture of 8-bit pixels with a row of weights, first along the rows, then along the columns.

Search words: gaussian, convolution, separable, transpose

## Versions

- **A**: for each pixel the loop over the weights tests whether it leaves the picture; the second pass walks down each column
- **B** `dav1d-025`: pixels near the border have a loop with tests, the middle has none; the second pass still walks down each column
- **C** `snes9x-158`: each row or column is copied into a line with filled ends, filtered there without tests and written back
- **D** `snes9x-158`: the same, but the first pass writes its rows as columns, so that both passes read along rows
- **E** `snes9x-158` + `fftw-029`: the same, 16 rows at a time are turned in small squares
- **F** `libvips-059`: the second pass takes whole rows: for each weight it adds weight times row to a line of sums
- **G** `libvips-059` + `dav1d-061`: the same, and only as many rows of the first pass are kept as there are weights

## Go straight to

- size: any: **F** (`libvips-059`). Gain over A 6.4-29x, B 4.4-20x, C 1.42-4.2x, D 1.44-4.1x, E 1.27-3.8x, G 1.00-1.67x.

## Notes

- See the path `row-filter-with-mirrored-ends` if only one row is filtered and its ends are mirrored.
- See the path `very-wide-blur` if the window is so wide that its weights are the cost.
- See the path `sums-of-three-by-three-pixels` if all weights are equal and the window is 3 x 3 or 5 x 5.
- The sums fit into 16 bits only if the weights are not negative and add up to 256 at most.
- G needs a few rows of extra memory, F a whole picture.
