# Sum per hashed key

Problem: Add up a value for each 64-bit key with a hash table on one thread.

Search words: hash aggregation, group by, open addressing, linear probing

## Versions

- **A**: the map of the library with its safe hash
- **B**: the map of the library with a cheap hash of one multiplication. Not if somebody else can choose the keys.
- **C**: a table of 32-bit group numbers; keys and sums stand in dense lists. Not if somebody else can choose the keys.
- **D** `clickhouse-064`: key and sum stand in the slot of the table. Not if somebody else can choose the keys.
- **E**: as C; the hashes of 256 rows are made first, and the slots are prefetched when the table is large. Not if somebody else can choose the keys.
- **F** `duckdb-094`: as C; the key before and its group are kept, and an equal key skips the table. Not if somebody else can choose the keys.
- **G** `postgresql-038`: the rows are split into 64 parts by their hash first; then each part has a table. Takes more memory. Not if somebody else can choose the keys.
- **H** `duckdb-040`: a small table that fits the cache takes the frequent keys; what it pushes out is split into 64 parts. Takes more memory. Not if somebody else can choose the keys.
- **I**: the rows are sorted by key, then added up. Takes more memory.

## Go straight to

- size: about 10 keys: **D** (`clickhouse-064`). Gain over A 5.3-7.3x, B 1.28-1.81x, C 1.42-1.88x, E 1.41-2.2x, F 1.01-1.89x, G 2.9-3.9x, H 1.37-2.3x, I 1.67-3.6x.
  - If somebody else can choose the keys: **I**. Gain over A 1.94-3.3x.
    - If memory is tight: **A**.
- size: about 1,000 keys; order: some keys are far more frequent, or short runs of equal keys: **D** (`clickhouse-064`). Gain over A 4.1-6.1x, B 1.08-1.43x, C 1.46-1.76x, E 1.43-2.1x, F 1.18-1.68x, G 2.3-4.3x, H 1.60-1.83x, I 3.9-4.4x.
  - If somebody else can choose the keys: **A**. Gain over I 0.73-0.95x. Slower than I in "100,000 rows, 1,000 keys, skewed" (compiled with AVX-512).
- size: about 1,000 keys; order: all keys about equally often: **B**. Gain over A 4.0-4.4x, C 1.94-2.2x, D 1.37-1.56x, E 1.84-2.3x, F 1.69-1.97x, G 2.1-3.8x, H 1.42-2.0x, I 3.8x.
  - If somebody else can choose the keys: **A**. Gain over I 0.94-0.95x.
- size: about 100,000 keys; order: equal keys seldom follow each other: **B**. Gain over A 2.0-2.5x, C 1.10-1.22x, D 1.15-1.41x, E 1.28-1.63x, F 1.04-1.13x, G 0.92-1.17x, H 1.67-1.72x, I 2.0-2.7x.
  - If somebody else can choose the keys: **A**. Gain over I 1.01-1.09x.
- size: about 100,000 keys; order: short runs of equal keys: **F** (`duckdb-094`). Gain over A 2.9-3.1x, B 1.45-1.60x, C 1.23-1.34x, D 1.60-1.66x, E 1.27x, G 1.50-1.58x, H 1.87-2.0x, I 3.9-4.0x.
  - If somebody else can choose the keys: **A**. Gain over I 1.28-1.33x.
- size: about a million keys; order: all keys about equally often: **G** (`postgresql-038`). Gain over A 2.6-2.7x, B 1.20-1.24x, C 1.68-1.70x, D 1.50-1.52x, E 1.84-1.91x, F 1.58x, H 1.47-1.49x.
  - If memory is tight: **B**. Gain over A 2.2x, C 1.37-1.40x, D 1.23-1.25x, E 1.49-1.59x, F 1.28-1.32x.
    - If somebody else can choose the keys: **A**.
- size: about a million keys; order: some keys are far more frequent: **B**. Gain over A 2.5-2.6x, C 1.43-1.63x, D 1.30-1.43x, E 2.3x, F 1.32-1.50x, G 1.25-1.31x, H 1.96-2.0x.
  - If somebody else can choose the keys: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `count-per-hashed-key` if rows are counted and nothing is added up.
- See the path `sum-per-small-code` if the keys are small numbers.
- Whoever chooses the keys can make them collide in a cheap hash, and the table then gets very slow.
- D marks an empty slot with the key 0, so the key 0 is added up apart.
- All tables start small and grow. E prefetches only the slots, not the lists of keys and sums.
- I was not timed with 2 million rows.
- Not exactly the same result: within the order of the groups; the sums are the same.
