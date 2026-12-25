# Nodes that matter to each output

Problem: Evaluate a shared graph of nodes for each of many outputs, when each output has only some of the sources.

Search words: routing

## Versions

- **A**: the whole graph is evaluated for every output
- **B** `bevy-023`: each output has a list of the nodes that it needs, in the order of evaluation. Not if the sources of an output change from one evaluation to the next.
- **C** `bevy-023`: the same lists, all in one array with a start for each output. Not if the sources of an output change from one evaluation to the next.
- **D** `bevy-023`: each output has one bit for each node. Not if the sources of an output change from one evaluation to the next.
- **E** `re2-026`: the values are pushed upwards from the sources; a counter in each node says when all its needed inputs have come. Not if a node can have more than one user.
- **F** `bevy-023`: the list is made for each evaluation, upwards from the sources

## Go straight to

- hits: an output has one source, or 3 in a graph of 100 nodes or more; use: its sources stay the same: **E** (`re2-026`). Gain over A 1.38-16x, B 1.55-2.6x, C 1.42-2.3x, D 2.2-3.7x.
  - If a node can have more than one user: **C** (`bevy-023`). Gain over A 0.88-7.2x, B 1.09-1.26x, D 1.41-1.77x. Slower than A in "127 nodes, 3 sources for each output" (compiled with AVX-512).
    - If the sources of an output change from one evaluation to the next: **A**.
- hits: about half of the leaves are sources: **A**. Gain over B 1.22-4.7x, C 1.08-4.7x, D 1.52-6.6x, E 1.31-13x, F 2.5-12x.
- hits: an output has one source, or 3 in a graph of 100 nodes or more; use: its sources change each time: **E** (`re2-026`). Gain over A 1.35-18x, F 2.7-4.9x.
  - If a node can have more than one user: **F** (`bevy-023`). Gain over A 0.50-3.6x. Slower than A in "127 nodes, 3 sources for each output, sources new each time" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- If the sources stay the same, making the lists is not part of the times.
- A node without a source must count as zero. With real numbers this fails if a weight is infinite or not a number.
- Each node has two inputs here. With more of them E adds in the order in which they arrive, so real numbers can differ by rounding.
