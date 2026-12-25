# Threads for a small job

Problem: Jobs of any size, from 64 to 8 million items, come to a pool of 8 waiting threads; decide how many of them share a job.

Search words: thread pool, granularity, wakeup, parallel for, grain size

## Versions

- **A**: always all 8 threads
- **B**: always one thread
- **C** `ppsspp-274`: one thread below 256 KB, at most 4 above
- **D** `kfr-049`: pieces of at least 4,096 items, which the threads take from a counter
- **E** `highway-104` + `kfr-049`: pieces of at least 4,096 items, at most one for each thread; a single piece runs on the calling thread
- **F** `duckdb-140`: as many threads as the estimated work feeds, and at most 4 if the work is limited by memory and does not fit into the cache
- **G** `duckdb-140`: as many threads as the estimated work (items times cost of an item) feeds

## Go straight to

- size: up to 10,000 items of cheap work (a copy, an addition), or 64 items with about 40 operations each: **B**. Gain over A 0.94-197x, C 0.94-1.21x, D 1.22-202x, E 0.93-1.77x, F 0.97-1.42x, G 1.00-1.27x.
- size: 100,000 items and more of cheap work: **A**. Gain over B 1.30-16x, C 1.23-3.4x, D 0.97-3.3x, E 0.97-1.07x, F 0.98-1.30x, G 0.98-1.14x.
- size: 1,000 items with about 40 operations each:
  - Compiled for plain x86-64: **A**. Gain over B 2.0x, C 2.0x, D 2.2x, E 2.0x, F 1.52x, G 1.52x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 1.54x, C 1.00x, D 1.75x, E 1.00x, F 1.35x, G 1.35x.
- size: 10,000 items and more with about 40 operations each: **A**. Gain over B 3.2-7.8x, C 1.21-6.2x, D 0.99-2.7x, E 0.99-2.7x, F 1.00x, G 1.00-1.05x.
- Anything else: **G** (`duckdb-140`), the best over all measured cases without special needs. Gain over A 0.66-155x. Slower than A in "40 operations per item, 1000 items" (compiled for plain x86-64).

## Notes

- See the path `large-copy-on-threads` if the job is one large copy.
- See the path `short-job-for-a-waiting-team` if the question is how the team is woken and how it waits.
- See the path `parallel-loop-hand-out` if the question is how the pieces reach the threads.
- See the path `pieces-of-work-on-several-threads` if the work consists of separate pieces of uneven length.
- One rule has to serve all sizes that can come. G picks the number of threads by itself at each size; A and B are right only at one end.
- The limits were set for this machine and for threads that wait actively. Threads that sleep cost more to wake, and the limits must then be higher.
- A limit in items alone (D, E) misses dear items: with 10,000 of them it used too few threads.
- The 8 threads lay on two groups of cores. A cap of 4 threads for work limited by memory (C, F) lost at 8 million items here.
