# Pool that grows for many threads

Problem: Threads take blocks of memory from a pool that asks the system for 1 MB whenever it is empty.

Search words: arena, allocator, contention, per-thread, doubling

## Versions

- **A**: one pool with one lock; what is left at the end of a piece of 1 MB is lost if the next block does not fit
- **B** `varnish-103`: four pools with a lock each, and each thread uses one of them
- **C** `embree-064`: one pool; the rest of a piece is handed out although it is shorter, and the caller asks again. Not if a block must be as long as it was asked for.
- **D** `varnish-103` + `embree-064`: four pools that also hand out the rest. Not if a block must be as long as it was asked for.

## Go straight to

- threads: one: **A**. Gain over B 0.99-1.00x, C 0.97-1.02x, D 0.99-1.01x.
- threads: 4 or 8; size: blocks of 4 KB: **B** (`varnish-103`). Gain over A 1.40-2.1x, C 1.36-2.1x, D 0.97-1.06x.
- threads: 4 or 8; size: blocks of 1 to 100 KB: **B** (`varnish-103`). Gain over A 1.08-1.18x, C 1.07-1.20x, D 0.94-1.02x.
- use: memory taken; size: blocks of 1 to 100 KB (fewest MB): **C** (`embree-064`). Gain over A 1.04-1.17x, B 1.08-1.17x, D 1.00x.
  - If a block must be as long as it was asked for: **A**. Gain over B 1.00-1.12x.
- Anything else: **B** (`varnish-103`), the best over all measured cases without special needs. Gain over A 1.00-2.1x.

## Notes

- See the path `small-objects-from-threads` for the small objects that are cut out of the blocks.
- Four pools can each hold a piece that is hardly used.
- Most of the time goes into new memory from the system, which changes from run to run for all versions alike.
