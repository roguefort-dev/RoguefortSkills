# Solve small symmetric system

Problem: Solve 3 or 4 linear equations with a symmetric matrix.

Search words: cholesky, cramer, gaussian, ldl, closed form

## Versions

- **A**: one determinant for the matrix and one for each unknown (Cramer), each worked out from scratch
- **B**: Gauss-Jordan elimination with row exchange on the matrix and the identity gives the inverse, then a product with the right side
- **C** `liquiddsp-013`: elimination with row exchange on the matrix and the right side
- **D** `eigen-019`: Cramer, but each 4 x 4 determinant from six shared 2 x 2 ones
- **E** `eigen-019`: inverse of the 4 x 4 matrix from the shared 2 x 2 determinants, then a product
- **F**: the six cofactors of the symmetric 3 x 3 inverse once, one division, then a product
- **G** `meshopt-062`: lower triangle and diagonal, then forward and back. Not if the matrix may be other than positive or negative definite.

## Go straight to

- size: 3 unknowns: **F**. Gain over A 1.11-1.27x, B 12-17x, C 9.9-11x, G 1.06-1.52x.
- size: 4 unknowns: **E** (`eigen-019`). Gain over A 3.5-4.6x, B 6.8-8.7x, C 4.8-7.1x, D 1.15-1.63x, G 0.90-1.11x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `unknowns-in-two-groups` if many groups of 3 unknowns share a few others.
- G divides by the pivots without row exchange: a solvable matrix that is not definite can have a zero pivot.
- Test the determinant (or each pivot) against a small limit before the division, in every version; the measured B, C and E have no such test.
- Badly conditioned systems: the elimination with row exchange (C) loses the fewest digits.
- Not exactly the same result: within rounding: about 1e-9 for 64-bit floats and well-conditioned matrices, more for badly conditioned ones.
