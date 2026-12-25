# Edge between two nodes

Problem: Find the edge from one node to another in a graph that does not change.

Search words: hash table, adjacency

## Versions

- **A**: a loop over the edges of the node
- **B**: the same loop compares 16 edges at once, in a form that the compiler turns into vectors
- **C**: a copy of each list is sorted by the other end and searched by halves. Not if the graph changes before there were a few searches for each edge. Takes more memory.
- **D**: a hash map of the library with both ends as key. Not if the graph changes before there were a few searches for each edge. Takes more memory.
- **E** `embree-019`: one open hash table for all edges, both ends packed into one 64-bit key. Not if the graph changes before there were a few searches for each edge. Takes more memory.
- **F** `envoy-012`: the same table only for nodes with more than 24 edges; the others are searched by the loop. Not if the graph changes before there were a few searches for each edge. Takes more memory.

## Go straight to

- size: about 4 edges for each node, the graph in the cache: **D**. Gain over A 1.69-1.71x, B 1.43-1.53x, C 1.31-1.40x, E 1.09-1.17x, F 1.46-1.58x.
  - If the graph changes before there were a few searches for each edge: **B**. Gain over A 1.12-1.18x.
- size: about 4 edges for each node, a graph larger than the cache: **E** (`embree-019`). Gain over A 1.21-1.22x, B 1.22-1.25x, C 1.38-1.40x, D 1.08-1.14x, F 1.24-1.25x.
  - If the graph changes before there were a few searches for each edge: **A**. Gain over B 1.00-1.04x.
- size: about 30 edges for each node: **D**. Gain over A 1.40-2.7x, B 1.40-3.4x, C 1.91-2.3x, E 0.82-1.77x, F 1.02-2.1x. Slower than E in "30 edges, many nodes: ns per search" (compiled with AVX-512).
  - If the graph changes before there were a few searches for each edge: **A**. Gain over B 0.99-1.25x.
- size: hundreds of edges for a node, or a few nodes with thousands: **D**. Gain over A 7.8-18x, B 3.9-6.8x, C 2.4-3.1x, E 1.01-1.57x, F 1.49-1.81x.
  - If the graph changes before there were a few searches for each edge: **B**. Gain over A 1.81-3.0x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.80-3.0x. Slower than A in "30 edges for each node: ns per search" (compiled for plain x86-64).

## Notes

- See the path `neighbours-by-shared-edge` if every edge of a mesh must find its partner in another triangle.
- Between two nodes there may be several edges: all versions give the first one. A table must not replace it by a later one.
- The index must be made again when the graph changes.
- With hundreds of edges for a node an index pays sooner, with fewer searches than edges. The time for sorting in C was not measured.
- If memory is tight, take the loops, A or B, as for few searches.
- If the index is made again, use the memory of the last one: memory that is new from the system costs extra at its first use.
- The hash map was timed with a cheap hash. A hash that resists chosen keys, which many libraries take by default, is slower.
