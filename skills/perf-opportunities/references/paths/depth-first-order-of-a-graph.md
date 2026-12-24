# Depth first order of a graph

Problem: Walk a graph depth first and list each node after its children.

## Versions

- **A**: a stack of its own with four fields for each level: graph, node, list of children, number of the next child
- **B** `simdjson-005`: a stack with the node and the number of the next child
- **C** `simdjson-005`: a stack with the node and the place and end of its list of children
- **D** `simdjson-005`: a stack with one number for each level, the place of the next edge; the node follows from the edge before
- **E** `bevy-110`: the children of all open nodes on one shared list, with a mark for "leave this node"
- **F** `esbuild-005`: down the first child in a loop; only nodes with further children go on the stack
- **G**: a function that calls itself. Not if the graph may be so deep that the call stack overflows.

## Go straight to

- use: speed counts; size: about 1,000 nodes: **G**. Gain over A 1.11-1.37x, B 1.25-2.3x, C 0.98-1.32x, D 1.00-1.52x, E 0.94-1.51x, F 0.96-2.2x.
  - If the graph may be so deep that the call stack overflows: **C** (`simdjson-005`). Gain over A 1.01-1.29x, B 1.08-2.1x, D 0.86-1.41x, E 0.80-1.48x, F 0.76-1.99x. Slower than D in "1000 nodes, wide" (compiled with AVX-512), E in "1000 nodes, wide" (compiled with AVX-512), F in "1000 nodes, wide" (compiled for plain x86-64).
- use: speed counts; size: hundreds of thousands of nodes: **E** (`bevy-110`). Gain over A 1.11-1.82x, B 1.04-1.77x, C 0.90-1.40x, D 0.85-1.54x, F 0.92-1.70x, G 0.98-2.4x. Slower than D in "200000 nodes, a long chain" (compiled for plain x86-64).
- use: the memory of the stack counts (fewest bytes): **D** (`simdjson-005`). Gain over A 10-20x, B 2.0-4.0x, C 3.0-6.0x, E 1.32-1001x, F 2.0x.
- Anything else: **E** (`bevy-110`), the best over all measured cases without special needs.

## Notes

- The mark of E takes one bit of the node number.
