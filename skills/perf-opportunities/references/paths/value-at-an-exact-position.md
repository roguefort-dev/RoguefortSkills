# Value at an exact position

Problem: Find the value of the entry at exactly this position, if there is one.

## Versions

- **A**: a hash table
- **B**: a tree
- **C** `rocksdb-004` + `duckstation-243`: a sorted array of positions and one of values, binary search. Not if entries are added between the look-ups.
- **D** `tantivy-018` + `rocksdb-004`: the same arrays, and above them lists with every eighth position; eight are compared in each list. Not if entries are added between the look-ups.
- **E** `rocksdb-059`: blocks of 32 entries as differences of one or two bytes, walked after a binary search over the first positions. Not if entries are added between the look-ups.
- **F** `rocksdb-059`: the same with blocks of 128 entries. Not if entries are added between the look-ups.

## Go straight to

- size: a few hundred entries: **A**. Gain over B 3.4-3.5x, C 2.0-4.0x, D 1.75-2.2x, E 4.2-5.0x, F 8.5-9.6x.
- size: about 20,000 entries: **A**. Gain over B 5.5-5.7x, C 3.6-6.4x, D 2.8-3.4x, E 7.3-7.9x, F 15x.
- size: about 1.5 million entries: **A**. Gain over B 3.4-5.4x, C 2.7-4.2x, D 1.93-4.0x, E 3.2-5.2x, F 5.2-9.0x.
- size: any; use: as little memory as possible (fewest bytes for each entry): **F** (`rocksdb-059`). Gain over B 6.6-6.9x, C 3.7-3.8x, D 4.1-4.3x, E 1.15-1.16x.
  - If entries are added between the look-ups: **B**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `last-entry-not-behind-an-address` if the entry before the address is wanted too.
- The memory of the hash table was not counted; it is larger than that of the arrays.
