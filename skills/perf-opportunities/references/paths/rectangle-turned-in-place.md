# Rectangle turned in place

Problem: Swap the rows and columns of a matrix of 32-bit numbers that is not square, with the result in the same memory.

Search words: cycle, transpose, permutation, non-square

## Versions

- **A**: the result is written to a second matrix, item by item, and copied back. Takes more memory.
- **B** `fftw-029`: the same in tiles of 16 x 16. Takes more memory.
- **C** `kfr-014`: the same in blocks of 64 rows and 8 columns, with 8 x 8 numbers turned in vector registers. Takes more memory.
- **D** `kfr-044`: each number goes to its new place, and the one that stood there is moved next; one bit for each number says that it is done
- **E** `fftw-006` + `kfr-014`: the matrix is cut into squares along its longer side, these are turned in place, and then whole rows of the squares are moved. Not if neither side is a multiple of the other.

## Go straight to

- size: about 1,000 numbers: **C** (`kfr-014`). Gain over A 4.7-5.7x, B 4.7-5.9x, D 16-19x, E 4.6-5.5x.
  - If memory is tight: **E** (`fftw-006` + `kfr-014`). Gain over D 3.5-3.6x.
    - If neither side is a multiple of the other: **D** (`kfr-044`).
- size: 256 x 1,024 or 1,024 x 256: **E** (`fftw-006` + `kfr-014`). Gain over A 9.0-51x, B 3.4-27x, C 1.58-3.1x, D 11-14x.
  - If neither side is a multiple of the other: **C** (`kfr-014`). Gain over A 3.5-26x, B 1.31-14x, D 4.1-6.7x.
    - If memory is tight: **D** (`kfr-044`).
- size: 2,048 x 1,024: **C** (`kfr-014`). Gain over A 13x, B 7.0-7.4x, D 4.1x, E 1.63-1.67x.
  - If memory is tight: **E** (`fftw-006` + `kfr-014`). Gain over D 2.5x.
    - If neither side is a multiple of the other: **D** (`kfr-044`).
- Anything else: **D** (`kfr-044`), the best over all measured cases without special needs. Gain over A 0.29-3.9x. Slower than A in "64 x 16 in place" (compiled with AVX-512).

## Notes

- See the path `transpose-in-place` if the matrix is square.
- A, B and C need room for a second matrix of the same size; it was kept from call to call. D needs one bit for each number, and E a flag and room for one row of a square.
- All sides were multiples of 8. For other sides C needs a plain loop for the rest.
- The time of D at 2,048 x 1,024 differed by up to twice between two runs. It was never the fastest.
