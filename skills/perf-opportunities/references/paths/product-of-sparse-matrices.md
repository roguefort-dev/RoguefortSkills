# Product of sparse matrices

Problem: Multiply two sparse matrices that are stored row by row; the items of each row of the result must be in order.

Search words: csr, spgemm

## Versions

- **A**: the rows of the second matrix are merged into the growing row one after the other
- **B** `croaring-086`: the two shortest rows are merged first, with a heap of the lengths
- **C**: all products of a row go to a list, which is sorted by place; equal places are added
- **D** `eigen-020`: the products are added into a dense row of all columns; a flag marks each touched place, and the list of touched places is sorted
- **E** `eigen-020`: the dense row and its flags; all flags are scanned from the first to the last column
- **F** `eigen-020` + `eigen-021`: as D or as E, whichever is estimated to be cheaper for this row

## Go straight to

- shape: a row of the result fills only a small part of its columns: **D** (`eigen-020`). Gain over A 1.35-3.2x, B 1.92-3.7x, C 0.96-4.0x, E 2.2-8.3x, F 0.98-1.05x.
- shape: 1,000 columns and 30 items or more in a row, so that a row of the result fills a large part: **E** (`eigen-020`). Gain over A 3.1-6.3x, B 2.7-6.7x, C 1.83-7.1x, D 1.11-1.30x, F 0.98-1.05x.
- Anything else: **D** (`eigen-020`), the best over all measured cases without special needs. Gain over A 1.35-5.1x.

## Notes

- See the path `room-for-a-sparse-product` if the question is how much memory to reserve for the result.
- See the path `counts-of-small-keys-in-short-calls` if a table that stays is only used to count small numbers.
- The dense row and its flags need the full width once for each thread.
- Products that cancel each other stay in the result as stored zeros.
- Not exactly the same result: within rounding, because the products of one place are added in another order; whole numbers give the same result.
