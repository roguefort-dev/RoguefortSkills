# Prefilter rows by join keys

Problem: Drop the rows whose key has no partner in a join, when the join table is an array indexed by the key.

Search words: semi-join, pushdown, bloom filter

## Versions

- **A**: a Bloom filter is built from the keys and asked for each row
- **B** `tigerbeetle-067`: a Bloom filter whose bits for a key all lie in one block of 256 bits
- **C** `duckdb-031`: a bitmap with one bit for each possible key
- **D** `clickhouse-004` + `duckdb-001`: no filter is built; the join table itself is asked, and the rows that pass are listed
- **E**: no list of rows: each row looks into the join table and goes on if there is a partner

## Go straight to

- size: far more possible keys than rows: **E**. Gain over A 25-46x, B 18-50x, C 4.8-8.8x, D 1.23-2.5x.
- size: rows about as many as possible keys, or more:
  - Compiled for plain x86-64: **C** (`duckdb-031`). Gain over A 3.7-14x, B 3.0-11x, D 1.13-2.8x, E 1.34-3.7x.
  - Compiled with AVX-512 allowed: **E**. Gain over A 4.8-25x, B 1.31-5.8x, C 0.63-2.5x, D 1.76-3.6x. Slower than C in "33554432 slots, 4000000 rows, 1% pass" (compiled with AVX-512).
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 2.2-46x.

## Notes

- See the path `filter-before-a-dear-lookup` if the join table is a general hash map.
- See the path `filter-on-one-side-of-a-join` if the query itself names one key.
- A Bloom filter (A, B) lets some rows without a partner through; the join table still has to be asked for the rows that pass.
