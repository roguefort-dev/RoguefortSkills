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

- shape: up to about 64 rows, a multiple of 8: **E** (`opus-089`). Gain over A 1.45-3.8x, B 1.00-1.67x, C 1.02-1.67x, D 0.77-1.84x. Slower than D in "8 x 8 stored by columns" (compiled for plain x86-64).
- shape: up to about 64 rows, not a multiple of 8: **B**. Gain over A 1.48-2.1x, C 1.35-1.65x, D 1.68-2.3x, E 1.63-2.2x, F 0.91-4.3x, G 1.01-3.8x.
- shape: hundreds of rows or more, one column: **A**. Gain over B 1.01-1.02x, C 1.00-1.18x, D 1.13-1.83x, E 1.00-1.12x.
- shape: hundreds of rows or more, several columns; size: a matrix of up to 1 MB, or more than about 4,000 rows: **B**. Gain over A 1.17-1.74x, C 0.99-1.14x, D 0.93-6.5x, E 0.91-1.94x.
- shape: hundreds to about 4,000 rows, many columns; size: a matrix of 2 MB or more:
  - Compiled for plain x86-64: **B**. Gain over A 1.02-1.50x, C 0.97-1.07x, D 1.19-4.2x, E 1.14-2.8x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 0.94-1.20x, C 0.91-1.24x, D 1.45-6.4x, E 1.04-2.2x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.83-2.5x. Slower than A in "2048 x 2048 stored by columns" (compiled with AVX-512).

## Notes

- See the path `matrix-by-one-vector` if the matrix is stored by rows.
- See the path `output-with-gaps` if the items of the output lie a fixed step apart in memory.
- Without masked loads the mask is a copy through a small buffer, and it brings nothing.
- D and E go from column to column. If the number of rows is a power of two such as 1,024 or 2,048, all columns fall into the same few places of the cache, and D takes several times as long as with 2,000 rows. A few unused rows at the end of each column avoid this.
- With a single column A and B run the same steps.
- Not exactly the same result: within rounding.
