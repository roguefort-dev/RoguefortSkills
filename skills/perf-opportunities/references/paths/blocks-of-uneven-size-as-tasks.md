# Blocks of uneven size as tasks

Problem: Hand many tables of uneven length to a pool of threads, where every task costs a fixed amount to start.

Search words: parallel for, chunk size, grain size, load balance

## Versions

- **A**: each table is cut into pieces of 64 items, each piece is a task
- **B** `kfr-049`: the size of a piece is worked out from all items and the number of threads, but is at least 64; each piece, however small, is a task
- **C** `lucene-128`: pieces of 64; tables that are shorter are collected until a task holds 64 items
- **D** `kfr-049` + `lucene-128`: pieces of the worked-out size; shorter ones are collected into one task
- **E** `kfr-049` + `lucene-128`: tables sorted by length, long ones cut, the rest packed into tasks
- **F** `kfr-049` + `box2d-067`: all items are numbered through with a table of running sums; a task is a range of numbers and may begin and end inside a table
- **G** `eigen-122`: one range of numbers for each thread, the lengths differ by one at most. Not if items cost different time, or if some threads may start late.

## Go straight to

- shape: thousands of tables, most of them short; use: time until all is done (fewest microseconds): **G** (`eigen-122`). Gain over A 1.04-8.8x, B 1.14-8.8x, C 1.02-2.9x, D 1.01-1.17x, E 1.01-1.25x, F 1.00-1.09x.
  - If items cost different time, or if some threads may start late: **F** (`kfr-049` + `box2d-067`). Gain over A 1.04-8.1x, B 1.14-8.1x, C 1.02-2.9x, D 1.01-1.17x, E 1.01-1.20x.
- shape: some long tables; use: time until all is done (fewest microseconds): **F** (`kfr-049` + `box2d-067`). Gain over A 1.02-3.4x, B 1.10-1.11x, C 1.02-3.4x, D 1.10-1.11x, E 1.10-1.11x, G 0.98-1.00x.
- shape: a single short table; use: time until all is done (fewest microseconds): **G** (`eigen-122`). Gain over A 1.30-4.5x, B 1.30-4.5x, C 1.30-4.5x, D 1.30-4.5x, E 1.30-4.5x, F 1.30-4.5x.
  - If items cost different time, or if some threads may start late: **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x.

## Notes

- See the path `parallel-loop-hand-out` if the question is how the pieces reach threads that run already.
- See the path `parts-of-very-different-size-as-tasks` if a task is dear to start, or the parts differ from a few rows to millions.
- This is a counted model: 8 threads, 300 ns to start a task, 15 ns for each piece in it. Measure what a task costs in your pool.
- Items must be independent of each other.
