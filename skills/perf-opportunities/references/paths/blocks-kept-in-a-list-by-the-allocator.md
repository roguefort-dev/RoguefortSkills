# Blocks kept in a list by the allocator

Problem: An allocator keeps every live block in a linked list behind a lock, and several threads take and release blocks.

## Versions

- **A**: one lock is held while the system allocator is called and the block is linked
- **B** `rocksdb-158`: the system allocator is called before the lock is taken or after it is given back; the lock covers only the links
- **C** `rocksdb-158` + `dolphin-297`: the same with a spin lock
- **D** `duckdb-137`: a list with a lock of its own for each thread; the block notes in its header to which list it belongs
- **E**: no list and no lock at all. Not if somebody has to find all live blocks, for a report or to free them together.

## Go straight to

- threads: 1:
  - Compiled for plain x86-64: **C** (`rocksdb-158` + `dolphin-297`). Gain over A 1.04-2.5x, B 1.04-1.22x, D 1.05-1.07x, E 0.92-0.96x.
  - Compiled with AVX-512 allowed: **E**. Gain over A 1.10-1.15x, B 1.11-1.13x, C 1.09-1.13x, D 1.13-1.16x.
    - If somebody has to find all live blocks, for a report or to free them together: **A**. Gain over B 0.99-1.01x, C 0.95-1.02x, D 1.01-1.02x.
- threads: 2 to 8: **D** (`duckdb-137`). Gain over A 1.53-24x, B 1.08-18x, C 0.83-14x, E 0.73-1.31x. Slower than C in "2 threads, one block in 50 of 300 KB" (compiled for plain x86-64), E in "4 threads, one block in 50 of 300 KB" (compiled for plain x86-64).
- Anything else: **D** (`duckdb-137`), the best over all measured cases without special needs.

## Notes

- See the path `own-block-tested-before-release` if the walk through the list before a release is the slow part.
- A block may be released by another thread than the one that took it: the number of the list in the header finds the right lock.
- Not exactly the same result: within the order of the list: with a list for each thread, blocks stand by thread, not by age.
