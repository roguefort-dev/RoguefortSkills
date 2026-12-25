# Column of mostly defaults

Problem: Work on a column in which most rows hold 0: sum and minimum of a function, a filter, or an addition to another column.

Search words: sparse, run-length, default value

## Versions

- **A**: every value is stored and every row is visited
- **B**: the same with 8 running sums side by side
- **C**: the same filter without a branch: the row number is always written, the count grows by the result
- **D** `duckdb-072`: pairs of value and length of the run
- **E** `duckdb-072`: a bitmap of the rows that are not 0, and their values
- **F** `clickhouse-070`: the values that are not 0 with their row numbers; the function is applied once more for all the zeros

## Go straight to

- use: sum or minimum; shape: the other values stand alone: **F** (`clickhouse-070`). Gain over A 2.7-46898x, B 1.85-63037x, D 1.26-4.0x.
- use: sum, minimum or filter; shape: the other values are equal in runs: **D** (`duckdb-072`). Gain over A 50-1352x, B 218-1074x, C 98-150x, E 11-20x, F 7.0-30x.
- use: a filter; rate: up to 6% of the rows are not 0: **F** (`clickhouse-070`). Gain over A 2.2-5670x, C 2.8-12614x, D 1.15-2.6x, E 1.49-186x.
- use: a filter; rate: about 30% are not 0; size: a column that fits the caches: **F** (`clickhouse-070`). Gain over A 1.66-2.1x, C 2.1-2.3x, D 1.34-1.73x, E 1.12-1.42x.
- use: a filter; rate: about 30% are not 0; size: millions of rows: **C**. Gain over A 2.0-2.1x, D 2.1x, E 2.1x, F 1.70-1.77x.
- use: added to a stored column; rate: up to 1% of the rows are not 0: **F** (`clickhouse-070`). Gain over A 1.31-1.67x, D 0.97-1.15x, E 1.04-1.13x.
- use: added to a stored column; rate: 6% or more are not 0: **A**. Gain over D 1.16-3.4x, E 0.90-1.69x, F 0.85-1.46x. Slower than F in "add to a column, 20000 rows, 6% not 0, per 1000 rows" (compiled for plain x86-64).
- use: added to a stored column; shape: the other values are equal in runs: **D** (`duckdb-072`). Gain over A 0.91-1.57x, E 0.83-1.46x, F 0.77-1.34x. Slower than E in "add to a column, 20000 rows, 6% not 0, in runs of 50, per 1000 rows" (compiled with AVX-512), F in "add to a column, 20000 rows, 6% not 0, in runs of 50, per 1000 rows" (compiled with AVX-512).
- Anything else: **F** (`clickhouse-070`), the best over all measured cases without special needs. Gain over A 0.69-46898x. Slower than A in "add to a column, 3000000 rows, 30% not 0, per 1000 rows" (compiled with AVX-512).

## Notes

- With floats, 8 running sums or value times length change the last digits of a sum.
