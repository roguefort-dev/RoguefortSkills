# Counters behind a pointer

Problem: Raise four counters of one of 20,000 objects while its lock is held.

Search words: cache line, false sharing

## Versions

- **A**: the object holds the lock and a pointer to its counters
- **B** `jemalloc-158`: the counters lie in the same line of 64 bytes as the lock. Needs a storage order of its own.

## Go straight to

- size: 20,000 objects: **B** (`jemalloc-158`). Gain over A 1.50-1.51x.
  - If the fields of the object cannot be moved: **A**.

## Notes

- One thread. If many threads read the counters, or fight for the lock, the shared line can cost instead; that was not measured.
