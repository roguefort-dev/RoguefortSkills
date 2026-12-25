# Value at an exact position

Problem: Find the value of the entry at exactly this position, if there is one.

Search words: point lookup, sorted

## Versions

- **A**: a hash table
- **B**: a tree
- **C** `rocksdb-004` + `duckstation-243`: a sorted array of positions and one of values, binary search. Not if entries are added between the look-ups.
- **D** `tantivy-018` + `rocksdb-004`: the same arrays, and above them lists with every eighth position; eight are compared in each list. Not if entries are added between the look-ups.
- **E** `rocksdb-059`: blocks of 32 entries as differences of one or two bytes, walked after a binary search over the first positions. Not if entries are added between the look-ups.
- **F** `rocksdb-059`: the same with blocks of 128 entries. Not if entries are added between the look-ups.

## Go straight to

- size: a few hundred entries: **A**. Gain over B 6.6-7.0x, C 4.0-8.0x, D 3.4-4.3x, E 8.3-10x, F 16-19x.
- size: about 20,000 entries: **A**. Gain over B 11-12x, C 7.4-13x, D 5.7-7.1x, E 15-16x, F 30-32x.
- size: about 1.5 million entries: **A**. Gain over B 17-22x, C 15-17x, D 9.0-15x, E 16-18x, F 27-32x.
- size: any; use: as little memory as possible (fewest bytes for each entry): **F** (`rocksdb-059`). Gain over B 6.6-6.9x, C 3.7-3.8x, D 4.1-4.3x, E 1.15-1.16x.
  - If entries are added between the look-ups: **B**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `last-entry-not-behind-an-address` if the entry before the address is wanted too.
- The memory of the hash table was not counted; it is larger than that of the arrays.
