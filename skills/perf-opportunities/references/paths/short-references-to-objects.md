# Short references to objects

Problem: Look up keys in a search tree whose nodes refer to each other.

Search words: arena, pointer compression, node size, b-tree

## Versions

- **A**: pointers of 8 bytes
- **B** `dragonfly-059`: references of 32 bits: the number of a segment of 8 MB, which a small table turns into an address, and the place inside it. Not if the nodes cannot be placed in large aligned pieces of memory.
- **C** `seastar-040`: references of 32 bits that are places in one array of nodes. Not if the nodes cannot all lie in one array.

## Go straight to

- size: up to 30,000 nodes: **C** (`seastar-040`). Gain over A 1.27-1.45x, B 1.42-1.49x.
  - If the nodes cannot all lie in one array: **A**. Gain over B 0.98-1.18x.
- size: 1 million nodes and more: **C** (`seastar-040`). Gain over A 1.91-2.1x, B 1.09-1.18x.
  - If the nodes cannot all lie in one array: **B** (`dragonfly-059`). Gain over A 1.68-1.81x.
    - If the nodes cannot be placed in large aligned pieces of memory: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `short-references-in-a-list` for a list of references that is walked or written.
- See the path `small-tree-nodes-in-a-pool` if the question is how far apart the nodes lie.
- See the path `width-of-the-items-in-a-ring` if the addresses go through a ring.
- B holds 4,096 segments at most, and its nodes stand at multiples of 8 bytes. C holds 4 billion nodes; if the array grows, it moves, and pointers into it end.
- Nodes with references of 32 bits have 16 bytes here instead of 24. In large trees this saves more misses than the extra step costs.
- Each lookup waited for the one before.
