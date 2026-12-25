# Formula of two small numbers

Problem: Compute a formula with two logarithms from two whole numbers, 1 to 63 and 1 to 255.

Search words: log2

## Versions

- **A**: computed at each use
- **B**: one table with the logarithms of all numbers; the product is computed
- **C** `redis-111`: a table with the result for each pair
- **D** `jemalloc-057`: a table for small pairs, the formula for the others

## Go straight to

- use: again and again in a loop: **C** (`redis-111`). Gain over A 14-28x, B 1.53-1.54x, D 3.6-28x.
- use: with much other data read in between: **B**. Gain over A 1.27-1.56x, C 1.00-1.01x, D 1.31-1.55x.
- Anything else: **C** (`redis-111`), the best over all measured cases without special needs. Gain over A 1.26-28x.

## Notes

- See the path `power-of-numbers-near-one` if the numbers are floats in a narrow range.
- See the path `division-by-one-or-two` if the slow part is a division by one of a few numbers.
- C and D store one byte for each pair: the results must fit.
- D is for formulas whose full table would be too large. It gains only if nearly all pairs are in the small table; with half of them there it is hardly faster than A.
- The times with other data in between contain the reading of that data.
