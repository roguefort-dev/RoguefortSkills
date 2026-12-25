# Sum for each tree node

Problem: Build a tree over a range that is cut in halves, with the bounds of its range in each node.

Search words: segment tree, implicit, augmented, interval

## Versions

- **A**: each node loops over its whole range for the bounds, on every level
- **B** `embree-016`: the recursive call returns the bounds of its part, the parent joins two
- **C** `embree-016`: the recursive call writes its node, the parent reads the two finished children
- **D** `box2d-001`: the build writes bounds in the leaves only; then one loop from the last node to the first joins the children. Needs a storage order of its own.

## Go straight to

- size: any: **D** (`box2d-001`). Gain over A 1.78-5.4x, B 1.16-2.0x, C 1.12-1.41x.
  - If the storage order is given: **C** (`embree-016`). Gain over A 1.39-4.8x, B 1.02-1.42x.

## Notes

- See the path `parents-made-from-children` if the tree exists already and only its parents have to be worked out.
- D needs children that stand behind their parent in the array.
- For smallest and largest values the result is the same; sums of real numbers differ by rounding, and values that cannot be joined (a median) do not work this way.
