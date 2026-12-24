# Arithmetic with constant columns

Problem: Add or multiply two columns of a batch, either of which may be a constant (one value for all rows).

## Versions

- **A**: each row asks for both sides whether they are constant
- **B** `duckdb-111`: the row number is multiplied by 0 for a constant and by 1 for a column
- **C** `duckdb-109` + `duckdb-110` + `duckdb-112`: the question is asked once for the batch, with a loop of its own for each combination; two constants give one value that fills the output
- **D** `datafusion-059`: a constant is written into an array for each batch, then one loop for two arrays
- **E** `datafusion-059`: the array of a constant is filled once and used for all batches
- **F** `duckdb-111`: both sides are read through a list of row numbers, all zero for a constant

## Go straight to

- size: any: **C** (`duckdb-109` + `duckdb-110` + `duckdb-112`). Gain over A 1.90-11x, B 0.97-5.5x, D 0.98-4.5x, E 0.98-2.6x, F 1.67-8.1x.

## Notes

- See the path `constant-for-an-array-argument` if the loop takes only arrays and one side is always the constant.
