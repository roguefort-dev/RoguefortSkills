# Results stored in a full cache

Problem: A cache on disk has reached its limit; decide which files go when a new result is stored.

Search words: eviction, lru, compiler cache, mtime

## Versions

- **A**: for each new file the ages of all files are read, and the oldest one is deleted
- **B** `lmdb-013`: the ages of all files are read, and the oldest tenth is deleted at once
- **C** `lmdb-013`: the same with an eighth
- **D** `duckstation-202`: all ages are read and sorted; files that were not used for a long time go, then the oldest until the cache is filled to 95%
- **E** `memcached-060`: five files are picked at random, their ages are read, and the oldest of the five is deleted
- **F** `nats-073`: the program keeps the order of use in memory, reads no ages, and deletes the oldest before it stores the new one. Not if several processes write to the cache.

## Go straight to

- size: any (fewest ms of the model): **F** (`nats-073`). Gain over A 2.0-21x, B 1.02-1.03x, C 1.02-1.03x, D 1.02-1.06x, E 1.01-1.02x.
  - If several processes write to the cache: **E** (`memcached-060`). Gain over A 1.96-21x, B 1.01x, C 1.01-1.02x, D 1.01-1.04x.

## Notes

- See the path `cache-that-fills-up` if the entries are in memory, not in files.
- See the path `cache-file-in-regions` if the whole cache is one large file that holds all pieces.
- See the path `disk-cache-trimmed-from-time-to-time` if the cache may grow over its limit for some time and is cleaned now and then.
- Nothing was timed: a model counted this, with 20 us to read an age, 60 us to delete a file and 20 ms to compute a result that is not in the cache.
- The model counts for 1,000 and 20,000 files, with a few favourites that stay or that change. B to E miss a few more requests than A.
- E needs a way to pick a file at random without reading the whole folder, for instance a list of names or folders by the first letters of a hash.
- F must read the order from the ages once at the start, or write it down.
- Not exactly the same result: within the choice of the files that go: only A and F always delete the one that was unused for the longest time.
