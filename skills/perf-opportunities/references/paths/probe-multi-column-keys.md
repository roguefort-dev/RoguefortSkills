# Probe multi column keys

Problem: Look up the rows of a batch in a hash table whose keys have one or several columns; each key is there at most once.

Search words: hash join, fingerprint

## Versions

- **A**: for each row: hash of all columns, then the slots one by one, and all columns are compared at every used slot
- **B** `duckdb-007`: 16 bits of the hash stand in the slot, and the row is read only if they fit
- **C** `duckdb-007`: the same, and the hashes of the batch are made column by column first
- **D** `duckdb-007` + `duckdb-009`: the batch moves together: a list of rows whose hash bits fit is compared column by column, and the rest goes on to the next slot
- **E** `duckdb-007` + `duckdb-009`: all pairs of rows with fitting hash bits are listed first, then one loop for each column drops the wrong ones
- **F** `duckdb-007` + `duckdb-116`: hashes by column, and the slot of the row 12 places ahead is prefetched
- **G** `duckdb-007` + `highway-034`: groups of 32 rows: all slots are prefetched, then the rows they name, then the lookups are finished

## Go straight to

- size: a table of about 2,000 rows: **C** (`duckdb-007`). Gain over A 1.22-2.3x, B 1.06-1.58x, D 1.13-1.49x, E 1.01-2.5x, F 0.98-1.03x, G 1.01-1.14x.
- size: a table of about 60,000 rows: **F** (`duckdb-007` + `duckdb-116`). Gain over A 1.52-3.0x, B 1.27-1.85x, C 1.14-1.28x, D 1.29-1.65x, E 1.16-2.8x, G 1.02-1.18x.
- size: a table of millions of rows, larger than the caches: **F** (`duckdb-007` + `duckdb-116`). Gain over A 1.94-3.8x, B 1.60-2.9x, C 1.18-1.96x, D 1.06-1.66x, E 1.14-1.98x, G 0.97-1.61x.
- Anything else: **F** (`duckdb-007` + `duckdb-116`), the best over all measured cases without special needs. Gain over A 1.20-3.8x.

## Notes

- See the path `joins-in-a-row-with-filters` if several joins follow each other.
- See the path `insert-groups-in-batches` if keys that are not there are inserted.
- The hash was a simple one. If strangers choose the keys, take one with a secret start value.
- The best distance for the prefetch depends on the processor and the memory; try a few values.
- Lists of matches pay only if the table is larger than the caches and most keys are found; in the cache they were slower than one row at a time with the same hashes.
- The groups also prefetch the rows, which are seldom read if few keys are found; then they were slower than the prefetch of the slots alone.
