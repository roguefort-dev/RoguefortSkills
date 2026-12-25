# Pool of the buffers that come back

Problem: Buffers that a device has sent go back to their pool in groups of 32; find out which pool that is.

Search words: mempool, tx completion, free, cache miss, header

## Versions

- **A**: the pool is read from the header of every buffer
- **B** `redis-136`: the same, and the headers of the next group are fetched ahead
- **C**: the pool is read from the header of the first buffer of a group. Not if the buffers of one group can come from different pools.
- **D** `jemalloc-033`: the pool is found from the address of every buffer, in a table with a byte for each 2 MB. Not if two pools can share a piece of 2 MB of memory.
- **E** `jemalloc-033`: the pool is found from the address of the first buffer of a group. Not if the buffers of one group can come from different pools. Not if two pools can share a piece of 2 MB of memory.
- **F** `dpdk-038`: the pool is noted in the queue at the first group; later no buffer is looked at. Not if the buffers of one queue can come from different pools. Not if the buffers of one group can come from different pools.

## Go straight to

- size: a few hundred buffers, still in the cache: **F** (`dpdk-038`). Gain over A 5.1-5.8x, B 5.2-6.7x, C 1.34-1.79x, D 5.1-7.0x, E 1.39-1.64x.
  - If the buffers of one queue can come from different pools: **C**. Gain over A 3.2-3.8x, B 3.7-3.9x, D 3.8-3.9x, E 0.92-1.04x.
    - If the buffers of one group can come from different pools: **A**. Gain over B 1.02-1.15x, D 1.00-1.21x.
- size: a million buffers, no longer in any cache: **F** (`dpdk-038`). Gain over A 42-57x, B 43-60x, C 6.2-7.2x, D 4.7-7.0x, E 1.09-1.22x.
  - If the buffers of one queue can come from different pools: **E** (`jemalloc-033`). Gain over A 39-47x, B 39-49x, C 5.1-6.6x, D 4.3-5.7x.
    - If the buffers of one group can come from different pools: **D** (`jemalloc-033`). Gain over A 8.2-9.0x, B 8.7-9.1x.
      - If two pools can share a piece of 2 MB of memory: **A**. Gain over B 1.01-1.05x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `owner-of-an-entry` if entries of a table are read together with a field of their owner.
- C, E and F put a buffer into the wrong pool if their promise is broken: test it in a debug build.
- F must forget its note when the queue gets another pool.
- Nobody else held the buffers. If a count of references in the header must be looked at before a buffer goes back, every header is loaded anyway, and C to F lose most of their gain.
