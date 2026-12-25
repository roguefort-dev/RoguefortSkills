# How often each position is covered

Problem: Work out how often each position of a range is covered by a list of smaller ranges.

Search words: difference array, sweep, interval, coverage

## Versions

- **A**: an ordered map with +1 at each start and -1 at each end, then a walk over its entries
- **B**: a counter for each position, raised by a loop over each range
- **C** `libjxl-017`: an array with one place for each position gets +1 at each start and -1 at each end; a running sum gives the counts
- **D** `kafka-011`: starts and ends are copied into two lists, each is sorted, and both are walked together

## Go straight to

- shape: about as many ranges as a third of the positions, or a handful of positions: **C** (`libjxl-017`). Gain over A 8.4-70x, B 0.81-360x, D 1.01-12x. Slower than B in "4 ranges over 16, how often each: ns per range" (compiled with AVX-512).
- shape: at least a hundred positions for each range: **D** (`kafka-011`). Gain over A 5.2-11x, B 3.0-19734x, C 2.2-4656x.
- Anything else: **D** (`kafka-011`), the best over all measured cases without special needs. Gain over A 5.2-11x.

## Notes

- See the path `ranges-that-cover-all-once` if the question is only whether every position is covered exactly once.
- See the path `marks-on-overlapping-ranges` if only a yes or no for each item is wanted.
- C writes one place behind the last position. Ranges that reach past the end must be cut before, for B too.
- A and D give the counts as pieces of equal height. If a number for each position is wanted, they still have to be written out.
