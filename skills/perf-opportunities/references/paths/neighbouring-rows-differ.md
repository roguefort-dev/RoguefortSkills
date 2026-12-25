# Neighbouring rows differ

Problem: Mark every row of a sorted table that differs from the row before it in one of the key columns.

Search words: group by, adjacent

## Versions

- **A**: the columns of each pair of rows are compared in their order, and the first difference ends the comparison
- **B**: the same, but from the last column to the first
- **C** `clickhouse-041`: the column that differed last time is compared first, then all columns in their order
- **D** `jemalloc-081`: all columns of a pair are compared, and the answers are joined with "or", without a branch
- **E**: one loop over the rows for each column; the answers are joined into one byte for each row, and a text is compared only while that byte is not set. Needs a storage order of its own.

## Go straight to

- shape: columns of numbers only: **E**. Gain over A 1.24-39x, B 1.24-39x, C 1.24-42x, D 8.0-16x.
  - If the storage order is given:
    - Compiled for plain x86-64: **A**. Gain over B 0.26-4.9x, C 0.26-1.79x, D 0.51-6.6x. Slower than B in "6 numbers, 400000 rows, groups of 1, the last column changes" (compiled for plain x86-64), C in "6 numbers, 400000 rows, groups of 1, the last column changes" (compiled for plain x86-64), D in "2 numbers, 400000 rows, groups of 1, any one column changes" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **D** (`jemalloc-081`). Gain over A 0.20-2.6x, B 0.25-2.6x, C 0.20-2.8x. Slower than A in "6 numbers, 400000 rows, groups of 1, the first column changes" (compiled with AVX-512), B in "6 numbers, 400000 rows, groups of 1, the last column changes" (compiled with AVX-512), C in "6 numbers, 400000 rows, groups of 1, the first column changes" (compiled with AVX-512).
- shape: columns of texts; hits: every row differs, in the last column: **C** (`clickhouse-041`). Gain over A 11-12x, B 0.99-1.24x, D 11-12x, E 10-11x.
- shape: columns of texts; hits: every row differs, in the first column: **A**. Gain over B 2.4-2.8x, C 0.95-1.04x, D 2.3-2.8x, E 0.97-1.03x.
- shape: columns of texts; hits: every row differs in some column, or every third row differs: **A**. Gain over B 0.75-1.29x, C 0.80-1.29x, D 0.80-1.27x, E 0.73-1.32x. Slower than B in "3 texts and a number, 400000 rows, groups of 3, the last column changes" (compiled for plain x86-64), C in "3 texts and a number, 400000 rows, groups of 3, the last column changes" (compiled with AVX-512), D in "3 texts and a number, 2000 rows, groups of 3, the last column changes" (compiled for plain x86-64), E in "3 texts and a number, 400000 rows, groups of 3, the last column changes" (compiled for plain x86-64).
- shape: columns of texts; hits: about 1 row in 50 differs: **A**. Gain over B 0.99-1.10x, C 1.08-1.41x, D 1.00-1.07x, E 0.78-0.99x. Slower than E in "3 texts and a number, 400000 rows, groups of 50, the last column changes" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `group-ends-in-sorted-rows` if the place where each group ends is needed, and not a mark for each row.
- See the path `smaller-and-larger-of-two-wide-keys` if the smaller of two keys is wanted.
- E needs the columns to be stored one by one. All times are for columns stored in this way.
- Real numbers need care: compare them in the way that the sort did (NaN, 0 and -0).
