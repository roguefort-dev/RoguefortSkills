# Rows cached from large groups

Problem: Cache rows from a disk that belong to sorted groups; reads ask for single rows, for rows that do not exist, or for a range of a group.

Search words: negative cache, row cache, lsm

## Versions

- **A**: a group is read and cached as a whole, or not at all
- **B**: single rows are cached; nothing says what lies between them
- **C** `rocksdb-105`: the same, and a row that was not found gets an entry, too
- **D** `nginx-088`: blocks of 64 neighbouring rows are read and cached
- **E** `scylladb-031`: single rows; each entry says whether a row may be missing in front of it
- **F** `scylladb-031` + `rocksdb-105`: the same, and a row that was not found gets an entry, too

## Go straight to

- use: the number of requests counts; hits: a few rows are wanted again and again, and all exist (fewest requests): **B**. Gain over A 1.29-1.62x, C 1.00x, D 1.29-1.52x, E 1.00-1.15x, F 1.00-1.15x.
- use: the number of requests counts; hits: a few rows are wanted again and again, a third do not exist (fewest requests): **C** (`rocksdb-105`). Gain over A 1.13-1.42x, B 1.08x, D 1.13-1.33x, E 1.08-1.37x, F 1.00-1.10x.
- use: the number of requests counts; shape: some or all reads are ranges; size: groups of 1,000 rows or more (fewest requests): **E** (`scylladb-031`). Gain over A 1.08-1.13x, B 1.03-1.14x, C 1.03-1.14x, D 1.22-1.80x, F 1.00x.
- use: the number of requests counts; shape: all reads are ranges; size: groups of 5 rows, fewer than a range asks for (fewest requests): **A**. Gain over B 1.32x, C 1.32x, D 1.00x, E 1.02x, F 1.02x.
- use: the rows read from the disk count; shape: single rows are wanted (fewest rows): **B**. Gain over A 6.4-120448x, C 1.00-1.10x, D 6.4-144x, E 1.00-1.50x, F 1.00-1.22x.
- use: the rows read from the disk count; shape: some or all reads are ranges; size: groups of 1,000 rows or more (fewest rows): **E** (`scylladb-031`). Gain over A 22-5045x, B 1.12-1.14x, C 1.12-1.14x, D 2.3-7.0x, F 1.00x.

## Notes

- Nothing was timed: a program counted requests and rows for a cache of 20,000 entries.
- If all rows are wanted equally often, a cache that holds a small part of them hardly helps, and all versions send about the same number of requests.
- E and F must set the marks right at every insertion and every eviction. A wrong mark hides a row.
- An entry for a row that does not exist must go when the row is written.
- With groups of 5 rows and one read in five for a range, all versions sent nearly the same number of requests.
- A frees up to a whole group at once, 50,000 rows in the largest case; D frees at most 64, the others one row.
