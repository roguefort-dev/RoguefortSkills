# Sums after the table changed

Problem: Keep the sum of one row of weights for each present item; every step changes the table of weights that is in force and some of the items.

Search words: nnue, incremental update, content hash, refresh, evaluation

## Versions

- **A**: the rows of all items are added again
- **B** `stockfish-036`: for each table the last set of items and its sum are kept; the difference to the present set is applied
- **C** `duckstation-201`: for each table two finished sums are kept under a hash of the items; an unknown hash means all rows again
- **D** `melonds-049`: each change of an item goes into the sums of all tables at once

## Go straight to

- size: 2 tables; rate: 1 of 32 items changes in a step: **D** (`melonds-049`). Gain over A 4.7-5.7x, B 1.51-1.72x, C 5.0-6.0x.
- size: 8 tables; rate: 1 of 32 items changes in a step: **D** (`melonds-049`). Gain over A 1.49-1.67x, B 1.08-1.09x, C 1.57-1.74x.
- size: 4 tables; rate: 2 of 32 items change in a step; hits: half of the steps go back to the state before the last one: **B** (`stockfish-036`). Gain over A 2.4-3.0x, C 1.42-1.72x, D 1.42-1.71x.
- size: 8 to 32 tables; rate: 4 of 32 items or more change in a step, or 1 of 32 with 32 tables: **A**. Gain over B 1.21-1.78x, C 1.02-1.05x, D 1.97-25x.
- Anything else: **B** (`stockfish-036`), the best over all measured cases without special needs. Gain over A 0.56-3.8x. Slower than A in "32 tables, 16 items change" (compiled with AVX-512).

## Notes

- See the path `sum-of-two-parts-of-which-one-changes` if one part of the sum does not depend on the table.
- See the path `sums-along-a-walk-through-a-tree` if the states form a tree and only some of them need a sum.
- The weights are whole numbers. With floats, taking rows out again leaves errors behind.
- With 8 tables and 1 change B and D take about the same time; which one is ahead differs between runs.
- C takes equal hashes of 64 bits as proof that the sets are equal.
- B must be able to go through the difference of two sets quickly, for example with one bit for each item.
