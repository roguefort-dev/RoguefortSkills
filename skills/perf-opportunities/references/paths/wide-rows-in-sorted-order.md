# Wide rows in sorted order

Problem: Write the rows of a table with many columns in the order of a sort key; the rows arrive in batches.

Search words: parquet, take, external sort

## Versions

- **A** `datafusion-091` + `duckdb-034`: only the key and the place of each row are sorted; then one output column after the other is filled with a jump into the batches for each value
- **B** `datafusion-091` + `duckdb-034` + `duckdb-116`: the same, with a prefetch for the row that comes 32 places later
- **C** `duckdb-062`: before the sort the fields of each row are copied side by side; after it the rows are read in sorted order, 256 at a time, and written out as columns
- **D** `duckdb-062`: the same, but the rows themselves are moved into sorted order first, 64 at a time

## Go straight to

- use: only the first 1% of the sorted rows is wanted: **A** (`datafusion-091` + `duckdb-034`). Gain over B 0.87-1.03x, C 1.26-15x, D 1.27-15x. Slower than B in "262144 rows of 32 columns, first 1% (duckdb-034): ns per value written" (compiled with AVX-512).
- size: about 8,000 rows; use: all rows are wanted: **A** (`datafusion-091` + `duckdb-034`). Gain over B 1.06-1.28x, C 1.00-1.16x, D 0.97-1.12x.
- size: hundreds of thousands of rows with 2 columns; use: all rows are wanted: **A** (`datafusion-091` + `duckdb-034`). Gain over B 0.95-1.01x, C 0.99-1.01x, D 1.01-1.06x.
- size: hundreds of thousands of rows with 8 columns; order: the rows arrive at random; use: all rows are wanted: **C** (`duckdb-062`). Gain over A 1.23x, B 1.06x, D 1.01x.
- size: hundreds of thousands of rows with 32 columns; order: the rows arrive at random; use: all rows are wanted: **B** (`datafusion-091` + `duckdb-034` + `duckdb-116`). Gain over A 1.30x, C 1.13-1.15x, D 1.13-1.15x.
- size: hundreds of thousands of rows with 8 columns or more; order: the rows arrive nearly sorted; use: all rows are wanted: **A** (`datafusion-091` + `duckdb-034`). Gain over B 1.06-1.14x, C 1.18-2.0x, D 1.16-2.0x.
- Anything else: **A** (`datafusion-091` + `duckdb-034`), the best over all measured cases without special needs.

## Notes

- See the path `merge-rows-of-many-columns` if the inputs are sorted already and only have to be merged.
- All batches must stay in memory until the last row is written. With C and D a batch can go as soon as its rows are copied.
- For the first 1% the wanted keys were selected first and only those were sorted.
