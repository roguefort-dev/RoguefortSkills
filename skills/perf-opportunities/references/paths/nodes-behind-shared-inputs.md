# Nodes behind shared inputs

Problem: Collect all nodes of a graph that one node depends on, directly or through others.

## Versions

- **A**: every path is walked, and each node is put into an ordered set
- **B** `esbuild-003`: an ordered set; a node that is in the set already is not walked again
- **C** `esbuild-003`: the same with a hash set
- **D** `esbuild-003` + `curl-015`: one byte for each node of the graph, cleared for each question. Not if the nodes have no small numbers.
- **E** `esbuild-003` + `curl-015`: one bit for each node of the graph, cleared for each question. Not if the nodes have no small numbers.
- **F** `esbuild-003` + `curl-015` + `meshopt-013`: one stamp for each node; a new question raises the current stamp and clears nothing. Not if the nodes have no small numbers.
- **G** `esbuild-003` + `curl-015` + `meshopt-013` + `re2-011`: the same, but only nodes with several users are tested and stamped. Not if the nodes have no small numbers.

## Go straight to

- shape: a tree, no node has two users: **G** (`esbuild-003` + `curl-015` + `meshopt-013` + `re2-011`). Gain over A 6.1-6.2x, B 7.7-8.0x, C 12-13x, D 1.24-1.27x, E 1.38-1.40x, F 1.28-1.33x.
  - If the nodes have no small numbers: **A**. Gain over B 1.25-1.31x, C 2.0-2.1x.
- shape: many nodes have several users; size: most of the graph is needed: **D** (`esbuild-003` + `curl-015`). Gain over A 57-63x, B 3.1-9.8x, C 4.4-6.1x, E 1.04-1.07x, F 0.86-1.10x, G 0.86-1.29x. Slower than F in "needed nodes, 24 nodes, much sharing: ns per question" (compiled with AVX-512), G in "needed nodes, 24 nodes, much sharing: ns per question" (compiled with AVX-512).
  - If the nodes have no small numbers: **C** (`esbuild-003`). Gain over A 10x, B 0.54-2.2x. Slower than B in "needed nodes, 24 nodes, much sharing: ns per question" (compiled for plain x86-64).
- size: a few nodes out of a very large graph: **F** (`esbuild-003` + `curl-015` + `meshopt-013`). Gain over B 3.8x, C 4.2x, D 4.2x, E 1.40-1.45x, G 1.08-1.09x.
  - If the nodes have no small numbers: **B** (`esbuild-003`). Gain over C 1.10-1.11x.
- Anything else: **B** (`esbuild-003`), the best over all measured cases without special needs.

## Notes

- See the path `nodes-ordered-after-their-inputs` if all nodes of the graph are wanted, in an order in which inputs come first.
- The graph must have no cycles: here a node is marked only after its inputs, so no version ends with one. Marking it before its inputs helps in B to F, but then the order of the result is another one. Very deep graphs need a stack of their own in place of recursion.
- F and G need one table of stamps for each thread, and the table must be cleared when the stamp wraps around.
- G needs the number of users of each node. It is counted before the times start.
- The hash set was timed with a cheap hash. A hash that resists chosen keys is slower.
