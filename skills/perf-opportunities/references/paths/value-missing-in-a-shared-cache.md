# Value missing in a shared cache

Problem: Look values up in a cache that several threads share, and compute a value that is missing.

Search words: concurrent map, lock, read-through, cache stampede

## Versions

- **A**: one lock for the whole cache; it is held while a missing value is computed
- **B** `haproxy-115`: one lock, but a missing value is computed without it; if another thread was faster, the second result is thrown away. Not if no value may be computed more than once.
- **C** `sqlite-176`: each entry has a lock; the value is computed while only that lock is held
- **D** `sqlite-176` + `haproxy-115`: each entry has a lock, and the value is computed without it. Not if no value may be computed more than once.
- **E** `rocksdb-106`: values are read as atomic words without a lock; a miss takes one lock for 16 entries, looks again and computes. Not if a value does not fit into one atomic word.
- **F** `haproxy-115`: no lock at all: a miss computes the value and puts it in place with one atomic exchange. Not if no value may be computed more than once. Not if a value does not fit into one atomic word.

## Go straight to

- threads: 1: **A**. Gain over B 1.00x, C 1.00x, D 1.00-1.01x, E 0.93-1.00x, F 0.90-1.00x.
- threads: 4 to 8; size: a small cache that all threads ask at once; use: a value costs well below a microsecond; hits: about 1 lookup in 40 misses: **F** (`haproxy-115`). Gain over A 12-31x, B 9.3-30x, C 1.81-7.4x, D 1.85-7.2x, E 1.39-2.7x.
  - If no value may be computed more than once: **E** (`rocksdb-106`). Gain over A 8.6-12x, C 1.30-2.8x.
    - If a value does not fit into one atomic word: **C** (`sqlite-176`). Gain over A 4.2-6.7x.
- threads: 4 to 8; size: a small cache that all threads ask at once; use: a value costs 10 to 20 microseconds; hits: about 1 lookup in 40 misses: **C** (`sqlite-176`). Gain over A 3.1-9.1x, B 1.03-1.34x, D 0.95-1.02x, E 1.52-2.4x, F 0.94-1.00x.
- threads: 4 to 8; size: thousands of entries; hits: more than a third of the lookups miss: **C** (`sqlite-176`). Gain over A 3.9-12x, B 0.97-8.1x, D 0.99-1.01x, E 0.98-1.02x, F 0.96-1.03x.
- Anything else: **C** (`sqlite-176`), the best over all measured cases without special needs. Gain over A 1.00-12x.

## Notes

- See the path `slow-work-for-one-key-at-a-time` if the work for a key is long and all others who want it should wait for its result.
- Without a lock around the computing, 1.1 to 1.5 values were computed for each one needed in the small cache and at most 1.01 in the large one. It depends on chance.
- The slots were fixed and nothing was ever thrown out. An exchange of pointers also needs a rule for when the old object may be freed.
- In the versions with atomic words 0 marks an empty slot. If 0 can be a value, choose another mark, or it is computed again and again.
