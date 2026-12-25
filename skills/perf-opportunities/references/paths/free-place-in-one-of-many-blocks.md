# Free place in one of many blocks

Problem: Places of a fixed size lie in blocks of 512; find a free one, and take places back in any order.

Search words: slab, free list, object pool, partial list

## Versions

- **A**: each block has a list of its free places, and a request walks over the blocks until one has any
- **B** `haproxy-059`: one list of free places over all blocks, first in, first out. Not if blocks that became empty must go back to the system.
- **C** `haproxy-059`: one list of free places over all blocks, last in, first out. Not if blocks that became empty must go back to the system.
- **D**: each block has its own list, and the blocks that have a free place are linked; a request takes from the first of them
- **E** `jemalloc-002`: a bit for each free place with two levels of summary; the lowest free place is taken

## Go straight to

- size: about 8 blocks: **C** (`haproxy-059`). Gain over A 3.0-3.1x, B 1.11x, D 3.7-3.8x, E 2.8x.
  - If blocks that became empty must go back to the system: **A**. Gain over D 1.24x, E 0.93-0.94x.
- size: hundreds of blocks: **C** (`haproxy-059`). Gain over A 13-15x, B 1.78-2.2x, D 1.28-1.55x, E 1.30-1.68x.
  - If blocks that became empty must go back to the system: **D**. Gain over A 9.9-10x, E 1.01-1.08x.
- use: few blocks stay in use after most places were given back (fewest % of the blocks): **A**. Gain over B 8.0-9.7x, C 8.0-9.7x, D 1.00x, E 1.00x. Counted, not timed.
- Anything else: **E** (`jemalloc-002`), the best over all measured cases without special needs. Gain over A 1.06-9.9x.

## Notes

- See the path `slots-of-a-page-handed-out` if the free places of one block are handed out in one go.
- See the path `any-entry-taken-until-none-is-left` if nothing is given back.
- 98% of the places were in use. The more places are free, the shorter the walk of A.
- Up to 32 places were given back and as many taken right after, so C mostly gave out places that were still in the cache. If long times lie between, it gains less.
- In D the change of a block from full to not full and back costs a few writes; with few blocks the walk is cheaper.
- Not exactly the same result: within which free place is given out.
