# Threads for short runs

Problem: Run a few blocking tasks at once on threads, again and again, with pauses in which the threads have nothing to do.

Search words: idle, keep-alive, timeout, spawn, thread creation

## Versions

- **A**: a new thread is started for each task
- **B** `tokio-020`: idle threads are kept for some time and take the next tasks; a new one starts only if more tasks wait than threads are idle
- **C** `tokio-020`: the same, and wakes that are already under way are counted, so that no thread is woken in vain
- **D** `lz4-058`: the same as B, but with at most 4 threads; further tasks wait in the queue

## Go straight to

- size: tasks of about 50 us, or one task of about 1 us at a time: **B** (`tokio-020`). Gain over A 1.98-30x, C 0.93-1.07x, D 0.94-1.49x.
- size: 4 or 8 tasks of about 1 us at once: **D** (`lz4-058`). Gain over A 22-62x, B 1.00-1.75x, C 1.26-2.8x.
- Anything else: **D** (`lz4-058`), the best over all measured cases without special needs. Gain over A 1.98-62x.

## Notes

- See the path `submit-tasks-to-sleeping-workers` if a fixed team of threads takes tasks from a shared queue.
- With D 8 tasks of 50 us at once took longer, because only 4 of them can run at the same time. Set the limit by the number of tasks that may block together.
- The times are the middle of many rounds, since single rounds of the same version differed several times over.
