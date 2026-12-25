# Undo a lens curve

Problem: Solve x * (1 + k * x * x) = y for every y of a list, with one k above 0 and k * y * y of at most 0.8 (a weak or strong lens curve).

Search words: radial distortion, undistort, newton, cubic equation

## Versions

- **A**: ten rounds of x = y / (1 + k * x * x), number by number. Not exact.
- **B**: the same, eight numbers in step. Not exact.
- **C** `faiss-010`: steps of Newton from x = y, until a step is smaller than a limit
- **D** `ffmpeg-021` + `faiss-010`: the same, but the first x comes from a short formula of y and k that is near the solution
- **E** `ffmpeg-021` + `faiss-010`: the same with eight numbers in step; all eight go on until the slowest is done
- **F** `ffmpeg-021`: the same first x, then always three steps and no test
- **G**: the closed formula with a square root and a cube root of the library
- **H** `libvips-033`: a table with 1,025 solutions over the range of y, and a straight line between two of them. Not if k or the range of y changes too often for a table. Not exact.

## Go straight to

- size: any: **H** (`libvips-033`). Gain over A 2.0-3.4x, B 2.2-2.7x, C 7.9-21x, D 6.4-13x, E 1.83-2.6x, F 1.02-1.81x, G 9.8-17x.
  - If k or the range of y changes too often for a table: **F** (`ffmpeg-021`). Gain over A 1.89-3.2x, B 1.46-2.2x, C 4.7-20x, D 3.7-12x, E 1.08-2.4x, G 5.7-15x.

## Notes

- See the path `undo-a-very-strong-lens-curve` if k * y * y can be larger than 0.8.
- See the path `cube-root-of-doubles` for the cube root in G.
- The first x of D to F: y / (1 + 0.75 * k * y * y / (1 + 0.6 * k * y * y)).
- The time to make the table is not in the figures. A y outside its range must be tested for.
- With a k below 0 there can be several solutions or none; nothing was tested there.
- In the build with AVX-512 H was only a few percent faster than F, which needs no table and has the smaller error.
- Not exactly the same result: within 0.2 millionths for H, tested by putting x back into the formula with y of up to 1.5, and far below that for C to G; A and B are off by up to 0.003 where k * y * y is near 0.8.
