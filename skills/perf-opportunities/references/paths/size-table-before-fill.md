# Size table before fill

Problem: Put the keys of many rows into a new hash table when nobody knows how many different keys there are.

Search words: hash aggregation, cardinality, rehash

## Versions

- **A**: the table starts small and doubles whenever it is half full
- **B** `redis-085`: the table gets room for as many keys as there are rows
- **C** `mold-001`: a first pass over the keys estimates with a small sketch how many differ; the table gets room for that and a little more
- **D** `clickhouse-080`: the table gets room for the number of keys that the last run had. Not if there was no earlier run over similar data.
- **E** `hashbrown-020` + `redis-085`: room for all rows; each key goes into the next empty slot without a comparison and without a test for growth. Not if a key can come twice.

## Go straight to

- rate: each key comes once: **E** (`hashbrown-020` + `redis-085`). Gain over A 1.54-3.3x, B 1.08-1.21x, C 1.19-6.3x, D 1.04-1.23x.
  - If a key can come twice: **B** (`redis-085`). Gain over A 1.38-3.0x, C 1.07-5.6x, D 0.97-1.03x.
- rate: each key comes about 8 times; size: about 1,000 keys: **B** (`redis-085`). Gain over A 2.7x, C 3.1-3.2x, D 2.2-2.3x.
- rate: each key comes about 8 times; size: 100,000 keys or more: **A**. Gain over B 1.29-1.39x, C 1.00-1.14x, D 0.85-1.02x. Slower than D in "100000 keys, 8 rows each" (compiled for plain x86-64).
- Anything else: **B** (`redis-085`), the best over all measured cases without special needs. Gain over A 0.72-3.0x. Slower than A in "2000000 keys, 8 rows each" (compiled with AVX-512).

## Notes

- See the path `merge-two-hash-tables` if the entries come from another hash table.
- A remembered size that is ten times too large made the table much slower from 100,000 keys on; one that is ten times too small cost no more than A. So limit it, and store the new size after each run.
- B takes memory for all rows, even if only a few keys differ.
- The table is made anew for each run, so the time to get its memory from the system is part of all times.
- In E a key that comes twice stands in the table twice.
- Not exactly the same result: within the order of the slots: the tables end with different sizes, so a walk over them can give the keys in another order.
