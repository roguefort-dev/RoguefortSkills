# Full blocks of a moving cache

Problem: A cache in blocks of movable memory needs an empty block for new entries.

Search words: slab, defragment, eviction, lru, compaction

## Versions

- **A** `memcached-052`: the live entries of the emptiest block are moved, as long as any block has a hole
- **B** `scylladb-071`: the oldest entries are dropped until the emptiest block is at most 95% full, then the rest of it is moved
- **C** `scylladb-071`: the same with a limit of 85%
- **D** `scylladb-071`: the same with a limit of 70%
- **E** `scylladb-071`: the same with a limit of 50%
- **F**: all entries of the emptiest block are dropped, nothing is moved

## Go straight to

- use: moving is dear, and a few more misses do no harm (fewest entries moved per new one): **F**.
- use: a miss is dear (fewest % misses): **A** (`memcached-052`). Gain over B 1.00-1.01x, C 1.00-1.03x, D 1.00-1.08x, E 1.00-1.10x, F 1.00-1.11x.

## Notes

- F also drops entries that are still wanted. It misses more often than A to C if few keys are wanted most, more than all others if many entries are deleted, and no more than A if all keys are wanted alike.
- From B to E a lower limit moves fewer entries and loses more hits. B already saves most of the moves of A and loses hardly any hits.
- Counted, no times.
- Not exactly the same result: within the entries that are kept: it is a cache, and each version drops others.
