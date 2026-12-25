# Slots of a small pool for all threads

Problem: Several threads take free slots from one pool and give them back; the threads would like to hold more slots than there are.

Search words: thread-local, per-cpu, stealing, contention

## Versions

- **A**: one list of free slots under one lock
- **B** `jemalloc-089`: lists with a lock each; a thread begins with its own and goes on to the others if that is empty; a slot goes back to its own list
- **C** `haproxy-127`: one linked list without a lock; its head holds a counter that changes with each step
- **D** `tokio-004`: a bit for each free slot in several atomic words; a thread begins at its own word

## Go straight to

- threads: two: **D** (`tokio-004`). Gain over A 1.01-2.5x, B 1.07-2.5x, C 0.98-1.10x.
- threads: eight: **D** (`tokio-004`). Gain over A 4.3-5.4x, B 1.88-2.6x, C 2.9-4.0x.
- Anything else: **D** (`tokio-004`), the best over all measured cases without special needs. Gain over A 1.01-5.4x.

## Notes

- See the path `slots-of-a-pool-for-all-threads` if there are far more slots than the threads hold at once.
- Do not give each thread a store of its own here (`haproxy-062`): half of the steps or more then found no slot, because the free ones waited in the stores of other threads.
- If no slot was free, the thread went on without one. That happened in all versions, and most often in A with eight threads.
- Not exactly the same result: within the choice of the slot that is given out.
