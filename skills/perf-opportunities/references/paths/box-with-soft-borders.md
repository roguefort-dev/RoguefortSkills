# Box with soft borders

Problem: Fill a box whose borders lie between pixels: each pixel gets the number of its 4 x 4 parts that the box covers.

Search words: coverage, anti-aliasing, msaa, rasterizer

## Versions

- **A**: 16 points are tested for each pixel
- **B**: each quarter row is added along its length, with a part at both ends
- **C** `skia-006`: the cover of each column is worked out once and multiplied by the number of quarter rows
- **D** `skia-006` + `kfr-007`: the same, but the middle of a row is filled with one value and only its ends pixel by pixel
- **E** `skia-006` + `pcsx2-235`: the first full row is made, all others are copies of it

## Go straight to

- size: a few pixels each way: **B**. Gain over A 3.1x, C 1.06-1.17x, D 1.92-2.0x, E 1.40-1.51x.
- shape: narrow and high, a few pixels wide: **C** (`skia-006`). Gain over A 14x, B 2.4-2.8x, D 2.7-2.8x, E 1.31-1.40x.
- size: from a dozen pixels each way: **E** (`skia-006` + `pcsx2-235`). Gain over A 29-779x, B 2.4-6.6x, C 1.11-2.9x, D 0.86-2.8x. Slower than D in "box of 1000 x 700 pixels, ns per box" (compiled with AVX-512).
- Anything else: **E** (`skia-006` + `pcsx2-235`), the best over all measured cases without special needs. Gain over A 2.1-779x.

## Notes

- Leave out an empty box first: all versions but A expect at least one quarter each way.
