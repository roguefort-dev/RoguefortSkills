# Parents made from children

Problem: Make each parent after all its children.

Search words: topological sort, bottom-up, refit

## Versions

- **A**: looks for a node that is ready, makes it, looks again
- **B**: passes over the nodes that are left
- **C** `bevy-022`: a counter for each parent and a queue of finished nodes
- **D** `bevy-022`: a counter for each parent, made right after its last child
- **E** `embree-016`: from the roots down with a stack, children return their summary
- **F**: an order worked out once and kept. Not if the tree changes between passes.
- **G** `box2d-001`: nodes stored so that parents come before children, one pass from the back. Needs a storage order of its own. Not if the tree changes between passes.

## Go straight to

- size: any: **G** (`box2d-001`). Gain over A 6.8-39x, B 2.5-442x, C 3.0-6.4x, D 2.9-9.6x, E 3.1-15x, F 1.03-2.8x.
  - If the storage order is given: **F**. Gain over A 5.6-37x, B 1.93-323x, C 1.92-4.2x, D 1.92-3.4x, E 2.2-5.3x.
    - If the tree changes between passes: **C** (`bevy-022`). Gain over A 1.96-11x, B 0.68-105x, D 0.67-1.51x, E 0.80-2.3x. Slower than B in "200 nodes, flat" (compiled with AVX-512), D in "200 nodes, deep" (compiled for plain x86-64), E in "200 nodes, flat" (compiled with AVX-512).

## Notes

- See the path `tree-after-items-moved` if the tree is a finished tree of boxes whose items have moved: there nodes without a moved item can be left out.
- A new storage order changes the index of every node: all indices kept elsewhere must be changed as well.
- Each node has at most one parent here. With several, C and D need a list of parents, and E must mark the nodes it has met.
- If the nodes can form a circle, test for it: B then never ends, and C, D and E leave those nodes out.
