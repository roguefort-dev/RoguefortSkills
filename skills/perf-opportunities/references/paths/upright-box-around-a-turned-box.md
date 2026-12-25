# Upright box around a turned box

Problem: Find the upright box around a box that was turned, scaled and shifted by a matrix.

Search words: aabb, transform, absolute value, arvo, corner

## Versions

- **A**: all eight corners through the matrix, then the least and greatest values
- **B** `bevy-067`: one product for the first corner; the others by adding the three columns times the edges
- **C** `filament-001`: the centre through the matrix, half the size through the matrix with absolute values

## Go straight to

- size: any: **C** (`filament-001`). Gain over A 2.7-6.6x, B 1.11-1.58x.

## Notes

- See the path `corners-of-a-box-through-a-matrix` if the matrix has a projection.
- C is right only without a projection. An empty box (least above greatest) or an endless one needs a test of its own.
- Not exactly the same result: within rounding (the last bits of a float, more where large numbers cancel).
