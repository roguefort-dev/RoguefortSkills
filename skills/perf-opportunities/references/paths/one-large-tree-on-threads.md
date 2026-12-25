# One large tree on threads

Problem: Walk a tree, or many trees, on several threads.

Search words: task, depth-first, parallel traversal, work stealing

## Versions

- **A**: one task for each tree; a single tree is then walked by one thread, as in B. Needs several free threads.
- **B**: one thread
- **C** `bevy-120`: inner nodes shared through a queue, leaves done afterwards in one sweep. Needs several free threads.
- **D** `bevy-120`: the same, half of the own nodes given away when others wait. Needs several free threads.
- **E** `embree-069`: subtrees below a fixed depth become tasks. Needs several free threads.
- **F** `box2d-001`: a kept list of the nodes level by level, each level split. Not if the tree changes between passes. Needs several free threads.

## Go straight to

- shape: balanced trees, long chains, or many small trees: **E** (`embree-069`). Gain over A 1.01-3.5x, B 1.94-3.6x, C 1.13-7.8x, D 0.93-3.6x, F 0.95-1.30x.
  - On one thread: **B**.
- shape: nearly all nodes below one child of the root: **F** (`box2d-001`). Gain over A 3.6-3.7x, B 3.6-3.7x, C 1.89-2.1x, D 1.20-1.21x, E 3.5-3.6x.
  - If the tree changes between passes: **D** (`bevy-120`). Gain over A 3.0-3.1x, B 3.0-3.1x, C 1.56-1.76x, E 3.0x.
    - On one thread: **B**.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.29-1.03x. Slower than A in "1,000 trees of 200" (compiled with AVX-512).

## Notes

- The work for a node may use only the node and its parent: the order of the others differs.
- With a single tree A and B do the same work, and A only adds the start of one task: take the gain over B.
- The time to make the lists of leaves (C, D), subtrees (E) and levels (F) is not in the timings.
