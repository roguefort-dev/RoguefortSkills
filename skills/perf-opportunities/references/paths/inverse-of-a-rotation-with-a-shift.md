# Inverse of a rotation with a shift

Problem: Invert 4 x 4 matrices that only turn and shift, such as those of a camera.

Search words: rigid, transpose, orthonormal, view matrix, affine transform

## Versions

- **A**: the general formula for 4 x 4 matrices
- **B**: the last row is known; the 3 x 3 part is inverted by its formula and the shift is turned with it. Not if the last row can be something else than 0 0 0 1.
- **C** `bevy-069`: the 3 x 3 part is transposed and the shift is turned with it. Not if the matrix can also scale or shear, or if its rotation has drifted through many products. Not if the last row can be something else than 0 0 0 1.

## Go straight to

- size: about 1,000 matrices, in the cache:
  - Compiled for plain x86-64: **C** (`bevy-069`). Gain over A 1.98x, B 1.17x.
    - If the matrix can also scale or shear, or if its rotation has drifted through many products: **B**. Gain over A 1.69x.
      - If the last row can be something else than 0 0 0 1: **A**.
  - Compiled with AVX-512 allowed: **B**. Gain over A 1.25x, C 0.98x.
    - If the last row can be something else than 0 0 0 1: **A**.
- size: a million matrices, from memory: **B**. Gain over A 1.03-1.62x, C 0.93-0.98x.
  - If the last row can be something else than 0 0 0 1: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `projection-times-view` if the matrix is not inverted but multiplied with a projection.
- See the path `points-through-many-matrices` if the matrices are stored and points go through them.
- C is very sensitive to drift: a rotation that is off in the third digit after the point already gives a wrong shift. Make the rotation exact again before, or take B.
- These are plain loops over many matrices. A build for AVX-512 joined many matrices into one vector, and all versions became slower than in the plain build. In a trial that kept the matrices apart in that build, all of them were faster, and C was clearly the fastest.
- Not exactly the same result: within rounding, as long as the matrices keep the conditions.
