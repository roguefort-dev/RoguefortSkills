# Oldest unused cache entry

Problem: A full cache must drop an entry that nobody uses at the moment, the one that was used longest ago if possible.

Search words: clock, lru, eviction, buffer pool, second chance

## Versions

- **A**: all entries are looked at for the oldest one without a user
- **B** `rocksdb-102`: only entries without a user stand in the list; its first one is dropped, and an entry leaves the list while it is used
- **C** `memcached-060`: one list with all entries; up to five are tried from its old end, and entries in use move to the other end
- **D** `postgresql-181`: no list: a hand goes round over the entries and lowers a small counter in each, until it finds one at zero

## Go straight to

- size: any: **B** (`rocksdb-102`). Gain over A 1.49-14x, C 0.98-1.26x, D 0.87-1.28x. Slower than D in "100000 entries, 1% in use" (compiled with AVX-512).

## Notes

- See the path `designed-filters-shared-by-users` if few entries are kept, each takes long to make, and the limit may be passed.
- See the path `uses-noted-by-many-readers` if the question is how hits of several threads are noted.
- See the path `purge-with-pinned-entries` if a pass after each step drops entries until a limit is kept.
- Measured on one thread. With several threads, D writes only a counter for a hit, while B and C change a shared list.
- Every version needs an answer for the case that all entries are in use: A and B see it at once, C and D search without end unless they give up after some tries. Here C tries again when its five tries fail.
- Not exactly the same result: within the choice of the entry: A and B always drop the oldest unused one, C and D often another; the values that are returned are the same.
