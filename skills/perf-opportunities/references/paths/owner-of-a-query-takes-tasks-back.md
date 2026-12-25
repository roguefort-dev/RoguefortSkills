# Owner of a query takes tasks back

Problem: A thread has cut its query into tasks for a shared pool and uses the results in order; choose what it does while the next result is missing.

Search words: work stealing, help, spin, thread pool

## Versions

- **A** `filament-060`: it runs the next task that nobody has started
- **B**: it only waits. Not if it can happen that all workers are busy with other work.
- **C** `questdb-087`: it waits while at least one of its tasks runs; if none does for a short time, it runs one
- **D** `questdb-087`: it waits while at least two of its tasks run; else, after a short time, it runs one
- **E** `questdb-087`: it waits while at least one of its tasks runs; else it runs one at once
- **F**: it runs a task only if that is the one whose result is needed next
- **G**: the same after a short wait

## Go straight to

- threads: few workers, or workers that also have other work (fewest units): **A** (`filament-060`). Gain over B 1.00-4.0x, C 1.00-1.80x, D 1.00-1.20x, E 1.00-1.80x, F 1.00-1.80x, G 1.00-1.80x.
- threads: many free workers; size: up to 8 results may wait to be used (fewest units): **C** (`questdb-087`). Gain over A 1.02-1.30x, B 1.00x, D 1.00x, E 1.00x, F 1.00x, G 1.00x.
- threads: many free workers; size: dozens of results may wait to be used (fewest units): **C** (`questdb-087`). Gain over A 1.00-1.06x, B 1.00x, D 1.00x, E 1.00x, F 1.00x, G 1.00x.

## Notes

- See the path `blocks-coded-by-threads-written-in-order` if a thread writes the results out in order.
- Nothing was timed: the figures come from a simulated clock, not from threads. Assumed: 64 tasks of 100 units on average, 10 units to use a result, a short wait of 20 units; waking a thread and handing over a task cost nothing.
- A may hold a long task when the missing result arrives; that is what costs time with a short ring.
