# Data of each thread in a pool

Problem: A task finds the private data of the thread that runs it.

Search words: thread-local, per-thread, tls

## Versions

- **A**: a map from thread to data behind a mutex
- **B**: the same map behind a read-write lock
- **C** `eigen-116`: a table with more places than threads; a thread adds itself with one atomic step and is found without a lock
- **D**: a thread-local variable
- **E**: a thread-local variable that is made at the first use
- **F** `highway-105`: the pool gives each task the number of its worker, which is the index into an array. Not if the pool does not tell a task its worker.

## Go straight to

- size: any: **D**. Gain over A 1.49-285x, B 1.49-308x, C 1.06-4.0x, E 0.98-1.51x, F 0.98-1.61x.

## Notes

- A thread-local variable is one for the whole program: if each pool or object needs data of its own, take F or C.
- The table (C) needs more places than threads ever come, or the search never ends; a thread number that is used again finds the old data.
