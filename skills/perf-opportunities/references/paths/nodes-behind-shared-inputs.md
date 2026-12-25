# Nodes behind shared inputs

Problem: Collect all nodes of a graph that one node depends on, directly or through others.

Search words: transitive closure, reachability, depth-first, visited set

## Versions

- **A**: every path is walked, and each node is put into an ordered set
- **B** `esbuild-003`: an ordered set; a node that is in the set already is not walked again
- **C** `esbuild-003`: the same with a hash set
- **D** `esbuild-003` + `curl-015`: one byte for each node of the graph, cleared for each question. Not if the nodes have no small numbers.
- **E** `esbuild-003` + `curl-015`: one bit for each node of the graph, cleared for each question. Not if the nodes have no small numbers.
- **F** `esbuild-003` + `curl-015` + `meshopt-013`: one stamp for each node; a new question raises the current stamp and clears nothing. Not if the nodes have no small numbers.
- **G** `esbuild-003` + `curl-015` + `meshopt-013` + `re2-011`: the same, but only nodes with several users are tested and stamped. Not if the nodes have no small numbers.

## Go straight to

- shape: a tree, no node has two users: **G** (`esbuild-003` + `curl-015` + `meshopt-013` + `re2-011`). Gain over A 6.5-6.6x, B 8.1-8.3x, C 8.5x, D 1.24-1.25x, E 1.37-1.39x, F 1.28-1.32x.
  - If the nodes have no small numbers: **A**. Gain over B 1.24-1.27x, C 1.30x.
- shape: many nodes have several users; size: most of the graph is needed: **D** (`esbuild-003` + `curl-015`). Gain over A 57-61x, B 3.4-10x, C 2.8-4.4x, E 1.08-1.09x, F 0.92-1.13x, G 0.92-1.28x.
  - If the nodes have no small numbers: **C** (`esbuild-003`). Gain over A 13-14x, B 0.78-3.6x. Slower than B in "needed nodes, 24 nodes, much sharing: ns per question" (compiled with AVX-512).
- size: a few nodes out of a very large graph: **F** (`esbuild-003` + `curl-015` + `meshopt-013`). Gain over B 3.9-4.0x, C 3.3x, D 4.1-4.2x, E 1.40x, G 1.10-1.11x.
  - If the nodes have no small numbers: **C** (`esbuild-003`). Gain over B 1.17-1.20x.
- Anything else: **C** (`esbuild-003`), the best over all measured cases without special needs. Gain over A 0.77-14x. Slower than A in "needed nodes, a tree of 63 nodes: ns per question" (compiled with AVX-512).

## Notes

- See the path `nodes-ordered-after-their-inputs` if all nodes of the graph are wanted, in an order in which inputs come first.
- See the path `check-of-types-with-shared-parts` if each node is tested, and the search can stop at the first one that fails.
- See the path `inputs-named-many-times` if the graph can have cycles, or a node names the same input several times.
- The graph must have no cycles: here a node is marked only after its inputs, so no version ends with one. Marking it before its inputs helps in B to F, but then the order of the result is another one. Very deep graphs need a stack of their own in place of recursion.
- F and G need one table of stamps for each thread, and the table must be cleared when the stamp wraps around.
- G needs the number of users of each node. It is counted before the times start.
- The hash set was timed with a cheap hash. A hash that resists chosen keys is slower.
