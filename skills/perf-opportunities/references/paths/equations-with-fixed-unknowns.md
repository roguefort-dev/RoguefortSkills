# Equations with fixed unknowns

Problem: Solve a symmetric system of 6 to 60 equations in which some unknowns are held fixed and come out as zero.

Search words: constraint, singular matrix, cholesky, eigenvalue

## Versions

- **A**: rows and columns of the fixed unknowns are set to zero; the singular matrix is solved by its eigenvalues, and those near zero are left out
- **B**: rows and columns are set to zero with a 1 on the diagonal; then a symmetric factorisation in full size. Not if the free unknowns can leave a singular matrix.
- **C** `opencv-019`: rows and columns of the free unknowns are copied into a smaller matrix; it is factorised, and the results go back to their places. Not if the free unknowns can leave a singular matrix.

## Go straight to

- size: any: **C** (`opencv-019`). Gain over A 3.9-89x, B 1.22-30x.
  - If the free unknowns can leave a singular matrix: **A**.

## Notes

- See the path `unknowns-in-two-groups` if the unknowns are free, but fall into groups that are linked only through a few shared ones.
- See the path `factor-positive-definite-matrix` for the way in which a larger matrix is factorised.
- If an unknown is fixed at another value than zero, first take its column times the value off the right side, and write the value into the result at the end.
- C: if all unknowns are fixed, the small system is empty. Handle it before the solver.
- Not exactly the same result: within rounding, if the equations of the free unknowns are well conditioned.
