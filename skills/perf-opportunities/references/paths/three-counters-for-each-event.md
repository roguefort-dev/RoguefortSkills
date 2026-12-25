# Three counters for each event

Problem: Several threads raise three shared counters at each short event of about 10 ns.

Search words: false sharing, sharded, per-cpu, statistics, cache line

## Versions

- **A**: three atomic additions to shared counters for each event
- **B** `netty-176`: each thread has its own three counters, each on a line of its own; a reader adds them up
- **C** `aeron-149`: each thread adds to plain variables; after every 100 events it adds them to the shared counters. Not if a reader must see every event at once.

## Go straight to

- threads: one: **A**. Gain over B 1.00x, C 1.00-1.03x.
- threads: 8: **B** (`netty-176`). Gain over A 29-34x, C 1.06-1.07x.
- Anything else: **B** (`netty-176`), the best over all measured cases without special needs. Gain over A 1.00-34x.

## Notes

- See the path `one-counter-for-many-threads` if there is only one number.
- See the path `records-of-many-modules-for-each-thread` if many modules each keep a record for each thread, and the question is where the records lie.
- The sum over the stripes of B is no picture of one moment: the threads go on while the reader adds.
- If a number follows from something that is counted anyway, such as blocks of 1,000 events, no counter is needed for it (`netty-176`); with 8 threads this took the time of B.
