# Constant for an array argument

Problem: Call a function that works on two arrays when one of the two is a constant.

## Versions

- **A**: a new array filled with the constant for each batch
- **B** `duckdb-078`: one array that is kept and filled again for each batch
- **C** `datafusion-059`: one array filled once with the largest length; each batch gets a view of it
- **D** `duckdb-111`: the function also takes a single value and has a loop for it. Not if the function cannot be changed.

## Go straight to

- size: any: **D** (`duckdb-111`). Gain over A 1.67-4.2x, B 1.52-2.3x, C 1.18-1.55x.
  - If the function cannot be changed: **C** (`datafusion-059`). Gain over A 1.36-2.7x, B 1.28-1.58x.

## Notes

- See the path `arithmetic-with-constant-columns` if either side may be a constant and the loop can be chosen for each batch.
