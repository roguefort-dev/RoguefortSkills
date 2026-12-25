# Tasks behind a blocked worker

Problem: A task on a worker thread starts other tasks and then blocks, while the new tasks lie in the queue of that worker.

Search words: work stealing, async, handoff, scheduler

## Versions

- **A**: the queue stays with the blocked worker; nobody else looks into it
- **B** `ripgrep-047`: idle workers take tasks from the queues of others, but only after the shared queue of new tasks is empty
- **C** `ripgrep-047`: idle workers take tasks from the queues of others before they begin new ones from the shared queue
- **D** `tokio-019`: before a task blocks, its worker hands its whole queue on, and all others look there before they begin new tasks. Not if the code cannot tell the pool before it blocks.
- **E** `filament-060`: the waiting worker runs tasks of its own queue until the wait is over. Not if the thread sleeps in a call of the system or of a library while it waits, so that it cannot run other tasks.
- **F** `ripgrep-047` + `filament-060`: the same, and idle workers take from the queues of others. Not if the thread sleeps in a call of the system or of a library while it waits, so that it cannot run other tasks.

## Go straight to

- use: a task waits for tasks that it made itself, and these should end soon: **D** (`tokio-019`). Gain over B 1.08-293x, C 1.02-1.25x, E 1.48-3.0x, F 0.79-1.02x. Slower than F in "4 workers, 40% load, parent waits for its children: slowest 1% of the children".
  - If the code cannot tell the pool before it blocks: **F** (`ripgrep-047` + `filament-060`). Gain over B 1.06-310x, C 1.02-1.29x, E 1.52-2.9x.
    - If the thread sleeps in a call of the system or of a library while it waits, so that it cannot run other tasks: **C** (`ripgrep-047`). Gain over B 1.03-287x.
- use: a task waits for tasks that it made itself, and it should end soon itself: **D** (`tokio-019`). Gain over B 1.12-90x, C 1.08-1.24x, E 1.94-3.7x, F 1.03-1.25x.
  - If the code cannot tell the pool before it blocks: **C** (`ripgrep-047`). Gain over B 1.04-78x, E 1.69-3.4x, F 0.93-1.16x.
- use: a task waits for an answer from outside, and the tasks that it made should end soon: **F** (`ripgrep-047` + `filament-060`). Gain over A 15-30x, B 1.18-16x, C 1.14-3.9x, D 1.10-3.9x, E 2.9-5.7x.
  - If the thread sleeps in a call of the system or of a library while it waits, so that it cannot run other tasks: **C** (`ripgrep-047`). Gain over A 7.5-24x, B 1.03-4.3x, D 0.94-1.00x.
- Anything else: **C** (`ripgrep-047`), the best over all measured cases without special needs. Gain over A 7.5-24x.

## Notes

- See the path `launch-a-group-and-wait` if one thread starts a group of tasks and waits for all of them.
- See the path `tasks-that-make-tasks` if no task blocks.
- Nothing was timed: this is a counted model with 4 or 8 workers, busy for 40% or 80% of the time. It assumes 0.05 us for the own queue, 0.3 us for the shared queue, 1 us to take tasks from another worker, nothing for handing a queue on (D), and 20 us for each of the new tasks. A task that waits works 5 us before and 2 us after its wait.
- In all versions a new worker thread may start 100 us after another one has been blocked.
- With A, tasks that wait for their own children may never end: all workers wait, and the children stay in their queues.
- With B the new tasks wait behind all other work. At 80% load they waited far longer than with C.
- A worker that runs other tasks while it waits needs more stack, and its own wait can end late if it has just begun a long task.
