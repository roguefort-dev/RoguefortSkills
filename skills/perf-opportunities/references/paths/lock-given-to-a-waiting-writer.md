# Lock given to a waiting writer

Problem: The last reader leaves a read-write lock and makes a waiting writer its owner; the writer must now get a processor.

Search words: handoff, wakeup, futex, writer starvation, scheduler

## Versions

- **A**: the writer is marked as ready and goes to the end of the queue
- **B** `haproxy-024`: the writer runs next on this processor, after the task that released the lock has given it up
- **C** `golang-184`: the releasing task gives its processor to the writer at once and goes itself to the front of the queue

## Go straight to

- use: how long a writer waits; rate: processors about half busy: **C** (`golang-184`). Gain over A 1.03-1.62x, B 2.7-13x.
- use: how long a writer waits; rate: processors 80% busy or more: **C** (`golang-184`). Gain over A 1.66-6.5x, B 8.8-12250x.
- use: how long a writer waits; rate: all work is there at the start: **A**. Gain over B 0.97-1.38x, C 0.92-1.00x.
- use: time of all operations: **A**. Gain over B 0.99-1330x, C 0.74-1.06x. Slower than C in "92% load, 50% writers: operation, 99th percentile" (compiled for plain x86-64).
- Anything else: **C** (`golang-184`), the best over all measured cases without special needs. Gain over A 0.94-6.5x.

## Notes

- Nothing here was timed: a model of a scheduler counts these times, with assumed costs for a switch and for each task. Take the order of the versions from it, not the size of the gains.
- Everybody else is blocked from the moment the writer owns the lock until it runs, so its place in the queue delays all of them.
- In the model a task works much longer after the lock than inside it. That is why the writer waits so long in B; if the releasing task soon sleeps or ends, B comes close to C.
- Not exactly the same result: within the order in which the tasks run.
