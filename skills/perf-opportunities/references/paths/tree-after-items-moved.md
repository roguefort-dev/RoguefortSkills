# Tree after items moved

Problem: Some or all items of a tree of boxes moved a little, none was added or removed, and the boxes of the tree must fit again.

Search words: refit, bvh, bottom-up, dirty, bounding volume

## Versions

- **A**: the tree is built again
- **B** `embree-023`: the structure stays; the boxes are worked out from the leaves up by recursion
- **C** `embree-023` + `box2d-001`: the structure stays; parents lie before their children, so one loop from the last node to the first is enough. Needs a storage order of its own.
- **D** `embree-023` + `box2d-001` + `box2d-023`: the way up from each moved item is marked until a marked node is met; the loop works only on marked nodes. Needs a storage order of its own.
- **E** `embree-023`: for each moved item the way up is walked and each box worked out, until one stays as it was
- **F** `embree-023` + `box2d-001` + `embree-069`: threads take subtrees and run the loop of C over each, then one thread does the nodes above. Needs several free threads. Needs a storage order of its own.

## Go straight to

- hits: a few of 1,000 items moved: **E** (`embree-023`). Gain over A 173-990x, B 28-83x, C 12-56x, D 3.2-6.1x, F 3.8-16x.
- size: about 1,000 items; hits: a tenth of the items moved: **D** (`embree-023` + `box2d-001` + `box2d-023`). Gain over A 27-30x, B 2.7-2.8x, C 1.14-1.19x, E 1.23-1.25x, F 1.14-1.19x.
  - If the storage order is given: **E** (`embree-023`). Gain over A 22-24x, B 2.2x.
- size: about 1,000 items; hits: all items moved: **C** (`embree-023` + `box2d-001`). Gain over A 22-26x, B 2.3-2.5x, D 2.2x, E 7.3-7.8x, F 1.00-1.01x.
  - If the storage order is given: **B** (`embree-023`). Gain over A 9.6-10x, E 3.1x.
- size: 50,000 items or more; hits: a tenth or all items moved: **F** (`embree-023` + `box2d-001` + `embree-069`). Gain over A 33-70x, B 3.4-7.9x, C 2.2-4.1x, D 2.6-13x, E 3.6-55x.
  - On one thread: **C** (`embree-023` + `box2d-001`). Gain over A 11-18x, B 1.45-2.2x, D 1.12-3.5x, E 1.62-15x.
    - If the storage order is given: **B** (`embree-023`). Gain over A 5.2-12x, E 1.08-9.2x.
- Anything else: **E** (`embree-023`), the best over all measured cases without special needs. Gain over A 0.74-990x. Slower than A in "1000000 items, 100% moved, ns per item" (compiled with AVX-512).

## Notes

- See the path `parents-made-from-children` if the parents are made for the first time, or from other data than boxes, so that every node has to be made.
- See the path `sum-for-each-tree-node` if each node needs a total of the nodes below it.
- See the path `heights-of-a-tree-measured-again` if the nodes hold heights of a layout and not boxes.
- See the path `one-large-tree-on-threads` if the work for a node uses the node and its parent, not its children.
- See the path `tree-with-a-few-changed-parts` if whole parts of the scene got other contents.
- Queries give the same items, but a tree that is kept gets worse: after many small moves queries take a little longer, after moves of several item widths several times as long. Build again (A) from time to time.
- D and E need a link from each item to its leaf and from each node to its parent.
- Not exactly the same result: within the shape of the tree: A makes a new one, the others keep the old one; all boxes are right, and a query finds the same items, perhaps in another order.
