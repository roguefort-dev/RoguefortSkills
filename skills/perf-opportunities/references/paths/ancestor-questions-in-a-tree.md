# Ancestor questions in a tree

Problem: Is node A an ancestor of node B (or B itself)?

Search words: dominator, depth-first, preorder, interval, dominance

## Versions

- **A**: climb from B over the parents until A or the root is reached
- **B**: the depth of each node is kept; climb from B as many levels as the depths differ, then compare
- **C** `wasmtime-003`: a walk gives each node a number and the largest number below it; two compares
- **D** `box2d-001`: the nodes themselves are stored in the order of that walk, only the last place of each subtree is kept; two compares. Needs a storage order of its own.
- **E** `curl-015`: for each node a set of bits with all its ancestors; one bit is tested. Takes more memory.

## Go straight to

- use: the tree is finished, only questions follow: **C** (`wasmtime-003`). Gain over A 5.4-489x, B 3.6-155x, D 0.60-2.2x, E 1.25-1.35x. Slower than D in "bushy, 300000 nodes, 33 levels deep on average, per question" (compiled with AVX-512).
- use: the tree changes; rate: few questions between two changes (number for each node times average depth below about 12): **A**. Gain over C 1.38-41x, E 3.0-89x.
- use: the tree changes; rate: more questions between two changes: **C** (`wasmtime-003`). Gain over A 1.38-63x, E 1.34-2.9x.
- Anything else: **C** (`wasmtime-003`), the best over all measured cases without special needs. Gain over A 0.02-489x. Slower than A in "8 children each, 1000 nodes, new tree, 0.1 questions for each node, per node" (compiled with AVX-512).

## Notes

- See the path `nearest-common-node-of-two-in-a-tree` if the deepest node above both is wanted.
- In the cases with changes the time to number the whole tree again is included, and B and D were not measured.
- C and D are right only until the tree changes. A new leaf can be given a number if gaps were left.
- The sets of E need a bit for each pair of nodes: only for some thousand nodes.
