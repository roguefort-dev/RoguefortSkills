# Unknowns in two groups

Problem: Solve a symmetric system in which many groups of 3 unknowns are linked only to 4 shared unknowns, such as the views of a camera and the camera itself.

Search words: schur complement, bundle adjustment, least squares, cholesky

## Versions

- **A**: the full matrix is filled, mostly with zeros, and eliminated with row exchanges
- **B** `filament-025`: the same, but a row whose factor is zero is left out of the step
- **C**: the full matrix and a symmetric factorisation. Not if the matrix may be other than positive definite.
- **D** `eigen-022`: the groups stand first and the shared unknowns last; in the symmetric factorisation each row begins at its first entry that is not zero. Not if the matrix may be other than positive definite.
- **E** `opencv-014`: no large matrix: each group is taken out with the inverse of its own 3 x 3 part, a system of the 4 shared unknowns is solved, and the groups follow from it. Not if the matrix may be other than positive definite.

## Go straight to

- size: any: **E** (`opencv-014`). Gain over A 2.6-277x, B 2.7-42x, C 3.0-161x, D 2.4-2.9x.
  - If the matrix may be other than positive definite: **B** (`filament-025`). Gain over A 0.96-6.7x.

## Notes

- See the path `order-of-a-sparse-elimination` if the links form no such groups.
- See the path `solve-small-symmetric-system` if there are only 3 or 4 unknowns in all.
- See the path `equations-with-fixed-unknowns` if some unknowns are held fixed.
- The time holds the filling of the matrix in A to D. E needs none.
- In E the sizes 3 and 4 stand fixed in the code; the other versions take their sizes at run time.
- E divides by the determinant of each 3 x 3 part without a test. Test it, or add a little to the diagonal, if a group can have too few measurements.
- If two groups are linked to each other, join them into one.
- Not exactly the same result: within rounding, if the matrix is not badly conditioned.
