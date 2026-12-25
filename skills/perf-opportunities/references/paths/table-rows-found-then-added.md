# Table rows found then added

Problem: A first loop finds the numbers of 4 or 30 rows of a table, a second loop adds these rows to a sum.

Search words: embedding, cache miss, random access

## Versions

- **A**: no prefetch
- **B** `duckdb-116`: the first loop prefetches the first cache line of each row
- **C** `duckdb-116`: the first two lines of each row
- **D** `duckdb-116`: all lines of each row
- **E** `duckdb-116`: the middle line of each row
- **F** `duckdb-116`: a loop of its own between the two reads one number of each row
- **G** `duckdb-116`: the second loop prefetches the first line of the row after the next
- **H** `duckdb-116` + `snappy-012`: as B, but only if there are more than 8 rows

## Go straight to

- size: a table of 8 MB or more; shape: rows of about 256 bytes: **B** (`duckdb-116`). Gain over A 1.07-1.36x, C 0.99-1.03x, D 0.99-1.09x, E 0.99-1.03x, F 1.07-1.21x, G 0.94-1.15x, H 0.99-1.30x.
- size: a table of 8 MB or more; shape: rows of about 2,000 bytes: **A**. Gain over B 0.90-1.00x, C 0.89-1.00x, D 0.95-1.18x, E 0.95-1.02x, F 0.96-1.04x, G 0.93-1.00x, H 0.94-1.01x. Slower than C in "4 rows of 2048 bytes, table 128 MB" (compiled for plain x86-64).
- size: a table that fits into the second cache (256 KB): **A**. Gain over B 0.94-1.03x, C 0.98-1.04x, D 1.09-1.80x, E 0.94-1.03x, F 1.02-1.07x, G 1.00-1.14x, H 0.97-1.01x.
- Anything else: **B** (`duckdb-116`), the best over all measured cases without special needs. Gain over A 0.97-1.36x.

## Notes

- See the path `objects-marked-through-a-graph` if the next address comes out of the object itself.
- See the path `insert-groups-in-batches` if the rows are found by a key in a hash table.
- Whole rows are read here, and B and E took nearly the same time. If only a part of each row is read, prefetch the line that is read first (`folly-055`).
