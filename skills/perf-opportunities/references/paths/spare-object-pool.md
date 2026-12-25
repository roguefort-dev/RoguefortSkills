# Spare object pool

Problem: Many threads take an object of 4 KB that is costly to make, use it for a short time and give it back.

Search words: object pool, thread-local, sharded, lock-free, scratch

## Versions

- **A**: one list of spare objects under a lock
- **B** `capnp-053`: a slot for each processor core, emptied and filled with one atomic exchange; what finds no place goes to the locked list
- **C** `mimalloc-018`: eight slots that all threads share; a compare-and-swap takes an object out of a full slot or puts it into an empty one, then the locked list
- **D**: each thread keeps up to two objects for itself. Not if threads end after a few uses.
- **E**: no pool: each use makes a new object

## Go straight to

- threads: 1: **C** (`mimalloc-018`). Gain over A 1.01-1.65x, B 0.98-1.42x, D 0.96-1.20x, E 5.6-66x.
- threads: 4 to 8 that live long, each on its own core:
  - Compiled for plain x86-64: **D**. Gain over A 11-290x, B 0.97-1.37x, C 1.24-139x, E 5.4-62x.
    - If threads end after a few uses: **B** (`capnp-053`). Gain over A 11-212x, C 1.28-101x, E 5.5-47x.
  - Compiled with AVX-512 allowed: **B** (`capnp-053`). Gain over A 23-279x, C 2.5-139x, D 0.84-1.19x, E 9.2-59x. Slower than D in "long-lived threads, 4 threads, 4 words used" (compiled with AVX-512).
- threads: 8 that live long and share two cores:
  - Compiled for plain x86-64: **D**. Gain over A 2.3-30x, B 1.03-1.20x, C 1.19-6.5x, E 5.5-53x.
    - If threads end after a few uses: **B** (`capnp-053`). Gain over A 2.2-25x, C 1.16-5.4x, E 5.3-44x.
  - Compiled with AVX-512 allowed: **B** (`capnp-053`). Gain over A 4.3-25x, C 1.50-6.3x, D 0.87-1.00x, E 9.6-46x. Slower than D in "two cores, 8 threads, 4 words used" (compiled with AVX-512).
- threads: 4 to 8 that end after 20 uses, or more threads than cores; use: the number of objects made counts (fewest objects): **C** (`mimalloc-018`). Gain over A 0.91-1.18x, B 1.00-18x, D 4.0-282x.
- Anything else: **B** (`capnp-053`), the best over all measured cases without special needs. Gain over A 0.97-279x.

## Notes

- See the path `slots-of-a-pool-for-all-threads` if the threads take numbers of slots from a fixed pool.
- See the path `object-for-each-call` if the object costs no more than its memory.
- See the path `freed-numbers-shared-by-threads` if the stock of numbers is fixed, and none can be made anew.
- See the path `buffers-borrowed-by-several-threads` if there are buffers of several sizes.
- See the path `work-buffer-from-a-shared-table` if each thread runs one job at a time and lives long.
- The objects in D are lost when their thread ends, and memory grows with the number of threads.
- In B a thread can be moved to another core between the look and the exchange. That is harmless, since the exchange itself is atomic.
- Limit the locked list, or the pool keeps the memory of its busiest moment.
- An object from a pool still holds the data of its last user. Clear what must not be seen.
