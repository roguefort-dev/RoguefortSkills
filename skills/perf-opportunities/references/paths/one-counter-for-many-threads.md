# One counter for many threads

Problem: Count events in one counter or in a few hundred, which several threads raise.

Search words: per-cpu, sharded, metrics, false sharing

## Versions

- **A**: an atomic addition for each event
- **B** `redis-082`: exact up to a few thousand; then a larger step is added with a falling chance, by one atomic addition. Not exact.
- **C** `redis-082`: eight bits for each counter, which go up with a falling chance. Not exact.
- **D** `haproxy-103`: each thread has a copy of all counters; a reader adds them up. Takes more memory.

## Go straight to

- rate: one event right after the other: **D** (`haproxy-103`). Gain over A 70-86x, B 13-172x, C 3.3-10x.
  - If memory is tight: **C** (`redis-082`). Gain over A 7.3-26x, B 3.7-18x.
    - If the result must be exact: **A**.
- rate: tens of nanoseconds of other work between two events; shape: one counter for all: **D** (`haproxy-103`). Gain over A 2.2-2.3x, B 1.10-1.13x, C 1.00x.
  - If memory is tight: **C** (`redis-082`). Gain over A 2.2-2.3x, B 1.10-1.13x.
    - If the result must be exact: **A**.
- rate: tens of nanoseconds of other work between two events; shape: some hundred counters: **A**. Gain over B 1.25x, C 0.97x, D 0.95-0.96x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `count-in-many-threads` if reports, threads that end, and the place of the copies in memory matter.
- See the path `counters-of-many-objects` if there are thousands of counters and only a few of them are busy.
- See the path `one-counter-with-one-writer` if only one thread ever writes the counter.
- See the path `count-from-many-threads` if the total of a few counters is wanted and each thread can have a cache line of its own.
- See the path `three-counters-for-each-event` if each event raises three counters.
- The time to add up the copies of D is not in the figures.
- Give the copies of each thread cache lines of their own.
- A plain load, add and store loses most counts when several threads raise one counter; it is right only with one writer.
- Not exactly the same result: within the error of the counts: A and D are exact, B is off by up to about 1% and C by 10 to 20%.
