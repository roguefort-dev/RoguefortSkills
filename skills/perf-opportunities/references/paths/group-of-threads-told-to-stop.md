# Group of threads told to stop

Problem: Give an order such as "stop" to a group of waiting threads and go on when all of them have carried it out.

Search words: fork-join, barrier, safepoint

## Versions

- **A**: a loop over the threads: tell one, wait until it is done, then the next; the signal is sent while the lock is held
- **B** `duckstation-040`: the same loop, but the signal is sent after the lock was given back
- **C** `kafka-123`: one loop tells all threads, a second loop waits for one after the other. Not if the threads must stop one after the other.
- **D** `kafka-123` + `duckstation-040`: the same two loops, and the signals are sent after the lock was given back. Not if the threads must stop one after the other.
- **E** `kafka-123` + `duckstation-040` + `tigerbeetle-098`: one loop tells all, each thread sets its bit in one word, and the last one wakes the caller once. Not if the threads must stop one after the other.

## Go straight to

- threads: 2 to 8 in the group: **C** (`kafka-123`). Gain over A 1.74-6.0x, B 1.70-6.0x, D 0.83-1.04x, E 0.81-1.14x. Slower than D in "8 threads, task of 50 µs" (compiled with AVX-512), E in "8 threads, task of 50 µs" (compiled with AVX-512).
  - If the threads must stop one after the other: **A**. Gain over B 0.94-1.02x.

## Notes

- See the path `stop-a-running-job` if a job that is at work has to notice a request to stop.
- See the path `short-job-for-a-waiting-team` if any thread may take any share of the job.
- One word of bits is enough for 64 threads. The word must be cleared before the next order is given.
- If a thread can fail to finish, the wait needs a time limit; in E the bits that are missing say which thread it was.
