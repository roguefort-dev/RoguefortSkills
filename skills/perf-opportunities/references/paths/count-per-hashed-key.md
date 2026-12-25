# Count per hashed key

Problem: Count the rows of each 64-bit key with one hash table on one thread.

Search words: aggregation, group by

## Versions

- **A**: a slot holds the address of a counter that lies elsewhere
- **B** `folly-080`: a slot holds a 32-bit number, the counter lies in an array
- **C** `clickhouse-064`: the counter lies in the slot
- **D** `clickhouse-064` + `duckdb-094`: the last key and its slot are kept, an equal key skips the look-up
- **E** `clickhouse-064` + `duckdb-094`: the last key is kept and the length of the run is counted; the table is touched when the key changes
- **F** `clickhouse-064` + `clickhouse-057`: 64 keys are compared with their neighbours, and there is one look-up for each run

## Go straight to

- order: equal keys seldom follow each other: **C** (`clickhouse-064`). Gain over A 1.17-1.56x, B 1.05-1.44x, D 1.01-1.09x, E 0.94-1.04x, F 1.00-1.09x.
- order: runs of equal keys (2 or more): **F** (`clickhouse-064` + `clickhouse-057`). Gain over A 1.41-7.5x, B 1.21-6.1x, C 1.18-6.1x, D 1.03-1.77x, E 0.65-1.75x. Slower than E in "100000 keys, runs of 100" (compiled for plain x86-64).
- Anything else: **F** (`clickhouse-064` + `clickhouse-057`), the best over all measured cases without special needs. Gain over A 1.11-7.5x.

## Notes

- See the path `totals-by-a-short-key` if the key has 2, 4 or 8 bytes and values are added up.
- See the path `count-keys-in-threads` if several threads count.
- See the path `sum-per-hashed-key` if a value is added up for each key.
- A slot with the key 0 counts as empty here: count the key 0 apart, or mark the used slots in another way.
