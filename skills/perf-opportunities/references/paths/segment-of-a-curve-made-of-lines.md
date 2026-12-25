# Segment of a curve made of lines

Problem: Find the piece of a curve made of straight lines that a number falls into, and compute the value there.

Search words: interpolation, piecewise, tone curve

## Versions

- **A**: the thresholds are compared one after the other
- **B** `golang-072`: a grid of equal cells, each at most half as wide as the smallest gap; a cell gives the first possible piece, and two comparisons correct it. Not if the smallest gap between thresholds is far below the average gap, which makes the table large.
- **C** `tantivy-052`: all thresholds that are not larger are counted, with no early end
- **D** `highway-036` + `tantivy-052`: the same in groups of 8, the last group filled up with NaN; it stops after the first group that is not full
- **E**: a binary search without branches
- **F** `pebble-013`: the piece of the last number is tested first, then a binary search
- **G** `meshopt-020`: the piece is guessed as if all gaps were equal, then steps to the left or right

## Go straight to

- size: 3 thresholds; order: each number independent of the last: **D** (`highway-036` + `tantivy-052`). Gain over A 1.72-6.1x, B 1.88-5.3x, C 1.05-2.4x, E 0.94-1.68x, F 2.5-9.9x, G 2.9-10x.
- size: 15 thresholds; order: each number independent of the last: **E**. Gain over A 2.7-5.0x, B 0.97-1.65x, C 1.09-1.59x, D 0.69-2.4x, F 3.4-4.8x, G 1.92-6.5x. Slower than D in "15 thresholds, mostly near the low end" (compiled with AVX-512).
- size: 15 or 63 thresholds; order: each number near the last: **F** (`pebble-013`). Gain over A 1.78-11x, B 1.02-3.3x, C 2.1-3.7x, D 0.84-4.8x, E 1.73-3.0x, G 2.0-9.9x. Slower than D in "15 thresholds, a slow signal" (compiled with AVX-512).
- size: 63 thresholds; order: each number independent of the last: **B** (`golang-072`). Gain over A 3.0-7.6x, C 1.30-2.1x, D 2.0-4.9x, E 1.04-1.68x, F 2.9-4.4x, G 2.7-8.1x.
  - If the smallest gap between thresholds is far below the average gap, which makes the table large: **E**. Gain over A 2.5-5.5x, C 1.25x, D 1.70-3.2x, F 2.5-3.0x, G 2.3-5.0x.
- size: 1,023 thresholds; order: each number independent of the last: **B** (`golang-072`). Gain over A 13-54x, C 7.7-23x, D 5.6-28x, E 1.71-3.1x, F 4.0-7.3x, G 3.6-42x.
  - If the smallest gap between thresholds is far below the average gap, which makes the table large: **E**. Gain over A 5.4-29x, C 4.4-7.3x, D 2.6-13x, F 2.3-2.6x, G 1.93-19x.
- size: 1,023 thresholds; order: each number near the last: **B** (`golang-072`). Gain over A 38-68x, C 8.4-23x, D 12-35x, E 1.84-3.2x, F 1.79-4.7x, G 2.5-57x.
  - If the smallest gap between thresholds is far below the average gap, which makes the table large: **E**. Gain over A 15-31x, C 4.5-7.2x, D 5.1-14x, F 0.97-1.46x, G 1.11-22x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.94-31x.

## Notes

- See the path `number-in-a-short-table-of-ranges` if only the number of the range is wanted, not a value on a line.
- The thresholds must rise. Decide what NaN and numbers outside the curve should give.
- The table of the grid took up to 2 MB in the measured cases with uneven gaps. Make it only if it stays below a limit.
- Fill the last group of D with NaN, not with infinity: for the number infinity a filled place would count as a threshold, and the number of the piece would lie behind the last one.
- With 3 thresholds and a slow signal the times of A and F changed from run to run, so there is no advice for it.
- Not exactly the same result: within the treatment of NaN: every other number gets the same piece; for NaN, G takes the second piece and the others the first.
