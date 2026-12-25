# Codes of cells along a row

Problem: Compare the eight corners of each cell of a grid with a limit; the answers make a code of 8 bits that picks the case in a table.

Search words: marching cubes, isosurface, voxel

## Versions

- **A**: a loop reads and compares all eight corners for each cell
- **B**: the eight corners are put into two vectors of four, each compared at once
- **C** `meshopt-027`: the four corners that are shared with the last cell are moved over by a shift; four tests in a loop give the new ones
- **D** `meshopt-027`: the same shift; the four new numbers are put into one vector with plain loads and compared at once
- **E** `netty-104`: a first loop over the row gives each place its half of the code, a second loop joins neighbours

## Go straight to

- size: about 16 places on a side: **D** (`meshopt-027`). Gain over A 1.16-1.42x, B 1.00-1.22x, C 1.03-4.4x, E 0.99-1.06x.
- size: 64 places on a side or more: **D** (`meshopt-027`). Gain over A 1.18-1.62x, B 1.03-1.33x, C 1.00-6.8x, E 0.88-1.32x. Slower than E in "64 places on a side, noise" (compiled with AVX-512).
- Anything else: **D** (`meshopt-027`), the best over all measured cases without special needs. Gain over A 1.16-1.62x.

## Notes

- In the build with AVX-512 the compiler turned the four tests of C into a gather instruction, which made C the slowest version. Look at the machine code if the tests stand in a loop.
- In the build with AVX-512, E was a little faster than D on grids of 64 places or more; in the plain build it was slower.
- The carried half must be made anew at the start of each row.
