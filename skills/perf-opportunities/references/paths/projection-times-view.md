# Projection times view

Problem: Multiply one projection matrix with many view matrices.

Search words: matrix multiply, broadcast, camera, transform

## Versions

- **A**: the full product of two 4 x 4 matrices, each row computed as one vector of 4 numbers
- **B** `filament-025`: only the five terms of the projection that are not zero are used, also with rows as vectors of 4 numbers; the last term is -1. Not if the projection can have other terms, such as a shifted centre. Not if the last row of a view matrix can be something else than 0 0 0 1.

## Go straight to

- size: about 1,000 matrices, in the cache: **B** (`filament-025`). Gain over A 1.99-2.2x.
  - If the projection can have other terms, such as a shifted centre: **A**.
- size: a million matrices, from memory: **A**. Gain over B 0.93-0.96x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `inverse-of-a-rotation-with-a-shift` if a matrix is to be inverted.
- Write the rows as vectors. From plain loops over single numbers, a build for wide vectors joined many matrices into one vector, and B became slower than A.
- Not exactly the same result: within the sign of a zero, for numbers that are finite.
