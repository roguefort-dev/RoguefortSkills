# Task graph run for every block

Problem: Run the same graph of small tasks again for every block of data, on a team of threads that waits between the blocks.

Search words: task graph, fork-join, spin, barrier, replay

## Versions

- **A** `ripgrep-047`: each thread has a queue with a lock and takes from the others if its own is empty; the first tasks all go to one thread; every ready task goes through a queue
- **B** `ffmpeg-227`: one queue with a lock for all threads; a thread runs one of the tasks that it made ready at once
- **C** `ffmpeg-227`: as A, but a thread runs one of the tasks that it made ready at once, and only further ones go to its queue
- **D** `pebble-126`: as A, but both ends of each queue stand in one atomic word instead of a lock
- **E** `pebble-126` + `ffmpeg-227` + `highway-100`: queues with both ends in one word, one ready task kept at hand, no counter for tasks with one input, and each thread takes its share of the first tasks itself

## Go straight to

- size: tasks of about 0.1 us; threads: 4 or 8: **E** (`pebble-126` + `ffmpeg-227` + `highway-100`). Gain over A 1.08-2.7x, B 1.07-8.5x, C 1.02-1.85x, D 1.02-1.60x.
- size: tasks of about 1 us; threads: 8: **D** (`pebble-126`). Gain over A 1.02-1.18x, B 1.11-1.69x, C 1.00-1.04x, E 0.90-0.99x.
- size: tasks of about 1 us with 4 threads, or of about 5 us with 4 or 8: **A** (`ripgrep-047`). Gain over B 0.96-1.07x, C 0.96-1.00x, D 0.96-1.00x, E 0.93-1.03x.
- threads: 1; size: tasks of 0.1 and 1 us: **A** (`ripgrep-047`). Gain over B 0.99-1.00x, C 0.99-1.01x, D 0.98-1.00x, E 0.98-1.01x.
- Anything else: **D** (`pebble-126`), the best over all measured cases without special needs. Gain over A 1.00-1.70x.

## Notes

- See the path `tasks-that-wait-for-others` if the tasks run once and not for every block.
- See the path `tasks-with-many-inputs` if most tasks need the results of dozens of others.
- See the path `tasks-that-make-tasks` if tasks make new tasks and do not wait for inputs.
- See the path `short-job-for-a-waiting-team` if the shares do not depend on each other.
- Measured with graphs of about 300 to 800 tasks: chains, a tree that opens and closes, and a random graph. The 8 threads lay on two groups of cores with a cache each.
- Three other changes were tried alone on top of A: joining chains into one task, sharing out the first tasks, and taking half of a queue. They helped only for chains of the smallest tasks with 8 threads.
- Leaving out the counter for tasks with one input, or polling for a set time before a thread yields, gave no clear gain alone.
- In D and E both ends of a queue are numbers of 16 bits in one word, so a queue can take at most 65,535 tasks in one round.
