# Buffers borrowed by several threads

Problem: Threads borrow buffers of a few sizes for a short time from a common pool and give them back.

Search words: buffer pool, thread-local, free list, object pool

## Versions

- **A**: one lock around a stack for each size
- **B**: no pool: the allocator is asked for every loan
- **C** `haproxy-124`: the same stacks behind a spin lock that waits longer after each failure
- **D** `mimalloc-018`: a small stack with a lock for each core and size; other cores are asked if it is empty
- **E** `dotnet-203`: a slot for each thread and size, behind it a small stack for each core
- **F** `haproxy-060`: a list for each thread and size; if it is full or empty, one buffer moves to or from the common pool
- **G** `jemalloc-021`: a list for each thread and size; half of it moves with one lock

## Go straight to

- threads: 1: **E** (`dotnet-203`). Gain over A 0.94-2.0x, B 3.8-16x, C 0.99-2.1x, D 1.14-3.3x, F 0.93-1.79x, G 0.94-1.75x.
- threads: 4 to 8; use: one buffer at a time, given back by its borrower: **E** (`dotnet-203`). Gain over A 70-168x, B 16-25x, C 18-50x, D 3.0-4.2x, F 1.53-1.65x, G 1.37-1.59x.
- threads: 4 to 8; use: several buffers of a size at once, given back by their borrower: **F** (`haproxy-060`). Gain over A 24-57x, B 4.3-6.3x, C 6.0-26x, D 1.60-2.2x, E 1.07-1.49x, G 0.99-1.05x.
- threads: 4 to 8; use: another thread gives the buffer back: **G** (`jemalloc-021`). Gain over A 6.1-14x, B 1.88-18x, C 1.31-4.4x, D 3.0-9.8x, E 2.4-8.4x, F 2.7-8.3x.
- Anything else: **G** (`jemalloc-021`), the best over all measured cases without special needs. Gain over A 1.00-106x.

## Notes

- See the path `connections-lent-to-many-requests` if the number of items is fixed, so that a thread may have to wait for one.
- See the path `freed-numbers-shared-by-threads` if the threads take numbers, all of one kind.
- See the path `spare-object-pool` if there is one kind of object, and the making of it is dear.
- See the path `buffers-that-return-at-the-end-of-a-pipeline` if all buffers have one size and the question is which one to use next.
- A buffer from a pool still holds the bytes of its last borrower: clear it if they are secret or if code expects zeros.
- Buffers in the lists of threads lie idle; a thread that ends must give its list back.
