# Mean and deviation over image windows

Problem: For every position in a picture of 8-bit pixels, find the mean and the standard deviation of the window around it.

Search words: integral image, variance, running sum, box filter

## Versions

- **A**: for each position a loop over all pixels of its window, values and squares added
- **B** `dav1d-005`: both sums slide along the line: the column that leaves is subtracted, the one that enters added
- **C** `brotli-017`: a table with the sums of values and squares above and to the left; each window from four entries. Takes more memory.
- **D** `kfr-004`: two sums for each column, moved down by one line; then two sums that slide along them

## Go straight to

- size: any: **D** (`kfr-004`). Gain over A 4.3-230x, B 2.2-27x, C 0.97-1.37x.

## Notes

- See the path `sums-over-image-windows` if only the sum is needed.
- The sums are whole numbers, so all versions give the same floats; with real numbers they differ by rounding.
- 32 bits hold the squares of up to 66,000 pixels in a window.
