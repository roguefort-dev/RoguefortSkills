# Problems: storage-engine (4)

Format: `page | problem`. The page is ../<page>.md.

- blocks-appended-by-threads | Threads make blocks of data and put them into one array that has room for all of them.
- commit-several-parts | Write a commit that has several parts (record, summary, mark) so that after a crash it is there as a whole or not at all.
- durable-append | Append records of 200 bytes to a log, each one safe on the disk before the next.
- filter-in-front-of-a-table | Look up keys in a large hash table; a small filter can tell for many absent keys that they are not there.

Pages in other lists that use a technique of this lens: allocate-block-number, changes-to-keys-in-steps, facts-that-hold-along-branches, group-of-threads-told-to-stop, parts-of-a-flight-that-get-lost, stored-reply-that-is-checked-again, use-counts-in-little-memory, waiting-requests-that-are-cancelled
