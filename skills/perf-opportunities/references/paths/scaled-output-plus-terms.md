# Scaled output plus terms

Problem: Work out c = beta * c + alpha * (sum of several lists), item by item.

Search words: gemm, blas, axpy, output factor, accumulate

## Versions

- **A**: one loop over the items with an inner loop over the lists
- **B** `openblas-020`: c is multiplied by beta once (filled with zeros if beta is 0, left alone if it is 1), then each list is added in a loop of its own
- **C**: the loop for the first list also multiplies by beta; the other lists are only added
- **D** `openblas-020` + `eigen-008`: c is multiplied by beta once, then each loop adds four lists
- **E** `openblas-020` + `eigen-008`: the same in blocks of 1,024 items, so that c is still in the first cache

## Go straight to

- shape: one list: **C**. Gain over A 2.7-7.2x, B 0.93-1.74x, D 0.90-1.71x, E 0.96-1.91x.
- shape: four lists or more: **D** (`openblas-020` + `eigen-008`). Gain over A 2.8-7.3x, B 1.09-1.81x, C 1.09-1.81x, E 0.90-1.32x. Slower than E in "256000 items, 4 lists, beta 0.5" (compiled with AVX-512).
- Anything else: **D** (`openblas-020` + `eigen-008`), the best over all measured cases without special needs. Gain over A 2.2-7.3x.

## Notes

- See the path `many-inputs-mixed-into-one-buffer` if each list has a factor of its own.
- See the path `two-updates-of-a-sum-in-a-row` if single rows are added and taken away.
- All lists must be as long as c.
- Decide what a factor of zero does with NaN and infinity, and do the same on all paths.
- E was no steady gain over D, not even with lists larger than the cache.
- Not exactly the same result: within rounding, as the sums are made in another order; A keeps NaN and infinity where a factor is zero, the others clear them.
