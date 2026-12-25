# Half sample errors around a block

Problem: Compare a block of a picture with the four places half a sample to the left, right, above and below in another picture; each half sample is the rounded mean of two neighbours.

Search words: half-pel, motion estimation, sad, subpixel

## Versions

- **A**: four passes over the block, one for each place
- **B** `x264-065`: one pass; each row of the block is loaded once and used for all four sums
- **C** `svtav1-128`: one pass; the mean below a row is kept as the mean above the next one, and the rows shifted by one sample are shared too
- **D** `svtav1-128` + `highway-075`: the same, and the shifted rows are cut out of one large load
- **E** `x264-026`: the means of the whole picture were made ahead; four plain comparisons against them. Takes more memory.

## Go straight to

- size: blocks of 16 x 16: **C** (`svtav1-128`). Gain over A 1.38-1.72x, B 0.98-1.04x, D 1.09-1.12x, E 1.03-1.20x.
- size: blocks of 64 x 64: **C** (`svtav1-128`). Gain over A 1.52-1.79x, B 1.04-1.13x, E 1.02-1.20x.
- Anything else: **C** (`svtav1-128`), the best over all measured cases without special needs. Gain over A 1.38-1.79x.

## Notes

- All versions here use AVX2.
- The time to make the means of the picture is not in the measured time of E, so E is worse than it looks. It also reads from three pictures where the others read from two, and that costs more than the means it saves, unless the same few blocks are compared again and again.
- D is a form for blocks of 16 columns only; with 64 columns C was measured in its place.
- All versions read one sample past each side of the place, so the picture needs an edge. D loads 32 samples of each row, so its edge on the right must be wider.
