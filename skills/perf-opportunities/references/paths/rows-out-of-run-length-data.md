# Rows out of run length data

Problem: Take a range of rows out of a column that is stored as runs of equal values, and hand it on in the same form.

Search words: run-end, rle, zero-copy

## Versions

- **A**: the whole column is decoded and cut, and the rows are encoded again
- **B** `duckdb-073`: only the rows of the range are decoded, then encoded again
- **C**: the runs of the range are copied, the first and the last one are cut, and all lengths are packed again
- **D** `velox-031`: whole runs are copied with their packed lengths; beside them stands how many rows to skip and how many to deliver
- **E** `velox-031` + `h2o-039`: nothing is copied: a reference to the runs in the source, with the rows to skip and to deliver. Not if the result has to outlive its source.

## Go straight to

- size: any: **E** (`velox-031` + `h2o-039`). Gain over A 23-365x, B 1.46-265x, C 1.21-3.1x, D 0.75-1.38x. Slower than D in "1048576 rows, runs of 3 on average, 1% taken" (compiled for plain x86-64).
  - If the result has to outlive its source: **D** (`velox-031`). Gain over A 21-328x, B 1.51-238x, C 1.01-2.8x.

## Notes

- D and E give the same rows in another form: their readers must know the number of rows to skip. Both begin at a run whose packed length starts at a whole byte, so a few runs before the range may come along.
- B to E walk over the run lengths from the beginning of the column to find the first row. In a long column keep the position of every few hundredth run.
- Answer an empty range before the search. In B to E the search for the first row runs past the last run if the range is empty and begins at the end of the column.
