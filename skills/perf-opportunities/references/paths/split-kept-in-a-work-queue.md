# Split kept in a work queue

Problem: Nodes of a tree wait in a queue until they are split. Decide what a waiting node carries with it.

Search words: bvh, build, work record, recompute

## Versions

- **A**: the split is searched when the node is put into the queue, and it waits there together with the bounds of all bins
- **B**: the same, but only for nodes that will be split; nodes that become leaves carry no split
- **C** `embree-054`: a waiting node holds only its range of items; the split is searched when the node is taken out

## Go straight to

- size: any: **C** (`embree-054`). Gain over A 1.07-1.46x, B 1.01-1.27x.

## Notes

- See the path `split-search-for-a-tree` to choose how the split is searched.
- If the queue is ordered by the quality of the split, the split must be known before. Then keep its value and its place, not the bins.
- The gain grows with the number of nodes: it is small with 16 items in a leaf.
