# Share out last tasks

Problem: Some tasks of many rows each go to a fixed team of threads; in the last round most threads would have nothing to do.

Search words: work stealing, load balance, thread pool, makespan

## Versions

- **A**: each free thread takes the next whole task
- **B** `polars-104`: the last task is cut into as many pieces as there are threads
- **C** `polars-104`: the tasks of the last round, those that no longer fill all threads, are cut
- **D**: every task is cut into as many pieces as there are threads
- **E** `faiss-094`: threads take pieces of rows that get smaller towards the end, across the borders of the tasks

## Go straight to

- size: 1 task for 8 threads, or 9 tasks of the same length: **C** (`polars-104`). Gain over A 1.47-7.7x, B 0.99-1.01x, D 0.92-1.86x, E 0.98-4.4x.
- size: 16 or 60 tasks of the same length for 8 threads: **A**. Gain over B 1.00-1.09x, C 0.96-1.04x, D 0.95-2.2x, E 0.95-1.41x.
- size: 9 or 16 tasks of uneven length for 8 threads: **E** (`faiss-094`). Gain over A 1.13-1.27x, B 1.07-1.23x, C 1.08-1.23x, D 1.07-1.21x.
- size: 60 tasks of uneven length for 8 threads: **A**. Gain over B 0.96-1.01x, C 0.97-0.99x, D 1.19-1.49x, E 0.94-1.00x.
- Anything else: **C** (`polars-104`), the best over all measured cases without special needs. Gain over A 0.96-7.7x.

## Notes

- See the path `blocks-of-uneven-size-as-tasks` if there are many small tables and starting a task costs more than its work.
- Every piece repeats the set-up of its task. If the set-up is a fifth of the work of a task, D and E lose more by that than they gain, except with a single task in D. The uneven tasks were measured with a small set-up only.
- A task must be cuttable at any row, and the results of the pieces must be joined in a way that does not depend on their order.
