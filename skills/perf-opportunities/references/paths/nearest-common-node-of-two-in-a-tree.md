# Nearest common node of two in a tree

Problem: Find the deepest node that is above both of two nodes of a tree.

Search words: ancestor, sparse table, lca

## Versions

- **A**: the deeper node climbs to the depth of the other, then both climb together
- **B**: nodes are numbered in the order of a walk; the node with the larger number climbs until both are the same
- **C** `mesa-012`: for each length that is a power of two a row with the smallest entries of the walk; two reads answer a question. Takes more memory.
- **D** `duckdb-015`: a tree of minima with 16 entries in each node over the order of the walk
- **E**: for each node its ancestors 1, 2, 4, 8 ... steps above. Takes more memory.

## Go straight to

- size: about 60 nodes: **C** (`mesa-012`). Gain over A 1.51-13x, B 1.41-12x, D 2.1-11x, E 2.3-7.1x.
  - If memory is tight: **B**. Gain over A 1.07-1.15x, D 0.90-1.52x.
- size: thousands of nodes; shape: long paths of hundreds of steps or more: **C** (`mesa-012`). Gain over A 18-572x, B 17-538x, D 1.59-17x, E 5.3-24x.
  - If memory is tight: **D** (`duckdb-015`). Gain over A 7.2-327x, B 6.7-307x.
- size: thousands of nodes; shape: bushy, with paths of some ten to thirty steps: **C** (`mesa-012`). Gain over A 1.52-11x, B 1.30-11x, D 2.2-17x, E 2.2-7.6x.
  - If memory is tight: **B**. Gain over A 1.03-1.26x, D 1.49-1.75x.
- Anything else: **D** (`duckdb-015`), the best over all measured cases without special needs. Gain over A 0.60-327x. Slower than A in "3000 nodes, bushy, few questions: ns per question with building" (compiled for plain x86-64).

## Notes

- See the path `ancestor-questions-in-a-tree` if the question is only whether one node is above the other.
- Climbing takes as many steps as the tree is deep: a long chain makes it useless.
- The rows and the tree of minima are void when the tree changes.
- The time to make the rows or the tree of minima is in the numbers, but not the walk that numbers the nodes and finds their depths.
- Making the rows pays already with one question for each eight nodes. With only a handful of questions for a large tree, climb.
