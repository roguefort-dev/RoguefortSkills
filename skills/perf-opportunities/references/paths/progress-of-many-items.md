# Progress of many items

Problem: Several threads work on many items and report the progress to a callback that writes a line.

Search words: progress bar, throttle, rate limit, clock

## Versions

- **A**: after each item the lock is taken and the callback is called
- **B**: after each range of 16 items the lock is taken and the callback is called
- **C** `curl-166`: after each range the lock is taken; the callback is called only if the progress has reached the next step
- **D** `curl-166`: the next step is compared without the lock; only a thread that reached it takes the lock
- **E** `curl-166` + `jolt-065`: the largest step so far is a shared number that is raised by compare-and-swap; the thread that raised it makes the report
- **F** `curl-166`: a clock is read after each range; a report at most every 0.1 ms

## Go straight to

- size: any: **D** (`curl-166`). Gain over A 1.18-145x, B 1.01-13x, C 0.98-6.9x, E 0.95-1.02x, F 1.01-1.47x.

## Notes

- With one thread C is as fast as D. With items of hundreds of ns B to F are nearly equal, and only A is slower, with eight threads by far.
- Every version must report the end apart from the steps, or the display stops short of 100.
- In E and F a report can arrive late. The callback keeps a lock of its own and drops a report that is lower than the last one.
- The callback here writes a short text to memory. One that writes to a terminal or a socket costs far more, and then the number of reports decides.
- Not exactly the same result: within the number of reports that come in between; they only rise, and the last one is the same.
