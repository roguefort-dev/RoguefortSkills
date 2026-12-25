# Neighbours by shared edge

Problem: Find for each edge of each triangle the edge of another triangle that joins the same two points, in a mesh in which no edge belongs to more than two triangles.

Search words: half-edge, adjacency, hash table

## Versions

- **A**: every edge is compared with every other edge, in both orders of its ends
- **B** `meshopt-039`: the same, but the two ends are put into a fixed order and joined into one 64-bit number, so one comparison is enough
- **C**: the library's hash map with the two ends as key, asked for both orders of the ends
- **D** `embree-019`: the library's hash map with one 64-bit number for both ends, smaller end first
- **E** `embree-019`: the same number in a plain table with open addressing: one array, the next slot if one is taken
- **F** `embree-019` + `highway-006`: the numbers of all edges are sorted together with the place of the edge; equal neighbours in the sorted list belong together

## Go straight to

- size: any: **E** (`embree-019`). Gain over A 1.93-132x, B 1.24-131x, C 1.15-2.6x, D 1.25-2.4x, F 1.22-4.3x.

## Notes

- See the path `edge-between-two-nodes` if the edge from one node to another is asked for in a graph.
- If three or more triangles meet at one edge, the versions name different partners.
- E marks a free slot with a number that no edge may have.
- The hash maps were timed with a cheap hash. A hash that resists chosen keys, which many libraries take by default, is slower.
