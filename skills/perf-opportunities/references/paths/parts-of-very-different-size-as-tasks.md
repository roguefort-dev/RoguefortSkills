# Parts of very different size as tasks

Problem: Search a set of data parts of different length with a pool of threads, where every task costs a fixed amount to start.

Search words: task granularity, bin packing, executor

## Versions

- **A**: a task for each part, in the order of the list
- **B** `ffmpeg-229`: a task for each part, the largest one first
- **C** `lucene-128`: large parts alone; smaller ones are collected until a task has 250,000 rows or 5 parts
- **D** `lucene-128`: the same without a limit for the number of parts
- **E** `eigen-119`: all rows are numbered through and cut into 32 equal shares. Not if a part can only be searched as a whole.

## Go straight to

- size: up to about 100 parts, each of about 1,000 rows; use: the end of the last task counts: **C** (`lucene-128`). Gain over A 1.67-2.4x, B 1.67-2.4x, D 2.7-3.9x, E 1.06-2.1x.
- size: all parts of about 200,000 rows; use: the end of the last task counts: **A**. Gain over B 1.00x, C 1.01-1.32x, D 1.01-1.32x, E 0.84-0.97x. Slower than E in "20 parts, all of 200,000 rows, until the last task ends".
- size: most parts small and a few with millions of rows; use: the end of the last task counts: **E** (`eigen-119`). Gain over A 1.45-4.9x, B 1.11-4.8x, C 1.05-5.1x, D 1.07-5.1x.
  - If a part can only be searched as a whole: **B** (`ffmpeg-229`). Gain over A 1.01-1.31x, C 0.95-1.06x, D 0.97-1.06x.
- size: all parts of about 1,000 rows; use: the work of all threads counts: **D** (`lucene-128`). Gain over A 4.2-4.9x, B 4.2-4.9x, C 1.50-1.77x, E 1.24-6.2x.
- size: about 200,000 rows, or a few parts with millions; use: the work of all threads counts: **A**. Gain over B 1.00x, C 0.94-0.99x, D 0.92-0.99x, E 0.93-1.05x.
- size: hundreds of parts, each of about 1,000 rows; use: the end of the last task counts: **E** (`eigen-119`). Gain over A 4.0x, B 4.0x, C 1.49x, D 3.2x.
  - If a part can only be searched as a whole: **C** (`lucene-128`). Gain over A 2.7x, B 2.7x, D 2.2x.
- Anything else: **C** (`lucene-128`), the best over all measured cases without special needs. Gain over A 0.76-2.8x. Slower than A in "20 parts, all of 200,000 rows, until the last task ends".

## Notes

- See the path `blocks-of-uneven-size-as-tasks` if the parts are short tables in memory and a task is cheap to start.
- See the path `uneven-shares-of-threads` if the items cost different time.
- Nothing was timed, this is a counted model. Assumed: 8 threads, 20 us for a task, 5 ns for a row. Measure both on your system.
