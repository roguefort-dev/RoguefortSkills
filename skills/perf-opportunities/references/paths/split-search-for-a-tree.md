# Split search for a tree

Problem: Find the place where each node of a tree of boxes is split, while the tree is built.

Search words: bvh, sah, binning, kd-tree, median split

## Versions

- **A** `box2d-002`: cheap: the items are counted in 16 bins along the widest axis, and the best border of a bin is taken
- **B** `box2d-002`: both searches at every node: the bins, and every position on all three axes with a sort for each; the better split is taken
- **C** `box2d-002` + `embree-010`: the costly search runs only if the cheap split leaves more than 0.6 of the cost of the node
- **D** `box2d-002` + `embree-010`: the costly search runs only if the cheap split leaves more than 0.8 of the cost

## Go straight to

- use: the time to build counts: **A** (`box2d-002`). Gain over B 4.5-6.9x, C 2.2-5.6x, D 1.02-1.08x.
- use: the time of the queries counts: **A** (`box2d-002`). Gain over B 0.95-0.98x, C 0.97-0.98x, D 0.98-1.00x.
- Anything else: **A** (`box2d-002`), the best over all measured cases without special needs.

## Notes

- See the path `split-kept-in-a-work-queue` if nodes wait in a queue until they are split.
- See the path `question-that-splits-samples-best` if a tree of questions over data is built.
- Here the costly search made queries only a few percent faster. Long, thin or much overlapping items were not measured; try them with your own queries.
- Take the cost of the cheap split from its bins. Working it out anew needs another pass over all items.
- If the centres of all items are equal, no border of a bin divides them. Then cut the list in the middle.
- The costly search sorts the items of each node anew. A version that sorts once at the start and keeps the order was not measured.
- Not exactly the same result: within the quality of the tree: the trees differ, a query finds the same items in all of them.
