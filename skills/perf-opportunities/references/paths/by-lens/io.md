# Problems: io (25)

Format: `page | problem`. The page is ../<page>.md.

- batches-read-ahead-of-use | Read blocks of rows from a slow store in order and work on them: how much is asked for in advance?
- blocks-in-a-row-from-a-file | Read blocks of a file that lie one after the other.
- cache-whose-stored-total-is-wrong | A cache on disk keeps its total size as a number in a file; if the number is wrong, entries are deleted for nothing or too few leave.
- cached-file-read-by-a-map | Read pieces at random places of a file whose pages are mostly in memory.
- columns-joined-by-chance-of-use | Read the columns of the next group of rows from a distant file, when some columns are needed only if a filter lets a row pass.
- delay-memory-that-starts-silent | Start a delay line in memory that was used before; reads before the first full round must give silence.
- facts-about-many-files | Find size and kind of each of 200 files in a folder.
- file-names-looked-up-beside-a-listing | A program lists a folder for its own use and also needs to know which of a few file names exists there.
- files-merged-in-several-rounds | There are more sorted files than one merge can take; merge some of them first, so that a last merge can take the rest.
- files-of-a-package-and-their-marker | Write the files of a package; a marker file, which says that the package is complete, must not exist before the others.
- folder-trees-put-into-a-target | Put many folder trees into one target folder.
- instances-that-start-from-an-image | Give each new instance a memory that begins with the same start data, run it, and throw its changes away.
- large-value-in-a-commit | Commit one large value: it must be safe, and in the end stand in its place in the data file.
- log-records-beside-the-main-write | Write a small record about each main write to a slower place, without holding up the main write.
- many-inserts-in-one-commit | Make many small inserts durable, each of which also changes a running total.
- merge-width-under-a-memory-budget | Merge many sorted files whose batches have different sizes, with a budget of memory for the batches that are held.
- one-of-a-few-files-in-a-folder | Find which of a few possible file names exists in a folder, for example a file with settings.
- pages-missing-in-a-cache | Read a range of pages through a cache, where some pages are there and the others must come from the disk.
- pages-of-a-mapped-file | List the records of a mapped file and send each one with a number that is worked out on the way.
- parts-written-as-they-finish | Threads finish the parts of a file in any order; write them to the file.
- pass-file-on | Copy a file to another place on the same disk.
- reads-a-decoder-will-make | A decoder needs some buffers of a file that lies behind slow requests; load them.
- small-files-read-whole | Read a whole file, already in the cache of the system, into memory of exactly its size.
- start-of-a-file-asked-again | Answer questions about the first 16 bytes of a file, again and again.
- writes-that-may-change-nothing | Writes mark elements as changed and a reader works on each marked one, but most writes bring the value that is there already.

Pages in other lists that use a technique of this lens: buffer-rewritten-while-a-device-reads-it, bytes-passed-between-two-ends, cache-entries-packed-by-use, changes-stored-in-a-slow-place, cleaning-paid-by-those-who-take, common-versions-over-a-network, compiled-code-read-from-a-file, completion-to-object-and-kind, csv-block-to-columns, data-that-travels-with-commands, decode-short-runs, digest-over-scattered-pieces, draws-that-change-a-few-settings, entries-of-a-new-period, entries-that-must-be-visible-at-once, equal-files-from-many-packages, event-list-that-came-back-full, few-random-bytes-at-a-time, file-sent-over-a-connection, files-looked-for-in-many-folders, first-use-of-large-buffer, folders-above-sorted-names, history-of-changing-values, large-table-emptied-between-tasks, lock-asks-who-holds-it, lookups-in-a-store-of-packed-blocks, many-files-checked-for-changes, many-small-files-put-into-a-tree, memory-reset-between-requests, message-in-pieces, new-names-checked-in-a-batch, next-id-in-a-list-of-blocks, numbers-from-a-buffered-stream, oldest-unused-cache-entry, one-small-file-of-a-remote-archive, one-timer-for-many-deadlines, output-into-a-list-of-buffers, packages-fetched-and-unpacked, part-of-a-packed-picture, place-in-a-text-made-of-pieces, record-made-of-several-pieces, small-files-served-again-and-again, stored-reply-that-is-checked-again, tiles-missing-in-a-batch, undo-point-before-each-unit
