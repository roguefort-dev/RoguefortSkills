# Problems: observability (20)

Format: `page | problem`. The page is ../<page>.md.

- allocations-picked-for-a-profile | Tell for each place in a program how many objects and bytes it allocates, from all allocations or from a sample of them.
- costly-part-made-with-each-object | Make many objects, each with a part that costs time or room and that may never be used, such as a text that describes a metric, or a block of counters.
- count-by-metric-name | Add one to the counter of a metric whose name is made of a fixed part, the name of an object and a status.
- counters-behind-a-pointer | Raise four counters of one of 20,000 objects while its lock is held.
- events-wanted-by-a-filter | Describe only those events that a filter of names, prefixes and patterns wants.
- export-of-metrics | Write all metrics of a store as lines of text, again and again.
- four-small-numbers-through-the-same-steps | Carry the four small entries of a matrix through 30 steps of a common divisor, each of which may exchange, add and double them.
- hooks-in-an-interpreter | Tell a watcher about chosen operations of an interpreter, and cost little as long as nobody watches.
- log-lines-from-hot-path | Write a line to the access log for each request.
- logger-or-counter-looked-up-by-name | Use a logger or a counter again and again that a registry knows by its name.
- memory-of-shared-buffers | Add up the memory of many slices, where several slices share a buffer that counts once.
- one-reading-of-a-clock | Read the time that has passed since some moment, on Windows.
- place-of-an-event-noted | Note for each event at which place of the program it happened, 20 calls deep, for a report that is rarely made.
- records-of-a-log-in-memory | Read a log in shared memory and count the values of one tag out of six.
- system-statistics-read-in-a-loop | A loop with a fixed time for each round shows a value (memory, load) that takes a slow call to the system.
- three-counters-for-each-event | Several threads raise three shared counters at each short event of about 10 ns.
- time-shares-of-short-sections | Find out which share of its time a thread spends in each of several short sections of its code.
- time-spent-in-short-work | Find out how much time all pieces of one kind of work take together.
- trace-of-an-error-in-layers | Give the caller of many nested functions an error with the call stack of the place where it began.
- tracing-that-is-off | Leave trace points in code that runs often, although tracing is switched off nearly all the time.

Pages in other lists that use a technique of this lens: count-in-many-threads, filter-in-front-of-a-table, ids-that-match-several-filters, joins-in-a-row-with-filters, load-seen-by-all-cores, log-records-beside-the-main-write, loops-at-any-address, metric-kept-under-a-name, order-of-conditions-learned, patterns-with-fixed-parts, progress-of-many-items, quantiles-of-a-stream, read-or-map-file, rules-that-need-one-name, size-read-without-the-lock, two-small-results-of-one-loop, workers-for-a-changing-load
