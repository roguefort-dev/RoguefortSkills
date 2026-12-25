# Reorder axes of an array

Problem: Copy an array with several axes into another order of its axes.

Search words: transpose, permute, tensor, tile, numpy

## Versions

- **A**: for each item of the output the place in the input is worked out from its number
- **B**: one loop for each axis, with a step for each
- **C** `eigen-006`: axes that stay neighbours are merged and axes of length 1 dropped, then one loop for each axis that is left
- **D** `eigen-006` + `kfr-014`: the same, and if two axes that change places are left, they are copied in tiles of 16 x 16

## Go straight to

- shape: some axes stay neighbours, and the innermost one stays: **C** (`eigen-006`). Gain over A 26-159x, B 0.87-2.9x, D 0.96-1.01x. Slower than B in "order kept, one axis of 1 moved, 4194304 items" (compiled with AVX-512).
- shape: the first two axes change places with the last two; size: a few thousand items: **C** (`eigen-006`). Gain over A 41-42x, B 1.27-1.30x, D 1.25-1.46x.
- shape: the first two axes change places with the last two; size: a million items or more: **D** (`eigen-006` + `kfr-014`). Gain over A 9.2-33x, B 1.32-4.9x, C 1.37-4.9x.
- shape: all axes reversed, nothing can be merged: **B**. Gain over A 2.7-33x, C 1.00-1.03x, D 0.99-1.05x.
- Anything else: **D** (`eigen-006` + `kfr-014`), the best over all measured cases without special needs. Gain over A 2.7-162x.

## Notes

- See the path `grid-visited-along-any-axis` if two arrays with steps of their own are combined item by item.
- Without tiles the loss is largest if the sizes are powers of two, because the lines of a column then compete for the same places in the cache.
- The tiles are used here only if exactly two axes are left. With all axes reversed D is the same loop as B.
- Measured with items of 4 bytes.
