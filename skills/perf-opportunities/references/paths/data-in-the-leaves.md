# Data in the leaves

Problem: Read the triangles in a leaf of a tree and test a point against them.

Search words: kd-tree, bvh, point in triangle, compact

## Versions

- **A**: each triangle holds copies of its three corners
- **B** `embree-062`: each triangle holds the numbers of its three corners, the points stand in one array

## Go straight to

- size: up to about 100,000 triangles, or leaves or points in no order: **A**. Gain over B 1.52-2.7x.
- size: millions of triangles; order: leaves are read in order and the points lie in the same order: **B** (`embree-062`). Gain over A 1.16-1.19x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `last-block-of-a-leaf` for the room of leaves that are not full.
- Corner numbers need a third of the room in the leaf. They are the choice if memory is short, or if points move and copies would have to be made again.
