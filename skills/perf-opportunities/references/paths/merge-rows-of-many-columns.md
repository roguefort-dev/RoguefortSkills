# Merge rows of many columns

Problem: Merge sorted inputs whose rows have many columns.

Search words: k-way merge, columnar, loser tree

## Versions

- **A**: each row is appended to every output column as soon as it is chosen
- **B** `datafusion-091`: only input number and row number are written first; then one pass for each column
- **C** `clickhouse-010`: all rows that come before the next input are copied at once, for every column
- **D** `clickhouse-010` + `datafusion-091`: such ranges are written down first; then one pass for each column copies them

## Go straight to

- shape: rows of all inputs mixed one by one: **B** (`datafusion-091`). Gain over A 1.01-1.58x, C 1.30-2.6x, D 1.38-2.5x.
- shape: about 20 rows or more in turn from one input: **D** (`clickhouse-010` + `datafusion-091`). Gain over A 2.8-6.5x, B 1.91-5.3x, C 0.93-1.71x.
- Anything else: **C** (`clickhouse-010`), the best over all measured cases without special needs. Gain over A 0.62-7.0x. Slower than A in "32 columns, mixed rows" (compiled with AVX-512).

## Notes

- See the path `merge-blocks-that-rarely-overlap` if a row has only one or two columns.
- See the path `merge-sorted-inputs` if only the order of the rows is wanted.
- See the path `heads-of-text-columns-in-a-merge` if the comparison of texts takes the time.
