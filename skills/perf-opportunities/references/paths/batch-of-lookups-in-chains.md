# Batch of lookups in chains

Problem: Look up a whole batch of keys in a hash table with chains, whose buckets, nodes and keys lie in different places.

Search words: interleave, cache miss

## Versions

- **A**: one key after the other
- **B** `rocksdb-133`: one loop fetches the buckets of the whole batch, then the lookups run
- **C** `rocksdb-133`: one loop fetches all buckets, the next all first nodes, the next their keys; then each chain is walked to its end
- **D** `redis-135`: a small state for each key; every turn moves one key on by one step and fetches what the next step reads
- **E** `redis-135`: rounds over a list of the keys that are still busy; each round compares one node for every key and fetches the next nodes

## Go straight to

- size: about 2,000 entries, a table that fits into the near caches: **A**. Gain over B 0.86-1.16x, C 0.86-1.20x, D 0.91-1.56x, E 0.90-1.36x. Slower than B in "2000 names, 1 node per chain, every 16th question goes 4 deep or more, batches of 16, much work for each value" (compiled with AVX-512), C in "2000 names, 1 node per chain, every 16th question goes 4 deep or more, batches of 16, much work for each value" (compiled with AVX-512).
- size: 50,000 entries or more; shape: most chains hold one node; use: batches of about 4 keys and little work for each value: **A**. Gain over B 0.94-1.24x, C 0.99-1.25x, D 1.13-1.53x, E 1.08-1.37x.
- size: some 50,000 entries; shape: most chains hold one node; use: batches of 16 or more keys, or much work for each value: **C** (`rocksdb-133`). Gain over A 1.12-1.99x, B 1.00-1.29x, D 1.00-1.22x, E 0.98-1.14x.
- size: about a million entries; shape: most chains hold one node; use: batches of 16 or more keys, or much work for each value: **E** (`redis-135`). Gain over A 1.34-3.3x, B 0.98-1.73x, C 0.98-1.44x, D 1.03-1.14x.
- size: 50,000 entries or more; shape: about 4 nodes in each chain: **E** (`redis-135`). Gain over A 1.06-4.6x, B 1.02-3.2x, C 1.01-2.4x, D 0.95-1.11x.
- Anything else: **E** (`redis-135`), the best over all measured cases without special needs. Gain over A 0.73-4.6x. Slower than A in "50000 names, short chains, batches of 4" (compiled with AVX-512).

## Notes

- See the path `batch-of-known-lookups` if the table is flat.
- The table must not change while a batch is under way.
- Write each answer to the place of its key: D and E finish short chains first.
- B to E work with the values after the whole batch is looked up. A does it behind each lookup, so the processor cannot look ahead to the next key.
- "Much work" was about 200 instructions that wait for each other.
