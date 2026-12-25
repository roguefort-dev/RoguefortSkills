# Slots of a pool for all threads

Problem: Several threads take free slots from one pool and give them back; there are far more slots than the threads hold at once.

Search words: lock-free, treiber, aba, thread-local

## Versions

- **A**: one list of free slots under one lock
- **B** `jemalloc-089`: eight lists, each with a lock; a thread begins with its own and goes on to the others if that is empty; a slot goes back to its own list
- **C** `haproxy-062`: a small list for each thread without a lock; 8 slots at a time come from the shared list or go back to it. Not if a thread must get the free slots that wait at another one.
- **D** `haproxy-127`: one linked list without a lock; its head holds a counter that changes with each step
- **E** `tokio-004`: a bit for each free slot in several atomic words; a thread begins at its own word

## Go straight to

- threads: one: **D** (`haproxy-127`). Gain over A 1.02-1.33x, B 1.02-1.38x, C 0.98-1.00x, E 0.98-1.03x.
- threads: two to eight: **C** (`haproxy-062`). Gain over A 1.04-207x, B 1.02-2.8x, D 1.00-164x, E 0.99-2.2x.
  - If a thread must get the free slots that wait at another one: **E** (`tokio-004`). Gain over A 1.04-96x, B 0.79-1.34x, D 1.01-79x. Slower than B in "8 threads, 64 slots for each thread, some work between, per step" (compiled with AVX-512).
- Anything else: **E** (`tokio-004`), the best over all measured cases without special needs. Gain over A 1.02-96x.

## Notes

- See the path `slots-of-a-small-pool-for-all-threads` if there are hardly more slots than the threads hold at once.
- See the path `freed-numbers-shared-by-threads` if slots are taken and given back in long bursts, or taken by one thread and freed by another.
- See the path `stack-shared-by-threads` if the shared list must be one stack, last in first out.
- See the path `spare-object-pool` if objects with contents are kept for later use.
- See the path `stack-with-separate-pushers-and-poppers` if some threads only push and others only pop.
- Each thread held up to 4 of 64 slots for each thread. The own list of C holds at most 12.
- Give the lock, the shared list and each own list a cache line of its own.
- Eight threads ran on two dies of the processor, two threads on one.
- Empty the own list of C when a thread ends.
- Not exactly the same result: within the choice of the slot that is given out.
