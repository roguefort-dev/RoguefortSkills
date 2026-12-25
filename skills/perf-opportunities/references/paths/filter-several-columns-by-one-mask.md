# Filter several columns by one mask

Problem: Copy the kept rows of one or more columns; only a mask with a byte for each row is at hand.

Search words: boolean mask, selection vector, take

## Versions

- **A**: for each column every value is stored, and the end moves on only if the row is kept
- **B**: a list of the kept rows is made from the mask once, and each column is copied by the list
- **C** `clickhouse-006`: the list if fewer than one row in eight is kept, else as in A
- **D** `polars-116`: 64 mask bytes become a word: a full one is a block copy, else the set bits are walked; room for the whole block is made first

## Go straight to

- size: one column, or two columns of small values (4 bytes); hits: up to about 12% are kept: **D** (`polars-116`). Gain over A 1.08-7.1x, B 0.94-3.6x, C 0.98-3.6x.
- size: two columns of large values (48 bytes), or about eight columns; hits: up to about 12% are kept: **B**. Gain over A 1.25-17x, C 0.98-1.09x, D 0.65-2.4x. Slower than D in "only a mask, 2 columns, 48 bytes, 1% kept" (compiled with AVX-512).
- size: two or more columns of 4 bytes; hits: 25 to 50% are kept: **B**. Gain over A 0.98-1.71x, C 0.98-1.71x, D 1.00-1.42x.
- hits: 25% or more are kept; size: one column, or values of 48 bytes, or anything if nearly all rows are kept: **A**. Gain over B 1.01-1.81x, C 0.98-1.04x, D 0.86-1.51x. Slower than D in "only a mask, 8 columns, 4 bytes, 99% kept" (compiled with AVX-512).
- Anything else: **D** (`polars-116`), the best over all measured cases without special needs. Gain over A 0.66-11x. Slower than A in "only a mask, 1 columns, 4 bytes, 50% kept" (compiled for plain x86-64).

## Notes

- See the path `filter-columns-by-rows-or-mask` if a list of the kept rows exists already.
- D needs mask bytes of 0 or 1, not other values, and code of its own for the last rows if their number is not a multiple of 8.
- D: do not test for room at each row (a push). With large values that can cost more than the walk itself.
