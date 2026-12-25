# Threads on a wide or square product

Problem: Share out a matrix product among 8 waiting threads.

Search words: gemm, matrix multiply, blas, load balance

## Versions

- **A**: each thread gets a strip of rows of the result
- **B**: each thread gets a strip of columns of the result
- **C** `ppsspp-121`: strips across the longer side of the result
- **D** `openblas-078`: a grid of pieces, with the pair of factors of the number of threads that gives the smallest sum of sides

## Go straight to

- shape: one side of the result is 8 times as long as the other or more: **C** (`ppsspp-121`). Gain over A 0.99-3.2x, B 0.98-4.0x, D 1.00-1.01x.
- shape: a square result of 384 rows with 256 steps, or of 1,536 rows: **D** (`openblas-078`). Gain over A 1.16-1.65x, B 0.97-1.20x, C 1.15-1.65x.
- Anything else: **D** (`openblas-078`), the best over all measured cases without special needs. Gain over A 0.98-3.2x.

## Notes

- See the path `wide-matrix-packed-in-slices` if the time goes into packing, or the product runs on one thread.
- Where one side is much longer, the best grid is the same cut as the strips across the longer side.
- For square results strips of columns and the grid were close to each other. The grid needs no knowledge of the shape beforehand. With 384 rows and only 64 steps this held in the plain build alone.
- Each thread copied its parts of both factors to a buffer of its own. The matrices were stored by rows.
