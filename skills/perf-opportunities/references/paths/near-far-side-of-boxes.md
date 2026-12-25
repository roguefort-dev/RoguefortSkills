# Near far side of boxes

Problem: Find where a ray enters and leaves each of many boxes, or that it misses.

Search words: nan, reciprocal, ray-box, slab test, aabb

## Versions

- **A**: one box at a time; both sides of each axis, then minimum and maximum
- **B** `embree-030`: one box at a time; the sign of the direction tells once for the ray which side is near
- **C**: four boxes at a time, minimum and maximum; the boxes are stored in groups of four. Needs a storage order of its own.
- **D** `embree-030`: four boxes at a time, near and far side chosen by the sign. Needs a storage order of its own.
- **E** `embree-030` + `filament-024`: the same, and origin times inverse direction is worked out once for the ray. Needs a storage order of its own.

## Go straight to

- size: any: **E** (`embree-030` + `filament-024`). Gain over A 2.4-7.3x, B 2.3-7.3x, C 1.21-2.1x, D 0.98-1.45x.
  - If the storage order is given:
    - Compiled for plain x86-64: **B** (`embree-030`). Gain over A 1.08-1.15x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 0.98-1.04x.

## Notes

- See the path `far-side-of-boxes-with-a-margin` if the far side is moved outwards against rounding.
- See the path `nearest-item-in-box-tree` if the boxes form a tree.
- The version with the product worked out once is less exact if the origin is far from the boxes; it pays where multiply and add are one instruction.
- A direction of exactly 0 gives an infinite inverse, and 0 times infinity is NaN: replace such a direction by a tiny one.
- If AVX-512 is allowed, the compiler makes slower code from the loops for one box than without it. Measure such a loop in both builds, or write the four lanes by hand.
- Not exactly the same result: within rounding at the edge of a box, and what happens when the ray runs exactly along a side.
