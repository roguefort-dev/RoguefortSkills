# Wait for next item

Problem: A thread waits for items that another thread puts into a list.

Search words: condition variable, spin, futex, wakeup, polling

## Versions

- **A**: the thread looks, and sleeps 1 ms if nothing is there
- **B** `aeron-098`: it looks 1,000 times, yields 1,000 times, then sleeps longer each time, up to 10 ms; nobody wakes it. Not if no whole core can be given to the waiting.
- **C** `netty-019`: it looks all the time with a pause instruction, without a limit. Not if no whole core can be given to the waiting.
- **D** `curl-136` + `mgba-060`: it blocks at once, and whoever puts an item in wakes it
- **E** `seastar-015` + `rocksdb-173`: it looks for 20 us, then it blocks and is woken
- **F** `seastar-015` + `rocksdb-173`: the same, but the time to look doubles after a success, up to 50 us, and halves after a failure, down to 0.5 us

## Go straight to

- rate: an item every 3 to 20,000 us; use: how late the middle item is taken: **C** (`netty-019`). Gain over A 4695-5211x, B 0.87-17851x, D 4.3-110x, E 1.00-111x, F 1.00-111x. Slower than B in "an item every 3 us: late, median" (compiled with AVX-512).
  - If no whole core can be given to the waiting: **E** (`seastar-015` + `rocksdb-173`). Gain over A 43-5211x, D 0.95-6.4x, F 1.00-1.12x.
- rate: an item every 3 us; use: share of a core that the thread takes (lowest share): **A**. Gain over B 157-215x, C 161-220x, D 136-143x, E 159-212x, F 159-217x.
- rate: an item every 30 us; use: share of a core that the thread takes (lowest share): **A**. Gain over B 171-177x, C 173-179x, D 20x, E 135-141x, F 21-25x.
- rate: an item every 1,000 us or more seldom; use: share of a core that the thread takes (lowest share): **D** (`curl-136` + `mgba-060`). Gain over A 1.61-20x, B 48-59x, C 283-3321x, E 4.3-6.7x, F 1.21-1.43x.

## Notes

- See the path `wait-for-other-thread` if two threads take turns and each waits for the other.
- See the path `signal-for-a-waiting-reader` for the way the writer finds out whether the reader sleeps.
- See the path `submit-tasks-to-sleeping-workers` if several workers wait for tasks.
- All versions hand over the same items in the same order; what differs is how late, and what the waiting costs.
- Middle item, in microseconds: A 740 to 900 always. With an item every 3 us B, C, E and F 0.13 to 0.16, D 0.6 to 1. With one every 30 us or 1,000 us C 0.15, D to F 3.9 to 4.6; B 0.2 and 480 to 550. With one every 20,000 us C 0.2, D to F 19, B 2,900 to 3,200.
- Share of a core with an item every 3, 30, 1,000 and 20,000 us: D 65 to 85, 12, 0.4, 0.03%; E 97 to 99, 78, 2.4, 0.1%; F 99, 12 to 14, 0.4, 0.04%; B 98, 99, 17, 1.7%; A 0.4 to 0.6% always.
- F keeps both ends: as quick as looking all the time while items come fast, and as cheap as D when they are rare.
