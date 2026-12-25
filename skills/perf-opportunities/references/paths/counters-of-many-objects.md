# Counters of many objects

Problem: Each of many objects has a counter that several threads raise; any object may become the busy one.

Search words: contention, striped, cas, sharded

## Versions

- **A**: one atomic counter for each object
- **B** `haproxy-103`: 32 cells for each object, chosen by a random number that each thread keeps. Takes more memory.
- **C** `jemalloc-089`: 32 cells, chosen by the mixed thread number of the system. Takes more memory.
- **D** `jemalloc-089`: 32 cells, chosen by a number that threads get in turn and keep. Takes more memory.
- **E** `folly-132`: cells chosen by the number of the processor, asked for each time. Takes more memory.
- **F** `caffeine-061`: one cell at first; after collisions an array of cells that doubles

## Go straight to

- threads: 1: **A**. Gain over B 0.97-1.95x, C 1.02-2.1x, D 0.96-2.4x, E 2.6-3.1x, F 1.75-3.5x.
- threads: 4 or more; shape: one busy object: **D** (`jemalloc-089`). Gain over A 21-60x, B 0.97-1.55x, C 1.00-1.30x, E 3.1-3.2x, F 1.97-2.1x.
  - If memory is tight: **F** (`caffeine-061`). Gain over A 11-29x.
- threads: 4 or more; shape: thousands of objects used alike: **B** (`haproxy-103`). Gain over A 1.40-4.1x, C 1.00-1.16x, D 0.88-1.34x, E 1.29-1.65x, F 2.5-7.9x. Slower than D in "4096 objects, 8 threads" (compiled for plain x86-64).
  - If memory is tight: **A**. Gain over F 1.75-2.0x.
- Anything else: **F** (`caffeine-061`), the best over all measured cases without special needs. Gain over A 0.29-29x. Slower than A in "4096 objects, 1 threads" (compiled for plain x86-64).

## Notes

- See the path `metric-kept-under-a-name` if one thread raises the metric and the search for its name takes the time.
- See the path `one-counter-for-many-threads` if there are at most some hundred counters, or counts may be approximate.
- See the path `uses-noted-by-many-readers` if hits of a cache are noted and some may be lost.
- To read a counter made of cells, all its cells are added up.
