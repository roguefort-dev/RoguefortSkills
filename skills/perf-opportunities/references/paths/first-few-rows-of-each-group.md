# First few rows of each group

Problem: Find the k smallest values of each group in a million rows.

Search words: top-k, row_number

## Versions

- **A**: all rows are sorted by group and value, then the first k of each group are taken
- **B** `duckdb-039`: k places for each group, kept in order; a better value is pushed into its place. Not if the groups are not numbered from zero without gaps.
- **C** `duckdb-006`: a heap of k values for each group with the worst one on top. Not if the groups are not numbered from zero without gaps.
- **D** `tantivy-010`: a buffer of 2k values for each group; when it is full, it is cut at the k-th value, which becomes the limit. Not if the groups are not numbered from zero without gaps.
- **E** `duckdb-021`: the rows are placed by group with a counting sort; then the k best of each group are picked and sorted. Not if the groups are not numbered from zero without gaps.

## Go straight to

- size: k is about 1% of the rows of a group or less; order: values in no order: **D** (`tantivy-010`). Gain over A 7.9-33x, B 0.96-1.97x, C 1.02-2.5x, E 1.64-6.1x.
  - If the groups are not numbered from zero without gaps: **A**.
- size: k is a tenth of the rows of a group or more; order: values in no order: **E** (`duckdb-021`). Gain over A 1.44-4.4x, B 0.89-3.8x, C 0.91-2.4x, D 1.17-1.66x. Slower than B in "300000 groups, k = 1" (compiled for plain x86-64).
  - If the groups are not numbered from zero without gaps: **A**.
- order: values that get better and better: **E** (`duckdb-021`). Gain over A 3.9-8.6x, B 0.62-14x, C 0.62-4.0x, D 1.25-3.5x. Slower than B in "1000 groups, k = 1, falling" (compiled with AVX-512), C in "1000 groups, k = 1, falling" (compiled with AVX-512).
  - If the groups are not numbered from zero without gaps: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Groups without such numbers can get them from a hash table first; that time is not in the figures.
- B, C and D set aside room for k or 2k values in every group, also for groups with few rows.
- Only values were compared. If whole rows are wanted, equal values may come from other rows.
