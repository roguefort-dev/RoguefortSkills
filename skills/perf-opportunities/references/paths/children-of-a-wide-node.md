# Children of a wide node

Problem: Find all boxes that meet a query box, in a tree that was built with two children for each node.

Search words: wide tree, aabb, range query

## Versions

- **A**: the tree with two children is walked as it is
- **B** `embree-020`: nodes with 4 children, filled by splitting the first child that can be split; the bounds are compared in one vector
- **C** `embree-020`: nodes with 4 children, filled level by level
- **D** `embree-020` + `embree-009`: nodes with 4 children, the child with the largest surface is split next
- **E** `embree-020`: nodes with 8 children, the first one is split next
- **F** `embree-020`: nodes with 8 children, filled level by level
- **G** `embree-020` + `embree-009`: nodes with 8 children, the largest one is split next

## Go straight to

- size: any: **F** (`embree-020`). Gain over A 1.86-2.7x, B 1.16-1.64x, C 1.06-1.35x, D 1.04-1.34x, E 1.10-1.44x, G 0.94-1.01x.

## Notes

- The wide nodes are made in one pass over the finished tree; that time is not in the figures. If the tree changes, they must be made again.
- For rays instead of boxes the numbers differ, but the choice of the largest child was made for them.
- Not exactly the same result: within the order in which the hits are found.
