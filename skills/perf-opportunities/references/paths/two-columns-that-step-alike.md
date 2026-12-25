# Two columns that step alike

Problem: Two rising columns of a table are stored in few bytes and are read in order or searched.

Search words: bit packing, frame of reference, line table, debug info

## Versions

- **A** `nats-046`: for each row the step of both columns as a number of variable length; every 64 rows the full values
- **B** `nats-046`: the step of one column, and the difference of the two steps
- **C** `nats-046` + `bun-094`: the step of one column, a bit for each row that says whether the other made the same step, and its step only if not
- **D** `duckdb-070`: in each block of 64 rows all steps of a column have the same number of bits
- **E**: two plain numbers for each row. Takes more memory.

## Go straight to

- size: any; use: memory; hits: both columns make the same step in most rows (fewest bytes per row): **C** (`nats-046` + `bun-094`). Gain over A 1.43-1.69x, B 1.37-1.54x, D 1.33-1.57x, E 4.3-5.1x.
- size: any; use: memory; hits: the steps are seldom the same (fewest bytes per row): **D** (`duckdb-070`). Gain over A 1.08x, B 1.16x, C 1.07x, E 3.2-3.3x.
- size: any; use: all rows read in order: **E**. Gain over A 5.7-37x, B 6.7-47x, C 4.9-43x, D 6.8-15x.
  - If memory is tight: **D** (`duckdb-070`). Gain over A 0.78-3.0x, B 0.93-3.6x, C 0.67-3.4x. Slower than A in "4096 rows, 75 % same step, all read, ns per row" (compiled with AVX-512), C in "4096 rows, 98 % same step, all read, ns per row" (compiled with AVX-512).
- size: any; use: searches for a value: **E**. Gain over A 2.6-8.1x, B 2.9-9.6x, C 2.7-9.2x, D 1.57-7.0x.
  - If memory is tight: **D** (`duckdb-070`). Gain over A 1.10-1.74x, B 1.14-1.90x, C 1.09-1.94x.
- size: any; use: making the table: **A** (`nats-046`). Gain over B 1.01-1.15x, C 1.07-1.54x, D 1.45-1.98x.
- Anything else: **D** (`duckdb-070`), the best over all measured cases without special needs. Gain over A 0.50-3.0x. Slower than A in "4096 rows, 75 % same step, built, ns per row" (compiled with AVX-512).

## Notes

- See the path `starts-of-packed-blocks` if there is one rising column of places in a file, and single entries are read.
- Neither column may fall from one row to the next.
