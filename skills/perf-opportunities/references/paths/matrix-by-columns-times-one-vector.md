# Matrix by columns times one vector

Problem: Multiply a matrix that is stored by columns by one vector.

Search words: gemv, axpy, matrix vector

## Versions

- **A**: one column at a time is added to the result
- **B**: four columns at a time are added to the result
- **C**: four columns at a time, in slices of 32 rows
- **D** `opus-089`: 16 results stay in registers over all columns, then the next 16
- **E** `opus-089`: 32 or 64 results stay in registers over 128 columns, then the next rows; then the next 128 columns
- **F** `opus-089` + `cmsisdsp-025` + `pcsx2-262`: the same; the last rows go under a mask, read from a table of ones and zeros with a sliding start
- **G** `opus-089` + `cmsisdsp-025` + `pcsx2-262`: 16 results over all columns; the last rows go under a mask

## Go straight to

- size: up to about 64 rows, a multiple of 8: **E** (`opus-089`). Gain over A 1.54-3.6x, B 0.77-1.67x, C 1.02-1.64x, D 0.85-1.60x. Slower than B in "8 x 8 stored by columns" (compiled with AVX-512), D in "8 x 8 stored by columns" (compiled for plain x86-64).
- size: up to about 64 rows, not a multiple of 8: **B**. Gain over A 1.48-2.2x, C 1.34-1.60x, D 1.64-2.3x, E 1.61-2.1x, F 1.03-3.7x, G 0.99-3.6x.
- size: hundreds of rows or more:
  - Compiled for plain x86-64: **B**. Gain over A 1.04-1.52x, C 0.97-1.09x, D 1.20-4.2x, E 1.14-2.7x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.05-1.19x, C 1.02-1.23x, D 1.44-6.3x, E 1.04-2.1x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.84-2.9x. Slower than A in "2048 x 2048 stored by columns" (compiled with AVX-512).

## Notes

- See the path `matrix-by-one-vector` if the matrix is stored by rows.
- See the path `output-with-gaps` if the items of the output lie a fixed step apart in memory.
- Without masked loads the mask is a copy through a small buffer, and it brings nothing.
- D and E go from column to column. If the number of rows is a power of two such as 2,048, all columns fall into the same few places of the cache, and D takes two to four times as long as with 2,000 rows. A few unused rows at the end of each column avoid this.
- Not exactly the same result: within rounding.
