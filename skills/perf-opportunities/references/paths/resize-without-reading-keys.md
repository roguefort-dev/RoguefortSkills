# Resize without reading keys

Problem: Double or halve a hash table whose slots point to text keys.

Search words: rehash, stored hash, open addressing

## Versions

- **A**: every key is read and hashed again
- **B**: the same, with the keys fetched ahead of time
- **C** `duckdb-011`: the whole hash stands in the slot beside the pointer. Takes more memory.
- **D** `dragonfly-004`: 16 bits of the hash stand in the unused upper bits of the pointer

## Go straight to

- size: any: **D** (`dragonfly-004`). Gain over A 1.29-11x, B 1.39-5.0x, C 0.31-5.7x. Slower than C in "double, 2048 keys" (compiled with AVX-512).

## Notes

- See the path `buckets-of-a-table-that-grows-in-steps` if the table must not stop while it grows.
- See the path `entries-hashed-again-on-growth` if the table has no room for bits of the hash.
- The spare bits of a pointer last for some doublings; after that the keys must be hashed once more. Check that your system leaves the upper 16 bits free.
