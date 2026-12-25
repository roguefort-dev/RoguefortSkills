# Bag of items for several threads

Problem: Several threads put items into a common store and take any item out of it.

Search words: deque, concurrent bag, thread-local, work stealing

## Versions

- **A**: one list behind one lock
- **B** `haproxy-124`: one list behind a spin lock whose waits grow and are random
- **C** `ripgrep-047`: a list with a lock for each thread; an empty thread takes one item from another list
- **D** `ripgrep-047`: the same, but half of the other list is taken
- **E** `crossbeam-044`: one ring with a turn number in each slot. Not if the number of items has no limit.
- **F** `crossbeam-044`: rings in a row, each twice as large as the last one; a full ring is closed and the next one is opened

## Go straight to

- threads: 1: **B** (`haproxy-124`). Gain over A 1.80x, C 1.98-1.99x, D 1.98-1.99x, E 1.36-2.3x, F 1.62-1.64x.
- threads: 2 or more; use: each thread puts items in and takes items out: **C** (`ripgrep-047`). Gain over A 9.9-175x, B 2.4-148x, D 0.98-2.1x, E 5.6-110x, F 7.9-129x.
- threads: 2; use: one puts items in, the other takes them out:
  - Compiled for plain x86-64: **E** (`crossbeam-044`). Gain over A 17x, B 11x, C 13x, D 3.5x, F 1.16x.
    - If the number of items has no limit: **F** (`crossbeam-044`). Gain over A 14x, B 9.7x, C 11x, D 3.0x.
  - Compiled with AVX-512 allowed: **F** (`crossbeam-044`). Gain over A 6.8x, B 7.5x, C 11x, D 7.1x, E 0.97x.
- threads: 4 or more; use: half of them put items in, the others take them out: **D** (`ripgrep-047`). Gain over A 21-26x, B 12-17x, C 11-22x, E 4.4-14x, F 4.0-14x.
- threads: 4 or more; use: one puts items in, all others take them out: **F** (`crossbeam-044`). Gain over A 2.8-4.8x, B 1.92-2.4x, C 2.6-4.2x, D 2.2-4.4x, E 0.84-1.10x. Slower than E in "8 threads, one puts, the others take" (compiled with AVX-512).
- Anything else: **D** (`ripgrep-047`), the best over all measured cases without special needs. Gain over A 0.91-175x.

## Notes

- See the path `one-queue-for-all-workers` if one thread hands out jobs and the order counts.
- See the path `queue-with-threads-on-both-sides` if the items should leave in the order in which they came.
- See the path `tasks-that-make-tasks` if the items are tasks that make new tasks.
- With a list for each thread "nothing found" does not prove that the store is empty: another thread may be moving items. Count the open items to know when all work is done.
- A full ring (E) makes the thread wait that puts an item in: if all threads put items in, nobody frees a place.
- F as measured never frees its old rings: free one only when no thread can still be in it.
- Not exactly the same result: within which thread gets which item, and in which order.
