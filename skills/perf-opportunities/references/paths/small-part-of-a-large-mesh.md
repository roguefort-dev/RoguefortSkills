# Small part of a large mesh

Problem: Count how many triangles of one part of a mesh use each vertex, with the vertices in the order of their numbers.

Search words: dense

## Versions

- **A**: an array for all vertices is cleared, the part is counted, and the whole array is searched for counts. Not if there is no room for an array with an entry for every vertex of the mesh, one for each thread.
- **B** `bevy-025`: a new hash map gives each vertex of the part a small number, and the counts lie in a short array
- **C** `bevy-025`: the same, but the map is cleared and used again for the next part
- **D** `meshopt-009`: an array for all vertices is always zero between the parts; each vertex goes into a list at its first use, and the list is used to set the entries back. Not if there is no room for an array with an entry for every vertex of the mesh, one for each thread.
- **E** `meshopt-013`: each vertex has a stamp and a small number; a new stamp for each part makes all old entries invalid. Not if there is no room for an array with an entry for every vertex of the mesh, one for each thread. Takes more memory.
- **F** `meshopt-010`: each vertex has a small number that counts only if the list of the part has this vertex at that place. Not if there is no room for an array with an entry for every vertex of the mesh, one for each thread.
- **G**: the corners of the part are copied and sorted

## Go straight to

- size: a part with up to about a hundredth of the vertices: **D** (`meshopt-009`). Gain over A 3.8-353x, B 2.4-4.8x, C 1.52-2.4x, E 1.56-2.2x, F 1.56-1.83x, G 2.4-3.8x.
  - If there is no room for an array with an entry for every vertex of the mesh, one for each thread: **C** (`bevy-025`). Gain over B 1.44-2.0x, G 1.14-1.77x.
- size: a part with a fifth of the vertices or more: **A**. Gain over B 4.6-25x, C 3.0-18x, D 1.51-5.8x, E 2.4-8.9x, F 2.4-14x, G 5.1-23x.
  - If there is no room for an array with an entry for every vertex of the mesh, one for each thread: **C** (`bevy-025`). Gain over B 1.32-1.56x, G 1.24-1.86x.
- Anything else: **C** (`bevy-025`), the best over all measured cases without special needs. Gain over A 0.06-158x. Slower than A in "1000000 vertices, neighbours have near numbers, part of 1000000 triangles" (compiled for plain x86-64).

## Notes

- Parts between a hundredth and a fifth were not measured.
- After 2^32 parts the stamps of E begin again; clear them then.
- If a part is given up halfway, the entries of D must be set back all the same.
