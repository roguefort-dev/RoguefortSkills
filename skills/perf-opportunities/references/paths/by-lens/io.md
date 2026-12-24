# Problems: io (8)

Format: `page | problem`. The page is ../<page>.md.

- batches-read-ahead-of-use | Read blocks of rows from a slow store in order and work on them: how much is asked for in advance?
- blocks-in-a-row-from-a-file | Read blocks of a file that lie one after the other.
- cache-whose-stored-total-is-wrong | A cache on disk keeps its total size as a number in a file; if the number is wrong, entries are deleted for nothing or too few leave.
- cached-file-read-by-a-map | Read pieces at random places of a file whose pages are mostly in memory.
- files-merged-in-several-rounds | There are more sorted files than one merge can take; merge some of them first, so that a last merge can take the rest.
- merge-width-under-a-memory-budget | Merge many sorted files whose batches have different sizes, with a budget of memory for the batches that are held.
- reads-a-decoder-will-make | A decoder needs some buffers of a file that lies behind slow requests; load them.
- writes-that-may-change-nothing | Writes mark elements as changed and a reader works on each marked one, but most writes bring the value that is there already.

Pages in other lists that use a technique of this lens: buffer-rewritten-while-a-device-reads-it, bytes-passed-between-two-ends, cache-entries-packed-by-use, digest-over-scattered-pieces, history-of-changing-values, message-in-pieces, record-made-of-several-pieces, small-files-served-again-and-again, stored-reply-that-is-checked-again, tiles-missing-in-a-batch, undo-point-before-each-unit
