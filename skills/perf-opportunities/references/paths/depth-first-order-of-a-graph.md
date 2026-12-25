# Depth first order of a graph

Problem: Walk a graph depth first and list each node after its children.

Search words: post-order, recursion, topological sort, traversal

## Versions

- **A**: a stack of its own with four fields for each level: graph, node, list of children, number of the next child
- **B** `simdjson-005`: a stack with the node and the number of the next child
- **C** `simdjson-005`: a stack with the node and the place and end of its list of children
- **D** `simdjson-005`: a stack with one number for each level, the place of the next edge; the node follows from the edge before
- **E** `bevy-110`: the children of all open nodes on one shared list, with a mark for "leave this node"
- **F** `esbuild-005`: down the first child in a loop; only nodes with further children go on the stack
- **G**: a function that calls itself. Not if the graph may be so deep that the call stack overflows.

## Go straight to

- use: speed counts; size: about 1,000 nodes: **G**. Gain over A 1.13-1.58x, B 1.09-2.1x, C 0.98-1.37x, D 0.91-1.35x, E 0.95-1.51x, F 0.87-1.92x. Slower than F in "1000 nodes, wide" (compiled with AVX-512).
  - If the graph may be so deep that the call stack overflows: **C** (`simdjson-005`). Gain over A 1.04-1.31x, B 0.93-1.60x, D 0.80-1.29x, E 0.79-1.41x, F 0.66-1.48x. Slower than D in "1000 nodes, wide" (compiled with AVX-512), E in "1000 nodes, wide" (compiled for plain x86-64), F in "1000 nodes, wide" (compiled for plain x86-64).
- use: speed counts; size: hundreds of thousands of nodes: **E** (`bevy-110`). Gain over A 1.19-1.84x, B 0.93-1.60x, C 0.89-1.32x, D 0.83-1.45x, F 0.86-1.47x, G 0.89-2.1x. Slower than C in "200000 nodes, a long chain" (compiled with AVX-512), D in "200000 nodes, a long chain" (compiled with AVX-512), F in "200000 nodes, a long chain" (compiled with AVX-512), G in "200000 nodes, wide, children through a hash table" (compiled with AVX-512).
- use: the memory of the stack counts (fewest bytes): **D** (`simdjson-005`). Gain over A 10-20x, B 2.0-4.0x, C 3.0-6.0x, E 1.32-1001x, F 2.0x.
- Anything else: **E** (`bevy-110`), the best over all measured cases without special needs. Gain over A 0.88-1.84x. Slower than A in "1000 nodes, a long chain" (compiled with AVX-512).

## Notes

- The mark of E takes one bit of the node number.
