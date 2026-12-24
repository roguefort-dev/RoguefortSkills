# Problems: scheduling (7)

Format: `page | problem`. The page is ../<page>.md.

- entries-with-own-lifetimes | Each entry has a lifetime of its own; take it out when it is due, or earlier when it is cancelled.
- one-job-on-unequal-devices | Share one job between a fast and a slow worker so that it ends as early as possible.
- rows-of-a-triangle-in-threads | Share the rows of a lower triangle among threads, though each row is longer than the one before.
- rows-of-uneven-length-in-threads | Share the rows of a packed table among threads, when the rows may differ in length.
- shares-for-each-round-on-unequal-devices | Devices of different speed share the work of each round, and each round ends with the last of them.
- tasks-that-wait-for-others | Run tasks of which each needs the results of one or two others, on several threads.
- tasks-with-many-inputs | Run tasks of which most need the results of dozens of others, on several threads.

Pages in other lists that use a technique of this lens: await-ready-result, batches-of-mixed-kinds, blocks-coded-by-threads-written-in-order, chains-that-may-be-hostile, files-merged-in-several-rounds, items-through-several-stages, jobs-with-conflicts-in-threads, least-used-entry-of-a-table, merge-sorted-inputs, one-clean-up-job-for-many-requests, operations-on-values-of-mixed-types, queries-of-mixed-directions, refine-many-starts, results-in-the-order-they-finish, short-label-of-a-shared-graph, slow-work-beside-a-loop, smallest-k-with-row, tests-over-machines, uneven-shares-of-threads, voice-with-controls-that-settle
