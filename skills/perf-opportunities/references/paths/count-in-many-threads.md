# Count in many threads

Problem: Many threads count calls and add up times for a few commands; a report is asked for now and then.

Search words: metrics, statistics, sharded, relaxed

## Versions

- **A**: one lock around all counters
- **B** `redis-143`: shared atomic counters, added to in full order
- **C** `redis-143`: shared atomic counters with relaxed order
- **D** `redis-143`: the same, with a cache line for each command
- **E** `haproxy-103`: a copy for each thread, written with plain loads and stores, but the copies of a command lie side by side
- **F** `redis-143` + `haproxy-103`: a copy for each thread on lines of its own, still with atomic additions
- **G** `haproxy-103` + `jemalloc-157`: a copy for each thread on lines of its own, written with a plain load and store
- **H** `haproxy-103`: the same with a line for each thread and command
- **I** `rocksdb-187`: a copy for each processor, found by asking for the number of the processor, with atomic additions
- **J** `rocksdb-187`: a copy for each thread, found through thread-local storage
- **K** `tokio-116`: numbers of the thread alone; they are given to the shared counters when a coarse clock has moved on, and at the end

## Go straight to

- threads: 1: **G** (`haproxy-103` + `jemalloc-157`). Gain over A 1.10-9.9x, B 1.00-9.9x, C 0.99-9.7x, D 1.00-10x, E 1.00-1.33x, F 1.00-9.9x, H 0.99-1.64x, I 0.99-9.9x, J 0.99-1.85x, K 1.00-2.6x.
- threads: 2 to 8; rate: nothing but counting: **G** (`haproxy-103` + `jemalloc-157`). Gain over A 62-784x, B 22-116x, C 23-109x, D 19-94x, E 2.1-45x, F 5.1-8.0x, H 1.53-1.65x, I 4.8-5.4x, J 1.49-2.0x, K 1.41-2.9x.
- threads: 2 to 8; rate: about 30 ns of other work between two counts: **K** (`tokio-116`). Gain over A 4.1-65x, B 0.98-5.4x, C 0.98-7.8x, D 0.99-3.3x, E 0.97-1.24x, F 0.94-1.00x, G 0.94-1.00x, H 0.98-1.05x, I 0.97-1.03x, J 1.00-1.01x.
- use: the time of a report counts: **D** (`redis-143`). Gain over A 3.9-4.3x, B 1.00-1.06x, C 1.00-1.06x, E 2.1x, F 3.5-3.6x, G 3.5-4.0x, H 3.7-3.8x, I 16-18x, J 3.0-3.3x, K 1.00-1.06x.
- Anything else: **G** (`haproxy-103` + `jemalloc-157`), the best over all measured cases without special needs. Gain over A 0.97-784x.

## Notes

- See the path `one-counter-for-many-threads` if counts may be approximate, or there is only one counter or a few hundred.
- See the path `time-spent-in-short-work` if reading the clock is what costs, not adding up.
- A plain load and store is right only if one thread alone writes the cell. Use atomic types for it too, with relaxed order, so that a reader never sees half a number.
- K: a thread that waits for long keeps its last counts to itself; hand them over before it goes to sleep.
- Copies of threads that have ended must stay in the sum.
- Not exactly the same result: within what a report sees while threads are counting: K shows counts late, by a clock tick or until the thread counts again; in all but A calls and time may be one event of each thread apart, in K a whole batch.
