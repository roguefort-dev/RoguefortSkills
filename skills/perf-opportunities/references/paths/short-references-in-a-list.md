# Short references in a list

Problem: Keep a long list of references to small objects; walk through the objects in the order of the list, or write new references.

Search words: pointer compression, 32-bit, base plus offset, cache miss

## Versions

- **A**: pointers of 8 bytes
- **B** `dragonfly-059`: references of 32 bits: the number of a segment of 8 MB and the place inside it. Not if the objects cannot be placed in large aligned pieces of memory.
- **C** `zstd-044`: references of 32 bits that are distances from one base address. Not if the objects do not lie within one reserved range of memory.

## Go straight to

- use: the objects of a list are read: **A**. Gain over B 0.97-2.1x, C 0.94-1.29x.
- use: references are written: **A**. Gain over B 1.13-1.32x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `short-references-to-objects` for the nodes of a search tree.
- The short forms take half of the memory for the list. This is their gain; they are not faster.
- C was not timed for writing; it subtracts the base from each pointer.
