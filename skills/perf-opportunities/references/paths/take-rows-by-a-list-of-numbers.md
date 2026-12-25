# Take rows by a list of numbers

Problem: Copy the rows that a list of row numbers names out of one or several columns.

Search words: selection vector, columnar, bounds check

## Versions

- **A**: one loop for each column that copies row by row
- **B**: every number is tested; if the list is one unbroken run, it is copied as a block
- **C**: the list is cut into unbroken runs once, each is copied as a block for every column
- **D** `datafusion-098`: every number is tested; one unbroken run of at least half of the rows gives a view into the column, else A. Not if the result must not keep the input columns alive.
- **E** `croaring-016` + `datafusion-098`: the same, but only the first and the last number are tested. Not if the result must not keep the input columns alive. Not if the numbers may be in any order or stand twice.

## Go straight to

- shape: the list is one unbroken run of at least half of the rows: **E** (`croaring-016` + `datafusion-098`). Gain over A 3.4-464x, B 1.97-208x, C 2.2-265x, D 1.05-14x.
  - If the result must not keep the input columns alive: **B**. Gain over A 1.56-2.6x, C 1.10-3.9x.
- shape: long runs with a few gaps or swaps; size: one column: **A**. Gain over B 0.99-1.17x, C 1.23-2.2x, D 1.00-1.17x, E 0.99-1.01x.
- shape: long runs with a few gaps or swaps; size: 8 columns: **C**. Gain over A 1.37-2.0x, B 1.37-2.0x, D 1.37-2.0x, E 1.37-2.0x.
- shape: numbers scattered: **A**. Gain over B 0.97-1.01x, C 1.80-8.8x, D 1.00-1.01x, E 1.00-1.01x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.86-2.6x. Slower than A in "8192 rows, 1 columns, two numbers swapped" (compiled for plain x86-64).

## Notes

- See the path `rows-picked-from-many-batches` if the rows come from several batches.
- A view keeps the whole column in memory as long as the result lives.
