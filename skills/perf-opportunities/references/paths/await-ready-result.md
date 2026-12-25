# Await ready result

Problem: Tasks on a single-threaded event loop await operations that have already finished.

Search words: async, coroutine, task queue, continuation

## Versions

- **A**: the task is suspended, its resume event goes to the end of the queue, the loop takes it up again
- **B** `capnp-056`: before the task is suspended: if its resume event is first in the queue, it is taken off again and the task goes on
- **C** `seastar-090`: a result that is ready is used at once, the queue is not asked. Not if the other tasks must keep their turn.

## Go straight to

- size: one task that can run: **C** (`seastar-090`). Gain over A 3.2-3.5x, B 1.72-1.90x.
  - If the other tasks must keep their turn: **B** (`capnp-056`). Gain over A 1.85-1.86x.
- size: two or more tasks that can run: **A**. Gain over B 1.01-1.15x, C 1.14-1.16x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- If the order may change, C is much faster than A and B also with many tasks, as soon as each task awaits several ready results in a row; it was measured by itself there, so the targets above do not show it.
- B and C can keep one task running for a long time while others and I/O wait: count the results used without a break and go back to the loop after a limit.
- Not exactly the same result: within the order in which the tasks run: C lets a task go on where A and B let the next one run first.
