# Pairs shared by rows of signs

Problem: Search rows of signed inputs for pairs of inputs that occur in several rows, so that each pair is added only once.

Search words: hadamard, common subexpression, greedy

## Versions

- **A**: all pairs of all rows are counted, the most frequent one becomes a new input, and all are counted again
- **B** `redis-038`: inputs that occur in one row only are dropped first, then the same search

## Go straight to

- shape: most inputs occur in several rows: **A**. Gain over B 1.07-1.66x.
- shape: many inputs, few in each row, most of them in one row only: **B** (`redis-038`). Gain over A 1.71-1.72x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `outputs-that-are-signed-sums` if the pairs are known and the sums must be fast.
- See the path `pairs-held-by-several-rows` if the numbers have no signs and only the pairs in two or more rows are wanted.
