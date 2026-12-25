# Blocks read once through a cache

Problem: Blocks are read and unpacked through a cache of limited size, and scans read many blocks that nobody asks for again.

Search words: block cache, eviction, lru, scan resistance, admission

## Versions

- **A**: every block that is read goes into the cache, the one used longest ago leaves
- **B** `rocksdb-096`: a table counts misses for each block; a block is kept only at its second miss, the first time it is unpacked into a buffer of the reader
- **C** `rocksdb-096`: the first miss leaves an entry without data in a second list, the block is kept at the second one
- **D** `rocksdb-095`: new blocks enter the older half of the list, a hit moves them to the front
- **E** `nats-075`: a scan that goes on to its next block marks the last one as the next to leave
- **F**: no cache, each block is unpacked again

## Go straight to

- hits: some blocks are used often, scans run beside them: **B** (`rocksdb-096`). Gain over A 1.31-1.41x, C 1.02-1.03x, D 1.14-1.19x, E 1.08-1.22x, F 1.64-2.7x.
- hits: scans only, no block comes back: **F**. Gain over A 1.17x, B 1.01x, C 1.03x, D 1.16x, E 1.14x.
- hits: every block comes exactly twice, soon after each other: **A**. Gain over B 1.71-1.74x, C 1.74-1.76x, D 1.00x, E 1.74-1.75x, F 1.52-1.54x.
- hits: far more blocks than places, some asked more often: **C** (`rocksdb-096`). Gain over A 1.13-1.14x, B 1.06x, D 1.06x, E 1.13-1.14x, F 1.42-1.47x.
- size: all blocks fit into the cache: **A**. Gain over B 1.20-1.22x, C 1.20-1.22x, D 0.99x, E 0.98-1.00x, F 7.4-8.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `new-keys-in-a-full-cache` if the entries are single keys and only the share of hits counts: more ways to choose are compared there.
- The table of misses in B needs a limit: clear it when it has a few times as many entries as the cache.
- A reader who still holds a block must keep it alive when the cache drops it.
