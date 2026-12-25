# Cache eviction policy

Problem: A cache of limited size on one thread: which entry leaves when a new one comes?

Search words: lru, clock, lfu, hit ratio

## Versions

- **A**: exact order of last use: a linked list, relinked on every hit
- **B** `memcached-056`: a hot, a warm and a cold list; a hit sets a flag, entries move only at the end of a list
- **C** `rocksdb-093`: a ring with one used bit for each slot and a hand that clears it
- **D** `re2-038`: nothing is noted on a hit; a full cache is emptied
- **E** `nginx-074`: a key is stored only when it is seen for the second time
- **F** `rocksdb-095`: new entries wait in a part of their own, a second hit moves them to the protected part
- **G** `rocksdb-093`: a ring with a small counter for each slot that hits raise and the hand lowers
- **H** `dragonfly-032`: buckets of 16 in which the place is the age; a hit moves the entry one place forward
- **I** `caffeine-030`: entries in order of arrival; a hit sets a flag, a hand walks from old to new and drops the first one without it
- **J** `redis-004`: a time in each entry; the oldest of five random entries leaves
- **K** `redis-004`: the same with a pool of good candidates that is kept between evictions
- **L**: a small cache in order of arrival in front of an exact one

## Go straight to

- order: some keys stay popular, with or without scans in between: **I** (`caffeine-030`). Gain over A 1.19-1.56x, B 1.08-2.1x, C 1.10-1.32x, D 1.13-1.81x, E 1.17-1.65x, F 1.00-1.39x, G 1.13-1.55x, H 1.05-1.69x, J 1.19-1.69x, K 1.35-6.8x, L 1.24-2.1x.
- order: the popular keys change all the time; size: a few hundred entries: **C** (`rocksdb-093`). Gain over A 1.33-1.35x, B 2.3-2.4x, D 1.68-1.70x, E 1.93-2.0x, F 1.77-1.80x, G 2.3-2.4x, H 5.5x, I 1.95-2.0x, J 1.25-1.29x, K 3.5-3.6x, L 2.9-3.0x.
- order: the popular keys change all the time; size: thousands of entries or more: **I** (`caffeine-030`). Gain over A 1.32-2.4x, B 1.38-4.8x, C 1.36-1.65x, D 1.71-3.0x, E 1.33-2.8x, F 1.40-3.3x, G 1.30-2.9x, H 0.95-2.6x, J 1.27-1.83x, K 1.36-5.2x, L 2.2-5.5x.
- Anything else: **I** (`caffeine-030`), the best over all measured cases without special needs. Gain over A 0.67-2.4x. Slower than A in "256 entries, drifting set, miss cheap" (compiled with AVX-512).

## Notes

- See the path `cache-that-fills-up` if everything may be dropped at once and only the way to drop it is open.
- See the path `split-of-a-cache-for-changing-use` if the cache has a part for new and a part for proven keys and their sizes are open.
- See the path `entries-with-different-costs` if some entries cost far more to make than others.
- See the path `entries-not-used-for-a-while` if entries leave by their age and not because the cache is full.
- Times hold hits, misses and evictions together; a lock around the cache is not part of them.
- Not exactly the same result: within which keys stay in the cache: an answer from it is always right.
