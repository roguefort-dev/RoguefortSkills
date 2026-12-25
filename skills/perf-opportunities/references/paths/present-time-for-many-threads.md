# Present time for many threads

Problem: Many threads need the present time at every step and read a clock now and then.

Search words: clock_gettime, coarse clock, timestamp, cached time

## Versions

- **A**: every thread writes each time it has read to a shared place, and all read it there
- **B** `haproxy-133`: a thread writes to the shared place only when 1 ms has passed since the time there. Not if a time that is a millisecond late is not good enough.
- **C** `haproxy-133`: each thread keeps the time it has read in a variable of its own

## Go straight to

- threads: about 8: **C** (`haproxy-133`). Gain over A 13-16x, B 0.96-0.97x.

## Notes

- See the path `clock-for-each-item` for the choice of the clock itself.
- See the path `one-reading-of-a-clock` if the question is which clock of Windows is read.
- With C two threads can see different times. If the order of events between threads matters, use B.
- Not exactly the same result: within the age of the time, and whether all threads see the same one.
