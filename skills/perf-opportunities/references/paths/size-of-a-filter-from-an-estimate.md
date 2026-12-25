# Size of a filter from an estimate

Problem: Build a filter with 10 bits for each key while a file is written, though the number of its keys is only estimated beforehand.

Search words: bloom filter, bits per key, fold, buffer hashes, sst

## Versions

- **A**: the filter is sized from the estimate and filled while the keys come
- **B** `scylladb-010`: the same; at the end it is built again from the keys if its size is wrong by more than two times. Not if the keys cannot be read again at the end.
- **C** `duckdb-011`: the hashes of all keys are kept in a list; at the end the filter is sized from their number and filled. Takes more memory.
- **D**: no filter is made while the file is written; at the end the keys are read from the finished index. Not if the keys cannot be read again at the end.
- **E** `pebble-085`: the filter is sized from the estimate, but never larger than for 3 million keys

## Go straight to

- rate: the estimate is right: **C** (`duckdb-011`). Gain over A 1.17-1.45x, B 1.17-1.45x, D 1.18-1.45x, E 1.17-1.45x.
  - If memory is tight: **A**. Gain over B 1.00x, D 1.00-1.01x, E 1.00x.
- rate: the estimate is too small; use: few absent keys may pass (fewest false hits per 1000): **C** (`duckdb-011`). Gain over A 5.5-126x, B 1.00-6.2x, D 1.00x, E 5.5-126x. A and E do not do this job: if neither the keys nor their hashes can be had at the end, take a filter that grows.
  - If memory is tight: **D**. Gain over A 5.5-126x, B 1.00-6.2x, E 5.5-126x.
    - If the keys cannot be read again at the end: **A**. Gain over E 1.00x.
- rate: the estimate is too large; use: the bytes in the file count (fewest bytes per key): **B** (`scylladb-010`). Gain over A 10x, C 1.00x, D 1.00x, E 1.50-10x. C and D give a filter of the same size as B and build it only once.
  - If the keys cannot be read again at the end: **C** (`duckdb-011`). Gain over A 10x, E 1.50-10x.
    - If memory is tight: **E** (`pebble-085`). Gain over A 1.00-6.7x.

## Notes

- See the path `bit-filter-for-an-unknown-number-of-keys` if there is no estimate at all, or it can be much too small and nothing can be read again at the end.
- With an estimate ten times too small the filters of A and E let nearly every absent key pass.
- B leaves a filter that is less than two times too small as it is. If it builds again, it takes twice the time and holds two filters for a moment.
- C holds 8 bytes for each key until the end, and up to twice that in a list that doubles.
- Reading the keys from the finished index, as D and B need it, is not in the times.
- Not exactly the same result: within the share of absent keys that pass by mistake; a present key is never refused.
