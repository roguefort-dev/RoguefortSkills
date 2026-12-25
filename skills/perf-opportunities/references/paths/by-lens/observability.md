# Problems: observability (9)

Format: `page | problem`. The page is ../<page>.md.

- allocations-picked-for-a-profile | Tell for each place in a program how many objects and bytes it allocates, from all allocations or from a sample of them.
- count-by-metric-name | Add one to the counter of a metric whose name is made of a fixed part, the name of an object and a status.
- events-wanted-by-a-filter | Describe only those events that a filter of names, prefixes and patterns wants.
- export-of-metrics | Write all metrics of a store as lines of text, again and again.
- hooks-in-an-interpreter | Tell a watcher about chosen operations of an interpreter, and cost little as long as nobody watches.
- log-lines-from-hot-path | Write a line to the access log for each request.
- memory-of-shared-buffers | Add up the memory of many slices, where several slices share a buffer that counts once.
- one-reading-of-a-clock | Read the time that has passed since some moment, on Windows.
- system-statistics-read-in-a-loop | A loop with a fixed time for each round shows a value (memory, load) that takes a slow call to the system.

Pages in other lists that use a technique of this lens: count-in-many-threads, filter-in-front-of-a-table, ids-that-match-several-filters, joins-in-a-row-with-filters, load-seen-by-all-cores, log-records-beside-the-main-write, loops-at-any-address, metric-kept-under-a-name, order-of-conditions-learned, patterns-with-fixed-parts, progress-of-many-items, quantiles-of-a-stream, read-or-map-file, rules-that-need-one-name, size-read-without-the-lock
