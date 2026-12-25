# Batch of known lookups

Problem: Look up a whole list of keys in a flat hash table and do some work with each value.

Search words: pipeline, cache miss, bulk

## Versions

- **A**: one key after another
- **B** `rocksdb-133`: groups of 4: the slots of all are fetched, then the lookups run
- **C** `rocksdb-133`: groups of 16
- **D** `seastar-082`: the slot of the key 8 places ahead is fetched in each step

## Go straight to

- size: a table that fits into the near caches (64 KB): **A**. Gain over B 0.95-1.19x, C 0.92-1.16x, D 0.96-1.06x.
- size: a table of 8 MB or more: **D** (`seastar-082`). Gain over A 1.10-2.9x, B 1.08-1.62x, C 1.05-1.44x.
- Anything else: **D** (`seastar-082`), the best over all measured cases without special needs. Gain over A 0.94-2.9x.

## Notes

- See the path `batch-of-lookups-in-chains` if an entry is found through pointers.
