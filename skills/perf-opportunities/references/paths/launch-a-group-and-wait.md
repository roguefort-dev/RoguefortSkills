# Launch a group and wait

Problem: Start a group of small tasks on a pool of threads and wait until all are done.

Search words: fork-join, latch, wait group, condition variable

## Versions

- **A**: for each task: take the lock, copy the arguments, wake a thread; the caller sleeps until the end
- **B** `filament-060`: the same, but the caller works on tasks while it waits
- **C** `kafka-039`: all tasks go into the queue under one lock, with a copy of the arguments for each
- **D** `kafka-039`: one lock, and the arguments stand once for the whole group
- **E** `kafka-039` + `filament-060` + `filament-063`: one lock, all threads are woken at once, and the caller works too
- **F** `ffmpeg-211`: one entry for the group; the threads take the number of the next task from an atomic counter
- **G** `ffmpeg-211` + `filament-060`: the counter, and the caller works too

## Go straight to

- size: a single task: **B** (`filament-060`). Gain over A 1.60-9.1x, C 1.63-9.2x, D 1.61-9.2x, E 0.97-1.07x, F 1.59-8.9x, G 0.98-1.18x.
- size: 16 tasks or more; use: tasks of about 2 us or less: **G** (`ffmpeg-211` + `filament-060`). Gain over A 1.97-27x, B 1.83-26x, C 1.66-9.7x, D 1.40-7.8x, E 1.16-7.0x, F 1.18-2.7x.
- size: 16 tasks or more; use: tasks of about 20 us: **B** (`filament-060`). Gain over A 1.12-1.19x, C 1.15-1.24x, D 1.12-1.21x, E 0.93-1.00x, F 1.11-1.20x, G 0.95-0.99x.
- Anything else: **G** (`ffmpeg-211` + `filament-060`), the best over all measured cases without special needs. Gain over A 1.14-27x.

## Notes

- See the path `parallel-loop-hand-out` if the tasks are pieces of one loop over an array.
- See the path `tasks-behind-a-blocked-worker` if a task on a worker waits for tasks that it made itself.
- A caller that works while it waits can get a task of another group; it must not hold a lock that such a task needs.
- In F and G a thread can still look at the counter when all tasks are done; the entry of the group must live until the last thread has left it.
