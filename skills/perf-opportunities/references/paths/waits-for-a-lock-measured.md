# Waits for a lock measured

Problem: Find out how much the threads wait for a lock.

Search words: lock contention, profiling, try_lock, uncontended

## Versions

- **A**: the clock is read before and after every use of the lock
- **B** `varnish-119`: the lock is tried first; only if it is taken, a counter goes up and the thread waits. Not if the length of the waits is needed.
- **C** `varnish-119`: the lock is tried first; only if it is taken, the clock is read before and after the wait

## Go straight to

- threads: any: **C** (`varnish-119`). Gain over A 1.24-10x, B 0.95-1.00x.

## Notes

- See the path `time-spent-in-short-work` if you want the time of the work itself.
- Measured with one thread and with four threads that take the lock as often as they can, with about 4 ns of work inside. Of two runs with four threads one differed from the other by up to 1.5 times.
- The try and the lock are two steps: a thread that finds the lock taken goes to the end of the queue as before.
- Keep the counters on cache lines of their own, away from the lock.
- Not exactly the same result: within what is told: the time of every use, the time of the waits, or their number.
