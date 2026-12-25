# Weighted quantile of a list

Problem: Find the value at which the running sum of the weights, in the order of the values, reaches a target.

Search words: weighted median, quickselect, weighted percentile

## Versions

- **A**: the row numbers are sorted by value with a stable sort; then the weights are added in this order
- **B** `mold-013`: the same with an unstable sort
- **C** `highway-006`: value and row number are packed into one 64-bit number, and these are sorted
- **D** `highway-006`: value and weight are packed into one 64-bit number, and these are sorted
- **E** `sqlite-008` + `polars-005`: the list is split around the middle one of nine of its values, the weights of the lower part are added, and only the part that holds the target is split again. Not if the values can hold NaN, or can be chosen by somebody who wants to slow the program down.

## Go straight to

- shape: most values differ, in any order: **E** (`sqlite-008` + `polars-005`). Gain over A 3.3-10x, B 3.7-10x, C 1.31-3.9x, D 1.32-3.9x.
  - If the values can hold NaN, or can be chosen by somebody who wants to slow the program down: **D** (`highway-006`). Gain over A 2.3-2.7x, B 2.4-2.8x, C 0.99-1.01x.
- shape: only about 100 different values, in any order: **E** (`sqlite-008` + `polars-005`). Gain over A 3.0-3.7x, B 2.8-4.1x, C 1.43-3.9x, D 1.44-3.5x.
  - If the values can hold NaN, or can be chosen by somebody who wants to slow the program down: **D** (`highway-006`). Gain over A 0.90-2.6x, B 0.83-2.8x, C 0.99-1.13x. Slower than B in "1000000 rows, 100 values" (compiled with AVX-512).
- shape: the values already rise: **C** (`highway-006`). Gain over A 1.52-2.3x, B 1.45-2.2x, D 0.95-1.15x, E 3.4-4.5x.
- Anything else: **D** (`highway-006`), the best over all measured cases without special needs. Gain over A 0.90-2.7x.

## Notes

- See the path `several-quantiles-of-one-list` if several quantiles of one list are wanted, or there are no weights.
- See the path `value-at-sorted-position` if there are no weights.
- All results are equal if the weights are whole numbers. The sum of real numbers depends on the order of equal values, so a result that lies on a border can be another one.
- With 32-bit real numbers as weights B gave another result than A in 0.05% of lists with 200 rows.
- C and D as shown need 32-bit values, and row numbers or weights below 2^32. They sort -0 before 0.
- E can take quadratic time with a list that was made for it, and may never end with many NaN.
