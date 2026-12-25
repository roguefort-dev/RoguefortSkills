# Columns by a merge plan

Problem: Build the columns of a merged table from a plan that says for each output row which of two sources it comes from.

Search words: k-way merge, take, interleave, compaction

## Versions

- **A**: a branch on the source for each row
- **B** `questdb-047`: source in the top bit of the row number, used as an index into an array of two addresses
- **C** `questdb-047`: source in the top bit, the address chosen by a select
- **D** `croaring-037`: one bit for each row; both cursors go forward by the bit
- **E** `clickhouse-010`: the plan holds blocks of rows from one source, and each block is copied in one piece

## Go straight to

- order: a tenth of the rows or more come from the second source, at random places: **C** (`questdb-047`). Gain over A 2.1-8.8x, B 0.89-1.11x, D 1.82-4.4x, E 1.83-8.4x. Slower than B in "3000000 rows, 10% new, 64 bits" (compiled with AVX-512).
- order: long stretches from one source (1% new rows, or all new rows in one block): **E** (`clickhouse-010`). Gain over A 2.2-15x, B 1.31-7.0x, C 1.31-7.1x, D 2.3-13x.
- Anything else: **C** (`questdb-047`), the best over all measured cases without special needs. Gain over A 1.41-8.8x.

## Notes

- B and C: one bit of 32 holds the source, so a source can have at most 2^31 rows.
