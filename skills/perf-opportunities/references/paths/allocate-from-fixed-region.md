# Allocate from fixed region

Problem: Hand out and take back blocks of many sizes from one fixed region of memory.

Search words: allocator, free list, buddy, size class, coalesce

## Versions

- **A**: one list of free blocks in order of address, the first one that is large enough is taken
- **B** `jemalloc-141`: one list of free blocks, the block freed last is looked at first; neighbours are found through the sizes at both ends
- **C** `dragonfly-016`: one tree of free ranges by size and one by address; the smallest range that is large enough is taken
- **D** `sqlite-078`: a buddy system: sizes rounded up to powers of two, one free list for each size
- **E** `nginx-052` + `duckdb-080`: pages with a bitmap of slots for each small size class, runs of pages for large blocks
- **F** `netty-048` + `nginx-052`: lists of freed blocks for each size class in front of such slabs

## Go straight to

- size: blocks of up to a few hundred bytes: **F** (`netty-048` + `nginx-052`). Gain over A 4.4-44x, B 2.6-235x, C 9.5-23x, D 1.15-1.77x, E 1.41-2.5x.
- size: blocks from 16 bytes to 64 KB: **D** (`sqlite-078`). Gain over A 3.5-40x, B 1.20-2.7x, C 13-23x, E 5.1-7.7x, F 0.74-1.86x. Slower than F in "16 bytes to 64 KB, 100 living, ns per free and allocate" (compiled for plain x86-64).
- Anything else: **F** (`netty-048` + `nginx-052`), the best over all measured cases without special needs. Gain over A 4.4-44x.

## Notes

- The tree by size (`dragonfly-016`) wastes the least room; the buddy system and the slabs round sizes up.
- Not exactly the same result: within the place of a block: every request is served while there is room, but each version puts it somewhere else and wastes another amount of room.
