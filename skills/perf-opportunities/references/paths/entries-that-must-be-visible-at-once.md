# Entries that must be visible at once

Problem: Several threads add entries to a table that readers use without a lock; each entry must be visible when the call returns.

Search words: group commit, writer, lock-free, publish

## Versions

- **A**: each call makes a new table with its entry under one lock and publishes it
- **B** `haproxy-120`: entries go into a waiting list; whoever gets the lock publishes all of them, and the others keep trying
- **C** `haproxy-120`: entries are chained by one atomic exchange; the first thread is the leader and publishes for all, the others watch a mark
- **D** `duckdb-122`: the first thread publishes for all, and the others sleep until it is done

## Go straight to

- threads: 1: **A**. Gain over B 1.00-1.08x, C 1.00-1.07x, D 1.00-1.07x.
- threads: 4 or 8: **C** (`haproxy-120`). Gain over A 0.99-4.6x, B 0.86-2.5x, D 0.75-2.6x. Slower than B in "table of 5000, 4 threads, 4 us of work between" (compiled with AVX-512), D in "table of 5000, 4 threads without pause" (compiled with AVX-512).
- Anything else: **C** (`haproxy-120`), the best over all measured cases without special needs. Gain over A 0.94-4.6x.

## Notes

- In B and C the waiting threads turn; use them only with fewer threads than processors.
- An old table may be freed only when no reader uses it any more.
- With 4 threads, a table of 5,000 entries and no pause between the calls, D was 1.3x faster than C. With little load all four are equal.
