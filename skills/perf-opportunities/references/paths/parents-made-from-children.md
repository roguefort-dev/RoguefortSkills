# Parents made from children

Problem: Make each parent after all its children.

## Versions

- **A**: looks for a node that is ready, makes it, looks again
- **B**: passes over the nodes that are left
- **C** `bevy-022`: a counter for each parent and a queue of finished nodes
- **D** `bevy-022`: a counter for each parent, made right after its last child
- **E** `embree-016`: from the roots down with a stack, children return their summary
- **F**: an order worked out once and kept. Not if the tree changes between passes.
- **G** `box2d-001`: nodes stored so that parents come before children, one pass from the back. Needs a storage order of its own. Not if the tree changes between passes.

## Go straight to

- size: any: **G** (`box2d-001`). Gain over A 6.8-40x, B 2.5-442x, C 3.0-6.5x, D 2.9-9.6x, E 3.1-15x, F 1.06-3.7x.
  - If the storage order is given: **F**. Gain over A 5.7-37x, B 1.93-317x, C 1.75-3.4x, D 1.89-3.1x, E 2.2-4.6x.
    - If the tree changes between passes: **C** (`bevy-022`). Gain over A 2.3-11x, B 0.84-106x, D 0.80-1.49x, E 1.03-2.4x. Slower than B in "5000 nodes, flat" (compiled for plain x86-64), D in "200 nodes, bushy" (compiled with AVX-512).

## Notes

- A new storage order changes the index of every node: all indices kept elsewhere must be changed as well.
- Each node has at most one parent here. With several, C and D need a list of parents, and E must mark the nodes it has met.
- If the nodes can form a circle, test for it: B then never ends, and C, D and E leave those nodes out.
