# Tree into a flat list in threads

Problem: Write a tree into a flat list, parents before children, with the size of each subtree.

Search words: preorder, dfs, flatten, recursion, serialize

## Versions

- **A**: a walk with a stack that appends each node; the sizes are added up from the end afterwards
- **B**: one pass finds the sizes of all subtrees, a second one gives each node its place, on one thread
- **C** `mold-018`: the same two passes with a task for each of 64 or more subtrees, on 6 threads. Needs several free threads.
- **D** `zlibng-005`: a loop from the last node to the first adds up the sizes, a loop from the first to the last gives the places, without a stack; each parent must lie before its children. Needs a storage order of its own.

## Go straight to

- size: about 1,000 nodes, or a long chain of any size; order: parents lie before their children: **D** (`zlibng-005`). Gain over A 1.55-5.7x, B 1.75-9.2x, C 1.78-9.2x.
  - If the storage order is given: **A**. Gain over B 1.09-1.79x, C 1.11-2.0x.
- size: 100,000 nodes or more; shape: many children for each node; order: parents lie before their children: **C** (`mold-018`). Gain over A 2.2-4.1x, B 2.4-4.6x, D 1.42-2.7x.
  - On one thread: **D** (`zlibng-005`). Gain over A 1.50-1.53x, B 1.67-1.70x.
    - If the storage order is given: **A**. Gain over B 1.10-1.14x.
- size: 100,000 nodes or more; shape: subtrees of very uneven size; order: parents lie before their children: **D** (`zlibng-005`). Gain over A 3.7-5.6x, B 5.6-9.2x, C 1.50-3.2x.
  - If the storage order is given: **C** (`mold-018`). Gain over A 1.69-2.4x, B 2.8-3.8x.
    - On one thread: **A**. Gain over B 1.55-1.66x.
- size: about 1,000 nodes, or a long chain of any size; order: the nodes lie scattered: **A**. Gain over B 1.12-2.1x, C 1.13-2.2x.
- size: 100,000 nodes or more with many subtrees; order: the nodes lie scattered: **C** (`mold-018`). Gain over A 1.30-3.2x, B 2.2-4.6x.
  - On one thread: **A**. Gain over B 1.38-3.4x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Below 4,096 nodes C was the same code as B. In a chain there is only one subtree, so its threads have nothing to share.
- Moving a subtree to another parent can break the order that D needs.
- On a chain in the order of creation the time of A differed by more than twice in one of four measurements; it was then behind B.
