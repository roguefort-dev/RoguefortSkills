# Items crowded in a grid cell

Problem: Build a tree over boxes from short grid codes when many boxes may lie in one cell of the grid.

Search words: lbvh, morton, median split, bvh

## Versions

- **A**: 30-bit codes sorted once; a run of equal codes is cut in the middle
- **B** `embree-015`: a run of equal codes gets new codes, relative to its own bounds, and is sorted again
- **C**: 63-bit codes for all items, sorted in twice the passes
- **D** `box2d-002`: no codes: each cut is chosen by area and count over 16 bins

## Go straight to

- use: queries; shape: many items lie in one small spot: **D** (`box2d-002`). Gain over A 1.34-3145x, B 1.02-1.15x, C 1.01-1.14x.
- use: queries; shape: items are spread evenly: **A**. Gain over B 0.90-1.01x, C 0.87-1.02x, D 0.92-1.06x. Slower than B in "2000 items, even, ns per query" (compiled for plain x86-64), C in "2000 items, even, ns per query" (compiled for plain x86-64).
- use: the time to build counts; shape: many items lie in one small spot: **A**. Gain over B 1.09-2.3x, C 1.24-2.4x, D 5.0-13x.
- use: the time to build counts; shape: items are spread evenly: **A**. Gain over B 0.99-1.02x, C 1.13-1.31x, D 4.9-9.1x.
- Anything else: **B** (`embree-015`), the best over all measured cases without special needs. Gain over A 0.43-2747x. Slower than A in "1000000 items, 99% in 1/2000 of the width, build, ns per item" (compiled for plain x86-64).

## Notes

- Items with the same centre cannot be told apart by any code. They still need the cut in the middle.
- The depth of the trees of A and C is limited by the bits of the code and the number of items. B and D can go deeper when one crowded spot lies inside another: give the stack of a query enough room.
- Not exactly the same result: within the order in which a query finds the items.
