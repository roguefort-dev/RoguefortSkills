# States of each group in small batches

Problem: Rows arrive in batches, each with a group number: bring the state of every group up to date after each batch.

Search words: aggregation, group by, scatter

## Versions

- **A**: the rows go into a list for each group; after the batch a loop over all groups hands on the lists that are not empty
- **B** `meshopt-009`: the same lists, and the groups that got a row are noted; the loop goes over these only
- **C** `duckdb-021`: the rows are sorted by group with a count for every group, then each group gets its piece
- **D** `duckdb-021` + `meshopt-009`: the same, with counts only for the groups that got a row
- **E** `tantivy-071`: one object holds the states of all groups in an array and takes each row together with its group number. Not if the state of a group can only take a whole list of rows at once.

## Go straight to

- size: about as many groups as rows in a batch, or fewer: **E** (`tantivy-071`). Gain over A 1.61-6.4x, B 1.91-8.4x, C 1.64-7.4x, D 3.2-8.4x.
  - If the state of a group can only take a whole list of rows at once: **A**. Gain over B 1.10-1.42x, C 1.01-1.16x, D 1.30-2.1x.
- size: ten times as many groups as rows in a batch, or more: **E** (`tantivy-071`). Gain over A 9.1-212x, B 2.5-5.7x, C 17-972x, D 3.5-6.5x.
  - If the state of a group can only take a whole list of rows at once: **B** (`meshopt-009`). Gain over A 1.65-46x, C 3.0-212x, D 1.02-1.38x.
- Anything else: **B** (`meshopt-009`), the best over all measured cases without special needs. Gain over A 0.70-46x. Slower than A in "batches of 1000 rows, 100 groups" (compiled with AVX-512).

## Notes

- The group numbers are dense, from 0 up. Keys must be turned into such numbers first.
- A and B keep a list for each group, and its memory stays.
- In B a group must be noted only at its first row of a batch, and the counts of D must be set back to zero for the noted groups.
