# Numbers with a mark added up

Problem: Add up and count a column of numbers in which one special value means "missing": the smallest whole number, or NaN in a column of 64-bit floats.

Search words: sentinel, masked sum, nullable

## Versions

- **A**: a branch over each missing number; the machine code has this branch too
- **B** `polars-070`: zero is selected in place of a missing number, and the test itself is added to the count
- **C** `duckdb-095`: for whole numbers: the number is multiplied by the test (0 or 1) before it is added
- **D** `duckdb-110`: 64 numbers at a time are searched for the mark; without one they are added in a plain loop (floats: in eight sums side by side), else as in A
- **E** `duckdb-110` + `polars-070`: for whole numbers: the same search, but a group with a mark is added with the select
- **F** `polars-070`: for floats: the select is made by hand with a compare and a mask, one number at a time
- **G** `polars-070`: for floats: eight sums side by side, each with the select of zero

## Go straight to

- shape: whole numbers; hits: nothing is missing:
  - Compiled for plain x86-64: **D** (`duckdb-110`). Gain over A 1.86-2.0x, B 1.72-1.73x, C 1.72x, E 1.00-1.01x.
  - Compiled with AVX-512 allowed: **B** (`polars-070`). Gain over A 4.2-6.4x, C 1.00-1.01x, D 1.22-1.61x, E 1.20-1.61x.
- shape: whole numbers; hits: 1 number in 100 or more is missing: **B** (`polars-070`). Gain over A 0.84-30x, C 0.99-1.01x, D 1.14-42x, E 1.07-2.3x. Slower than A in "sum of whole numbers, 4000000 rows, 99% missing" (compiled for plain x86-64).
- shape: 64-bit floats; hits: nothing is missing:
  - Compiled for plain x86-64: **D** (`duckdb-110`). Gain over A 4.7x, B 4.6-4.7x, F 4.7x, G 1.35-1.37x.
  - Compiled with AVX-512 allowed: **G** (`polars-070`). Gain over A 6.1-7.4x, B 6.2-7.4x, D 1.21-1.36x, F 6.1-7.3x.
- shape: 64-bit floats; hits: 1 number in 100 or more is missing: **G** (`polars-070`). Gain over A 1.71-33x, B 3.4-20x, D 1.88-35x, F 3.4-7.3x.
- Anything else: **B** (`polars-070`), the best over all measured cases without special needs. Gain over A 0.49-30x. Slower than A in "sum of floats, 4096 rows, 99% missing" (compiled with AVX-512).

## Notes

- See the path `sum-of-numbers-with-missing-ones` if only one pattern of NaN is the mark, or floats must be added in the order of the column.
- See the path `sums-per-group-with-rare-gaps` if each group of rows gets a sum of its own.
- See the path `spread-values-over-present-rows` if packed values are spread over the rows that have one.
- See the path `aggregate-with-missing-values` if a bitmap marks the missing numbers.
- See the path `smallest-number-beside-a-mark` if the smallest number is wanted.
- The compiler may make B or a branch out of a plain `if`, and a branch out of the select in B: without AVX-512 the time of B with floats rose as much as that of A when half of the numbers were missing. Look at the machine code. F and G cannot become a branch.
- Floats: select minus zero, not zero: only minus zero leaves every sum as it is. Do not multiply by the test: zero times NaN is NaN.
- Floats: every NaN counts as missing. If a real NaN must stay in the sum, compare the bits with the one pattern that is the mark.
- Not exactly the same result: within rounding for floats, because D and G add them in eight lanes and the others in the order of the column; whole numbers give the same sums.
