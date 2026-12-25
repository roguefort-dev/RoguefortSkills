# Smallest of a column with missing values

Problem: Find the smallest value of a column in which a bitmap marks the missing ones.

Search words: null bitmap, validity bitmap, masked

## Versions

- **A**: a test of the bit and a compare for each value
- **B** `polars-070`: a missing value is replaced by the largest number of the type with a select, then one running minimum
- **C** `polars-070` + `redis-116`: the same, with 32 running minimums side by side that are joined at the end
- **D** `polars-116` + `redis-116`: 64 values at a time: a full word goes through 16 running minimums, else the set bits are visited one after the other

## Go straight to

- hits: no value missing, or missing ones in long runs: **D** (`polars-116` + `redis-116`). Gain over A 3.7-16x, B 1.48-11x, C 0.89-16x. Slower than C in "min 65,536 f32 values, none missing" (compiled with AVX-512).
- hits: 1 to 50 of 100 missing, in no order; shape: whole numbers:
  - Compiled for plain x86-64: **D** (`polars-116` + `redis-116`). Gain over A 1.09-8.2x, B 0.98-1.51x, C 1.34-2.1x.
  - Compiled with AVX-512 allowed: **B** (`polars-070`). Gain over A 3.4-28x, C 1.02-2.7x, D 1.71-2.7x.
- hits: 1 to 50 of 100 missing, in no order; shape: real numbers:
  - Compiled for plain x86-64: **D** (`polars-116` + `redis-116`). Gain over A 1.47-14x, B 1.45-12x, C 1.69-2.9x.
  - Compiled with AVX-512 allowed: **C** (`polars-070` + `redis-116`). Gain over A 3.6-32x, B 4.4-5.5x, D 1.62-2.6x.
- hits: nearly all values missing: **D** (`polars-116` + `redis-116`). Gain over A 20-36x, B 5.2-36x, C 5.8-35x.
- Anything else: **D** (`polars-116` + `redis-116`), the best over all measured cases without special needs. Gain over A 1.09-36x.

## Notes

- See the path `aggregate-with-missing-values` if the sum is wanted.
- See the path `sum-under-a-mask-word` if the values with a set bit are added up.
- See the path `sum-of-a-list-of-whole-numbers` if the sum is wanted and no value is missing.
- See the path `sums-per-group-with-rare-gaps` if each group of rows gets a sum of its own.
- See the path `smallest-number-beside-a-mark` if a special value marks the missing numbers.
- See the path `column-built-value-by-value` if the column is built.
- See the path `results-with-few-missing-values` if a new column with a bitmap is made.
- If all values are missing, every version returns the largest number of the type (infinity for real numbers): count the set bits to tell that apart.
- NaN is passed over by all versions. If both 0 and -0 are the smallest, the sign that comes out may differ.
- The bits behind the end of the column must be zero in D: a set one makes it read past the end, and a last word with all bits set loses values.
