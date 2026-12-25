# Filter in front of a table

Problem: Look up keys in a large hash table; a small filter can tell for many absent keys that they are not there.

Search words: bloom filter, join, probe, cache miss, blocked

## Versions

- **A** `rocksdb-038`: each key goes through a filter first, one block of the filter for each key
- **B** `rocksdb-037`: no filter: each key goes to the table
- **C** `rocksdb-038` + `memchr-004`: the filter counts what it lets through; if that is more than 70% of the first 1,000 keys, it is switched off for good
- **D** `rocksdb-038` + `duckdb-153`: the same, but the count starts again after each 50,000 keys
- **E** `rocksdb-038` + `sqlite-033`: the expected share of found keys decides before the first key whether the filter is used. Not if you do not know what part of the keys will be found.

## Go straight to

- hits: up to about 60% of the keys are found: **A** (`rocksdb-038`). Gain over B 0.73-10x, C 1.07-7.4x, D 1.07-3.9x, E 0.98-1.10x. Slower than B in "table of 64 KB, 60% found: ns per key" (compiled for plain x86-64).
- hits: about 90% of the keys or more are found: **B** (`rocksdb-037`). Gain over A 0.99-3.1x, C 1.04-3.4x, D 1.14-1.94x, E 0.93-1.02x.
- Anything else: **A** (`rocksdb-038`), the best over all measured cases without special needs.

## Notes

- See the path `filter-before-a-dear-lookup` if a look-up costs far more than one probe of a hash table.
- If the share is not known and can change, take A or D: in their worst cases they lose less than B and C do in theirs.
- The time to fill the filter is not in the figures.
