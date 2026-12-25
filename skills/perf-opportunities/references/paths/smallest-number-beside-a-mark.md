# Smallest number beside a mark

Problem: Find the smallest number of a column of whole numbers in which one special value (the smallest number of the type) means "missing".

Search words: sentinel, blend

## Versions

- **A**: a branch over each missing number, then a comparison
- **B** `polars-070`: the largest number is selected in place of a missing one, then one running minimum
- **C**: one is taken off each number, so that the mark wraps to the largest number; one is added to the minimum at the end. Not if the mark is not the smallest number of the type.

## Go straight to

- hits: any share missing: **C**. Gain over A 1.34-28x, B 1.00-11x.
  - If the mark is not the smallest number of the type: **B** (`polars-070`). Gain over A 0.71-27x. Slower than A in "smallest number, 4096 rows, 50% missing" (compiled for plain x86-64).

## Notes

- See the path `smallest-of-a-column-with-missing-values` if a bitmap marks the missing numbers.
- See the path `numbers-with-a-mark-added-up` if the sum is wanted.
- See the path `largest-of-a-list-with-missing-values` if the numbers are floats.
- If all numbers are missing, every version returns the largest number of the type.
- The compiler may make a branch of the select in B: without AVX-512 its time rose as much as that of A when half of the numbers were missing. Look at the machine code.
