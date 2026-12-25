# Keys with two possible buckets

Problem: Look up keys of 16 bytes in a hash table that gives each key two possible buckets of 8 entries; the keys lie in an array beside the table.

Search words: cuckoo, fingerprint, signature, partial-key

## Versions

- **A**: both hashes of 32 bits stand in each entry; the entries are compared one after the other
- **B** `dpdk-002`: only 16 bits of the hash stand in an entry; the other bucket is the present one XOR these bits; entries one after the other
- **C** `dpdk-002` + `abseil-081`: the same, the 8 stored pieces of a bucket are compared at once
- **D** `dpdk-002` + `abseil-081` + `rocksdb-133`: the same for 32 keys in stages: fetch the buckets, then the keys, then compare. Not if the keys come one at a time.
- **E** `abseil-081`: another table: a byte with 7 bits of the hash for each slot, 16 compared at once, the next group if none of them is empty. Not if the table must keep its two buckets for each key.
- **F** `abseil-081` + `rocksdb-133`: that table for 32 keys in stages. Not if the keys come one at a time. Not if the table must keep its two buckets for each key.

## Go straight to

- size: up to about 100,000 keys; hits: all keys present: **C** (`dpdk-002` + `abseil-081`). Gain over A 2.2-2.7x, B 2.2-2.5x, D 1.01-1.56x, E 0.92-1.08x, F 1.09-1.50x.
- size: up to about 100,000 keys; hits: half of the keys absent: **B** (`dpdk-002`). Gain over A 1.02-1.12x, C 0.86-0.98x, D 0.99-1.37x, E 1.35-1.49x, F 1.77-2.5x. Slower than C in "111,000 keys, half absent" (compiled with AVX-512).
- size: millions of keys: **D** (`dpdk-002` + `abseil-081` + `rocksdb-133`). Gain over A 2.2-2.5x, B 1.80-2.2x, C 1.42-1.84x, E 1.82-1.99x, F 1.19-1.57x.
  - If the keys come one at a time: **C** (`dpdk-002` + `abseil-081`). Gain over A 1.36-1.57x, B 1.19-1.28x, E 1.02-1.40x.
- use: memory counts (fewest bytes per key): **E** (`abseil-081`). Gain over A 3.2x, C 1.60x.
  - If the table must keep its two buckets for each key: **C** (`dpdk-002` + `abseil-081`). Gain over A 2.0x.
- Anything else: **C** (`dpdk-002` + `abseil-081`), the best over all measured cases without special needs. Gain over A 1.05-2.7x.

## Notes

- See the path `absent-keys-and-table-fill` if the table has one place to start from for each key, and the question is how full it gets.
- See the path `hash-table-nearly-full` if entries are added while the table is nearly full.
- See the path `batch-of-known-lookups` if the table is flat and the question is only how to look up a list of keys.
- All tables were about 85% full. Memory was counted for A, C and E; B and D use the table of C, F that of E. The buckets of A are filled up to two cache lines, 128 bytes, of which 96 are used.
- The stored bits must reach every bit of the bucket number: with 16 bits a table can have up to 65,536 buckets for two free choices; in a larger one the two buckets lie near each other.
- The number of buckets must be a power of two, and an entry with a stored piece of zero must not be taken for an empty one.
- E and F need at least one empty slot: in a full table the search for an absent key never ends.
- D and F take whole groups of 32 keys; the rest needs C or E.
