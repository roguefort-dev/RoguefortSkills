# Joins in a row with filters

Problem: Send rows through three joins, one after the other, where each join drops the rows without a partner.

Search words: hash join, bloom, selectivity, probe

## Versions

- **A**: a Bloom filter in front of each table, tested bit by bit, right before the lookup in this table
- **B**: no filters, only the tables
- **C** `rocksdb-130` + `tigerbeetle-067`: the same place, but all 8 bits of a key lie in one block and are tested at once
- **D** `rocksdb-130` + `tigerbeetle-067` + `duckdb-116`: the same, and filter blocks and table slots are prefetched 16 keys ahead when they are large
- **E** `duckdb-031`: the filters of all three joins are tested first, on the first scan; bit by bit. Not if the key of a later join comes from the table of an earlier one.
- **F** `duckdb-031` + `rocksdb-130` + `tigerbeetle-067`: all three filters first, all bits of a key at once. Not if the key of a later join comes from the table of an earlier one.
- **G** `duckdb-031` + `rocksdb-130` + `tigerbeetle-067` + `duckdb-116`: the same, with prefetches for filters and tables. Not if the key of a later join comes from the table of an earlier one.
- **H** `duckdb-031`: all three first; a filter is the lowest key, the highest key and one bit for each key between them. Not if the keys of a table are spread over a range far wider than their number. Not if the key of a later join comes from the table of an earlier one.
- **I** `duckdb-153` + `duckdb-031` + `rocksdb-130` + `tigerbeetle-067`: all bits at once; filters go in the order of the share they let through, measured in every 32nd batch, and one that drops hardly anything is left out. Not if the key of a later join comes from the table of an earlier one.

## Go straight to

- hits: at least one of the joins drops many rows; size: about 2,000 keys in each table:
  - Compiled for plain x86-64: **H** (`duckdb-031`). Gain over A 4.3-7.8x, B 4.1-6.0x, C 3.0-6.6x, D 3.2-7.1x, E 3.7-5.3x, F 2.8-4.7x, G 2.7-4.4x, I 1.75-2.8x.
    - If the keys of a table are spread over a range far wider than their number: **I** (`duckdb-153` + `duckdb-031` + `rocksdb-130` + `tigerbeetle-067`). Gain over A 1.52-4.4x, B 1.46-3.4x, C 1.07-3.8x, D 1.15-4.0x, E 1.31-3.0x, F 0.99-2.7x, G 0.95-2.5x.
      - If the key of a later join comes from the table of an earlier one: **C** (`rocksdb-130` + `tigerbeetle-067`). Gain over A 1.17-1.42x, B 0.91-1.36x, D 1.07x.
  - Compiled with AVX-512 allowed: **I** (`duckdb-153` + `duckdb-031` + `rocksdb-130` + `tigerbeetle-067`). Gain over A 3.7-14x, B 3.4-10x, C 1.48-7.1x, D 1.48-7.1x, E 3.2-9.4x, F 1.12-2.8x, G 1.06-2.5x, H 0.83-1.81x. Slower than H in "three joins, 2000 keys, each drops half" (compiled with AVX-512).
    - If the key of a later join comes from the table of an earlier one: **C** (`rocksdb-130` + `tigerbeetle-067`). Gain over A 2.0-2.5x, B 1.46-2.3x, D 1.00-1.01x.
- hits: at least one of the joins drops many rows; size: hundreds of thousands of keys in each table:
  - Compiled for plain x86-64: **H** (`duckdb-031`). Gain over A 3.6-5.6x, B 3.5-4.5x, C 2.3-4.5x, D 2.2-4.3x, E 3.0-3.7x, F 1.80-2.5x, G 2.4-3.6x, I 0.95-1.78x.
    - If the keys of a table are spread over a range far wider than their number: **I** (`duckdb-153` + `duckdb-031` + `rocksdb-130` + `tigerbeetle-067`). Gain over A 2.0-5.9x, B 1.96-4.7x, C 1.28-4.8x, D 1.24-4.5x, E 1.69-3.9x, F 1.01-2.7x, G 1.33-3.8x.
      - If the key of a later join comes from the table of an earlier one: **C** (`rocksdb-130` + `tigerbeetle-067`). Gain over A 1.24-1.57x, B 0.99-1.53x, D 0.94-0.97x.
  - Compiled with AVX-512 allowed: **I** (`duckdb-153` + `duckdb-031` + `rocksdb-130` + `tigerbeetle-067`). Gain over A 3.8-14x, B 3.6-11x, C 1.61-7.8x, D 1.44-7.0x, E 3.2-9.5x, F 1.12-3.1x, G 1.08-3.1x, H 1.02-2.4x.
    - If the key of a later join comes from the table of an earlier one: **D** (`rocksdb-130` + `tigerbeetle-067` + `duckdb-116`). Gain over A 2.0-2.7x, B 1.57-2.5x, C 1.12x.
- hits: no join drops any row: **B**. Gain over A 1.69-2.0x, C 1.19-1.71x, D 1.10-1.82x, E 1.77-2.0x, F 1.27-1.83x, G 1.21-1.85x, H 1.16-1.44x, I 0.94-1.01x.
- Anything else: **C** (`rocksdb-130` + `tigerbeetle-067`), the best over all measured cases without special needs. Gain over A 0.99-2.5x.

## Notes

- See the path `join-table-from-the-smaller-side` for the choice of the side that gets the table.
- See the path `probe-multi-column-keys` if there is one lookup and the key has several columns.
- A filter may drop rows only in joins that drop rows without a partner. In an outer join it may not.
