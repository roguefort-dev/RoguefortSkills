# Problems: observability (22)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- allocations-picked-for-a-profile | Tell for each place in a program how many objects and bytes it allocates, from all allocations or from a sample of them. | random number, malloc, heap profiler
- costly-part-made-with-each-object | Make many objects, each with a part that costs time or room and that may never be used, such as a text that describes a metric, or a block of counters. | lazy initialization
- count-by-metric-name | Add one to the counter of a metric whose name is made of a fixed part, the name of an object and a status. | prometheus, contention, intern
- counters-behind-a-pointer | Raise four counters of one of 20,000 objects while its lock is held. | cache line, false sharing
- events-wanted-by-a-filter | Describe only those events that a filter of names, prefixes and patterns wants. | tracing, logging, lazy formatting, predicate, disabled
- export-of-metrics | Write all metrics of a store as lines of text, again and again. | prometheus, exposition
- four-small-numbers-through-the-same-steps | Carry the four small entries of a matrix through 30 steps of a common divisor, each of which may exchange, add and double them. | gcd, modular inverse
- hooks-in-an-interpreter | Tell a watcher about chosen operations of an interpreter, and cost little as long as nobody watches. | instrumentation, tracing, breakpoint, debugger
- load-of-a-polling-loop | A thread calls its services again and again; show which share of its time was useful work. | busy poll, utilization, tsc, pmd, cpu usage
- log-lines-from-hot-path | Write a line to the access log for each request. | buffered write, group commit
- logger-or-counter-looked-up-by-name | Use a logger or a counter again and again that a registry knows by its name. | handle, metrics
- memory-of-shared-buffers | Add up the memory of many slices, where several slices share a buffer that counts once. | memory accounting, last seen
- one-reading-of-a-clock | Read the time that has passed since some moment, on Windows. | queryperformancecounter, rdtsc, tick count, conversion
- place-of-an-event-noted | Note for each event at which place of the program it happened, 20 calls deep, for a report that is rarely made. | stack trace, unwind
- records-of-a-log-in-memory | Read a log in shared memory and count the values of one tag out of six. | ring buffer, zero-copy
- system-statistics-read-in-a-loop | A loop with a fixed time for each round shows a value (memory, load) that takes a slow call to the system. | polling, refresh, vdso, background, ttl
- three-counters-for-each-event | Several threads raise three shared counters at each short event of about 10 ns. | false sharing, sharded, per-cpu, statistics, cache line
- time-of-single-dispatches-on-the-device | Find out with time stamps where a run of hundreds of small dispatches spends its time, and disturb the run as little as possible. (graphics card) | profiler, timestamp query, gpu timing, instrumentation
- time-shares-of-short-sections | Find out which share of its time a thread spends in each of several short sections of its code. | profiler, rdtsc, sampling, instrumentation, metrics
- time-spent-in-short-work | Find out how much time all pieces of one kind of work take together. | metrics, statistics, relaxed, instrumentation, rdtsc
- trace-of-an-error-in-layers | Give the caller of many nested functions an error with the call stack of the place where it began. | backtrace, exception, unwind, stack trace, symbolize
- tracing-that-is-off | Leave trace points in code that runs often, although tracing is switched off nearly all the time. | tracepoint, static key, nop, logging, log level

Pages in other lists that use a technique of this lens: 17. The lines of ../../index/observability.md name them.
