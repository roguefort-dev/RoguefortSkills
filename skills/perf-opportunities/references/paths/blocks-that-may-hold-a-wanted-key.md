# Blocks that may hold a wanted key

Problem: Find the blocks of a column, each with its smallest and largest value, that may hold one of many wanted keys.

Search words: zone map, min/max, pruning, statistics, bloom filter

## Versions

- **A**: for each block a loop over all keys, with a branch for each
- **B** `clickhouse-060`: lowest and highest values stand in two arrays; each key is compared with all blocks in lanes
- **C** `datafusion-028`: the keys are sorted once; one binary search for each block finds the first key that is not below its lowest value
- **D** `datafusion-028`: sorted keys as before, but the search goes on from the place of the block before
- **E** `duckdb-031`: smallest and largest key, and a map of 65,536 parts between them that says where keys lie. Not if a block that is read in vain costs much.
- **F** `duckdb-031`: the same with a map of 1,024 parts. Not if a block that is read in vain costs much.
- **G** `duckdb-031`: only the smallest and the largest key are compared with the range of the block. Not if the wanted keys are spread over the whole range of values: nearly every block passes then. Not if a block that is read in vain costs much.

## Go straight to

- size: a handful of keys: **G** (`duckdb-031`). Gain over A 3.3-4.7x, B 2.1-7.2x, C 2.6-3.3x, D 3.1-6.5x, E 2.5-22x, F 1.51-1.74x.
  - If the wanted keys are spread over the whole range of values: nearly every block passes then: **F** (`duckdb-031`). Gain over A 2.0-3.0x, B 1.34-4.8x, C 1.59-2.1x, D 1.91-3.7x, E 1.65-14x.
    - If a block that is read in vain costs much: **C** (`datafusion-028`). Gain over A 1.28-1.64x, B 0.74-2.5x, D 1.07-2.2x. Slower than B in "5 keys in three clusters, ranges anywhere" (compiled with AVX-512).
- size: about a thousand keys; order: blocks rise with their values: **G** (`duckdb-031`). Gain over A 655-907x, B 129-200x, C 10-11x, D 3.9-4.0x, E 3.4-4.7x, F 1.65-1.88x.
  - If the wanted keys are spread over the whole range of values: nearly every block passes then: **F** (`duckdb-031`). Gain over A 348-552x, B 71-118x, C 5.8-6.2x, D 2.1-2.4x, E 1.80-2.8x.
    - If a block that is read in vain costs much: **D** (`datafusion-028`). Gain over A 169-227x, B 32-50x, C 2.5-2.9x.
- size: about a thousand keys; order: blocks in any order: **G** (`duckdb-031`). Gain over A 605-856x, B 114-192x, C 11-17x, D 20-33x, E 17-22x, F 1.68-2.3x.
  - If the wanted keys are spread over the whole range of values: nearly every block passes then: **F** (`duckdb-031`). Gain over A 265-510x, B 57-108x, C 6.3-8.6x, D 12-17x, E 7.6-13x.
    - If a block that is read in vain costs much: **C** (`datafusion-028`). Gain over A 36-80x, B 6.7-17x, D 1.90-1.92x.
- size: 100,000 keys: **G** (`duckdb-031`). Gain over C 45-115x, D 41-134x, E 3.4-20x, F 3.1-5.7x.
  - If the wanted keys are spread over the whole range of values: nearly every block passes then: **F** (`duckdb-031`). Gain over C 14-21x, D 13-28x, E 1.10-3.5x.
    - If a block that is read in vain costs much: **C** (`datafusion-028`). Gain over D 0.88-1.35x. Slower than D in "100000 keys in three clusters, ranges in order" (compiled for plain x86-64).
- Anything else: **C** (`datafusion-028`), the best over all measured cases without special needs. Gain over A 1.28-89x.

## Notes

- See the path `same-filter-over-unchanged-blocks` if the filter is a simple test, and the same filters come back over the same blocks.
- The times are those of the test alone. Reading a block costs far more than testing it: count how many blocks pass before you take E, F or G.
- A block with missing values or with NaN needs a rule of its own.
- Not exactly the same result: within blocks that are read in vain: A to D pass exactly the blocks whose range holds a key, E to G pass some more, none loses a block.
