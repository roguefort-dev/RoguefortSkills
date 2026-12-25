# Sum of two parts of which one changes

Problem: Keep a sum of two parts, of which only one becomes invalid when the table of weights changes; the sum is read after each step.

Search words: nnue, accumulator, incremental update, neural network

## Versions

- **A**: only one sum is kept; if the table changes, the other part is added up again too
- **B** `rocksdb-051` + `stockfish-098`: only one sum is kept; if the table changes, the old value of the invalid part is taken off and the new one added
- **C** `rocksdb-051`: two arrays are kept, and each read adds them

## Go straight to

- rate: the table changes in half of the steps; use: the sum is read 1 to 8 times after each step: **B** (`rocksdb-051` + `stockfish-098`). Gain over A 2.2-5.6x, C 0.95-1.70x.

## Notes

- See the path `sums-after-the-table-changed` if the whole sum depends on the table.
- See the path `sums-along-a-walk-through-a-tree` if the items change by a few at each step, and not every state is asked for.
- See the path `rows-added-to-and-taken-from-a-sum` if no part becomes invalid; some rows go out and others come in.
- See the path `two-updates-of-a-sum-in-a-row` if two updates follow each other and nobody reads the sum between them.
- B needs the old value of the part that becomes invalid, so keep it or compute it before the change.
- Whole numbers only: with floats, taking a part off leaves errors behind. If a part is limited or rounded before the addition, both arrays are needed.
