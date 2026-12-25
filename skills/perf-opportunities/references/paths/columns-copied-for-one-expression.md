# Columns copied for one expression

Problem: Evaluate an expression that reads two columns on the selected rows of a batch with many columns.

Search words: projection, selection vector, column pruning

## Versions

- **A**: every column of the batch is filtered first
- **B** `datafusion-040`: only the columns that the expression reads are filtered
- **C** `duckdb-058`: nothing is copied; the expression reads through a list of the selected row numbers
- **D**: the expression is evaluated for all rows, then its result is filtered. Not if the expression can fail or has an effect on rows that are not selected.

## Go straight to

- use: a cheap expression; rate: half of the rows or fewer are selected: **C** (`duckdb-058`). Gain over A 11-68x, B 1.35-3.1x, D 0.90-2.5x.
- use: a cheap expression; rate: nearly all rows are selected: **D**. Gain over A 25-155x, B 1.60-1.66x, C 1.30-1.55x.
  - If the expression can fail or has an effect on rows that are not selected: **C** (`duckdb-058`). Gain over A 17-101x, B 1.03-1.27x.
- use: a dear expression (dozens of steps); rate: a few percent of the rows are selected: **C** (`duckdb-058`). Gain over A 4.2-36x, B 1.05-1.99x, D 2.5-17x.
- use: a dear expression (dozens of steps); rate: half of the rows or more are selected: **B** (`datafusion-040`). Gain over A 3.1-37x, C 0.92-4.1x, D 0.81-1.71x. Slower than D in "40 columns, 98% selected, dear expression" (compiled with AVX-512).
- Anything else: **C** (`duckdb-058`), the best over all measured cases without special needs. Gain over A 2.1-101x.
