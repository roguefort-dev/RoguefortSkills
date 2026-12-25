# Blocks kept in a list by the allocator

Problem: An allocator keeps every live block in a linked list behind a lock, and several threads take and release blocks.

Search words: allocation tracking, leak, spinlock, per-thread, sharded

## Versions

- **A**: one lock is held while the system allocator is called and the block is linked
- **B** `rocksdb-158`: the system allocator is called before the lock is taken or after it is given back; the lock covers only the links
- **C** `rocksdb-158` + `dolphin-297`: the same with a spin lock
- **D** `duckdb-137`: a list with a lock of its own for each thread; the block notes in its header to which list it belongs
- **E**: no list and no lock at all. Not if somebody has to find all live blocks, for a report or to free them together.

## Go straight to

- threads: 1: **B** (`rocksdb-158`). Gain over A 0.95-1.16x, C 0.86-0.98x, D 0.97-1.07x, E 0.84-1.09x. Slower than C in "1 threads, one block in 50 of 300 KB" (compiled for plain x86-64), E in "1 threads" (compiled for plain x86-64).
- threads: 2 to 8:
  - Compiled for plain x86-64: **D** (`duckdb-137`). Gain over A 1.93-23x, B 1.63-18x, C 1.53-12x, E 0.87-1.28x. Slower than E in "8 threads, one block in 50 of 300 KB" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **E**. Gain over A 2.1-25x, B 1.17-19x, C 1.19-16x, D 0.93-1.60x.
    - If somebody has to find all live blocks, for a report or to free them together: **D** (`duckdb-137`). Gain over A 1.33-24x, B 0.73-18x, C 0.86-15x. Slower than B in "2 threads, one block in 50 of 300 KB" (compiled with AVX-512), C in "2 threads, one block in 50 of 300 KB" (compiled with AVX-512).
- Anything else: **D** (`duckdb-137`), the best over all measured cases without special needs. Gain over A 0.89-24x. Slower than A in "1 threads" (compiled for plain x86-64).

## Notes

- See the path `own-block-tested-before-release` if the walk through the list before a release is the slow part.
- See the path `voices-mixed-by-threads-into-one-bus` if the threads add blocks of numbers to one output.
- A block may be released by another thread than the one that took it: the number of the list in the header finds the right lock.
- Not exactly the same result: within the order of the list: with a list for each thread, blocks stand by thread, not by age.
