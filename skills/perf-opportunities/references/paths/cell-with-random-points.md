# Cell with random points

Problem: For a place in space find the distance to the nearest random point, one point in each of the 27 cells around it.

Search words: hash function, square root, noise, worley noise, voronoi

## Versions

- **A**: three hashes give the three coordinates of a point; a square root for each distance
- **B** `liquiddsp-047`: three hashes; squared distances are compared, one root at the end
- **C** `jemalloc-010`: one mixing step gives all three coordinates; a root for each distance. Not if the pattern must stay as it is.
- **D** `jemalloc-010` + `liquiddsp-047`: one mixing step, and one root at the end. Not if the pattern must stay as it is.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **D** (`jemalloc-010` + `liquiddsp-047`). Gain over A 3.4x, B 3.3x, C 1.12x.
    - If the pattern must stay as it is: **A**. Gain over B 0.96x.
  - Compiled with AVX-512 allowed: **C** (`jemalloc-010`). Gain over A 2.2x, B 2.0x, D 0.93x.
    - If the pattern must stay as it is: **A**. Gain over B 0.94x.

## Notes

- See the path `soft-spots-around-random-points` if the points have spots of limited radius that are added up.
- See the path `two-smallest-of-a-few-numbers` if the distances to the two nearest points are wanted.
- Not exactly the same result: within the pattern: C and D take other random points of the same quality.
