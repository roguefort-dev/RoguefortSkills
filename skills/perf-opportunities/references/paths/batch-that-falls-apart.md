# Batch that falls apart

Problem: Find the nearest hit of each ray in a tree of boxes, with groups of eight rays that may take different ways.

Search words: bvh, ray tracing, traversal, packet

## Versions

- **A**: the eight rays go through the tree together to the end, with a mask of those that still take part
- **B** `embree-045`: if only 1 ray is left at a node, it goes on alone
- **C** `embree-045`: the same if at most 2 are left
- **D** `embree-045`: the same if at most 3 are left
- **E** `embree-045`: the same if at most 5 are left
- **F**: every ray goes through the tree alone from the start

## Go straight to

- shape: the rays of a group are close together or slightly spread: **A**. Gain over B 0.95-1.03x, C 0.99-1.06x, D 1.00-1.17x, E 1.05-1.32x, F 1.22-3.2x.
- shape: the rays of a group have nothing in common: **F**. Gain over A 1.03-1.82x, B 1.04-1.41x, C 1.08-1.32x, D 1.11-1.24x, E 1.11-1.18x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `queries-of-mixed-directions` if the groups are not settled yet: the question is which rays go together, or whether to make groups at all.
- See the path `nearest-item-in-box-tree` if each ray goes through the tree alone, and that walk itself is slow.
- See the path `thin-slanted-items-in-a-tree` if the items are thin and slanted, so that their boxes are mostly empty.
- If your groups are mixed, sort the rays by place and direction first or measure a limit of 2 or 3: it costs little with close rays.
- Lanes that have dropped out must not change their result.
- A ray along an axis divides by zero, and infinity times 0 is "not a number", which lanes and the single test treat differently: replace the 0 by a tiny number first.
- Not exactly the same result: within which of two hits at the same distance is taken.
