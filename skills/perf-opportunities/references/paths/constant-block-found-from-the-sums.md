# Constant block found from the sums

Problem: Find out whether a block of sound samples holds a single value, before the best of the simple predictors is taken.

Search words: silence, rle, flac

## Versions

- **A**: a pass of its own compares the samples with the first one and stops at the first that differs
- **B**: the same pass, but always to the end of the block
- **C** `flac-007`: no pass: the sum of the errors of order 1 is worked out anyway; if it is zero, only the first four samples are compared
- **D**: the pass of A, but 32 samples are compared before each test whether one differed

## Go straight to

- rate: blocks are constant, or differ early: **D**. Gain over A 1.00-1.65x, B 1.07-1.15x, C 0.99-1.76x.
- rate: blocks differ only near their end: **C** (`flac-007`). Gain over A 1.36-2.3x, B 1.07-1.18x, D 1.06-1.17x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.00-1.98x.

## Notes

- See the path `simple-predictors-for-a-block` for the way to work out the sums.
- In C the sum must not wrap round to zero, so it needs enough bits for the longest block.
- A, B and D can leave out the sums of a constant block. C has to work them out first.
