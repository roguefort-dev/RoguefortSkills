# Sums over image windows

Problem: For every position in a picture of 8-bit pixels, add up the pixels of the window around it.

Search words: box filter, integral image, sliding window, box blur

## Versions

- **A**: for each position a loop over all pixels of its window
- **B** `brotli-017`: a table of 32 bits with the sum of all pixels above and to the left; each window from four entries. Takes more memory.
- **C** `x264-021`: sums along each line, added up down each column in 16 bits that may wrap; each window from two entries. Takes more memory.
- **D** `kfr-004`: one sum for each column, moved down by one line; then a sum that slides along them

## Go straight to

- size: any: **D** (`kfr-004`). Gain over A 8.1-93x, B 1.06-2.1x, C 0.87-1.46x. Slower than C in "640 x 360, sums of 4 x 4" (compiled for plain x86-64).

## Notes

- See the path `mean-and-deviation-over-image-windows` if the squares are needed too.
- See the path `polynomial-fitted-to-each-window` if a curve is fitted to each window.
- 16 bits hold the sum of up to 257 pixels (a window of 16 x 16); take 32 bits for larger ones.
- With real numbers the errors of a sliding sum pile up: start it again from time to time (`kfr-004`). The tables of B and C lose digits as well.
