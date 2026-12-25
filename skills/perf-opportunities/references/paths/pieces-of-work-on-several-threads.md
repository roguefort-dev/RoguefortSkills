# Pieces of work on several threads

Problem: Share out pieces of work among several threads, so that all of them are done as early as possible.

Search words: atomic counter, dynamic scheduling, mutex, work stealing

## Versions

- **A**: one thread does one piece after the other
- **B**: a new thread for each piece. Needs several free threads.
- **C** `postgresql-212` + `ares-011` + `zstd-142`: a pool of 4 threads; each takes the next piece when it is free. Needs several free threads.
- **D** `postgresql-212` + `ares-011` + `zstd-142`: the same with 8 threads. Needs several free threads.
- **E** `postgresql-212` + `ares-011` + `zstd-142`: the same with 12 threads, as many as there are cores. Needs several free threads.
- **F** `zstd-142`: a pool of 8 threads tries settings and shares the best result; settings from ranges that never win are left out. Not if it is not known which trials never win. Needs several free threads.
- **G** `redis-142`: 4 threads do the part of each piece that is independent, such as parsing; then one thread does the part that needs the order. Needs several free threads.
- **H**: 8 threads; each piece takes the locks of the two neighbours that it changes. Needs several free threads.
- **I** `tigerbeetle-092`: 8 threads without locks: first all pieces with an even number, then all with an odd one. Needs several free threads.

## Go straight to

- shape: a dozen independent pieces of uneven length; size: about 0.1 microseconds each: **C** (`postgresql-212` + `ares-011` + `zstd-142`). Gain over A 1.34-1.35x, B 591-603x, D 2.0x, E 2.9x.
  - On one thread: **A**.
- shape: a dozen independent pieces of uneven length; size: 1 to 100 microseconds each: **E** (`postgresql-212` + `ares-011` + `zstd-142`). Gain over A 3.8-7.2x, B 3.4-146x, C 1.26-2.2x, D 1.08-1.45x.
  - On one thread: **A**.
- shape: hundreds of trials of about half a microsecond, of which only the best one counts: **F** (`zstd-142`). Gain over A 9.5-9.7x, D 1.94-1.96x.
  - If it is not known which trials never win: **D** (`postgresql-212` + `ares-011` + `zstd-142`). Gain over A 4.9-5.0x.
    - On one thread: **A**.
- shape: requests to parse and then to execute in order; size: parsing costs 20 times as much as executing: **G** (`redis-142`). Gain over A 3.4x.
  - On one thread: **A**.
- shape: requests to parse and then to execute in order; size: executing costs 20 times as much as parsing: **A**. Gain over G 0.98x.
- shape: each piece changes two neighbours in a row; size: about 0.1 microseconds each: **A**. Gain over H 1.22-1.26x, I 1.76-1.77x.
- shape: each piece changes two neighbours in a row; size: about 5 microseconds each: **I** (`tigerbeetle-092`). Gain over A 6.2-6.3x, H 2.4x.
  - On one thread: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `threads-for-a-small-job` if one job is cut into parts and the question is into how many.
- See the path `pieces-for-a-pool-of-workers` if the question is how fine to cut the work.
- See the path `settings-tried-on-a-picture` if each trial works on a large picture.
- See the path `jobs-with-conflicts-in-threads` if pieces share data in no regular pattern.
- See the path `job-handed-to-another-thread` if one thread has to go on while others do the work.
- See the path `uneven-shares-of-threads` if the threads are there already, and the slowest one decides because items differ in cost.
- The machine had 12 cores. The threads of the pool were awake and spun. A pool that sleeps needs larger pieces to pay.
- If the pieces read from a disk or use much memory, share out that load too.
- If a range that was left out holds the best setting after all, F gives another result. If two settings are equally good, decide by their place in the list and not by the thread that was first.
- H and I do neighbours in another order. That is allowed only if a piece does not need the result of its neighbour. In I a piece that comes too late for its half waits for the next one.
