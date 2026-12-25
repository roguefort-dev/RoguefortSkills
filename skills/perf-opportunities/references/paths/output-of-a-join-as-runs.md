# Output of a join as runs

Problem: Write the rows of a join whose output is ranges of the left input beside repeated rows of the right one.

Search words: cross join, late materialization

## Versions

- **A**: each match is gathered into a small array, which is then appended to the output
- **B**: row by row straight to the output
- **C** `duckdb-084`: row numbers for the whole output first, then one gather for each column at its final size
- **D** `datafusion-090`: for each run a copy of the range on the left and a fill on the right, straight to the final place
- **E** `clickhouse-021`: the left column is written, the right one stays; a row number for each output row. Not if the reader needs the values in a plain column.

## Go straight to

- shape: runs of about 1 row: **C** (`duckdb-084`). Gain over A 16-27x, B 1.17-1.72x, D 1.56-2.2x, E 1.02-2.1x.
- shape: runs of about 4 rows: **B**. Gain over A 5.6-10x, C 0.97-1.28x, D 0.97-1.34x, E 0.77-1.49x. Slower than E in "write, 40-byte right column, runs of about 4" (compiled with AVX-512).
- shape: runs of about 64 rows or more; use: few of the written rows are read: **E** (`clickhouse-021`). Gain over A 5.9-22x, B 5.0-10x, C 3.5-6.7x, D 1.16-4.2x.
  - If the reader needs the values in a plain column: **D** (`datafusion-090`). Gain over A 2.8-10x, B 1.99-6.8x, C 1.45-3.8x.
- shape: runs of about 64 rows or more; use: all written rows are read afterwards: **D** (`datafusion-090`). Gain over A 2.0-8.0x, B 1.68-4.7x, C 1.29-2.9x, E 0.51-1.72x. Slower than E in "write and read, 40-byte right column, runs of about 1000" (compiled with AVX-512).
- Anything else: **D** (`datafusion-090`), the best over all measured cases without special needs. Gain over A 2.0-16x.

## Notes

- Not exactly the same result: within the form of the output: E leaves the right column where it is and adds a list of row numbers; read through it, the values are the same.
