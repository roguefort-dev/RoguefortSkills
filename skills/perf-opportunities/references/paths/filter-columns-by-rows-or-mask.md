# Filter columns by rows or mask

Problem: Copy the kept rows of a column; both a mask with a byte for each row and a list of the kept rows are at hand.

Search words: selection vector, take, validity bitmap, set bits

## Versions

- **A**: the mask byte of each row is tested
- **B** `highway-028`: each value is stored; the end moves on only if the row is kept
- **C**: the row numbers of the list are read and their values copied
- **D** `clickhouse-006` + `highway-028`: the list if fewer than one row in eight is kept, else as in B
- **E** `clickhouse-006`: neighbours in the list are joined to ranges, and each range is one block copy
- **F** `polars-116`: 64 mask bytes become a word: a full one is a block copy, else the set bits are walked; room for the whole block is made first

## Go straight to

- size: any: **C**. Gain over A 1.01-111x, B 0.86-84x, D 0.85-4.8x, E 1.09-14x, F 0.96-22x. Slower than B in "48 bytes, 25% kept" (compiled for plain x86-64), D in "48 bytes, 25% kept" (compiled for plain x86-64).

## Notes

- See the path `filter-several-columns-by-one-mask` if there is only the mask.
- See the path `filter-column-by-bitmap` if the mask has one bit for each row.
- C reads by the numbers in the list without a test: the numbers must be right.
- F needs mask bytes of 0 or 1, not other values, and code of its own for the last rows if their number is not a multiple of 8.
- F: do not test for room at each row (a push). With large values that can cost more than the walk itself.
