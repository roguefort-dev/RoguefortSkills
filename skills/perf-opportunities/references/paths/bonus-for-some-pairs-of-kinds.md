# Bonus for some pairs of kinds

Problem: Add a bonus that depends on two kinds; some kinds get none.

Search words: sparse matrix

## Versions

- **A**: a test guards the look-up in the table
- **B** `duckdb-095`: the look-up is always done and multiplied by the test
- **C** `ffmpeg-068`: the table has entries of zero for the kinds without a bonus, and the test is gone
- **D** `ffmpeg-068`: the same, and the products are stored in the table instead of the factors

## Go straight to

- shape: the kinds come in no order: **D** (`ffmpeg-068`). Gain over A 6.2-6.3x, B 1.76-1.77x, C 1.26-1.35x.
- shape: nearly all items have the same kind: **A**. Gain over B 2.2x, C 1.59-1.68x, D 1.25-1.26x.
- Anything else: **D** (`ffmpeg-068`), the best over all measured cases without special needs. Gain over A 0.79-6.3x. Slower than A in "bonus, nearly all of one kind" (compiled with AVX-512).

## Notes

- The compiler may make a branch of the test in B. Here the factor was hidden from it, so B has no branch.
- The table must have an entry for every kind that can come, also for wrong ones.
