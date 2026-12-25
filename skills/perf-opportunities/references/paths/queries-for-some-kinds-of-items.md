# Queries for some kinds of items

Problem: Find the items of a tree of boxes that touch a query box and are of a wanted kind.

Search words: broadphase, filter mask, bvh, collision, bitmask

## Versions

- **A**: the item is loaded and tested exactly, then its kind is looked at
- **B** `box2d-050`: the kinds stand in an array beside the tree and are read at the leaf, before the exact test
- **C** `haproxy-004`: each node holds the OR of the kinds below it, tested when the node is visited
- **D** `haproxy-004`: the same, but the masks of both children are tested before they are visited
- **E** `box2d-004`: a tree for each kind

## Go straight to

- hits: one kind out of several is wanted: **E** (`box2d-004`). Gain over A 2.4-151x, B 1.98-78x, C 1.48-4.4x, D 1.43-3.7x.
- hits: all kinds are wanted: **A**. Gain over B 0.88-1.10x, C 0.90-1.12x, D 0.88-1.21x, E 0.97-4.2x. Slower than B in "2000 items, kinds in regions, all kinds, large queries" (compiled for plain x86-64), C in "2000 items, kinds in regions, all kinds, large queries" (compiled for plain x86-64), D in "300000 items, kinds in regions, all kinds, large queries" (compiled with AVX-512).
- Anything else: **E** (`box2d-004`), the best over all measured cases without special needs. Gain over A 0.24-151x. Slower than A in "300000 items, kinds at random, all kinds, small queries" (compiled with AVX-512).

## Notes

- See the path `pairs-between-two-trees` if two whole sets are tested against each other.
- See the path `ready-trees-joined-into-one` if there are many ready trees, and the queries go over all of them.
- Use one tree with masks (`haproxy-004`) if both sorts of queries occur.
- E needs items that have exactly one kind; an item of several kinds would be found several times.
- Not exactly the same result: within the order of the found items: E lists them kind by kind, all versions find the same ones.
