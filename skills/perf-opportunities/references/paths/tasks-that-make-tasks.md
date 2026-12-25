# Tasks that make tasks

Problem: Worker threads run small tasks, and tasks make new ones for the same workers.

Search words: work stealing, deque, thread pool, fork-join, lock-free

## Versions

- **A**: one queue with a lock for all workers; new tasks go back into it
- **B** `ripgrep-047`: a queue for each worker; new tasks go to the own queue, an empty worker takes from the others; the shared queue only takes tasks from outside, and its lock is taken for each look
- **C** `ripgrep-047` + `tokio-008`: the same, but the length of the shared queue stands in front of its lock, and an empty one is not locked
- **D** `ripgrep-047` + `tokio-011`: as C, and a worker that takes from another one takes the older half of the queue

## Go straight to

- threads: 1: **A**. Gain over B 0.83-1.01x, C 0.83-1.02x, D 0.83-1.00x. Slower than B in "1 workers, no work, time for a task" (compiled for plain x86-64), C in "1 workers, no work, time for a task" (compiled with AVX-512), D in "1 workers, no work, time for a task" (compiled for plain x86-64).
- threads: 4; size: tasks of about 1 us: **A**. Gain over B 0.98-1.01x, C 0.98-1.01x, D 0.98-1.03x.
- threads: 4; size: tasks with almost no work; shape: each task makes two new ones: **B** (`ripgrep-047`). Gain over A 89-100x, C 0.97x, D 0.96-0.98x.
- threads: 12; shape: each task makes two new ones: **D** (`ripgrep-047` + `tokio-011`). Gain over A 8.9-51x, B 0.99-2.3x, C 0.99-1.16x.
- threads: 4; size: tasks with almost no work; shape: one task makes all others:
  - Compiled for plain x86-64: **D** (`ripgrep-047` + `tokio-011`). Gain over A 1.49x, B 1.11x, C 1.12x.
  - Compiled with AVX-512 allowed: **B** (`ripgrep-047`). Gain over A 1.42x, C 1.04x, D 0.97x.
- threads: 12; shape: one task makes all others: **D** (`ripgrep-047` + `tokio-011`). Gain over A 2.2-4.8x, B 1.15-3.2x, C 1.74-3.5x.
- Anything else: **D** (`ripgrep-047` + `tokio-011`), the best over all measured cases without special needs. Gain over A 0.97-104x.

## Notes

- See the path `bag-of-items-for-several-threads` if the workers only store items and take any of them out.
- See the path `one-queue-for-all-workers` if one thread hands out all jobs.
- See the path `task-graph-run-for-every-block` if each task waits for the results of others.
- See the path `tasks-behind-a-blocked-worker` if a task blocks while its new tasks wait.
- See the path `parallel-call-inside-a-parallel-job` if the tasks call a parallel routine, such as a library with threads of its own.
- In B, C and D every queue still has a lock. Queues without locks were not timed here.
- The 12 workers lay on two groups of cores with a cache each. The first tasks came from a thread that is no worker.
- If one task makes all others, they all lie in one queue, and the other workers must take them from there. With 12 workers it paid to take half of it and not one task.
- With 12 workers the length in front of the shared lock helped with the smallest tasks if each made two. Where one task made all others, it was slower than taking the lock.
- If each task made two, it made no difference which end the others take from; with the smallest tasks, owners should take the newest one.
