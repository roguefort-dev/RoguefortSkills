# Thread that fills a full ring

Problem: One thread puts tasks into a ring of limited size, eight workers take them; the thread should have put in its last task soon.

Search words: bounded queue, backpressure, mpmc, ring buffer, blocking

## Versions

- **A**: the place in the ring is given back when the task is done; places become free in the order of the ring
- **B** `crossbeam-044`: the same, with a turn number in each place instead of one shared index
- **C**: as A with a ring four times as large. Takes more memory.
- **D** `questdb-089`: a worker copies the task, gives the place back at once and then runs the task. Not if the task or its result must stay in the ring while it runs.
- **E** `questdb-089` + `crossbeam-044`: the same with a turn number in each place. Not if the task or its result must stay in the ring while it runs.
- **F** `questdb-089`: as D with a ring four times as large. Not if the task or its result must stay in the ring while it runs. Takes more memory.

## Go straight to

- rate: all tasks take equally long (fewest units): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x.
- rate: one task in 20 to 100 takes a hundred times as long (fewest units): **F** (`questdb-089`). Gain over A 1.92-5.4x, B 1.92-5.4x, C 1.03-3.7x, D 1.01-1.86x, E 1.01-1.86x.
  - If the task or its result must stay in the ring while it runs: **C**. Gain over A 1.26-2.4x, B 1.26-2.4x.
    - If memory is tight: **A**. Gain over B 1.00x.

## Notes

- See the path `queue-place-of-a-running-task` if the end of all tasks counts.
- See the path `queue-with-threads-on-both-sides` if several threads put items in, and the claim of a place is what costs.
- Nothing was timed: a model counts units of a clock. Assumed: eight workers, 6 units for a task, 600 for a long one, 1 unit to put a task in, 2,000 tasks. The cost of the copies, of the index and of the turn numbers is not counted.
- If memory is tight take D: up to 16 places it is nearly as good as F, with 64 a little worse, with 256 clearly worse.
- If tasks come in faster than the workers can do them for ever, a larger ring only fills later.
- Not exactly the same result: within the order in which the results arrive.
