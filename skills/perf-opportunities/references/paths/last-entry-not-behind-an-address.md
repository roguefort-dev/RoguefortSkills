# Last entry not behind an address

Problem: Find the last entry whose position is not behind a given address, among entries sorted by position.

## Versions

- **A**: a tree; the last element of the range up to the address is taken from its end
- **B** `rocksdb-004` + `duckstation-243`: a sorted array of positions and one of values, binary search. Not if entries are added between the look-ups.
- **C** `tantivy-018` + `rocksdb-004`: the same arrays, and above them lists with every eighth position; eight are compared in each list. Not if entries are added between the look-ups.
- **D** `rocksdb-059`: blocks of 32 entries as differences of one or two bytes; binary search over the first positions, then the block is walked. Not if entries are added between the look-ups.
- **E** `rocksdb-059`: the same with blocks of 128 entries. Not if entries are added between the look-ups.

## Go straight to

- size: a few hundred entries: **C** (`tantivy-018` + `rocksdb-004`). Gain over A 2.1-2.8x, B 0.94-2.7x, D 3.3-3.6x, E 7.0-7.5x.
  - If entries are added between the look-ups: **A**.
- size: about 20,000 entries: **C** (`tantivy-018` + `rocksdb-004`). Gain over A 2.1-2.8x, B 1.14-3.0x, D 2.9-4.0x, E 6.2-7.1x.
  - If entries are added between the look-ups: **A**.
- size: about 1.5 million entries: **C** (`tantivy-018` + `rocksdb-004`). Gain over A 1.69-2.1x, B 1.18-1.47x, D 1.66-2.2x, E 3.0-3.1x.
  - If entries are added between the look-ups: **A**.
- size: any; use: as little memory as possible (fewest bytes for each entry): **E** (`rocksdb-059`). Gain over B 3.7-3.8x, C 4.1-4.3x, D 1.15-1.16x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `value-at-an-exact-position` if only an entry at the address itself counts.
- Do not walk the range of a tree from its start to its last element: that is a step for each entry before the address.
