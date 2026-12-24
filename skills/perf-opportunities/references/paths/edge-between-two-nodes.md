# Edge between two nodes

Problem: Find the edge from one node to another in a graph that does not change.

## Versions

- **A**: a loop over the edges of the node
- **B**: the same loop compares 16 edges at once, in a form that the compiler turns into vectors
- **C**: a copy of each list is sorted by the other end and searched by halves. Not if the graph changes before there were a few searches for each edge. Takes more memory.
- **D**: a hash map of the library with both ends as key. Not if the graph changes before there were a few searches for each edge. Takes more memory.
- **E** `embree-019`: one open hash table for all edges, both ends packed into one 64-bit key. Not if the graph changes before there were a few searches for each edge. Takes more memory.
- **F** `envoy-012`: the same table only for nodes with more than 24 edges; the others are searched by the loop. Not if the graph changes before there were a few searches for each edge. Takes more memory.

## Go straight to

- size: about 4 edges for each node, the graph in the cache: **E** (`embree-019`). Gain over A 1.59-1.61x, B 1.28-1.32x, C 1.19-1.21x, D 1.46-1.49x, F 1.35-1.37x.
  - If the graph changes before there were a few searches for each edge: **B**. Gain over A 1.22-1.23x.
- size: about 4 edges for each node, a graph larger than the cache:
  - Compiled for plain x86-64: **E** (`embree-019`). Gain over A 1.10x, B 1.13x, C 1.40x, D 2.6x, F 1.12x.
    - If the graph changes before there were a few searches for each edge: **A**. Gain over B 1.03x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 0.99x, C 1.24x, D 2.3x, E 0.96x, F 1.01x.
- size: about 30 edges for each node: **E** (`embree-019`). Gain over A 1.61-1.65x, B 1.58-1.90x, C 1.11-2.9x, D 1.01-3.4x, F 1.16-1.27x.
  - If the graph changes before there were a few searches for each edge: **A**. Gain over B 0.98-1.18x.
- size: hundreds of edges for a node, or a few nodes with thousands: **E** (`embree-019`). Gain over A 5.8-17x, B 3.0-6.1x, C 2.0-2.3x, D 1.43-1.74x, F 1.06-1.64x.
  - If the graph changes before there were a few searches for each edge: **B**. Gain over A 1.86-3.1x.
- Anything else: **B**, the best over all measured cases without special needs.

## Notes

- Between two nodes there may be several edges: all versions give the first one. A table must not replace it by a later one.
- The index must be made again when the graph changes.
- With hundreds of edges for a node an index pays sooner, with fewer searches than edges. The time for sorting in C was not measured.
- If memory is tight, take the loops, A or B, as for few searches.
- If the index is made again, use the memory of the last one: memory that is new from the system costs extra at its first use.
