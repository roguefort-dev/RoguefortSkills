# Short text keys in a table

Problem: Give each different short text a number with a hash table.

Search words: intern, tokenizer, string pool, inline key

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

- size: up to a few hundred different texts:
  - Compiled for plain x86-64: **J** (`duckdb-007`). Gain over A 1.14-1.52x, B 1.11-1.50x, C 1.02-1.04x, D 1.01-1.02x, E 0.98-1.12x, F 0.99-1.01x, G 0.99-1.12x, H 1.00-1.01x, I 0.88-1.18x, K 1.31-1.64x, L 1.00-1.15x, M 1.02-1.14x, N 1.01-1.14x, O 0.95-1.04x. Slower than I in "20000 rows, 100 texts of 9 to 16 bytes" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **I** (`duckdb-007` + `duckdb-011` + `xxhash-005`). Gain over A 1.21-1.84x, B 1.15-1.76x, C 1.05-1.19x, D 1.06-1.19x, E 1.15-1.22x, F 1.09-1.18x, G 1.14-1.18x, H 1.06-1.17x, J 1.06-1.18x, K 1.50-1.94x, L 1.12-1.23x, M 1.16-1.28x, N 1.15-1.29x, O 1.10-1.19x.
    - If memory is tight: **C** (`xxhash-005`). Gain over A 1.15-1.55x, B 1.10-1.47x, D 1.00-1.01x, E 1.01-1.14x, F 0.99-1.04x, G 0.99-1.12x, H 0.98-1.01x, J 0.99-1.01x, K 1.33-1.63x, L 0.99-1.12x, M 1.03-1.17x, N 1.02-1.16x, O 0.97-1.07x.
- size: about 10,000 different texts: **J** (`duckdb-007`). Gain over A 1.32-1.70x, B 1.25-1.60x, C 1.09-1.17x, D 1.07-1.13x, E 1.09-1.14x, F 1.04-1.08x, G 1.02-1.07x, H 1.03-1.06x, I 1.30-1.55x, K 1.32-1.52x, L 1.01-1.15x, M 1.04-1.17x, N 1.03-1.16x, O 0.97-1.07x.
- size: hundreds of thousands of different texts: **L** (`abseil-081`). Gain over A 1.38-1.68x, B 1.34-1.53x, C 1.05-1.14x, D 1.03-1.11x, E 1.05-1.12x, F 0.99-1.04x, G 1.00-1.03x, H 0.90-1.01x, I 1.06-1.10x, J 1.06-1.15x, K 1.10-1.24x, M 0.97-1.03x, N 0.92-0.97x, O 0.94-0.99x. Slower than H in "300000 rows, 200000 texts of 9 to 16 bytes" (compiled for plain x86-64).
- Anything else: **J** (`duckdb-007`), the best over all measured cases without special needs. Gain over A 1.14-1.70x.

## Notes

- See the path `absent-keys-and-table-fill` if the keys are numbers of a fixed size.
- See the path `number-of-each-text` if a whole column of texts of any length gets its numbers in one go.
- F to O also search once and hash with overlapping loads.
- These hashes have no secret start value: if strangers choose the texts, they can make all of them collide.
