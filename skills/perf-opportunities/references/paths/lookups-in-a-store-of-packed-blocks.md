# Lookups in a store of packed blocks

Problem: Look up a batch of thousands of keys first in a cache of single keys, then in a sorted store of packed blocks.

Search words: multi get, block cache

## Versions

- **A**: one key after the other in the order in which they came
- **B** `rocksdb-002`: the same, but the search goes on in the block of the key before if the key lies there
- **C** `duckdb-124`: the batch is sorted first
- **D** `duckdb-124` + `rocksdb-002`: sorted, and the search goes on from the place of the key before
- **E** `rocksdb-132`: the cache is asked for all keys first; only the misses are sorted and go to the blocks
- **F** `rocksdb-132` + `rocksdb-002`: misses sorted, and the search goes on from the place of the miss before
- **G** `rocksdb-132` + `haproxy-003`: misses sorted; each block is walked once for all its misses
- **H** `rocksdb-132` + `duckdb-021`: misses grouped by block with a counting sort, not sorted inside a block

## Go straight to

- order: keys of a batch spread over the whole store: **H** (`rocksdb-132` + `duckdb-021`). Gain over A 1.52-2.6x, B 1.51-2.8x, C 1.01-3.2x, D 1.02-3.5x, E 1.03-1.90x, F 1.02-1.96x, G 1.06-1.76x.
- order: keys of a batch close together; hits: none in the cache of keys; use: most blocks unpacked already: **A**. Gain over B 1.16-1.39x, C 1.73-1.75x, D 1.51-1.53x, E 1.68-1.84x, F 1.61-1.75x, G 1.44-1.48x, H 1.03-1.15x.
- order: keys of a batch close together; hits: most keys in the cache, or few blocks unpacked: **H** (`rocksdb-132` + `duckdb-021`). Gain over A 1.14-6.5x, B 1.09-6.9x, C 1.43-3.4x, D 1.29-3.2x, E 1.16-1.49x, F 1.05-1.38x, G 1.08-1.34x.
- Anything else: **H** (`rocksdb-132` + `duckdb-021`), the best over all measured cases without special needs. Gain over A 0.87-6.5x. Slower than A in "keys close together, 0% known, 256 blocks cached (ns)" (compiled for plain x86-64).

## Notes

- Put the answers back into the order of the questions.
- All keys asked for are in the store here. If a key can be missing, the walk of G must also stop at the end of the block, and each version must compare the key that it finds.
- H clears a counter for each block of the store in each batch: with far more blocks than keys, sort instead.
