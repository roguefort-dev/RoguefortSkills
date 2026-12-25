# Problems: scheduling (35)

Format: `page | problem`. The page is ../<page>.md.

- attempts-that-may-never-succeed | A place in a program is examined from time to time for a faster way; if it does not fit now, when is it examined again?
- background-work-beside-requests | Background work is done in small pieces with pauses, so that it takes a given share of the time (here 1%).
- backlog-under-a-lock | A large backlog must be worked off under a lock that requests need as well.
- branches-of-work-in-idle-lanes | Some lanes hold an item with several equal branches of work, other lanes are idle; run all branches.
- cache-entries-packed-by-use | Entries of a cache on disk are packed when they are stored, and the caller waits for it.
- clock-that-tests-can-stop | Read the time from a clock that tests can stop, though it is hardly ever stopped.
- entries-with-own-lifetimes | Each entry has a lifetime of its own; take it out when it is due, or earlier when it is cancelled.
- helper-started-after-the-own-work | A program has its own files to work on and also a helper program to run; the two do not need each other's results.
- how-many-reads-at-a-time | Decide how many reads, each with steps of work and waits for the disk, may run at the same time on one processor.
- item-passed-between-two-tasks | Pass items from a writing task to a reading task when all tasks take turns on one thread.
- lanes-that-choose-different-tables | Read one value for each lane from tables, when the lanes can want different tables.
- lock-given-to-a-waiting-writer | The last reader leaves a read-write lock and makes a waiting writer its owner; the writer must now get a processor.
- next-ready-instruction | Put the instructions of a block into an order in which each one comes after its inputs, and the most expensive one that is ready comes next.
- one-job-on-unequal-devices | Share one job between a fast and a slow worker so that it ends as early as possible.
- one-timer-for-many-deadlines | Many entries each have a deadline; a timer must take them out when they are due.
- parallel-call-inside-a-parallel-job | A part of a parallel job calls a routine that would like to use several threads itself.
- partners-that-wake-each-other | Two tasks answer each other in turn, while other tasks compute; decide where a scheduler puts the task that was just woken.
- parts-of-very-different-size-as-tasks | Search a set of data parts of different length with a pool of threads, where every task costs a fixed amount to start.
- pieces-for-a-pool-of-workers | Cut one picture into pieces for a pool of threads so that it is done as early as possible.
- pieces-of-several-pictures-at-once | Several pictures are in flight in a pool of threads; choose into how many pieces each one is cut.
- rows-of-a-triangle-in-threads | Share the rows of a lower triangle among threads, though each row is longer than the one before.
- rows-of-uneven-length-in-threads | Share the rows of a packed table among threads, when the rows may differ in length.
- senders-that-begin-at-the-same-target | Several senders deal out their batches in turn to a number of targets.
- share-out-last-tasks | Some tasks of many rows each go to a fixed team of threads; in the last round most threads would have nothing to do.
- shares-for-each-round-on-unequal-devices | Devices of different speed share the work of each round, and each round ends with the last of them.
- submit-tasks-to-sleeping-workers | One thread puts tasks into a shared queue, and seven workers wait for them.
- tasks-ordered-by-what-they-read-and-write | Each task names the things that it reads and writes; work out which tasks must wait for which, so that the others can run at the same time.
- tasks-that-make-tasks | Worker threads run small tasks, and tasks make new ones for the same workers.
- tasks-that-wait-for-others | Run tasks of which each needs the results of one or two others, on several threads.
- tasks-with-many-inputs | Run tasks of which most need the results of dozens of others, on several threads.
- threads-for-the-stages-of-a-pipeline | Work goes through several stages; choose how many threads each stage gets.
- threads-that-share-a-core | Choose the number of threads for a job on cores that offer two processors each.
- wait-and-count-of-many-places | Keep for each of thousands of places how many runs are left until the next examination, and how often it has failed.
- workers-over-a-forward-source | Let several threads work on the tiles of a picture whose source can only be read forward, row after row.
- yield-from-long-work | Let a long loop on a shared thread look for other work about every half millisecond.

Pages in other lists that use a technique of this lens: area-inside-an-earlier-one, await-ready-result, batches-of-mixed-kinds, big-clear-beside-other-threads, blocks-coded-by-threads-written-in-order, blocks-of-uneven-size-as-tasks, borders-between-tiles, buffer-rewritten-while-a-device-reads-it, cells-and-repetitions-in-groups-of-lanes, cells-that-need-the-row-above, chains-that-may-be-hostile, choice-of-files-to-merge, cleaning-paid-by-those-who-take, clock-for-each-item, clock-of-two-simulated-parts, columns-encoded-by-threads, earliest-timer-of-a-list, effort-for-functions-that-get-hot, entries-of-a-new-period, equal-keys-from-several-inputs, events-due-soon, events-in-order-for-each-key, features-that-are-mostly-off, files-merged-in-several-rounds, files-shared-out-among-workers, flush-at-least-every-few-steps, fragments-that-are-soon-left, graph-of-units-called-in-order, graph-search-with-a-filter, index-or-scan-for-a-small-part, items-through-several-stages, jobs-that-wait-under-overload, jobs-with-conflicts-in-threads, keys-of-a-request-on-other-threads, least-used-entry-of-a-table, merge-sorted-inputs, one-clean-up-job-for-many-requests, operations-on-values-of-mixed-types, owner-of-a-query-takes-tasks-back, packages-fetched-and-unpacked, partners-for-differences-in-a-window, parts-written-as-they-finish, passes-repeated-until-nothing-changes, paths-through-stages-in-lane-groups, picture-made-twice-as-large, product-of-sparse-matrices, programs-in-groups-of-lanes, proof-looked-for-up-a-tree, queries-of-mixed-directions, queue-place-of-a-running-task, refine-many-starts, restore-block-order, results-in-the-order-they-finish, results-that-finish-out-of-order, run-of-pages-in-a-free-list, scaled-by-the-largest-of-all, settings-tried-for-each-structure, several-yes-no-stages, shared-set-up-of-late-workers, short-job-for-a-waiting-team, short-jobs-behind-long-ones, short-label-of-a-shared-graph, single-loads-of-a-slow-source, slow-work-beside-a-loop, smallest-k-with-row, steps-of-a-file-on-a-helper-thread, take-expired-fields, task-graph-run-for-every-block, tasks-behind-a-blocked-worker, tests-over-machines, thread-that-fills-a-full-ring, threads-for-short-runs, threads-on-a-wide-or-square-product, tiles-or-direct-drawing, timers-set-by-every-thread, tiny-new-parts-in-a-view, uneven-shares-of-threads, voice-with-controls-that-settle, wait-for-next-item, work-after-overlapping-requests, workers-for-a-changing-load
