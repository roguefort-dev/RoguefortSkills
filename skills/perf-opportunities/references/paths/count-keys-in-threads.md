# Count keys in threads

Problem: Count the rows of each key with several threads.

Search words: aggregation, group by

## Versions

- **A**: each thread fills a table of all keys it meets; the tables are merged by parts of the hash
- **B** `duckdb-134`: rows are first sent to parts by the hash, then each part is counted by one thread
- **C** `duckdb-010`: each thread has a small table that is written out and emptied when it is full, then merged
- **D** `clickhouse-087`: each thread has a small table that is frozen when it is full: known keys are counted there, other rows go to a buffer chosen by hash

## Go straight to

- size: about 1,000 different keys, or 90% of the rows on so few: **D** (`clickhouse-087`). Gain over A 1.08-2.5x, B 1.88-8.9x, C 0.95-1.14x.
- size: about 100,000 different keys: **A**. Gain over B 0.99-1.06x, C 2.4-2.6x, D 1.65-1.67x.
- size: a million different keys or more: **B** (`duckdb-134`). Gain over A 1.83-4.4x, C 1.27-1.97x, D 1.05-1.50x.
- order: rows with the same key lie close together: **C** (`duckdb-010`). Gain over A 1.53-1.54x, B 1.51-1.56x, D 2.1-2.2x.
- Anything else: **D** (`clickhouse-087`), the best over all measured cases without special needs. Gain over A 0.60-2.9x. Slower than A in "100K keys" (compiled for plain x86-64).

## Notes

- See the path `parts-and-slots-from-one-hash` if each part gets a hash table of its own and the question is which bits of the hash to use.
