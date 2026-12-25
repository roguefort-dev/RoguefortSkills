# Buffers at equal page offsets

Problem: Several work buffers are read and written together in one loop, and all start at the same place of a memory page.

Search words: 4k aliasing, cache associativity

## Versions

- **A**: every buffer starts at a page
- **B** `dav1d-058` + `pffft-010`: each buffer starts one cache line further into its page than the one before
- **C** `highway-091`: each buffer starts four cache lines further than the one before
- **D** `jemalloc-038`: each buffer starts at a random cache line of its page
- **E**: the page is shared evenly: buffer j starts at j parts of it

## Go straight to

- size: 2 to 4 buffers: **A**. Gain over B 0.99-1.02x, C 0.98-1.07x, D 0.99-1.19x, E 0.99-1.09x.
- size: 8 or more buffers: **C** (`highway-091`). Gain over A 1.00-3.7x, B 1.01-1.28x, D 0.95-1.09x, E 0.98-1.03x.
- Anything else: **C** (`highway-091`), the best over all measured cases without special needs. Gain over A 0.93-3.7x.

## Notes

- See the path `copy-target-close-behind-source` if one buffer is copied or changed into another one.
- See the path `rings-of-one-size-written-in-step` if the buffers are rings that are written a few bytes at a time.
- It costs up to a page of memory for each buffer.
