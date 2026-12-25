# Order of a sparse elimination

Problem: Factor a symmetric sparse matrix and solve with it.

Search words: cholesky, supernode, linear algebra

## Versions

- **A**: the unknowns stay in the given order, and the places of all entries are worked out in each call
- **B** `eigen-035`: the given order; the places are worked out once, and each call fills in the numbers. Not if the places of the entries that are not zero change from matrix to matrix.
- **C** `eigen-022`: the unknown with the fewest links goes next; the order is found anew in each call
- **D** `eigen-022` + `eigen-035`: the same, but order and places are worked out once. Not if the places of the entries that are not zero change from matrix to matrix.

## Go straight to

- shape: a grid of up to about 5,000 unknowns that are numbered row by row: **D** (`eigen-022` + `eigen-035`). Gain over A 2.7-4.9x, B 2.1-4.5x, C 7.2-8.1x.
  - If the places of the entries that are not zero change from matrix to matrix: **A**. Gain over C 1.66-2.7x.
- shape: the numbers of the unknowns say nothing about their links, or an unknown at the front is linked to most others: **D** (`eigen-022` + `eigen-035`). Gain over A 26-4811x, B 24-4739x, C 7.1-75x.
  - If the places of the entries that are not zero change from matrix to matrix: **C** (`eigen-022`). Gain over A 3.1-74x.
- shape: a chain or a narrow band along the diagonal: **B** (`eigen-035`). Gain over A 1.20-1.33x, C 3.3-9.3x, D 0.99-1.11x.
  - If the places of the entries that are not zero change from matrix to matrix: **A**. Gain over C 2.8-7.1x.
- Anything else: **C** (`eigen-022`), the best over all measured cases without special needs. Gain over A 0.14-74x. Slower than A in "factor, within 40 places, 3000 columns" (compiled for plain x86-64).

## Notes

- See the path `parents-in-a-sparse-elimination` for the step that finds which column each column waits for.
- See the path `unknowns-in-two-groups` if small groups of unknowns are linked only through a few shared ones.
- The matrix must be positive definite, or the order must also look at the numbers.
- The lead of A over C shrinks as the grid grows; measure larger grids.
- The times of C and D do not hold putting the right side into the new order and the answer back, nor for D the numbers of the matrix.
- Not exactly the same result: within rounding, since the numbers are added in another order.
