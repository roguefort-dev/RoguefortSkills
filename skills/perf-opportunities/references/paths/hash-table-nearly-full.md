# Hash table nearly full

Problem: An open-addressing table that must be nearly full to save memory.

Search words: load factor, robin hood, cuckoo, swiss table, linear probing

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

- size: table fits the caches; hits: some or all keys present: **D** (`abseil-081`). Gain over A 0.79-2.4x, B 1.36-8.2x, C 1.15-8.2x, E 0.58-4.6x, F 0.80-4.2x, G 2.0-12x, H 0.85-4.2x. Slower than A in "3563 keys, 87%, half found" (compiled with AVX-512), E in "3563 keys, 87%, half found" (compiled for plain x86-64), F in "3563 keys, 87%, half found" (compiled with AVX-512), H in "3563 keys, 87%, half found" (compiled with AVX-512).
  - If memory is tight: **E** (`rocksdb-015`). Gain over B 0.71-7.7x, C 0.98-3.0x, F 0.70-1.55x, G 2.4-4.2x, H 0.70-1.66x. Slower than B in "2703 keys, 66%, found" (compiled for plain x86-64), F in "3563 keys, 87%, found" (compiled for plain x86-64), H in "3563 keys, 87%, found" (compiled for plain x86-64).
- size: table fits the caches, about 87% full; hits: all keys absent:
  - Compiled for plain x86-64: **E** (`rocksdb-015`). Gain over A 2.9-3.6x, B 8.4-8.7x, C 5.6-6.2x, D 3.4-4.4x, F 1.39-1.49x, G 9.2-10x, H 1.71-1.97x.
  - Compiled with AVX-512 allowed: **F** (`dragonfly-001` + `dragonfly-002` + `dragonfly-040`). Gain over A 1.82-2.2x, B 5.3-5.4x, C 3.6-3.8x, D 2.3-3.0x, E 1.84-1.87x, G 6.0-6.4x, H 1.04-1.20x.
- size: table fits the caches, about 66% or 95% full; hits: all keys absent: **D** (`abseil-081`). Gain over A 1.95-4.3x, B 3.6-34x, C 3.6-8.6x, E 0.77-3.7x, F 1.38-1.90x, G 8.7-12x, H 1.60-2.3x. Slower than E in "2703 keys, 66%, absent" (compiled for plain x86-64).
  - If memory is tight:
    - Compiled for plain x86-64: **E** (`rocksdb-015`). Gain over B 4.6-27x, C 4.1-7.9x, F 1.33-1.90x, G 8.4-11x, H 1.61-2.2x.
    - Compiled with AVX-512 allowed: **F** (`dragonfly-001` + `dragonfly-002` + `dragonfly-040`). Gain over B 2.3-20x, C 2.3-4.8x, E 1.49-1.97x, G 5.7-6.5x, H 1.08-1.19x.
- size: table far larger than the caches; hits: all keys present: **A**. Gain over B 1.34-2.0x, C 1.75-3.4x, D 1.13-1.23x, E 1.44-2.1x, F 1.84-2.0x, G 4.7-5.8x, H 1.85-2.0x.
  - If memory is tight: **B**. Gain over C 1.26-1.99x, E 0.76-1.50x, F 0.96-1.47x, G 2.8-3.6x, H 0.96-1.48x. Slower than E in "1992294 keys, 95%, found" (compiled for plain x86-64).
- size: table far larger than the caches; hits: half or more of the keys absent: **D** (`abseil-081`). Gain over A 1.16-3.3x, B 1.79-19x, C 1.92-6.7x, E 0.87-3.9x, F 0.92-2.2x, G 3.9-12x, H 1.01-2.6x. Slower than E in "1824522 keys, 87%, half found" (compiled for plain x86-64).
  - If memory is tight:
    - Compiled for plain x86-64: **E** (`rocksdb-015`). Gain over B 1.64-9.5x, C 1.99-3.5x, F 0.91-1.42x, G 3.6-6.0x, H 1.05-1.55x.
    - Compiled with AVX-512 allowed: **H**. Gain over B 1.17-7.4x, C 1.34-2.7x, E 1.13-2.1x, F 0.88-0.94x, G 2.5-4.7x. Slower than F in "1992294 keys, 95%, absent" (compiled with AVX-512).
- use: filling the table: **A**. Gain over B 0.77-2.5x, C 0.88-3.2x, D 1.03-2.5x, E 1.03-4.4x. Slower than B in "2703 keys, 66%, build" (compiled with AVX-512), C in "2703 keys, 66%, build" (compiled for plain x86-64).
  - If memory is tight: **B**. Gain over C 1.13-1.35x, E 1.34-2.1x.
- Anything else: **E** (`rocksdb-015`), the best over all measured cases without special needs. Gain over A 0.23-3.9x. Slower than A in "3891 keys, 95%, build" (compiled with AVX-512).

## Notes

- See the path `absent-keys-and-table-fill` if there is memory for a table that doubles early.
- See the path `keys-of-a-table-that-is-filled-once` if the table is filled once and then only read.
- See the path `hash-table-churn-deletions` if what fills the table is the marks of deleted entries.
- See the path `buckets-of-a-table-that-grows-in-steps` if you choose where an entry may go in a table that grows group by group.
- See the path `inserts-into-a-table-of-two-buckets` if each key has two buckets and inserts are slow.
- Filling F, with its splits, takes several times as long as filling the plain tables.
- E: an insert can fail although slots are free; then the table must grow.
- B needs at least one empty slot, or the search for an absent key never ends.
- One value marks a free slot: a real key with that value needs a place of its own.
