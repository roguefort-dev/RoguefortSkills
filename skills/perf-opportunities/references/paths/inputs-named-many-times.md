# Inputs named many times

Problem: Walk through a graph from its top and mark every node that is reached, when nodes name the same input several times and the graph can have cycles.

Search words: visited set, depth-first, reachability

## Versions

- **A**: every input is followed; a hash set holds the nodes on the open path, against cycles
- **B**: the inputs of a node are copied and sorted, and repeats are skipped; a flag for each node on the open path
- **C**: the same without the copy: an input is skipped if it stands among the inputs before it
- **D** `esbuild-003`: a node that was entered once is never entered again. Not if the mark also depends on the path that leads to the node.
- **E** `re2-010`: a node is never entered again with the same kind of path: one bit for each pair of node and kind. Not if the graph has cycles and only paths that meet no node twice may count.

## Go straight to

- use: one mark for each node, whatever the path: **D** (`esbuild-003`). Gain over A 4.8-657x, B 2.3-25x, C 0.88-5.4x. Slower than C in "4 layers of 6, 1 inputs named 10 times" (compiled with AVX-512).
  - If the mark also depends on the path that leads to the node: **C**. Gain over A 3.7-487x, B 2.2-7.0x.
- use: the mark depends on the kind of the path to the node: **E** (`re2-010`). Gain over A 4.6-435x, B 2.3-16x, C 0.85-3.8x. Slower than C in "4 layers of 6, 1 inputs named 10 times, result by path" (compiled with AVX-512).
  - If the graph has cycles and only paths that meet no node twice may count: **C**. Gain over A 3.6-480x, B 2.2-7.1x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 3.6-487x.

## Notes

- See the path `starts-that-reach-a-version` if you need to know which of several starts reach one node, not only what is reached.
- See the path `nodes-behind-shared-inputs` if the graph has no cycles, and each input stands once in its node.
- See the path `everything-reached-from-a-few-nodes` if the walk begins at several nodes and wants a list of all that it reaches.
- See the path `items-reached-from-roots` if the marks may stand in the records themselves, and each record is visited once whatever the path.
- D and E do the work of a node once. If the work must be done for each path (a sum over all paths), they are wrong; keep the result of the node and use it again.
- E needs a small number of kinds. C is slow for nodes with very many inputs.
