# Insert groups in batches

Problem: Give each key its group number from a hash table and insert the keys that are not there yet.

Search words: group by, aggregation

## Versions

- **A**: one key after the other: hash, look up, insert if absent
- **B** `duckdb-116`: for 64 keys at a time all hashes are computed and their slots requested ahead, then the ordinary loop runs
- **C** `redis-135`: stages for 64 keys: hash all, request all, read all slots; each key is then looked up again before the insert
- **D** `redis-135`: the same stages, but looked up again only if the table has changed since the stage began
- **E** `highway-034` + `duckdb-009`: after the requests, the hits of the first slot are finished without a branch; the other keys go to a list and through the ordinary loop

## Go straight to

- size: the table fits the cache; hits: nearly all keys are there already, or a new key comes again at once: **A**. Gain over B 1.04-1.29x, C 1.86-2.1x, D 1.45-1.96x, E 0.90-1.35x.
- size: the table is far larger than the cache: **A**. Gain over B 0.77-1.01x, C 1.03-1.41x, D 1.06-1.44x, E 0.90-1.22x. Slower than B in "table of 128 MB, all are new, each twice in a row: ns per key" (compiled for plain x86-64), E in "table of 128 MB, half are new, each once: ns per key" (compiled for plain x86-64).
- size: the table fits the cache; hits: about half of the keys are new, in random order: **E** (`highway-034` + `duckdb-009`). Gain over A 1.30-1.36x, B 1.23-1.28x, C 2.3-2.4x, D 2.3-2.4x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `probe-multi-column-keys` if keys are only looked up.
- See the path `table-rows-found-then-added` if whole rows with known numbers are added up.
- The keys must be hashed again after the table has grown. Test for room before each group of 64 keys.
- The numbers follow the order in which new keys arrive in every version.
- The key zero marks an empty slot here and needs a place of its own.
