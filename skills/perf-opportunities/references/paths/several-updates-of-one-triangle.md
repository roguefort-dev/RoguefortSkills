# Several updates of one triangle

Problem: Subtract several products of the same two vectors from one triangle of a symmetric matrix.

Search words: syrk, rank update, cache blocking, triangular, fusion

## Versions

- **A**: one pass over the triangle for each update
- **B** `kfr-012`: all updates on one column, then the next column
- **C** `kfr-009`: one loop over the rows of a column that computes the formula of all updates at once
- **D** `eigen-008`: the factors that are fixed for a column are combined first, so the loop needs only two products for each item

## Go straight to

- size: 8 to 3,000 rows: **D** (`eigen-008`). Gain over A 1.97-2.8x, B 1.64-2.8x, C 1.04-1.85x.

## Notes

- See the path `formula-over-arrays` if the formula goes over whole arrays, not a triangle.
- See the path `many-inputs-mixed-into-one-buffer` if many arrays are only added.
- See the path `two-updates-of-a-sum-in-a-row` if the updates only add and subtract rows.
- No update may depend on what an earlier one wrote. If the next pair of vectors is computed from the updated matrix, keep that part apart.
- Not exactly the same result: within rounding, about 1 part in 10^12 for 64-bit numbers.
