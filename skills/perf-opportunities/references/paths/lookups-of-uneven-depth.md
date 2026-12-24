# Lookups of uneven depth

Problem: Look up a batch of keys in a chained table in which some chains are long.

## Versions

- **A**: one key after the other
- **B** `rocksdb-133`: one loop fetches all buckets, the next all first nodes, the next their names; then each chain is walked to its end
- **C** `redis-135`: a small state for each key; every turn moves one key on by one step and fetches the next node
- **D** `redis-135`: rounds over a list of the keys that are still busy, one step for each

## Go straight to

- size: table fits the caches: **A**. Gain over B 0.88-1.15x, C 1.05-1.94x, D 0.94-1.42x. Slower than B in "2000 names, 4 nodes per chain, batches of 16" (compiled for plain x86-64).
- size: table far larger than the caches; use: batches of about 4: **A**. Gain over B 0.95-1.14x, C 0.90-1.31x, D 0.84-1.32x. Slower than D in "1000000 names, 4 nodes per chain, mostly absent, batches of 4" (compiled for plain x86-64).
- size: table far larger than the caches; use: batches of 16 or more: **D** (`redis-135`). Gain over A 1.21-3.2x, B 1.09-2.8x, C 1.03-1.21x.
- Anything else: **D** (`redis-135`), the best over all measured cases without special needs.

## Notes

- See the path `batch-of-lookups-in-chains` if nearly all chains hold one node, or much work is done with each value.
- See the path `batch-of-known-lookups` if the table is flat.
- The table must not change while a batch is under way.
