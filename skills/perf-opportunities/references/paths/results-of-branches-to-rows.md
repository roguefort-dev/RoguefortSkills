# Results of branches to rows

Problem: Each row took one of several branches, and each branch gave a dense array of results; put the results back in the order of the rows.

Search words: zip, coalesce, scatter, selection vector, case when

## Versions

- **A**: the results of each branch are spread to the full length, then combined with the output so far
- **B**: one pass over all rows for each branch, straight into the output
- **C** `datafusion-022`: one pass over the rows with a cursor for each branch
- **D** `datafusion-022` + `clickhouse-010`: the same, but a stretch of rows of the same branch is copied at once
- **E** `duckdb-021`: the row numbers that selected the rows of a branch say where its results go. Not if the list of rows of each branch no longer exists.

## Go straight to

- order: the branch of a row is random: **E** (`duckdb-021`). Gain over A 10-95x, B 4.5-31x, C 1.08-3.2x, D 2.6-12x.
  - If the list of rows of each branch no longer exists: **C** (`datafusion-022`). Gain over A 7.1-66x, B 3.1-21x, D 1.53-4.3x.
- order: stretches of about 100 rows of the same branch: **E** (`duckdb-021`). Gain over A 3.5-95x, B 1.24-37x, C 1.60-2.7x, D 1.04-1.71x.
  - If the list of rows of each branch no longer exists: **D** (`datafusion-022` + `clickhouse-010`). Gain over A 2.8-88x, B 1.01-30x, C 1.22-2.2x.
- Anything else: **C** (`datafusion-022`), the best over all measured cases without special needs. Gain over A 1.94-66x.

## Notes

- The number of a branch is one byte here, so there can be 256 of them.
- Every row must have a branch. In E a row that is in no list keeps what was in the output before.
