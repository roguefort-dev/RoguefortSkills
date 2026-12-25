# Thin slanted items in a tree

Problem: Find the first of many thin slanted items (hair, cables) that a ray hits, with a tree of boxes.

Search words: oriented bounding box, bvh, obb, ray tracing

## Versions

- **A**: a tree of upright boxes
- **B**: a node over at most 64 items gets a box turned along its items if that box has less than half of the surface of the upright one. Takes more memory.
- **C** `embree-007`: a tree of upright boxes; before the exact test the ray is tested against a box that lies along the item. Takes more memory.
- **D** `embree-018`: each item is cut into 4 pieces, which are items of their own in the tree. Not exact. Takes more memory.

## Go straight to

- size: the exact test takes about 10 ns: **D** (`embree-018`). Gain over A 1.26-1.87x, B 1.22-1.99x, C 1.35-1.95x. D gives another answer for a few rays in 10,000.
  - If the result must be exact: **A**. Gain over B 0.83-1.29x, C 1.02-1.16x. Slower than B in "20000 strands, tufts of 16, cheap test: ns per ray" (compiled with AVX-512).
- size: the exact test takes about 100 ns more, as for a curve; shape: items slanted in all directions: **C** (`embree-007`). Gain over A 1.96-2.8x, B 1.27-2.4x, D 0.94-1.20x.
  - If memory is tight: **A**.
- size: the exact test takes about 100 ns more, as for a curve; shape: items along the axes: **D** (`embree-018`). Gain over A 1.87-2.2x, B 1.90-2.3x, C 1.19-1.29x. D gives another answer for a few rays in 10,000.
  - If the result must be exact: **C** (`embree-007`). Gain over A 1.49-1.87x, B 1.52-1.93x.
    - If memory is tight: **A**.
- use: the memory of the nodes counts (fewest KB of nodes): **A**. Gain over B 1.12-2.4x, C 2.4-2.6x, D 4.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `curves-mostly-outside-the-view` if curves are cut into lines for drawing.
- See the path `batch-that-falls-apart` if the items fill their boxes, and the rays of a group go different ways.
- See the path `nearest-item-in-box-tree` if the items fill their boxes well, and the order of the visits counts.
- Measured with 20,000 and 200,000 items. D makes the tree four times as large, and building it was not timed.
- C needs a box with its three directions for each item.
- Not exactly the same result: within rounding at the rim of an item: with D a few rays in 10,000 hit another item or none.
