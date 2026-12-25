# Nth item visible at a node

Problem: Pick the n-th of all items that are visible at a node of a tree: its own ones and those of all nodes above it.

Search words: ancestor, prefix count, git

## Versions

- **A**: the complete list of visible items is built for each pick
- **B**: the way to the root is climbed twice: once to add up the numbers of items, once to find the node; no list
- **C** `spirv-008` + `git-028`: each node knows how many items lie above it; the climb stops at the node where n fits
- **D** `spirv-008`: the same counts, and each node also has a link that skips many levels
- **E**: every node keeps its complete list. Takes more memory.

## Go straight to

- size: about 1,000 nodes; use: counts and links are kept between the picks: **E**. Gain over A 226-1538x, B 11-522x, C 4.1-177x, D 5.1-18x.
  - If memory is tight: **D** (`spirv-008`). Gain over A 44-87x, B 2.1-30x, C 0.79-10x. Slower than C in "1000 nodes, flat" (compiled for plain x86-64).
- size: about 100,000 nodes; use: counts and links are kept between the picks: **D** (`spirv-008`). Gain over A 20-1594x, B 2.7-290x, C 1.12-86x.
- size: about 1,000 nodes; use: counts made for about 10 picks; shape: a tree of few levels: **B**. Gain over A 22-24x, C 7.5x, D 25-26x.
- size: about 1,000 nodes; use: counts made for about 10 picks; shape: hundreds of levels: **C** (`spirv-008` + `git-028`). Gain over A 6.1-9.0x, B 0.96-2.2x, D 0.74-2.4x. Slower than D in "1000 nodes, chain, counts made in the call, 10 picks" (compiled for plain x86-64).
- size: about 1,000 nodes; use: counts made for about 1,000 picks; shape: a tree of few levels: **C** (`spirv-008` + `git-028`). Gain over A 40-41x, B 2.7x, D 1.48-1.61x.
- size: about 1,000 nodes; use: counts made for about 1,000 picks; shape: hundreds of levels: **D** (`spirv-008`). Gain over A 39-69x, B 5.0-23x, C 1.91-8.1x.
- Anything else: **D** (`spirv-008`), the best over all measured cases without special needs. Gain over A 0.89-1594x. Slower than A in "1000 nodes, flat, counts made in the call, 10 picks" (compiled with AVX-512).

## Notes

- The counts, links and lists are right only until the tree changes: a new item in a node changes the numbers of all nodes below it.
- A and B keep nothing beside the tree, C one number for each node, D three, E a complete list.
- Nodes must stand in the list after the node above them, so that one pass makes the counts.
