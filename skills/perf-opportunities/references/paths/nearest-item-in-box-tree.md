# Nearest item in box tree

Problem: Find the first item that a ray hits in a tree of boxes.

Search words: bvh, ray tracing, traversal, closest hit

## Versions

- **A**: both children go on a stack in the order in which they are stored
- **B** `jolt-004`: the distance is kept on the stack; a box is dropped when it is taken off, if a nearer hit was found since
- **C** `jolt-004`: the same, and the nearer child is visited first
- **D** `jolt-004`: the nearer child first, without the second test
- **E**: a heap gives the nearest open box
- **F**: four children in a node, tested one after the other. Needs a storage order of its own.
- **G** `embree-020`: four children in a node, tested at once. Needs a storage order of its own.
- **H** `embree-020` + `embree-030`: the same, and near and far sides are chosen by the sign of the direction. Needs a storage order of its own.
- **I**: the boxes of both children stand in the parent. Needs a storage order of its own.
- **J**: the boxes in the parent, and the items of the leaves in an array of their own. Needs a storage order of its own.

## Go straight to

- size: any: **G** (`embree-020`). Gain over A 1.22-15x, B 1.31-15x, C 1.19-1.95x, D 1.19-1.80x, E 1.21-2.8x, F 1.47-2.9x, H 0.94-1.13x, I 1.08-1.82x, J 1.04-1.78x.
  - If the storage order is given: **D** (`jolt-004`). Gain over A 0.95-9.5x, B 1.04-9.7x, C 0.91-1.17x, E 1.02-1.84x.

## Notes

- See the path `near-far-side-of-boxes` if there is no tree, or to make the test of the boxes faster.
- See the path `batch-that-falls-apart` if eight rays go through the tree together.
- See the path `thin-slanted-items-in-a-tree` if the items are thin and slanted, so that many rays hit a box and miss its item.
- Write the distance of a hit back at once: every later test uses it.
- If any hit will do, stop at the first one; the order then matters less.
- The nodes with four children are made from the finished tree before; that time is not in the numbers.
- The stack must have room for the deepest path; a tree that is not balanced can run over a stack of fixed size.
- A direction of exactly 0 gives an infinite inverse, and 0 times infinity is NaN: replace such a direction by a tiny one.
- Not exactly the same result: within ties and rounding: the distance is the same, but another item at that distance may be found, and a ray that runs exactly along a side can hit or miss.
