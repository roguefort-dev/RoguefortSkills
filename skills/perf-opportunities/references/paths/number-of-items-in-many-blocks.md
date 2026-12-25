# Number of items in many blocks

Problem: Count the items that lie in many blocks that each have their own length.

Search words: metadata, chunked, row group

## Versions

- **A**: the items are stepped through and counted one by one
- **B** `abseil-014`: the lengths of the blocks are added up
- **C** `box2d-067`: the last entry of a table with the first number of each block is read

## Go straight to

- size: any: **C** (`box2d-067`). Gain over A 6680-16612x, B 1.39-2504x.

## Notes

- See the path `nth-and-count-over-blocks` if the n-th item is wanted.
- The table of C must be up to date.
