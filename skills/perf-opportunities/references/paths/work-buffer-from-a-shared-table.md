# Work buffer from a shared table

Problem: Give each job a work buffer for a short time, with several threads that run jobs at the same time.

Search words: scratch, object pool, thread-local, free list, lock-free

## Versions

- **A**: a table of buffers under one lock
- **B** `meshopt-090`: each buffer has a flag; a job takes the first free one with one atomic exchange
- **C** `meshopt-090`: the same, but the thread tries the buffer it had last time first
- **D** `haproxy-060`: each thread keeps the buffers it gave back in a short list of its own
- **E** `haproxy-067`: each thread has one buffer for ever, found by the number of the thread. Not if the threads have no numbers.
- **F** `eigen-116`: each thread has one buffer for ever, found in a small table by the identity of the thread
- **G** `varnish-068` + `highway-017`: an array on the stack. Not if the buffer is too large for the stack.
- **H**: each job allocates its buffer

## Go straight to

- threads: 1 to 8; size: jobs that use 64 bytes to 2 KB of the buffer: **E** (`haproxy-067`). Gain over A 1.12-534x, B 0.99-143x, C 1.00-1.68x, D 0.99-1.64x, F 0.96-1.51x, G 0.83-1.08x, H 3.0-690x. Slower than G in "8 threads, 64 bytes used" (compiled for plain x86-64).
  - If the threads have no numbers: **G** (`varnish-068` + `highway-017`). Gain over A 1.13-560x, B 1.01-163x, C 1.03-1.81x, D 1.00-1.77x, F 0.96-1.51x, H 3.0-748x.
    - If the buffer is too large for the stack: **F** (`eigen-116`). Gain over A 1.16-410x, B 1.03-120x, C 0.89-1.30x, D 0.96-1.27x, H 3.1-549x. Slower than C in "8 threads, 64 bytes used" (compiled with AVX-512).

## Notes

- See the path `buffers-borrowed-by-several-threads` if a buffer is returned by another thread than the one that took it.
- See the path `data-of-each-thread-in-a-pool` if the threads belong to a pool that knows its workers.
- See the path `freed-numbers-shared-by-threads` if the numbers are kept for any time, and a thread can hold many of them.
- See the path `spare-object-pool` if threads end after a few uses, or a job can hold more than one object.
- E and F give the same buffer to a job that is started inside another job of the same thread. Use C or D there.
- The table of F needs room for every thread that ever comes, and the identity of a finished thread may be given to a new one.
- With 2 KB of work in each job D to G lay close together; A, B and H stayed far behind with several threads.
- H allocated 64 KB with the heap of Windows for each job. Another allocator can differ.
