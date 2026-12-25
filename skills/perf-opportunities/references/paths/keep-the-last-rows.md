# Keep the last rows

Problem: Keep the last n rows of a stream of batches, where each row must be converted.

Search words: ring buffer

## Versions

- **A**: all rows of a batch are converted and appended, then the front is cut off
- **B**: a ring in which each new row takes the place of the oldest one; every row is converted
- **C** `datafusion-039`: the rows of a batch that cannot be among the last n are left out before the conversion
- **D**: the batches are only noted, old ones are let go when newer ones hold n rows, and the conversion comes at the end. Not if a batch is gone when the next one arrives, or the kept rows are read in between.

## Go straight to

- size: a batch is longer than n: **D**. Gain over A 56-6388x, B 41-5280x, C 4.6-46x.
  - If a batch is gone when the next one arrives, or the kept rows are read in between: **C** (`datafusion-039`). Gain over A 8.6-1284x, B 8.9-933x.
- size: a batch is shorter than n; shape: all batches together are far longer than n: **D**. Gain over A 1.70-16x, B 1.53-16x, C 1.66-17x.
  - If a batch is gone when the next one arrives, or the kept rows are read in between: **A**. Gain over B 0.90-1.16x, C 0.95-1.04x. Slower than B in "numbers, last 10000 rows, batches of 10" (compiled for plain x86-64).
- size: all batches together hold no more than n rows: **A**. Gain over B 0.91-1.06x, C 0.98-1.03x, D 0.98-1.72x.
- Anything else: **C** (`datafusion-039`), the best over all measured cases without special needs. Gain over A 0.96-1284x.

## Notes

- The conversion of a row must not have an effect outside, because C and D do not convert every row.
- B needs an n of at least 1. D keeps whole batches in memory until the end, also those of which only a few rows are needed.
