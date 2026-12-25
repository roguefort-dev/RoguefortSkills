# Rows split over many targets

Problem: Take a batch of rows apart by a target number for each row, such as the partition of a hash, and keep the order inside a target.

Search words: counting sort, scatter, exchange

## Versions

- **A**: a list of row numbers for each target, and for each target and column a loop that picks the values of these rows
- **B** `duckdb-021`: the rows of each target are counted first, then all row numbers stand in one array, sorted by target; the values are picked for each target and column
- **C** `datafusion-096`: the lists of all targets are joined to one, each column is picked once in this order, and a target gets a part of the result. Not if a target must own its memory: a part that is kept alive keeps the memory of the whole batch.
- **D** `datafusion-096` + `duckdb-021`: the same, and the one list of row numbers comes from counting. Not if a target must own its memory: a part that is kept alive keeps the memory of the whole batch.
- **E**: no row numbers: each value of a column is written straight to the next free place of its target. Not if a target must own its memory: a part that is kept alive keeps the memory of the whole batch.

## Go straight to

- shape: one column; size: up to 64 targets: **A**. Gain over B 1.01-1.60x, C 1.00-1.04x, D 0.99-1.59x, E 1.01-1.45x.
- shape: one column; size: thousands of targets, a few rows for each: **E**. Gain over A 1.24-1.38x, B 1.17-1.28x, C 1.21-1.32x, D 0.94-0.98x.
  - If a target must own its memory: a part that is kept alive keeps the memory of the whole batch: **A**. Gain over B 0.93-0.95x.
- shape: several columns; size: a few targets, or one target gets nearly all rows: **A**. Gain over B 1.02-1.23x, C 0.94-0.99x, D 0.99-1.16x, E 2.1-2.7x.
- shape: several columns; size: 64 targets with a hundred rows for each: **C** (`datafusion-096`). Gain over A 1.23-1.26x, B 1.24-1.28x, D 0.99-1.01x, E 1.73-1.88x.
  - If a target must own its memory: a part that is kept alive keeps the memory of the whole batch: **A**. Gain over B 1.00-1.02x.
- shape: several columns; size: thousands of targets, a few rows for each: **D** (`datafusion-096` + `duckdb-021`). Gain over A 1.73-2.1x, B 1.70-1.99x, C 1.09-1.14x, E 1.18-1.29x.
  - If a target must own its memory: a part that is kept alive keeps the memory of the whole batch: **A**. Gain over B 0.96-0.99x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `rows-picked-from-many-batches` for the opposite way, one output from many batches.
- Measured with batches of 8,192 rows and values of 8 bytes; memory that is freed was used again. A program that gets new memory from the system for each target loses more with A and B.
- Check that each target number is below the number of targets: every version uses it as an index.
