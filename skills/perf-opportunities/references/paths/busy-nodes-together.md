# Busy nodes together

Problem: A finished search tree is walked many times; choose the order in which its nodes lie in memory.

Search words: bvh, van emde boas, depth-first, cache line

## Versions

- **A**: nodes lie where the allocator put them
- **B** `box2d-049`: the two children of a node lie side by side, the pairs anywhere
- **C** `box2d-001`: depth first, each node behind its parent
- **D** `box2d-001` + `box2d-049`: pairs of children, depth first
- **E** `box2d-049`: pairs of children, breadth first
- **F** `box2d-049`: the 4,096 nodes with the largest boxes first, in pairs; the other pairs anywhere
- **G** `box2d-001` + `box2d-049`: the 4,096 nodes with the largest boxes first; the other pairs depth first
- **H** `box2d-001` + `box2d-049`: the 4,096 nodes with the most counted visits first; the other pairs depth first

## Go straight to

- size: a few thousand items: **A**. Gain over B 0.98-1.00x, C 0.96-1.00x, D 0.96-1.00x, E 0.97-1.00x, F 0.97-1.00x, G 0.97-1.00x, H 0.98-1.00x.
- size: 100,000 items or more: **C** (`box2d-001`). Gain over A 1.10-1.99x, B 1.03-1.66x, D 0.94-1.01x, E 0.97-1.24x, F 0.99-1.61x, G 0.96-1.02x, H 0.93-1.01x.
- Anything else: **C** (`box2d-001`), the best over all measured cases without special needs. Gain over A 1.00-1.99x.

## Notes

- All numbers that point to nodes from outside must be changed with the order.
