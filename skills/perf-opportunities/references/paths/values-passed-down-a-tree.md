# Values passed down a tree

Problem: Values flow from parents to children (placement in the world, inherited settings), and a few nodes have changed.

Search words: transform propagation, dirty flag, scene graph, hierarchy

## Versions

- **A**: all nodes are worked out again, parents first
- **B**: for each changed node, the range of the nodes below it is worked out. Needs a storage order of its own. Not if many changed nodes may lie below each other.
- **C** `bevy-007`: from each changed node the way up is walked to see whether an ancestor changed; only the ranges below the topmost ones are worked out. Needs a storage order of its own.
- **D** `filament-010`: changed nodes are marked; one pass over all nodes hands the mark down and works out the marked ones
- **E** `box2d-023`: the way up from each changed node is marked until a marked node is met; one pass skips ranges without a mark. Needs a storage order of its own.
- **F** `box2d-001`: the changed nodes are sorted by place; a node inside a range that is already done is skipped. Needs a storage order of its own.
- **G** `bevy-007` + `bevy-033`: as C, but as A if more than a quarter of all nodes changed. Needs a storage order of its own.

## Go straight to

- hits: up to one node in 1,000 changed: **F** (`box2d-001`). Gain over A 12-15159x, B 0.81-1.04x, C 1.27-2.6x, D 1.90-1577x, E 1.27-195x, G 1.18-2.6x. Slower than B in "100000 nodes, one bushy tree, 0.1% changed" (compiled for plain x86-64).
  - If the storage order is given: **D** (`filament-010`). Gain over A 5.6-16x.
- hits: about 5% of the nodes changed: **F** (`box2d-001`). Gain over A 1.00-5.2x, B 0.82-3.9x, C 1.25-1.66x, D 0.97-1.64x, E 1.16-2.2x, G 1.26-1.63x. Slower than B in "1000 nodes, trees of 50, 5% changed" (compiled with AVX-512).
  - If the storage order is given: **D** (`filament-010`). Gain over A 1.03-3.3x.
- hits: half or all nodes changed: **A**. Gain over B 1.23-57x, C 1.28-2.5x, D 0.93-1.09x, E 1.10-1.61x, F 1.06-1.56x, G 0.97-1.02x.
- Anything else: **D** (`filament-010`), the best over all measured cases without special needs. Gain over A 0.92-16x.

## Notes

- See the path `tree-after-items-moved` if values flow from the children to the parents.
- See the path `heights-of-a-tree-measured-again` if a parent needs the heights of its children.
- See the path `sums-along-a-walk-through-a-tree` if a search walks through the tree and each node differs from its parent by a few items.
- The ranges need the nodes in depth-first order and the end of the range below each node; moving a node in the tree means moving its range.
