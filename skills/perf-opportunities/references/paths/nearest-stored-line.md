# Nearest stored line

Problem: Find the stored line (a point and a direction) that fits a small group of points best.

Search words: codebook, least squares, endpoint

## Versions

- **A**: the full error for all lines
- **B**: the directions are compared with the main direction of the points; the full error only for the best ones. Not exact.
- **C**: the same, with more room for lines that look a little worse. Not exact.
- **D** `meshopt-042`: a cheap lower bound first; the full error only if the bound is below the best so far
- **E** `meshopt-042` + `embree-004`: all bounds first; the lines are taken from the smallest bound on, until a bound is not below the best
- **F** `speexdsp-005`: all bounds first; the full error only for the eight smallest. Not exact.

## Go straight to

- size: any: **D** (`meshopt-042`). Gain over A 9.1-19x, B 5.5-19x, C 8.7-19x, E 0.65-1.12x, F 0.86-1.23x. Slower than E in "256 lines, points near a line: ns per line" (compiled for plain x86-64), F in "256 lines, a wide cloud: ns per line" (compiled for plain x86-64).

## Notes

- See the path `candidates-with-lower-bounds` if the candidates are not lines.
- See the path `pattern-with-the-best-fit` if the candidates are ways to split one block into two groups.
- See the path `best-of-a-list-by-a-costly-score` if there is no lower bound and a slightly worse choice is allowed.
- The bound must never be larger than the true error, rounding included, or the best line can be lost.
- The middle, the products and the main direction of the points are worked out before; that time is not in the numbers.
- The version with the eight smallest bounds needs at least eight lines.
- Not exactly the same result: within the error of the fit: versions that leave lines out by an estimate can take a slightly worse one; the others can differ only between lines with the same error.
