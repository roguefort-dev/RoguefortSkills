# Two updates of a sum in a row

Problem: Apply two updates to a long vector of 16-bit sums, one after the other; only the last sum is read.

Search words: loop fusion, nnue, accumulator

## Versions

- **A**: one update after the other, each with a load and a store of all sums
- **B** `eigen-008`: all rows of both updates in one loop
- **C** `tigerbeetle-023`: a row that the first update adds and the second takes away is left out; else one update after the other

## Go straight to

- rate: up to a third of the updates take back a row of the one before: **B** (`eigen-008`). Gain over A 1.07-1.28x, C 0.99-1.29x.
- rate: every update takes back a row of the one before: **C** (`tigerbeetle-023`). Gain over A 1.52-1.73x, B 1.22-1.49x.
- Anything else: **C** (`tigerbeetle-023`), the best over all measured cases without special needs. Gain over A 0.98-1.73x.

## Notes

- See the path `rows-added-to-and-taken-from-a-sum` if each sum is read before the next update.
- See the path `several-updates-of-one-triangle` if the updates multiply by factors and go to a triangle of a matrix.
- See the path `sum-of-two-parts-of-which-one-changes` if the sum is read after each step.
- B and C never compute the sum after the first update. Use them only if nobody reads it.
- C was measured with single updates for the pairs that do not cancel. With the loop of B for these pairs it should not lose to B by more than the comparison.
