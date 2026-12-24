# Changed items of two lists

Problem: Find the smallest number of deletions and insertions that turn one list of numbers into another.

## Versions

- **A**: a table with a cell for each pair of items, row by row
- **B** `v8-010`: a round for each further change; the furthest place on each diagonal is kept, and the search ends at the first solution
- **C**: the same table, 64 cells of a row as the bits of one word, with a mask of its places for each different number. Takes more memory.

## Go straight to

- size: about 12 items: **C**. Gain over A 1.20-1.65x, B 1.20-18x.
  - If memory is tight: **A**. Gain over B 0.90-13x.
- size: about 100 items or more; rate: one item changed: **B** (`v8-010`). Gain over A 31-5117x, C 2.6-449x.
- size: about 100 items; rate: 1 in 10 changed: **C**. Gain over A 10-12x, B 1.90-2.1x.
  - If memory is tight: **B** (`v8-010`). Gain over A 4.9-6.5x.
- size: thousands of items; rate: 1 in 10 changed: **B** (`v8-010`). Gain over A 17-23x, C 1.97-2.1x.
- size: about 100 items or more; rate: half or more changed: **C**. Gain over A 8.0-17x, B 8.8-153x.
  - If memory is tight: **A**. Gain over B 0.85-12x. Slower than B in "numbers only, 3000 lines, half changed" (compiled for plain x86-64).
- Anything else: **B** (`v8-010`), the best over all measured cases without special needs.

## Notes

- See the path `changed-lines-of-two-texts` if the items are lines of text.
- These versions return the number only. For the list of changes keep a row of bits for each item (C) or the state of each round (B).
- The masks of C take one bit for each pair of item and different number; numbers must be small, or be looked up in a table.
