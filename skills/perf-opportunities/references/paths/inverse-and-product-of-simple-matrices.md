# Inverse and product of simple matrices

Problem: Multiply pairs of 3 x 3 matrices and invert the products, when most of them only move and scale.

Search words: affine transform, identity, determinant

## Versions

- **A**: the general formulas for all matrices
- **B** `filament-025`: formulas without the bottom row, if it is 0 0 1 in both
- **C** `skia-077`: the class of each matrix is found from its entries when it is needed, then the short formula of the class
- **D** `skia-077`: the class is kept with the matrix and passed on; it is tested once for the product and again for the inverse, which reads the product back from memory
- **E** `skia-077`: the class is kept with the matrix; one test of it chooses the formulas for product and inverse together, so the short inverse uses numbers that are still in registers

## Go straight to

- shape: nearly all matrices only move, or move and scale: **E** (`skia-077`). Gain over A 4.1-7.1x, B 1.66-2.4x, C 5.5-7.8x, D 5.1-7.1x.
- shape: most matrices turn: **B** (`filament-025`). Gain over A 2.5-2.9x, C 3.3-3.5x, D 2.3-3.1x, E 1.01-1.06x.
- shape: most matrices use the bottom row: **A**. Gain over B 0.99-1.00x, C 1.36-1.50x, D 1.04x, E 0.99-1.01x.
- shape: a mixture, about 70% only move or scale: **B** (`filament-025`). Gain over A 1.63-1.74x, C 2.6-2.7x, D 1.76-1.99x, E 1.04-1.18x.
- Anything else: **E** (`skia-077`), the best over all measured cases without special needs. Gain over A 0.99-7.1x.

## Notes

- Matrices that cannot be inverted (a scale of zero), infinite entries and zeros with a sign can come out differently, so test for them before.
- Not exactly the same result: within the last bits, for finite numbers: scales that are no powers of two round differently.
