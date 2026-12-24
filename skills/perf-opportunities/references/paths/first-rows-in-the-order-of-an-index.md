# First rows in the order of an index

Problem: Return the first k rows in the order of a column, among rows that pass a filter.

## Versions

- **A**: all rows that pass are sorted, then the first k are taken
- **B**: a heap keeps the best k rows
- **C** `postgresql-031`: an index in that order is walked; it stops at the k-th row that passes. Not if there is no index in that order.

## Go straight to

- size: up to about 1,000 rows wanted: **C** (`postgresql-031`). Gain over A 795-37491x, B 231-9357x.
  - If there is no index in that order: **B**. Gain over A 3.4-4.3x.
- size: a large part of the rows wanted: **C** (`postgresql-031`). Gain over A 4.1-4.5x, B 11x.
  - If there is no index in that order: **A**. Gain over B 2.4-2.6x.
- Anything else: **B**, the best over all measured cases without special needs.

## Notes

- See the path `index-or-scan-by-a-histogram` if all rows of a range are wanted.
- If few rows pass the filter, or they all lie at the far end of the index, the walk goes over almost everything.
- The heap needs a test of its own if 0 rows are wanted.
- Not exactly the same result: within ties: rows that are equal in that column can come in another order, and at the end another one of them can be returned.
