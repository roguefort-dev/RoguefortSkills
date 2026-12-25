# Value of a graph with shared parts

Problem: Compute a value for one node of a graph without cycles from the values of the nodes below it, where several nodes can share a part.

Search words: dag, common subexpression, recursion, topological sort

## Versions

- **A**: a recursive function that visits a shared part once for each path that leads to it
- **B**: a map from node to value is asked at every node
- **C** `postgresql-111`: the map is asked only from the first node on that has several children
- **D** `re2-011`: the map is asked only at nodes with several ways in
- **E** `re2-010`: one bit and one value for each node of the graph, in arrays that are made anew for each question
- **F** `re2-011`: only nodes with several ways in have a place in such an array; the places were numbered when the graph was built
- **G** `postgresql-111`: the value of each node is kept between questions, next to the number of the question for which it was computed. Not if no value and no number can be kept for each node between questions, or several threads ask at the same time.
- **H** `box2d-001` + `libdeflate-005`: children are stored in front of their parents; one loop computes all nodes from the first up to the one asked. Needs a storage order of its own.

## Go straight to

- shape: no node has two parents; use: most of the nodes stored in front of the one asked belong to it: **H** (`box2d-001` + `libdeflate-005`). Gain over A 1.45-2.4x, B 4.6-8.7x, C 2.1-7.6x, D 1.54-2.5x, E 1.92-3.0x, F 1.70-2.7x, G 1.66-2.4x.
  - If the storage order is given: **A**. Gain over B 2.9-5.0x, C 1.03-4.8x, D 1.06-1.13x, E 1.08-1.59x, F 1.08-1.21x, G 0.97-1.18x.
- shape: some nodes have several parents; use: most of the nodes stored in front of the one asked belong to it: **H** (`box2d-001` + `libdeflate-005`). Gain over A 1.99-6.0x, B 3.9-7.9x, C 3.8-7.9x, D 2.2-5.0x, E 1.57-3.3x, F 1.31-2.7x, G 1.29-2.5x.
  - If the storage order is given: **G** (`postgresql-111`). Gain over A 1.46-2.8x, B 2.0-3.5x, C 1.98-3.6x, D 1.00-2.7x, E 1.02-2.4x, F 0.96-1.89x.
    - If no value and no number can be kept for each node between questions, or several threads ask at the same time: **F** (`re2-011`). Gain over A 1.45-2.7x, B 1.65-3.6x, C 1.57-3.7x, D 1.01-2.4x, E 0.95-1.31x.
- shape: no node has two parents; use: only a small part of the nodes stored in front of the one asked belongs to it: **A**. Gain over B 5.2-5.4x, C 5.3-5.4x, D 1.04x, E 2.8x, F 1.08-1.12x, G 1.17-1.24x, H 70-72x.
- Anything else: **F** (`re2-011`), the best over all measured cases without special needs. Gain over A 0.82-2.7x. Slower than A in "12 nodes, tree" (compiled for plain x86-64).

## Notes

- See the path `folders-left-empty` if a node goes when all below it have gone.
- See the path `starts-that-reach-a-version` if the question is which starting points lead to a node.
- See the path `questions-that-overlap-in-a-shared-graph` if many questions are asked about the same graph and their answers can be kept.
- See the path `facts-about-a-deep-tree` if each node has one parent, and every node of the tree gets its fact.
- See the path `cheapest-form-of-shared-values` if all values are wanted, each the cheaper one of several forms.
- A question for a small part was measured only where no node has two parents. The loop over all nodes does needless work there in every graph.
- With many shared parts the number of paths explodes: the plain recursion was left out from 200 nodes on.
- The number of the question can wrap around. Clear all numbers when it does.
- Every version but the loop over all nodes calls itself. A long chain needs a deep stack, or a stack of your own.
