# Aggregate with missing values

Problem: Add up a column of numbers in which a bitmap marks the missing ones.

Search words: null bitmap, validity bitmap, nullable

## Versions

- **A**: a test of the bit for each value
- **B**: the column is first copied into wide numbers, then a test for each value. Takes more memory.
- **C** `polars-070`: 64 values at a time: each is widened in the loop, and a missing one is replaced by zero with a select
- **D** `polars-070`: the same, but the 64 bits are first turned into 64 bytes of all ones or zeros
- **E** `polars-116`: 64 values at a time: a full word is added in a plain loop, else the set bits are visited one after the other
- **F** `polars-070` + `polars-116`: 64 values at a time: a full word in a plain loop, an empty word skipped, a mixed one with the select

## Go straight to

- shape: whole numbers; hits: hardly any value missing, or missing ones in long runs: **F** (`polars-070` + `polars-116`). Gain over A 1.30-9.0x, B 1.71-28x, C 1.23-3.0x, D 1.19-3.6x, E 0.70-3.1x. Slower than E in "sum 1,000 i32 values, missing in runs" (compiled for plain x86-64).
- shape: whole numbers; hits: about half of the values missing, in no order:
  - Compiled for plain x86-64: **E** (`polars-116`). Gain over A 2.2-8.4x, B 2.7-11x, C 1.06-1.63x, D 1.17-1.93x, F 1.07-1.63x.
  - Compiled with AVX-512 allowed: **D** (`polars-070`). Gain over A 5.7-29x, B 6.3-39x, C 1.04-1.13x, E 1.97-3.0x, F 1.04-1.13x.
- shape: whole numbers; hits: nearly all values missing: **E** (`polars-116`). Gain over A 21-32x, B 25-37x, C 5.1-27x, D 4.9-31x, F 3.2-15x.
- shape: real numbers; hits: any share missing: **E** (`polars-116`). Gain over A 1.49-31x, B 1.75-37x, C 1.16-34x, D 1.60-44x, F 1.00-19x.
- Anything else: **E** (`polars-116`), the best over all measured cases without special needs. Gain over A 1.05-32x.

## Notes

- See the path `smallest-of-a-column-with-missing-values` if the smallest or largest value is wanted.
- See the path `sum-of-a-list-of-whole-numbers` if no value is missing.
- See the path `sum-under-a-mask-word` if only the sum of the values with a set bit is wanted.
- See the path `numbers-with-a-mark-added-up` if a special value or NaN marks the missing numbers.
- See the path `sums-per-group-with-rare-gaps` if each group of rows gets a sum of its own.
- See the path `column-built-value-by-value` if the column is built.
- See the path `results-with-few-missing-values` if a new column with a bitmap is made.
- The numbers behind missing places may be anything, also NaN: every version leaves them out.
- The bits behind the end of the column must be zero in E: it reads past the end at each one that is set.
- Not exactly the same result: within rounding for real numbers, because the versions add in another order; whole numbers give the same sum.
