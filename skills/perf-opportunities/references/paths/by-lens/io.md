# Problems: io (5)

Format: `page | problem`. The page is ../<page>.md.

- batches-read-ahead-of-use | Read blocks of rows from a slow store in order and work on them: how much is asked for in advance?
- files-merged-in-several-rounds | There are more sorted files than one merge can take; merge some of them first, so that a last merge can take the rest.
- merge-width-under-a-memory-budget | Merge many sorted files whose batches have different sizes, with a budget of memory for the batches that are held.
- reads-a-decoder-will-make | A decoder needs some buffers of a file that lies behind slow requests; load them.
- writes-that-may-change-nothing | Writes mark elements as changed and a reader works on each marked one, but most writes bring the value that is there already.

Pages in other lists that use a technique of this lens: digest-over-scattered-pieces, history-of-changing-values, record-made-of-several-pieces, small-files-served-again-and-again, stored-reply-that-is-checked-again, tiles-missing-in-a-batch, undo-point-before-each-unit
