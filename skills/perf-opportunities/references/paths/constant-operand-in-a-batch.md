# Constant operand in a batch

Problem: Add or multiply two columns of a batch, either of which may be a constant (one value for all rows).

Search words: broadcast, scalar, constant vector, vectorized execution

## Versions

- **A**: each row asks for both sides whether they are constant. Not if the function takes only arrays and cannot be changed.
- **B**: a new array is filled with the constant for each batch
- **C** `duckdb-078`: one array is kept and filled again for each batch
- **D** `datafusion-059`: one array is filled once with the largest length; each batch gets a view of it. Not if the constant changes from batch to batch.
- **E** `duckdb-111`: both sides are read through a list of row numbers, all zero for a constant. Not if the function takes only arrays and cannot be changed.
- **F** `duckdb-111`: the row number is multiplied by 0 for a constant and by 1 for a column. Not if the function takes only arrays and cannot be changed.
- **G** `duckdb-109` + `duckdb-110` + `duckdb-112`: the question is asked once for the batch, with a loop of its own for each combination; two constants give one value that fills the output. Not if the function takes only arrays and cannot be changed.

## Go straight to

- size: any: **G** (`duckdb-109` + `duckdb-110` + `duckdb-112`). Gain over A 1.81-11x, B 0.97-47x, C 0.95-6.1x, D 0.68-3.6x, E 1.46-9.1x, F 0.96-5.9x. Slower than D in "a + b, 100 rows, two constants" (compiled for plain x86-64).
  - If the function takes only arrays and cannot be changed: **D** (`datafusion-059`). Gain over B 0.97-13x, C 0.96-3.1x.
    - If the constant changes from batch to batch: **C** (`duckdb-078`). Gain over B 0.87-8.6x. Slower than B in "(a + b) ^ b, 100000 rows, a mix of all" (compiled for plain x86-64).

## Notes

- The array that is filled once serves only as long as the constant stays the same; a new value has to be filled in again. The function must not write into it.
- If the operation can fail (a check for overflow), G may compute two constants only when the batch has at least one row.
