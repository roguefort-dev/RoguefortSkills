# Hash table nearly full

Problem: An open-addressing table that must be nearly full to save memory.

## Versions

- **A**: linear probing, kept half empty. Takes more memory.
- **B**: linear probing, nearly full
- **C** `clickhouse-065`: linear probing in the order of the hash, nearly full
- **D** `abseil-081`: a tag for each slot, compared a group at a time; the table doubles above 7/8 full. Takes more memory.
- **E** `rocksdb-015`: two groups of four slots for each key; if both are full, an entry is moved to its other group
- **F** `dragonfly-001` + `dragonfly-002` + `dragonfly-040`: segments that split when full, with tags, a stash and hints to it
- **G**: the segments without tags
- **H**: the segments without hints

## Go straight to

- size: table fits the caches; hits: some or all keys present: **D** (`abseil-081`). Gain over A 0.85-2.3x, B 1.36-7.7x, C 1.24-7.9x, E 0.58-4.5x, F 0.86-4.2x, G 2.2-12x, H 0.89-4.1x. Slower than A in "3563 keys, 87%, half found" (compiled with AVX-512), E in "3563 keys, 87%, half found" (compiled for plain x86-64), F in "3563 keys, 87%, half found" (compiled for plain x86-64), H in "3563 keys, 87%, half found" (compiled with AVX-512).
  - If memory is tight: **E** (`rocksdb-015`). Gain over B 0.72-7.5x, C 0.97-2.9x, F 0.69-1.58x, G 2.4-4.1x, H 0.70-1.69x. Slower than B in "2703 keys, 66%, found" (compiled for plain x86-64), F in "3563 keys, 87%, found" (compiled for plain x86-64), H in "3563 keys, 87%, found" (compiled for plain x86-64).
- size: table fits the caches, about 87% full; hits: all keys absent:
  - Compiled for plain x86-64: **E** (`rocksdb-015`). Gain over A 2.6-3.6x, B 7.3-8.8x, C 5.0-6.3x, D 3.0-4.5x, F 1.40-1.52x, G 8.2-10x, H 1.63-2.0x.
  - Compiled with AVX-512 allowed: **F** (`dragonfly-001` + `dragonfly-002` + `dragonfly-040`). Gain over A 1.45-2.1x, B 4.1-5.2x, C 2.8-3.7x, D 1.76-2.9x, E 1.33-2.0x, G 4.3-6.3x, H 1.15-1.20x.
- size: table fits the caches, about 66% or 95% full; hits: all keys absent:
  - Compiled for plain x86-64: **E** (`rocksdb-015`). Gain over A 2.3-3.9x, B 4.0-26x, C 3.7-7.7x, D 0.96-1.32x, F 1.42-1.93x, G 8.1-12x, H 1.69-2.2x.
  - Compiled with AVX-512 allowed: **D** (`abseil-081`). Gain over A 1.75-4.1x, B 3.4-28x, C 3.1-8.1x, E 2.1-3.5x, F 1.37-1.81x, G 7.2-11x, H 1.45-2.1x.
    - If memory is tight: **F** (`dragonfly-001` + `dragonfly-002` + `dragonfly-040`). Gain over B 2.3-18x, C 2.2-4.5x, E 1.56-1.94x, G 5.2-6.3x, H 1.06-1.19x.
- size: table far larger than the caches; hits: all keys present: **A**. Gain over B 1.54-2.6x, C 1.78-5.3x, D 1.15-1.60x, E 1.46-2.4x, F 2.0-2.6x, G 6.3-7.0x, H 2.0-2.4x.
  - If memory is tight: **E** (`rocksdb-015`). Gain over B 0.75-1.52x, C 0.85-3.1x, F 1.09-1.39x, G 3.0-4.3x, H 0.95-1.40x. Slower than B in "1384120 keys, 66%, found" (compiled with AVX-512), C in "1384120 keys, 66%, found" (compiled with AVX-512).
- size: table far larger than the caches; hits: half or more of the keys absent: **D** (`abseil-081`). Gain over A 1.06-3.3x, B 2.2-22x, C 2.3-9.0x, E 0.89-3.9x, F 1.01-2.4x, G 4.5-14x, H 1.07-3.1x. Slower than E in "1824522 keys, 87%, half found" (compiled for plain x86-64).
  - If memory is tight:
    - Compiled for plain x86-64: **E** (`rocksdb-015`). Gain over B 2.2-11x, C 2.1-4.3x, F 0.91-1.56x, G 4.7-6.9x, H 1.06-1.65x.
    - Compiled with AVX-512 allowed: **F** (`dragonfly-001` + `dragonfly-002` + `dragonfly-040`). Gain over B 1.49-9.6x, C 1.49-4.0x, E 1.10-2.1x, G 3.4-5.6x, H 1.05-1.38x.
- use: filling the table: **A**. Gain over B 0.76-1.77x, C 1.02-2.3x, D 1.06-2.4x, E 1.31-4.4x. Slower than B in "3891 keys, 95%, build" (compiled for plain x86-64).
  - If memory is tight: **B**. Gain over C 1.07-2.0x, E 1.39-2.9x.
- Anything else: **E** (`rocksdb-015`), the best over all measured cases without special needs.

## Notes

- See the path `absent-keys-and-table-fill` if there is memory for a table that doubles early.
- See the path `keys-of-a-table-that-is-filled-once` if the table is filled once and then only read.
- See the path `hash-table-churn-deletions` if what fills the table is the marks of deleted entries.
- See the path `buckets-of-a-table-that-grows-in-steps` if you choose where an entry may go in a table that grows group by group.
- Filling F, with its splits, takes several times as long as filling the plain tables.
- E: an insert can fail although slots are free; then the table must grow.
- B needs at least one empty slot, or the search for an absent key never ends.
- One value marks a free slot: a real key with that value needs a place of its own.
