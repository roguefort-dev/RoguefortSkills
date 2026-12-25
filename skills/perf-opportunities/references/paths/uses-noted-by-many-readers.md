# Uses noted by many readers

Problem: Note each hit in a cache, so that the entries that were not used for long can be thrown out.

Search words: access buffer, eviction, clock, contention, promotion

## Versions

- **A**: every hit takes the lock of the list and moves the entry to the front
- **B** `pebble-091`: each thread keeps its last 64 uses and then moves them all under one lock
- **C** `varnish-108`: an entry is moved only if this was not done for some time, and only if the lock is free. Not if every use must be counted.
- **D** `memcached-018`: each thread writes its uses into a ring of its own; another thread moves the entries, and what does not fit into the ring is lost. Not if no thread of its own can be spared for the list. Not if every use must be counted.
- **E** `memcached-018`: 128 small rings for all threads; who finds one full moves the entries of all rings if the lock is free. Not if every use must be counted.
- **F** `caffeine-061`: the same with one ring at first; their number is doubled when threads collide. Not if every use must be counted.
- **G** `postgresql-181`: no list: a small counter in each entry is raised up to 5. Not if the cache needs a list in the order of use.
- **H** `rocksdb-093`: no list: one bit in each entry is set at each use. Not if the cache needs a list in the order of use.
- **I** `rocksdb-093`: the same bit, but it is read first and written only if it is not yet set. Not if the cache needs a list in the order of use.
- **J** `caffeine-016`: only a flag is read that says whether the cache comes near its limit; nothing is noted before. Not if the cache is close to its limit.

## Go straight to

- threads: one, on hits only: **J** (`caffeine-016`). Gain over A 9.6x, B 3.9x, C 6.9-7.3x, D 1.34-1.41x, E 24x, F 6.4-6.5x, G 3.2x, H 1.05-1.08x, I 1.43-1.47x.
  - If the cache is close to its limit: **H** (`rocksdb-093`). Gain over A 8.8-9.1x, B 3.6-3.7x, C 6.5-6.7x, D 1.24-1.34x, E 22-23x, F 6.0-6.1x, G 2.9-3.0x, I 1.32-1.39x.
    - If the cache needs a list in the order of use: **D** (`memcached-018`). Gain over A 6.8-7.2x, B 2.7-2.9x, C 4.9-5.4x, E 17-18x, F 4.6-4.9x.
      - If no thread of its own can be spared for the list: **B** (`pebble-091`). Gain over A 2.4-2.5x, C 1.78-1.85x, E 6.1-6.2x, F 1.66-1.67x.
- threads: 4 or 8, on hits only: **J** (`caffeine-016`). Gain over A 323-1284x, B 25-93x, C 22-75x, D 0.89-1.38x, E 22-70x, F 28-71x, G 1.53-2.9x, H 4.9-27x, I 0.99-1.19x. Slower than D in "4 threads" (compiled with AVX-512).
  - If the cache is close to its limit: **I** (`rocksdb-093`). Gain over A 326-1262x, B 25-92x, C 21-74x, D 0.90-1.28x, E 22-65x, F 28-66x, G 1.55-2.8x, H 5.0-24x. Slower than D in "4 threads" (compiled with AVX-512).
    - If the cache needs a list in the order of use: **D** (`memcached-018`). Gain over A 263-1310x, B 21-95x, C 16-76x, E 17-67x, F 23-69x.
      - If no thread of its own can be spared for the list: **E** (`memcached-018`). Gain over A 15-19x, B 1.09-1.41x, C 0.97-1.14x, F 1.02-1.37x.
        - If every use must be counted: **B** (`pebble-091`). Gain over A 13-16x.
- Anything else: **B** (`pebble-091`), the best over all measured cases without special needs. Gain over A 2.4-16x.

## Notes

- See the path `oldest-unused-cache-entry` if the question is how to find the entry that goes.
- See the path `counters-of-many-objects` if exact counts are wanted.
- See the path `mark-set-by-many-threads` if threads set a mark or a round number that mostly stands there already.
- Half of the reads went to 100 of 10,000 entries; other mixes were not measured.
- Of 100 uses reached the list: with one thread C 34, D 22 to 40, E and F 94; with 4 threads C 4 to 7, D 7 to 13, E 22 to 25, F 36; with 8 threads C 3, D 3 to 5, E 11, F 16. The others are lost.
- D and I took about the same time with 4 and 8 threads; which one was ahead changed between the runs. The time of D is that of a ring that is mostly full: most uses are dropped.
- G, H and I need a hand that goes round and lowers the counters when an entry must go; that work was not timed.
- H writes the bit at every use, I only as long as it is not set.
- J needs a rule for the moment when the limit comes near: from then on another version has to note the uses, and it begins without a history.
- Not exactly the same result: within what is noted: A and B bring every use into the list, C, D, E and F only a part of them, G, H and I keep no order, and J notes nothing.
