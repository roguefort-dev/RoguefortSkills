# Changed items of two lists

Problem: Find the smallest number of deletions and insertions that turn one list of numbers into another.

Search words: myers, diff, edit distance

## Versions

- **A**: a table with a cell for each pair of items, row by row
- **B** `v8-010`: a round for each further change; the furthest place on each diagonal is kept, and the search ends at the first solution
- **C**: the same table, 64 cells of a row as the bits of one word, with a mask of its places for each different number. Takes more memory.

## Go straight to

- size: about 12 items: **C**. Gain over A 1.22-2.7x, B 1.25-24x.
  - If memory is tight: **A**. Gain over B 0.91-13x.
- size: about 100 items or more; rate: one item changed: **B** (`v8-010`). Gain over A 27-5087x, C 2.3-457x.
- size: about 100 items; rate: 1 in 10 changed: **C**. Gain over A 11-12x, B 1.85-2.2x.
  - If memory is tight: **B** (`v8-010`). Gain over A 4.8-6.7x.
- size: thousands of items; rate: 1 in 10 changed: **B** (`v8-010`). Gain over A 17-23x, C 1.96-2.1x.
- size: about 100 items or more; rate: half or more changed: **C**. Gain over A 7.9-17x, B 8.7-156x.
  - If memory is tight: **A**. Gain over B 0.85-12x. Slower than B in "numbers only, 3000 lines, half changed" (compiled for plain x86-64).
- Anything else: **B** (`v8-010`), the best over all measured cases without special needs. Gain over A 0.08-5087x. Slower than A in "numbers only, 12 lines, all different" (compiled with AVX-512).

## Notes

- See the path `changed-lines-of-two-texts` if the items are lines of text.
- These versions return the number only. For the list of changes keep a row of bits for each item (C) or the state of each round (B).
- The masks of C take one bit for each pair of item and different number; numbers must be small, or be looked up in a table.
