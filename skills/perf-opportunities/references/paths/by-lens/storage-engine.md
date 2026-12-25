# Problems: storage-engine (9)

Format: `page | problem`. The page is ../<page>.md.

- blocks-appended-by-threads | Threads make blocks of data and put them into one array that has room for all of them.
- commit-several-parts | Write a commit that has several parts (record, summary, mark) so that after a crash it is there as a whole or not at all.
- durable-append | Append records of 200 bytes to a log, each one safe on the disk before the next.
- filter-in-front-of-a-table | Look up keys in a large hash table; a small filter can tell for many absent keys that they are not there.
- level-for-the-result-of-a-merge | A store with levels of growing size has merged all its files; choose the level for the result.
- newest-range-covering-key | Find for a key the range with the highest number among all ranges that contain it.
- room-found-by-cleaning-pages | No free block of memory is large enough; decide which pages to clean of dead objects before the program goes on.
- sorted-files-under-many-writes | Keep sorted files of keys and values on disk while values are written again and again.
- tiny-new-parts-in-a-view | Every second all threads hand over the rows they have collected, and a new view must show them to the queries.

Pages in other lists that use a technique of this lens: allocate-block-number, changes-to-keys-in-steps, facts-that-hold-along-branches, group-of-threads-told-to-stop, many-small-files-put-into-a-tree, one-key-against-many-filters, one-name-in-stacked-tables, one-range-over-many-rows, parts-of-a-flight-that-get-lost, pass-file-on, pieces-of-work-on-several-threads, replies-that-wait-for-the-log, small-files-that-live-briefly, snapshot-while-writes-go-on, space-while-large-files-are-merged, stored-reply-that-is-checked-again, use-counts-in-little-memory, versions-that-changed-a-path, waiting-requests-that-are-cancelled, writers-and-a-flush-of-memory
