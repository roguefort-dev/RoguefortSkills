# Scattered reads past the file cache

Problem: Read 2,048 blocks of 16 KB from scattered places of a file on a solid-state disk, past the cache of the system.

Search words: io_uring, queue depth, direct io, thread pool, async io

## Versions

- **A**: one thread makes one read after the other
- **B**: 32 threads, each of which waits for its own read
- **C** `tokio-097` + `rocksdb-139`: one thread keeps 32 reads under way and takes them as they finish

## Go straight to

- size: any: **C** (`tokio-097` + `rocksdb-139`). Gain over A 11-12x, B 1.18-1.19x.

## Notes

- See the path `cached-file-read-by-a-map` if the pages of the file are mostly in memory.
- See the path `how-many-reads-at-a-time` if the question is how many reads may run at once.
- See the path `uncached-read-pattern` if pages are read in the order of their keys and could lie side by side.
- The lead of C over B is small, and in one of four runs there was hardly any. B needs a thread with its own stack for each read under way.
- A buffer belongs to the read until it has finished. Blocks that lie in the cache of the system were not timed.
