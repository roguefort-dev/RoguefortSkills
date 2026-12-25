# Tasks that wait for others

Problem: Run tasks of which each needs the results of one or two others, on several threads.

Search words: task graph, dag, atomic counter, continuation

## Versions

- **A**: one thread, in an order that respects the inputs
- **B**: tasks sorted into levels; all threads wait until a level is done. Needs several free threads.
- **C**: every idle thread looks through all tasks for one whose inputs are done. Needs several free threads.
- **D**: a counter of missing inputs for each task; ready tasks in one sorted list behind a lock. Needs several free threads.
- **E** `ffmpeg-227`: the counters, and a queue for each of a few priorities. Needs several free threads.
- **F** `ffmpeg-227`: the counters, and one queue of ready tasks behind a lock. Needs several free threads.
- **G** `ffmpeg-227`: the same, but the thread that makes a task ready runs it at once; only further ones go to the queue. Needs several free threads.
- **H** `csound-079`: a blocked task stands in the list of one unfinished input and moves on when that one ends; one queue. Needs several free threads.
- **I** `csound-079` + `ffmpeg-227`: the same, but the thread that makes a task ready runs it at once. Needs several free threads.

## Go straight to

- size: tasks of about 1 us: **G** (`ffmpeg-227`). Gain over A 2.6-7.2x, B 1.00-1.77x, C 0.96-2.0x, D 1.11-4.1x, E 1.06-3.3x, F 1.04-3.2x, H 1.02-3.2x, I 0.99-1.10x.
  - On one thread: **A**.
- size: tasks of about 10 us or more: **G** (`ffmpeg-227`). Gain over A 2.2-5.9x, B 1.15-1.71x, C 1.00-1.03x, D 0.96-1.02x, E 0.99-1.02x, F 1.00-1.03x, H 1.00-1.02x, I 1.00-1.02x.
  - On one thread: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `tasks-with-many-inputs` if each task needs dozens of others.
- See the path `stages-that-wait-for-the-one-before` if the tasks are the stages of a few flows.
- See the path `task-graph-run-for-every-block` if the same graph runs again for every block of data.
- Measured with 4 and 8 threads that spin while they wait.
- Not exactly the same result: within the order in which ready tasks run; each one starts after all its inputs.
