# Unrelated data under one lock

Problem: Guard a queue, a table of statistics and a list of free buffers that have nothing to do with each other.

Search words: lock splitting, fine-grained, mutex, false sharing

## Versions

- **A**: one lock for all three
- **B** `nats-100`: one lock for all three that lets readers in together
- **C** `haproxy-116`: the queue has a lock of its own, the other two share one. Not if someone must see or change two of them at one single moment.
- **D** `jemalloc-090`: a lock for each of the three, side by side in memory. Not if someone must see or change two of them at one single moment.
- **E** `jemalloc-090`: a lock for each, and each lock with its data on cache lines of its own. Not if someone must see or change two of them at one single moment.
- **F** `jemalloc-090` + `nats-100`: the same, and the lock of the statistics lets readers in together. Not if someone must see or change two of them at one single moment.

## Go straight to

- threads: one: **A**. Gain over B 0.99-1.10x, C 0.98-1.04x, D 0.98-1.02x, E 0.95-1.02x, F 1.00-1.09x.
- threads: 3 or 8; use: every operation changes something: **E** (`jemalloc-090`). Gain over A 1.34-1.96x, B 1.53-1.92x, C 1.26-1.52x, D 1.04-1.74x, F 0.94-1.04x.
  - If someone must see or change two of them at one single moment: **A**. Gain over B 0.86-1.20x. Slower than B in "all writes, short work, 3 threads, ns per operation" (compiled with AVX-512).
- threads: 3 or 8; use: 9 of 10 operations only read the same one of the three: **F** (`jemalloc-090` + `nats-100`). Gain over A 1.23-2.6x, B 1.05-1.88x, C 1.25-2.1x, D 1.24-2.6x, E 1.24-2.3x.
  - If someone must see or change two of them at one single moment: **B** (`nats-100`). Gain over A 0.94-1.61x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `locks-side-by-side` if there are many small locks in an array.
- An operation that needs two of them takes the two locks one after the other and never holds both. If both are needed at once, take them in the same order everywhere.
- Measured with about 5 ns and about 120 ns of work under the lock, and with nothing to do between two operations. Threads with other work between two operations were not timed.
