# Count from many threads

Problem: Several threads count their steps, and the total is read now and then.

Search words: relaxed, per-thread, sharded counter, false sharing

## Versions

- **A**: one counter with an atomic addition for each step
- **B**: one counter behind a lock
- **C** `redis-143`: a counter for each thread, side by side in memory, with atomic additions
- **D** `redis-143` + `aeron-087`: the same counters, but each has one writer that loads, adds and stores without an atomic addition. Not if two threads can add to the same counter.
- **E** `redis-143` + `rocksdb-162`: a counter for each thread with 128 bytes to itself, with atomic additions
- **F** `redis-143` + `rocksdb-162` + `aeron-087`: 128 bytes for each counter, and one writer that loads, adds and stores. Not if two threads can add to the same counter.

## Go straight to

- threads: one: **D** (`redis-143` + `aeron-087`). Gain over A 3.7-3.8x, B 8.0-9.4x, C 3.7x, E 3.8-4.4x, F 1.00x.
  - If two threads can add to the same counter: **A**. Gain over B 2.1-2.5x, C 0.99x, E 1.00-1.19x.
- threads: several: **F** (`redis-143` + `rocksdb-162` + `aeron-087`). Gain over A 49-169x, B 539-1656x, C 57-173x, D 11-36x, E 3.8x.
  - If two threads can add to the same counter: **E** (`redis-143` + `rocksdb-162`). Gain over A 13-44x, B 143-434x, C 15-46x.
- Anything else: **E** (`redis-143` + `rocksdb-162`), the best over all measured cases without special needs. Gain over A 0.84-44x. Slower than A in "count of all steps, 1 threads" (compiled with AVX-512).

## Notes

- See the path `mark-set-by-many-threads` if only a mark is left.
- See the path `one-counter-for-many-threads` if approximate counts are enough, or there are many counters.
- The reader adds up all counters. While threads still count, the total is a little old and belongs to no exact moment.
- Loads and stores must still be atomic ones without order, so that no half-written number is read.
