# Glow of spots on a row

Problem: Add soft spots with the shape of a bell curve to a row of samples.

Search words: gaussian, exponential, recurrence, brush

## Versions

- **A**: the exponential of the library for each sample of the row
- **B** `libjxl-008`: the same, but only up to the distance at which the spot is too weak to be seen. Not exact.
- **C** `kfr-027`: eight lanes that step by a factor which itself changes by a constant factor, set anew every 64 samples. Not exact.
- **D** `libvips-033`: a table of the curve, two entries are mixed. Not exact.
- **E** `ffmpeg-013`: the curve is computed at every fourth sample and mixed in between; narrow spots as in A. Not exact.
- **F** `libjxl-008` + `kfr-027`: the distance of B with the lanes of C. Not exact.
- **G** `libjxl-008` + `libvips-033`: the distance of B with the table of D. Not exact.
- **H** `libjxl-008` + `ffmpeg-013`: the distance of B with the coarse steps of E. Not exact.
- **I**: a short polynomial for the exponential, written so that the compiler makes lanes. Not exact.
- **J** `libjxl-008`: the distance of B with the polynomial of I. Not exact.

## Go straight to

- size: spots narrower than the row: **J** (`libjxl-008`). Gain over A 30-1002x, B 1.85-7.2x, C 25-1239x, D 6.6-186x, E 11-1002x, F 2.4-5.3x, G 1.79-8.5x, H 1.86-3.2x, I 1.74-38x.
  - If the result must be exact: **A**.
- size: spots wider than the row: **I**. Gain over A 6.6-8.8x, B 6.6-8.6x, C 3.4-6.2x, D 7.2-9.6x, E 2.6-3.1x, F 3.5-6.2x, G 7.4-10x, H 2.8-3.3x, J 1.13-1.16x.
  - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `soft-spots-around-random-points` if the spots stand at random points of a grid and one place is asked at a time.
- The distance leaves out up to 1/512 of each spot. With many weak spots on one place the errors add up.
- All loops were compiled for AVX2 in both builds.
- Work out the distance from the weight without its sign, or spots with a negative weight are left out.
- Not exactly the same result: within 1/512 for each spot.
