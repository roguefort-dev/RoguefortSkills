# Leaves emptied by deletes

Problem: Delete most keys from a tree with sorted leaves, and go on using it.

Search words: b-tree, underflow, rebalance, tombstone

## Versions

- **A**: a leaf is freed only when its last key goes
- **B**: a leaf is joined with a neighbour as soon as both fit in one
- **C** `lmdb-012`: a leaf is joined or filled up only when it falls below a quarter
- **D** `valkey-010`: when all leaves under one parent together fall below 50%, they are packed again to 80%
- **E** `valkey-010`: below 50% they are packed to 60%
- **F** `valkey-010`: below 75% they are packed to 80%

## Go straight to

- use: the time of the deletes counts: **A**. Gain over B 1.08-1.13x, C 1.01-1.07x, D 1.04-1.13x, E 1.09-1.25x, F 1.34-1.62x.
- use: the time of later deletes and inserts counts: **A**. Gain over B 1.08-1.32x, C 1.06-1.23x, D 0.99-1.16x, E 1.00-1.16x, F 0.99-1.22x.
- use: the time of a walk over all keys counts: **F** (`valkey-010`). Gain over A 1.39-3.3x, B 1.03-1.43x, C 1.06-1.62x, D 0.93-1.22x, E 0.93-1.19x.
- use: the memory after the deletes counts (fewest bytes): **F** (`valkey-010`). Gain over A 2.4-20x, B 1.00-1.16x, C 1.00-2.2x, D 1.00-1.40x, E 1.00-1.46x.
- Anything else: **D** (`valkey-010`), the best over all measured cases without special needs. Gain over A 0.87-3.3x. Slower than A in "20000 keys, 10% left, then delete and insert" (compiled with AVX-512).

## Notes

- D to F need the number of keys under each parent.
