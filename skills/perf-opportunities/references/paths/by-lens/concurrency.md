# Problems: concurrency (54)

Format: `page | problem`. The page is ../<page>.md.

- a-set-that-grows-while-threads-look | Threads test ids against one shared set and add those that it lacks.
- add-to-several-locked-targets | Several threads each hold work for several targets, and each target has its own lock; every piece of work goes into its target once.
- answers-in-a-small-shared-cache | Several threads ask a small cache for answers that can always be worked out again.
- bag-of-items-for-several-threads | Several threads put items into a common store and take any item out of it.
- big-clear-beside-other-threads | Remove many entries that stand behind one lock while other threads need that lock for short requests.
- blocks-coded-by-threads-written-in-order | Cut the input into blocks, let threads code them, and write the results in the order of the input.
- blocks-kept-in-a-list-by-the-allocator | An allocator keeps every live block in a linked list behind a lock, and several threads take and release blocks.
- blocks-of-uneven-size-as-tasks | Hand many tables of uneven length to a pool of threads, where every task costs a fixed amount to start.
- borders-between-tiles | Tiles are worked on by several threads, and each border between two tiles needs both of them finished.
- callbacks-registered-by-many-threads | Threads register a callback at a common source and remove it soon after; the source can call them all.
- cells-that-need-the-row-above | Work through a grid in which each cell needs its left, upper and upper right neighbour, with several threads.
- clean-up-after-every-change | Threads put changes on a list, and somebody has to apply them under a lock.
- columns-encoded-by-threads | Encode the columns of a block, each on its own, with scratch buffers that every column needs.
- commands-of-several-threads-under-a-deadline | Several threads send messages to one thread that has a deadline and must not wait.
- count-dense-keys-in-threads | Count how often each key occurs, where the keys are whole numbers below a known limit.
- count-in-many-threads | Many threads count calls and add up times for a few commands; a report is asked for now and then.
- count-keys-in-threads | Count the rows of each key with several threads.
- counter-with-one-writer | One thread puts items into a ring: it claims a position, writes the item and announces it to a reader.
- counters-of-each-worker-in-a-table | Keep the current amount and the peak for each worker, for a report that is seldom read.
- counters-of-many-objects | Each of many objects has a counter that several threads raise; any object may become the busy one.
- data-of-each-thread-in-a-pool | A task finds the private data of the thread that runs it.
- drawing-commands-shared-by-threads | Draw a list of blended rectangles into a picture; every pixel must see them in the order of the list.
- due-work-for-one-thread | Many threads read a value that is due for renewal every 50 us; exactly one of them renews it, the others go on with the old one.
- elements-read-from-a-shared-list | Threads read elements of a list that another thread changes now and then.
- entries-hashed-again-on-growth | A hash table grows: every entry is put into a table of twice the size, and its hash is made from a key that lies elsewhere.
- entries-that-must-be-visible-at-once | Several threads add entries to a table that readers use without a lock; each entry must be visible when the call returns.
- entry-about-to-be-removed | A thread meets an entry that another thread is about to remove and has to wait until it is gone.
- events-in-order-for-each-key | Several threads handle events; those of the same key must be handled one after the other and in order.
- exclude-a-rare-operation | A frequent operation runs in many threads, and a rare one must not run at the same time as any of them.
- files-below-a-remote-folder | List the files below a folder of a remote store that answers in pages.
- files-of-uneven-cost-in-batches | Work on many files with eight workers, but keep the number of files that are in memory at one time limited.
- files-shared-out-among-workers | Divide a list of files among eight workers; some files turn out not to be needed.
- item-with-use-count-in-a-locked-table | Items with use counts stand in a table that several threads share; an item leaves the table when its last user is done.
- items-through-several-stages | Each item passes through three stages of work, the last of which needs the other two.
- jobs-with-conflicts-in-threads | Run a set of jobs on several threads again and again; two jobs that use the same resource, and one of them writes it, must not overlap.
- key-locks-of-one-thread | One thread owns the data; each piece of work has to be sure that no other one holds the keys that it uses.
- keys-looked-up-while-the-table-grows | Threads look up keys in a table with chains while one writer adds keys and the table doubles.
- list-that-only-grows-read-by-all | Many threads walk over a list to which entries are added now and then and from which none is removed.
- nearest-surface-for-each-pixel | Several threads write points with a depth and a number into one picture; the nearest point of each pixel stays.
- one-clean-up-job-for-many-requests | Many requests ask for the same clean-up in the background; it must run again after the last request, but not once for each.
- one-large-tree-on-threads | Walk a tree, or many trees, on several threads.
- one-queue-for-all-workers | One thread hands jobs to several workers; each job is done by one of them.
- one-ring-for-several-senders | Several threads send small messages through one ring.
- owners-counted-by-their-own-thread | Take and drop references to objects that several threads may use.
- present-time-for-many-threads | Many threads need the present time at every step and read a clock now and then.
- queue-between-two-threads | One thread hands small items to one other thread.
- queue-with-threads-on-both-sides | Several threads put items into one ring, and several take them out.
- random-numbers-for-several-threads | Several threads take random numbers that need not be secret.
- readers-of-rarely-replaced-data | Many threads read data that is replaced seldom.
- readers-while-an-entry-is-rewritten | One thread builds a new value from the old one and stores it, while several threads read that value.
- slow-work-beside-a-loop | A loop with a fixed time for each round needs programs that must be compiled first, each when it is first asked for.
- stages-that-wait-for-the-one-before | Six stages work in a chain on one shared ring; each has to know how far it may go.
- tests-over-machines | Give the tests of many files to several machines so that all are done soon.
- uneven-shares-of-threads | Several threads work on a list whose items may differ widely in cost, and the slowest thread decides when all is done.

Pages in other lists that use a technique of this lens: backlog-under-a-lock, blocks-appended-to-a-growing-array, buffers-borrowed-by-several-threads, change-one-entry-of-a-published-table, compute-then-write-strips, connections-lent-to-many-requests, cost-not-measured-yet, delays-that-must-differ, drained-pages-given-back, entry-that-is-mostly-there, free-many-results, memory-of-many-results-back-soon, memory-reserved-from-a-shared-pool, parts-of-a-message-in-any-order, pool-for-each-request, random-entry-of-a-table, rows-of-a-triangle-in-threads, rows-of-uneven-length-in-threads, settings-tried-on-a-picture, threads-filter-into-one-array, threads-partition-an-array, tree-after-items-moved
