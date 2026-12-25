# Points through many matrices

Problem: Send one point through each of many stored matrices that only turn and shift.

Search words: rigid, affine transform, soa, transpose, quaternion

## Versions

- **A**: sixteen numbers for each matrix, the full product, then a division by the fourth coordinate
- **B**: sixteen numbers stored, but the last row is not used. Not if the last row of a matrix can be something else than 0 0 0 1.
- **C** `bevy-093`: only the twelve numbers of the first three rows are stored. Needs a storage order of its own. Not if the last row of a matrix can be something else than 0 0 0 1.
- **D** `filament-042`: eight numbers: a rotation as a quaternion, a shift and one scale. Not if the matrices also shear or scale differently along the axes. Not if the last row of a matrix can be something else than 0 0 0 1. Needs a storage order of its own.

## Go straight to

- size: about 1,000 matrices, in the cache: **D** (`filament-042`). Gain over A 1.36-4.6x, B 0.95-3.5x, C 0.96-3.5x.
  - If the matrices also shear or scale differently along the axes: **B**. Gain over A 1.33-1.42x, C 0.99-1.00x.
    - If the last row of a matrix can be something else than 0 0 0 1: **A**.
- size: a million matrices, from memory: **D** (`filament-042`). Gain over A 1.54-6.9x, B 1.41-6.2x, C 1.21-3.4x.
  - If the matrices also shear or scale differently along the axes: **C** (`bevy-093`). Gain over A 1.27-2.0x, B 1.16-1.81x.
    - If the storage order is given: **B**. Gain over A 1.09-1.12x.
      - If the last row of a matrix can be something else than 0 0 0 1: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `inverse-of-a-rotation-with-a-shift` if a matrix is to be inverted.
- See the path `points-through-a-matrix` if many points go through one matrix.
- Not exactly the same result: within rounding.
