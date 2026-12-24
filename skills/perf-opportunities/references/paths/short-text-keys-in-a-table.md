# Short text keys in a table

Problem: Give each different short text a number with a hash table.

## Versions

- **A**: hash made byte by byte; one search to look, one more to insert
- **B** `tigerbeetle-001`: one search that finds or inserts
- **C** `xxhash-005`: short texts hashed with two overlapping loads
- **D** `xxhash-005` + `tigerbeetle-001`: both, only numbers in the table
- **E** `xxhash-005` + `tigerbeetle-001`: both, short texts hashed by words
- **F** `duckdb-007` + `duckdb-011`: the hash kept in the slot next to the number
- **G** `duckdb-007` + `duckdb-011` + `xxhash-005`: the same with the hash for short texts
- **H** `duckdb-007` + `duckdb-011` + `xxhash-005` + `arrow-115`: the same, large tables filled more
- **I** `duckdb-007` + `duckdb-011` + `xxhash-005`: the same, table made for the expected number of texts
- **J** `duckdb-007`: 16 bits of the hash packed with the number
- **K** `clickhouse-065`: 7/8 full, in the order of the hash
- **L** `abseil-081`: tags for eight slots in one word
- **M** `abseil-081` + `arrow-114`: the same, numbers as narrow as the table allows
- **N** `abseil-081` + `arrow-114` + `arrow-115`: the same, large tables filled more
- **O** `abseil-081` + `tigerbeetle-085`: 16 tags in a vector register

## Go straight to

- up to a few hundred texts: **I** (`duckdb-007` + `duckdb-011` + `xxhash-005`). Faster than A 1.15-1.83x, B 1.13-1.74x, C 1.04-1.17x, D 1.03-1.15x, E 1.11-1.19x, F 1.01-1.18x, G 1.12-1.17x, H 1.03-1.16x, J 1.02-1.18x, K 1.46-1.92x, L 1.1-1.21x, M 1.13-1.27x, N 1.13-1.26x, O 1.06-1.18x.
- about 10,000 texts: **O** (`abseil-081` + `tigerbeetle-085`). Faster than A 1.29-1.75x, B 1.22-1.66x, C 1.05-1.2x, D 1.03-1.16x, E 1.05-1.16x, F 1.02-1.1x, G 1.0-1.11x, H 1.0-1.11x, I 1.38-1.56x, J 0.96-1.04x, K 1.33-1.49x, L 1.03-1.11x, M 1.06-1.13x, N 1.06-1.12x.
- hundreds of thousands of texts: **N** (`abseil-081` + `arrow-114` + `arrow-115`). Faster than A 1.47-1.73x, B 1.45-1.63x, C 1.17-1.22x, D 1.12-1.18x, E 1.13-1.2x, F 1.04-1.12x, G 1.07-1.11x, H 0.97-1.01x, I 1.15-1.24x, J 1.12-1.21x, K 1.21-1.25x, L 1.05-1.07x, M 1.07-1.13x, O 1.01-1.06x.
