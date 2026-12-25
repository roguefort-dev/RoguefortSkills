# Small batches after a filter

Problem: A filter cuts batches of 1,024 rows down to the rows that pass and hands them to the next step.

Search words: coalesce, compact, selection vector, concat

## Versions

- **A**: each batch gets a new output with the rows that pass, and it is handed on, also if it is empty or has few rows
- **B**: the same, but an output without rows is not handed on
- **C** `duckdb-108`: small outputs are kept in a list and joined by a second copy once they hold 1,024 rows. Not if rows that pass must reach the next step at once and not wait for later ones.
- **D** `duckdb-108`: the same with 8,192 rows. Not if rows that pass must reach the next step at once and not wait for later ones.
- **E** `duckdb-108`: the rows of all batches go straight into one output, which is handed on when it holds 1,024 rows. Not if rows that pass must reach the next step at once and not wait for later ones.
- **F** `duckdb-058`: nothing is copied: the next step gets the batch and a list of the rows that pass. Not if the next step cannot read its rows through a list of row numbers.
- **G** `duckdb-108` + `duckdb-058`: above 256 rows the batch and a list are handed on, else the rows go into the common output. Not if the rows must stay in their order. Not if the next step cannot read its rows through a list of row numbers. Not if rows that pass must reach the next step at once and not wait for later ones.

## Go straight to

- use: a next step with little work for each batch; rate: up to 10% pass: **E** (`duckdb-108`). Gain over A 1.07-1.16x, B 1.08-1.19x, C 1.04-1.11x, D 1.04-1.21x, F 1.08-1.15x, G 0.99-1.04x.
  - If rows that pass must reach the next step at once and not wait for later ones: **A**. Gain over B 0.98-1.03x, F 0.96-1.03x.
- use: a next step with little work for each batch; rate: half or more pass: **A**. Gain over B 1.06-1.12x, C 1.19-1.37x, D 1.33-1.47x, E 1.10-1.16x, F 1.05-1.12x, G 1.02-1.11x.
- use: a next step with little work for each batch; order: rows that pass stand together: **A**. Gain over B 0.94-1.11x, C 0.92-1.11x, D 0.93-1.35x, E 0.93-1.08x, F 0.93-1.03x, G 0.93-1.04x.
- use: a next step with work for each batch, such as clearing a table: **E** (`duckdb-108`). Gain over A 1.10-2.3x, B 1.11-2.3x, C 1.02-1.14x, D 1.01-1.12x, F 1.09-2.3x, G 0.98-1.22x.
  - If rows that pass must reach the next step at once and not wait for later ones: **A**. Gain over B 0.81-1.06x, F 0.79-1.05x. Slower than B in "0.1% pass at random, heavy next step" (compiled for plain x86-64), F in "0.1% pass at random, heavy next step" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The versions that collect rows must hand on what is left after the last batch.
- The next step made a new column for each of four operations; the heavy one also cleared a table of 1,024 entries for each batch.
