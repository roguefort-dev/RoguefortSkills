# Window over the whole partition

Problem: Give every row the sum and the largest value of the partition it belongs to.

Search words: window function, partition by, hash aggregation, self join

## Versions

- **A**: for each row the general code reads all rows of its frame again
- **B** `duckdb-014` + `polars-004`: a running sum and a queue of candidates for the largest value, which are moved on from row to row
- **C**: the last result is kept and used again while the frame has the same start and end
- **D** `datafusion-045`: the frame is known to be the whole partition: the result is computed once and written into all rows

## Go straight to

- size: any: **D** (`datafusion-045`). Gain over A 6.6-534x, B 14-34x, C 2.7-5.7x.

## Notes

- See the path `total-over-a-long-moving-window` if the frame moves with the row.
- D is right only if both ends of every frame are open. C finds frames that are equal by chance too.
- The sums were whole numbers. With floats a sum that is moved on can differ in the last digits from one that is computed anew.
