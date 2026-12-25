# Escape time picture

Problem: For every point of a picture count the rounds of a small loop until the point leaves a circle.

Search words: mandelbrot, escape time

## Versions

- **A**: one point after the other
- **B**: rows of 8 lanes; masks for the lanes that leave are kept and merged at the end. Needs AVX2.
- **C** `ispc-037`: lanes that leave are cleared from the live mask at once. Needs AVX2.
- **D** `ispc-037` + `ispc-038`: the same, and the values of dead lanes are no longer kept by a blend. Needs AVX2.
- **E** `ispc-037` + `ispc-038` + `ispc-042`: the same with tiles of 4 x 2 points instead of rows. Needs AVX2.
- **F** `ispc-037` + `ispc-038` + `simdjson-071`: rows, two registers of lanes in each step. Needs AVX2.
- **G** `ispc-037` + `ispc-038` + `ispc-042` + `simdjson-071`: tiles, two registers of lanes in each step. Needs AVX2.
- **H** `ispc-037` + `ispc-038` + `embree-045`: rows; the last live lane goes on in a scalar loop. Needs AVX2.
- **I** `ispc-037` + `ispc-038` + `embree-045`: rows; the last two live lanes go on in a scalar loop. Needs AVX2.
- **J**: a lane that is done gets the next point of the picture at once. Needs AVX2.
- **K**: the same as soon as three lanes are done. Needs AVX2.

## Go straight to

- rate: many points take many rounds: **F** (`ispc-037` + `ispc-038` + `simdjson-071`). Gain over A 4.4-11x, B 1.77-2.8x, C 1.82-2.7x, D 1.55-1.70x, E 1.43-1.69x, G 0.88-1.03x, H 1.52-1.62x, I 1.64-2.1x, J 1.41-3.4x, K 1.32-3.1x. Slower than G in "whole set: ns per point" (compiled with AVX-512).
  - On a processor without AVX2: **A**.
- rate: all points leave after a few rounds: **D** (`ispc-037` + `ispc-038`). Gain over A 6.0-6.1x, B 1.25-1.31x, C 1.15-1.18x, E 1.08-1.10x, F 1.00-1.01x, G 1.06-1.07x, H 0.91-0.96x, I 0.93-0.96x, J 16-17x, K 15-16x.
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Fused multiply-add changes the rounding, and with it the count of points near the edge.
- Rows and tiles need a picture whose sides are multiples of them, or a loop for the rest.
