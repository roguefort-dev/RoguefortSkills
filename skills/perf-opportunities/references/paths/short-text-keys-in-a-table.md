# Short text keys in a table

Problem: Give each different short text a number with a hash table.

## Versions

- **A**: hash made byte by byte; one search to look, one more to insert
- **B** `tigerbeetle-001`: one search that finds or inserts
- **C** `xxhash-005`: short texts hashed with two overlapping loads
- **D** `xxhash-005` + `tigerbeetle-001`: both, only numbers in the table
- **E** `xxhash-005` + `tigerbeetle-001`: both, short texts hashed by words
- **F** `duckdb-007` + `duckdb-011` + `xxhash-005`: the hash kept in the slot next to the number
- **G** `duckdb-007` + `duckdb-011` + `xxhash-005`: the same as F, short texts hashed by words
- **H** `duckdb-007` + `duckdb-011` + `xxhash-005` + `arrow-115`: the same as F, large tables filled more
- **I** `duckdb-007` + `duckdb-011` + `xxhash-005`: the same as F, table made at once for the number of rows. Takes more memory.
- **J** `duckdb-007`: 16 bits of the hash packed with the number
- **K** `clickhouse-065`: 7/8 full, in the order of the hash
- **L** `abseil-081`: tags for eight slots in one word
- **M** `abseil-081` + `arrow-114`: the same, numbers as narrow as the table allows
- **N** `abseil-081` + `arrow-114` + `arrow-115`: the same, large tables filled more
- **O** `abseil-081` + `tigerbeetle-085`: 16 tags in a vector register

## Go straight to

- size: up to a few hundred different texts: **I** (`duckdb-007` + `duckdb-011` + `xxhash-005`). Gain over A 1.15-1.83x, B 1.13-1.74x, C 1.04-1.17x, D 1.03-1.15x, E 1.11-1.19x, F 1.01-1.18x, G 1.12-1.17x, H 1.03-1.16x, J 1.02-1.18x, K 1.46-1.92x, L 1.10-1.21x, M 1.13-1.28x, N 1.13-1.26x, O 1.06-1.18x.
  - If memory is tight: **J** (`duckdb-007`). Gain over A 1.12-1.59x, B 1.10-1.50x, C 0.98-1.04x, D 0.98-1.02x, E 0.99-1.12x, F 0.99-1.02x, G 0.98-1.13x, H 0.98-1.01x, K 1.31-1.64x, L 0.98-1.16x, M 1.02-1.15x, N 1.01-1.14x, O 0.96-1.05x.
- size: about 10,000 different texts: **J** (`duckdb-007`). Gain over A 1.31-1.69x, B 1.24-1.61x, C 1.08-1.17x, D 1.07-1.16x, E 1.07-1.14x, F 1.04-1.09x, G 1.02-1.10x, H 1.01-1.08x, I 1.33-1.63x, K 1.32-1.53x, L 0.99-1.16x, M 1.03-1.17x, N 1.02-1.17x, O 0.97-1.05x.
- size: hundreds of thousands of different texts: **L** (`abseil-081`). Gain over A 1.39-1.64x, B 1.36-1.53x, C 1.10-1.15x, D 1.07-1.11x, E 1.07-1.14x, F 1.00-1.05x, G 1.02-1.05x, H 0.93-0.95x, I 1.10-1.17x, J 1.07-1.15x, K 1.14-1.17x, M 1.00-1.08x, N 0.93-0.95x, O 0.94-1.02x.
- Anything else: **J** (`duckdb-007`), the best over all measured cases without special needs.

## Notes

- See the path `absent-keys-and-table-fill` if the keys are numbers of a fixed size.
- F to O also search once and hash with overlapping loads.
- These hashes have no secret start value: if strangers choose the texts, they can make all of them collide.
