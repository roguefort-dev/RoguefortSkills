# Sums per group with rare gaps

Problem: Add a column to the sum of the group of each row and note which groups got a value; some values are missing, as a bitmap shows.

Search words: null bitmap, validity bitmap, aggregate, set bits

## Versions

- **A**: each value is tested; a present one is added and its group marked
- **B** `duckdb-110`: one test for each batch: without a gap a loop without tests runs, else as in A
- **C** `duckdb-061`: as B, and no group is marked until the first gap comes; then all groups so far are marked at once. Not if it is not known for each batch how many groups there are so far.
- **D** `polars-116`: 64 rows at a time: a full word goes through a plain loop, else the set bits are visited
- **E** `duckdb-061` + `polars-116`: 64 rows at a time, and no marks until the first gap. Not if it is not known for each batch how many groups there are so far.
- **F** `polars-070`: no branch: a missing value is added as zero, and the mark is joined with its bit

## Go straight to

- hits: nothing is missing, or the first gap comes only in the last batch: **C** (`duckdb-061`). Gain over A 1.67-2.3x, B 1.11-1.23x, D 1.06-1.22x, E 0.96-1.01x, F 1.39-1.81x.
  - If it is not known for each batch how many groups there are so far: **D** (`polars-116`). Gain over A 1.54-1.90x, B 1.00-1.05x, F 1.29-1.49x.
- hits: 1 value in 100 or more is missing: **D** (`polars-116`). Gain over A 1.34-28x, B 1.34-32x, C 1.34-28x, E 0.97-1.10x, F 1.10-39x.
- Anything else: **D** (`polars-116`), the best over all measured cases without special needs. Gain over A 1.34-28x.

## Notes

- See the path `aggregate-with-missing-values` if there is one sum for the whole column and a bitmap marks the gaps.
- See the path `numbers-with-a-mark-added-up` if there is one sum and a special value or NaN marks the gaps.
- See the path `smallest-of-a-column-with-missing-values` if the smallest value of the whole column is wanted.
- See the path `sum-under-a-mask-word` if there is one sum and the bits say which values belong to it.
- See the path `column-built-value-by-value` if the column is built.
