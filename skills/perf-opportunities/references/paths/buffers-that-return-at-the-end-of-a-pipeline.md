# Buffers that return at the end of a pipeline

Problem: A pipeline takes empty buffers from a pool, fills them, passes them on, reads them and gives them back; which one is used next?

Search words: mempool, lifo, fifo, cache reuse, ring

## Versions

- **A**: the pool is a queue: the buffer that has rested longest is used next
- **B** `haproxy-061`: the pool is a stack: the buffer that came back last is used next (between two threads behind a lock)
- **C** `nats-063`: the group that was just read is filled again at once, without the pool. Not if the buffers that were just read cannot go straight to the input, because another thread fills them or the counts differ.

## Go straight to

- threads: one fills and reads; size: pool within the caches (up to about 4 MB): **B** (`haproxy-061`). Gain over A 0.99-1.48x, C 0.96-1.01x.
- threads: one fills and reads; size: pool far larger than the caches (64 MB): **B** (`haproxy-061`). Gain over A 1.82-4.6x, C 0.97-1.00x.
- threads: one fills, another reads; size: pool within the caches: **A**. Gain over B 0.95-2.6x.
- threads: one fills, another reads; size: pool far larger than the caches (64 MB): **B** (`haproxy-061`). Gain over A 1.13-1.62x.
- Anything else: **B** (`haproxy-061`), the best over all measured cases without special needs. Gain over A 0.39-4.6x. Slower than A in "two cores, pool of 2,048, 1,500 bytes" (compiled with AVX-512).

## Notes

- See the path `buffers-borrowed-by-several-threads` if several threads borrow and return buffers of several sizes.
- Between two threads the buffer that came back last lies in the cache of the other core, so the stack gains only when the buffers of the queue have left all caches.
- The buffers had 2 KB, and 128 or 1,500 bytes of each were used; groups of 32.
- Not exactly the same result: within which buffer is used.
