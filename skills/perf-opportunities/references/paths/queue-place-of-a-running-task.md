# Queue place of a running task

Problem: One thread puts tasks into a ring of limited size, eight workers take them; all tasks should be done soon.

Search words: mpmc, wakeup, thread pool, condition variable, bounded

## Versions

- **A**: the place in the ring is given back when the task is done; places become free in the order of the ring
- **B** `crossbeam-044`: the same, with a turn number in each place instead of one shared index
- **C**: as A with a ring four times as large. Takes more memory.
- **D** `questdb-089`: a worker copies the task, gives the place back at once and then runs the task. Not if the task or its result must stay in the ring while it runs.
- **E** `questdb-089` + `crossbeam-044`: the same with a turn number in each place. Not if the task or its result must stay in the ring while it runs.
- **F** `questdb-089`: as D with a ring four times as large. Not if the task or its result must stay in the ring while it runs. Takes more memory.

## Go straight to

- rate: all tasks take equally long (fewest units): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x.
- rate: one task in 20 to 100 takes a hundred times as long (fewest units): **D** (`questdb-089`). Gain over A 1.00-5.0x, B 1.00-5.0x, C 1.00-3.2x, E 1.00x, F 1.00x.
  - If the task or its result must stay in the ring while it runs: **C**. Gain over A 1.00-2.3x, B 1.00-2.3x.
    - If memory is tight: **A**. Gain over B 1.00x.

## Notes

- See the path `thread-that-fills-a-full-ring` if the thread that puts the tasks in should be free soon.
- See the path `one-queue-for-all-workers` if all jobs are short, and the queue itself is what costs.
- See the path `submit-tasks-to-sleeping-workers` if the workers sleep, and waking them is what costs.
- Nothing was timed: a model counts units of a clock. Assumed: eight workers, 6 units for a task, 600 for a long one, 1 unit to put a task in, 2,000 tasks. The cost of the copies, of the index and of the turn numbers is not counted, so B and E can differ from A and D in a real program.
- The gain comes from small rings, in which a long task blocks the places behind it. With 256 places it was small when one task in 100 was long, and none when one in 20 was.
- In D to F a task that fails after its place was given back must still be counted as done, or the end never comes.
- Not exactly the same result: within the order in which the results arrive.
