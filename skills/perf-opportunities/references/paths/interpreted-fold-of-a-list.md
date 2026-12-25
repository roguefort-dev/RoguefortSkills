# Interpreted fold of a list

Problem: Reduce each list of a column to one value with a function of two values that a user wrote and an interpreter evaluates.

Search words: lambda, bytecode, udf

## Versions

- **A**: the interpreter for columns is called for each value, with columns of length one
- **B** `velox-009`: neighbours of a list are combined in one call, then the results, until one is left; list by list. Not if the function gives another result when its calls are grouped in another way.
- **C** `velox-009`: the same, but the pairs of all lists go into one call. Not if the function gives another result when its calls are grouped in another way.
- **D** `duckdb-108`: one call combines the next value of every list with the results so far
- **E**: a second interpreter that walks the tree for single values and allocates nothing

## Go straight to

- shape: a thousand or more lists of up to about 60 values: **D** (`duckdb-108`). Gain over A 8.4-16x, B 3.9-12x, C 1.72-2.5x, E 0.80-1.83x. Slower than E in "larger value, 3,000 lists of 4 values" (compiled for plain x86-64).
- shape: some dozens of lists of about 1,000 values: **B** (`velox-009`). Gain over A 20-26x, C 2.2-3.5x, D 1.68-2.2x, E 1.82-3.0x.
  - If the function gives another result when its calls are grouped in another way: **D** (`duckdb-108`). Gain over A 11-12x, E 1.07-1.38x.
- shape: one list; size: up to about 100 values: **E**. Gain over A 7.9-11x, B 1.60-6.5x, C 1.54-7.2x, D 9.3-13x.
- shape: one list; size: 100,000 values:
  - Compiled for plain x86-64: **E**. Gain over A 11x, B 0.97-1.37x, C 0.98-1.18x, D 11-12x.
  - Compiled with AVX-512 allowed: **B** (`velox-009`). Gain over A 9.5-16x, C 0.97-1.32x, D 10-17x, E 1.10-1.64x.
    - If the function gives another result when its calls are grouped in another way: **E**. Gain over A 8.6-9.8x, D 9.2-10x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 7.9-11x.

## Notes

- Sums and products of real numbers are not regroupable to the last bit.
- An empty list has no first value; give it an answer of its own before any of the versions.
