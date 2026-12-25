# State handed down a tree

Problem: Walk through a tree and have at each node the set of all entries that were added on the way from the root to it.

Search words: undo, copy-on-write, depth-first, watermark

## Versions

- **A**: every child gets a copy of the set of its parent; all sets stay until the end
- **B**: the same, but a set is freed when all children have their copy
- **C** `rayon-042`: the last child gets the set of the parent itself, the others a copy
- **D** `rayon-042`: the same, and the walk goes depth first
- **E** `zstd-056`: one set for the whole walk; the entries of a node are taken out when the walk leaves it. Not if several branches are walked at once.
- **F** `pebble-003`: each node keeps only its own additions and a link to its parent; a question climbs from node to node

## Go straight to

- shape: long chains with few children; use: values that are not there are asked for as well: **C** (`rayon-042`). Gain over A 1.19-1.49x, B 1.14-1.28x, D 1.06-1.19x, E 0.85-1.09x, F 0.50-7.9x. Slower than E in "5000 nodes, long chains" (compiled with AVX-512), F in "100 nodes, long chains" (compiled with AVX-512).
- shape: many children, a tree of few levels: **F** (`pebble-003`). Gain over A 3.5-17x, B 3.5-17x, C 2.5-16x, D 2.7-18x, E 1.91-14x.
- shape: long chains with few children; use: the memory counts (fewest entries per node): **E** (`zstd-056`). Gain over A 58-499x, B 3.4-9.2x, C 2.6-15x, D 1.84-5.5x, F 1.74-16x.
  - If several branches are walked at once: **D** (`rayon-042`). Gain over A 31-153x, B 1.85-2.8x, C 1.40-2.7x, F 0.95-3.0x.
- shape: many children; use: the memory counts (fewest entries per node): **E** (`zstd-056`). Gain over A 48-519x, B 16-143x, C 16-628x, D 2.7-6.5x, F 16-395x.
  - If several branches are walked at once: **D** (`rayon-042`). Gain over A 18-101x, B 5.9-28x, C 5.8-96x, F 5.9-60x.
- shape: long chains with few children; use: every value that is asked for was added a few nodes above: **F** (`pebble-003`). Gain over A 2.0-3.1x, B 1.89-3.0x, C 1.37-2.6x, D 1.68-2.9x, E 1.18-2.7x.
- Anything else: **F** (`pebble-003`), the best over all measured cases without special needs. Gain over A 0.35-17x. Slower than A in "1000 nodes, long chains" (compiled for plain x86-64).

## Notes

- See the path `state-of-a-search-that-branches` if the state is a list of entries that a search extends and drops again.
- If the sets are needed after the walk, only A and F still have them.
- F climbs from node to node until every value is found, and to the root for a value that is not there. In the long chains with missing values it climbed to the root at every node, 34 to 192 levels on average, and took 2.5 to 3.7 times as long in the plain build as with AVX-512.
- A keeps every set, so in long chains its memory grows with the square of the depth. A and B were measured with up to 1,000 nodes.
- E must take out only what the node itself put in: an entry that was there before must stay.
