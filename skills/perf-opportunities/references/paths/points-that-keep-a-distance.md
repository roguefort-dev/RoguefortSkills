# Points that keep a distance

Problem: Go through a list of points in order and keep each one that lies no closer than d to a point kept before.

Search words: poisson disk, minimum distance, spatial hash, thinning

## Versions

- **A**: each new point is compared with the kept points one after the other, until one is too near
- **B**: x and y of the kept points stand in lists of their own, and 16 of them are compared before each test
- **C** `opencv-004`: an array of square cells with side d, each with a list of its kept points; the nine cells around the new point are searched. Not if the points lie in an area of unknown size, or spread very widely.
- **D** `opencv-004`: the same cells in a hash map
- **E**: an array of cells so small that each holds one kept point at most; the own cell and those around it are looked at. Not if the points lie in an area of unknown size, or spread very widely.
- **F** `opencv-004`: the array of cells with side d, but the point's own cell is searched first, then the four beside it, then the corners. Not if the points lie in an area of unknown size, or spread very widely.

## Go straight to

- size: about 30 points: **A**. Gain over B 1.20-1.27x, C 1.08-1.15x, D 6.9x, E 4.9-5.0x, F 1.03-1.12x.
- size: 3,000 points or more; hits: fewer than about 100 points are kept: **B**. Gain over A 2.6-3.0x, C 3.0x, D 4.9-5.3x, E 2.6-2.8x, F 1.11-1.18x.
- size: about 300 points; hits: 200 points or more are kept: **F** (`opencv-004`). Gain over A 4.5-7.4x, B 1.16-2.1x, C 1.02-1.08x, D 5.0-6.4x, E 1.90-4.9x.
  - If the points lie in an area of unknown size, or spread very widely: **B**. Gain over A 2.7-5.6x, D 2.8-4.9x.
- size: 3,000 points or more; hits: 700 points or more are kept: **F** (`opencv-004`). Gain over A 8.2-202x, B 2.4-53x, C 1.07-1.97x, D 2.7-5.3x, E 1.18-1.96x.
  - If the points lie in an area of unknown size, or spread very widely: **D** (`opencv-004`). Gain over A 2.5-40x, B 0.66-12x. Slower than B in "100000 points, 764 kept" (compiled with AVX-512).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.79-7.7x. Slower than A in "30 points, 29 kept" (compiled with AVX-512).

## Notes

- See the path `pairs-of-points-that-lie-close` if all pairs of near points are wanted and none is dropped.
- See the path `centres-far-from-each-other` if a fixed number of points is wanted, each as far as possible from the others.
- The points came in no order of place, as when they are sorted by strength.
- C, E and F work out the cell from the place: subtract the smallest x and y first, else points with negative numbers land in the wrong cell.
- C, E and F clear their array for each new list. With a wide area, a small d and few points that is most of the work.
- In E the side of a cell is d / 1.4143, and all cells up to two steps away belong to the search, the four corners too.
