# Problems: scheduling (19)

Format: `page | problem`. The page is ../<page>.md.

- attempts-that-may-never-succeed | A place in a program is examined from time to time for a faster way; if it does not fit now, when is it examined again?
- background-work-beside-requests | Background work is done in small pieces with pauses, so that it takes a given share of the time (here 1%).
- backlog-under-a-lock | A large backlog must be worked off under a lock that requests need as well.
- cache-entries-packed-by-use | Entries of a cache on disk are packed when they are stored, and the caller waits for it.
- entries-with-own-lifetimes | Each entry has a lifetime of its own; take it out when it is due, or earlier when it is cancelled.
- helper-started-after-the-own-work | A program has its own files to work on and also a helper program to run; the two do not need each other's results.
- how-many-reads-at-a-time | Decide how many reads, each with steps of work and waits for the disk, may run at the same time on one processor.
- item-passed-between-two-tasks | Pass items from a writing task to a reading task when all tasks take turns on one thread.
- lanes-that-choose-different-tables | Read one value for each lane from tables, when the lanes can want different tables.
- lock-given-to-a-waiting-writer | The last reader leaves a read-write lock and makes a waiting writer its owner; the writer must now get a processor.
- next-ready-instruction | Put the instructions of a block into an order in which each one comes after its inputs, and the most expensive one that is ready comes next.
- one-job-on-unequal-devices | Share one job between a fast and a slow worker so that it ends as early as possible.
- rows-of-a-triangle-in-threads | Share the rows of a lower triangle among threads, though each row is longer than the one before.
- rows-of-uneven-length-in-threads | Share the rows of a packed table among threads, when the rows may differ in length.
- senders-that-begin-at-the-same-target | Several senders deal out their batches in turn to a number of targets.
- shares-for-each-round-on-unequal-devices | Devices of different speed share the work of each round, and each round ends with the last of them.
- tasks-that-wait-for-others | Run tasks of which each needs the results of one or two others, on several threads.
- tasks-with-many-inputs | Run tasks of which most need the results of dozens of others, on several threads.
- wait-and-count-of-many-places | Keep for each of thousands of places how many runs are left until the next examination, and how often it has failed.

Pages in other lists that use a technique of this lens: area-inside-an-earlier-one, await-ready-result, batches-of-mixed-kinds, big-clear-beside-other-threads, blocks-coded-by-threads-written-in-order, blocks-of-uneven-size-as-tasks, borders-between-tiles, buffer-rewritten-while-a-device-reads-it, cells-that-need-the-row-above, chains-that-may-be-hostile, choice-of-files-to-merge, cleaning-paid-by-those-who-take, clock-for-each-item, columns-encoded-by-threads, earliest-timer-of-a-list, effort-for-functions-that-get-hot, entries-of-a-new-period, equal-keys-from-several-inputs, events-due-soon, events-in-order-for-each-key, features-that-are-mostly-off, files-merged-in-several-rounds, files-shared-out-among-workers, flush-at-least-every-few-steps, fragments-that-are-soon-left, graph-of-units-called-in-order, graph-search-with-a-filter, index-or-scan-for-a-small-part, items-through-several-stages, jobs-that-wait-under-overload, jobs-with-conflicts-in-threads, keys-of-a-request-on-other-threads, least-used-entry-of-a-table, merge-sorted-inputs, one-clean-up-job-for-many-requests, operations-on-values-of-mixed-types, queries-of-mixed-directions, refine-many-starts, results-in-the-order-they-finish, short-label-of-a-shared-graph, slow-work-beside-a-loop, smallest-k-with-row, tests-over-machines, uneven-shares-of-threads, voice-with-controls-that-settle
