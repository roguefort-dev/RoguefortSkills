# Buffers for a poll that finds little

Problem: A function returns up to 32 waiting items and needs an empty buffer from a pool for each one.

Search words: rx burst, mempool, bulk allocation, polling

## Versions

- **A**: 32 buffers are taken from the pool, those for which there is an item are filled, and the rest goes back
- **B** `dpdk-103`: the waiting items are counted first, then exactly so many buffers are taken in one call
- **C**: a buffer is taken from the pool for each item that is found
- **D** `jemalloc-021`: buffers that were not needed stay with the function for the next call; when fewer than 32 are left, it takes 64 more. Not if the pool is so small that up to 95 buffers may not lie idle in the function.

## Go straight to

- hits: 9 of 10 polls find nothing: **B** (`dpdk-103`). Gain over A 3.7-4.7x, C 0.97-1.18x, D 1.04-1.26x.
- hits: mostly 0 to 3 items: **C**. Gain over A 1.61-1.92x, B 0.94-1.11x, D 0.90-1.05x.
- hits: any number from 0 to 32: **A**. Gain over B 0.89-0.96x, C 1.21-1.56x, D 0.97-1.10x. Slower than B in "0 to 32 items, pool behind a lock, a poll" (compiled for plain x86-64).
- hits: always 32 items: **A**. Gain over B 1.10-1.12x, C 1.54-2.2x, D 1.16-1.19x.
- Anything else: **B** (`dpdk-103`), the best over all measured cases without special needs. Gain over A 0.90-4.7x. Slower than A in "always 32 items, pool of the thread, a poll" (compiled for plain x86-64).

## Notes

- See the path `buffers-borrowed-by-several-threads` if the question is how the pool itself is built.
- A fails when fewer than 32 buffers are free, and D when it needs new ones and fewer than 64 are free, even if only one item waits. In B, cut the group to the number of free buffers.
- The lock was never held by another thread here. If threads fight for it, the number of its uses counts more: to take buffers, B and D need it at most once for each poll, C once for each item.
- If a device or another thread sets the marks, read an item only after its mark, with a barrier between the count and the reads where the processor needs one.
- Not exactly the same result: within which of the free buffers an item gets.
