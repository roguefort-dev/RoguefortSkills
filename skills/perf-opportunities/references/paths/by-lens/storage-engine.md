# Problems: storage-engine (10)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- blocks-appended-by-threads | Threads make blocks of data and put them into one array that has room for all of them. | fetch-add, parallel append
- commit-several-parts | Write a commit that has several parts (record, summary, mark) so that after a crash it is there as a whole or not at all. | fsync, transaction, atomic commit, write-ahead log, checksum
- durable-append | Append records of 200 bytes to a log, each one safe on the disk before the next. | wal, fsync, write-ahead log, preallocate, journal
- filter-in-front-of-a-table | Look up keys in a large hash table; a small filter can tell for many absent keys that they are not there. | bloom filter, join, probe, cache miss, blocked
- large-read-with-bad-places | A large read fails because some sectors are bad; save all good sectors of the range. | disk error, salvage, bisection, scrub, retry
- level-for-the-result-of-a-merge | A store with levels of growing size has merged all its files; choose the level for the result. | lsm, compaction, placement
- newest-range-covering-key | Find for a key the range with the highest number among all ranges that contain it. | interval, range tombstone, fragment, stabbing
- room-found-by-cleaning-pages | No free block of memory is large enough; decide which pages to clean of dead objects before the program goes on. | lazy sweep, garbage collector, compaction, fragmentation
- sorted-files-under-many-writes | Keep sorted files of keys and values on disk while values are written again and again. | lsm, compaction, leveled, tiered, write amplification
- tiny-new-parts-in-a-view | Every second all threads hand over the rows they have collected, and a new view must show them to the queries. | lsm, memtable, materialized view, compaction

Pages in other lists that use a technique of this lens: 21. The lines of ../../index/storage-engine.md name them.
