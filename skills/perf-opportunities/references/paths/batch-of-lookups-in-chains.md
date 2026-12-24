# Batch of lookups in chains

Problem: Look up a whole list of keys in a hash table with chains, whose nodes, keys and values lie in different places.

## Versions

- **A**: one key after another
- **B** `rocksdb-133`: groups of 8: the buckets of all are fetched, then the lookups run
- **C** `rocksdb-133`: groups of 16
- **D** `redis-135`: 8 lookups take turns; each goes one step (bucket, node, key, value) and fetches what the next step reads
- **E** `redis-135`: the same with 16 lookups

## Go straight to

- size: about 1,000 entries, or some 10,000 with little work for each value: **A**. Gain over B 1.01-1.14x, C 1.02-1.17x, D 0.91-1.86x, E 0.96-2.3x.
- size: some 10,000 entries; use: much work for each value: **D** (`redis-135`). Gain over A 2.0x, B 1.89-1.91x, C 1.88-1.91x, E 1.01-1.03x.
- size: millions of entries: **E** (`redis-135`). Gain over A 1.29-4.7x, B 1.48-4.1x, C 1.38-4.0x, D 1.38-1.44x.
- Anything else: **E** (`redis-135`), the best over all measured cases without special needs.

## Notes

- See the path `batch-of-known-lookups` if the table is flat.
- See the path `lookups-of-uneven-depth` if many chains hold several nodes, or a batch holds only about 4 keys.
- The table must not change while the lookups are under way.
- If the order of the answers counts, write each one to the place of its key.
- Not exactly the same result: within the order in which the values are used: D and E finish short chains first.
