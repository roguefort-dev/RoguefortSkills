# Queue with threads on both sides

Problem: Several threads put items into one ring, and several take them out.

Search words: mpmc, ring buffer, sequence, compare-and-swap, bounded queue

## Versions

- **A** `crossbeam-044`: places are claimed with compare-and-swap; the index of the other side is read first to test for full or empty
- **B** `crossbeam-044` + `crossbeam-045`: the turn number of the slot is read first, the other index only if the slot looks full or empty

## Go straight to

- threads: 1 to 4 on each side: **B** (`crossbeam-044` + `crossbeam-045`). Gain over A 0.79-5.4x. Slower than A in "65536 places, 1 threads on each side" (compiled for plain x86-64).

## Notes

- See the path `queue-between-two-threads` if one thread sends and one receives.
- See the path `one-queue-for-all-workers` if a single thread hands out the items.
- See the path `thread-that-fills-a-full-ring` if a single thread puts tasks in and has to wait because the ring is full.
- See the path `gap-between-the-two-ends-of-a-ring` if the question is where the positions lie in memory.
- Not exactly the same result: within the order in which the threads get their turn.
