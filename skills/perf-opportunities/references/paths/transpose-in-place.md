# Transpose in place

Problem: Swap the rows and columns of a square matrix of 32-bit numbers in its own memory.

Search words: cache blocking, recursive, tile

## Versions

- **A**: the numbers above and below the diagonal are swapped one by one, row after row
- **B** `kfr-014`: the matrix is cut into tiles of 8 x 8, and the numbers of two tiles are swapped one by one
- **C** `kfr-014`: tiles of 8 x 8 are turned in vector registers, two tiles at a time
- **D** `fftw-029`: tiles of 32 x 32, with the numbers swapped one by one
- **E** `fftw-005` + `kfr-014`: the longer side is halved until a part has at most 32 rows; these parts are turned in vector registers
- **F** `fftw-029`: tiles of 32 x 32: one is copied to a small buffer, the other one takes its place, and the buffer is written to the other place

## Go straight to

- size: any; shape: the rows do not begin near a multiple of 4 KB apart: **C** (`kfr-014`). Gain over A 1.08-11x, B 1.42-4.1x, D 1.42-3.9x, E 0.99-1.87x, F 1.30-6.2x.
- size: 1,024 rows or more; shape: the rows begin a multiple of 4 KB apart, or a few bytes more: **F** (`fftw-029`). Gain over A 2.2-24x, B 3.2-9.5x, C 1.58-3.3x, D 3.2-14x, E 1.78-3.1x.
- Anything else: **C** (`kfr-014`), the best over all measured cases without special needs. Gain over A 0.66-11x. Slower than A in "4096 rows, eigen one spare item per row" (compiled for plain x86-64).

## Notes

- See the path `rectangle-turned-in-place` if the matrix is not square.
- See the path `rotate-image-by-90-degrees` if a picture is turned by 90 degrees into another place.
- Rows that begin a multiple of 4 KB apart compete for the same few places in the cache. If you choose the memory yourself, give each row about 100 spare numbers (`dav1d-058`): then C was the fastest with 1,024 and 4,096 rows too, and faster than F without spare numbers. One spare number is not enough: A gains much from it, but F gets slower.
- C and E use vectors of 32 bytes in a build that allows them, else of 16 bytes.
- The distance of the rows decides, not their number: 1,024 rows with 100 spare numbers took about as long for each number as 1,000 or 1,500 rows.
