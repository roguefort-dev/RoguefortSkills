# Bounded cache asked then filled

Problem: A cache with a fixed number of places is asked for a key; after a miss the value is worked out and stored in the place of another one.

Search words: set associative, direct-mapped, eviction, fingerprint

## Versions

- **A**: each key may lie in 8 places from any start, found with a division; after a miss the places are searched again for a victim
- **B** `rocksdb-135`: 8 places in one cache line, number of the line by division, searched again after a miss
- **C** `rocksdb-135` + `redis-001`: the same, but the first search remembers the victim
- **D** `rocksdb-135` + `redis-001` + `tigerbeetle-002`: the same, and the line is found with a multiplication
- **E** `rocksdb-135` + `redis-001` + `tigerbeetle-002` + `tigerbeetle-085`: keys and values lie apart; 8 keys are compared with one vector instruction
- **F** `rocksdb-135` + `redis-001` + `tigerbeetle-002`: three short keys are packed into one word, compared one by one. Not if a key has more bits than the number of its line and the packed part together.
- **G** `rocksdb-135` + `redis-001` + `tigerbeetle-002` + `abseil-083`: three keys in one word, compared together with integer arithmetic. Not if a key has more bits than the number of its line and the packed part together.
- **H** `valkey-071`: a line holds a mask, a tag byte for each place and the numbers of the records, which lie elsewhere. Takes more memory.

## Go straight to

- size: 64 MB; hits: nearly all: **E** (`rocksdb-135` + `redis-001` + `tigerbeetle-002` + `tigerbeetle-085`). Gain over A 1.11-1.12x, B 1.55-1.56x, C 1.56-1.65x, D 1.49-1.50x, F 1.34-1.35x, G 1.37x, H 3.3-3.4x.
- size: 64 MB; hits: many missing: **F** (`rocksdb-135` + `redis-001` + `tigerbeetle-002`). Gain over A 1.19-1.27x, B 1.20-1.24x, C 1.45-1.80x, D 1.39-1.50x, E 1.18x, G 0.96x, H 1.22-1.28x.
  - If a key has more bits than the number of its line and the packed part together: **A**. Gain over B 0.98-1.01x, C 1.22-1.42x, D 1.17-1.18x, E 0.93-0.99x, H 1.01-1.03x.
- size: 512 KB, fits into the cache of the core; hits: nearly all: **E** (`rocksdb-135` + `redis-001` + `tigerbeetle-002` + `tigerbeetle-085`). Gain over A 1.34-1.43x, B 3.7-4.0x, C 3.7-4.1x, D 3.3-3.4x, F 2.3-2.6x, G 1.25-1.40x, H 2.2-2.4x.
- size: 512 KB, fits into the cache of the core; hits: many missing: **E** (`rocksdb-135` + `redis-001` + `tigerbeetle-002` + `tigerbeetle-085`). Gain over A 1.74-1.81x, B 1.78-1.83x, C 1.80-1.85x, D 1.54-1.58x, F 1.33-1.39x, G 1.08-1.12x, H 1.20-1.23x.
- Anything else: **E** (`rocksdb-135` + `redis-001` + `tigerbeetle-002` + `tigerbeetle-085`), the best over all measured cases without special needs. Gain over A 1.01-1.81x.

## Notes

- Packed keys leave out the bits that the number of the line gives: this is right only if the key is mixed in a way that can be undone.
- F and G miss more often: if a value is dear to work out, weigh that against the time of the search.
- A to E keep the key plus one, and 0 marks an empty place: the largest key needs a case of its own.
- Not exactly the same result: within which entries are still there: a miss works out the value again, a wrong value never comes.
