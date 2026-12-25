# Undo a very strong lens curve

Problem: Solve x * (1 + k * x * x) = y for every y of a list, with one k above 0 and k * y * y of up to 36.

Search words: cubic equation, newton, distortion, fixed iterations

## Versions

- **A** `faiss-010`: steps of Newton from x = y, until a step is smaller than a limit
- **B** `ffmpeg-021` + `faiss-010`: the same, but the first x comes from a short formula of y and k
- **C** `ffmpeg-021` + `faiss-010`: the same with eight numbers in step; all eight go on until the slowest is done
- **D** `ffmpeg-021`: the same first x, then always five steps and no test
- **E**: the closed formula with a square root and a cube root of the library
- **F** `libvips-033`: a table with 1,025 solutions over the range of y, and a straight line between two of them. Not if k or the range of y changes too often for a table. Not exact.

## Go straight to

- size: any: **F** (`libvips-033`). Gain over A 22-36x, B 19-31x, C 3.4-5.3x, D 1.67-3.3x, E 10-16x.
  - If k or the range of y changes too often for a table: **D** (`ffmpeg-021`). Gain over A 6.8-21x, B 5.9-18x, C 1.05-3.1x, E 3.1-9.5x.

## Notes

- See the path `undo-a-lens-curve` if k * y * y stays below 0.8: three steps are enough there.
- Rounds of x = y / (1 + k * x * x) do not settle here, and three steps from the formula were off by up to 0.008.
- The time to make the table is not in the figures. A y outside its range must be tested for.
- Five steps were enough up to 36. Look at the error again for a stronger curve.
- Not exactly the same result: within 2.5 millionths for F, tested by putting x back into the formula with y of up to 3, and 0.00001 millionths for the others.
