# Many queues that are mostly empty

Problem: Each of up to thousands of flows has a queue with a limit of 64 items of 8 bytes; all queues together hold few items.

Search words: chunked, free list, per-connection, deque

## Versions

- **A**: a ring of 64 places for each queue. Takes more memory. Not if the largest length of a queue is not known.
- **B**: single linked items from a pool that all queues share
- **C**: a buffer for each queue that doubles when it is full and keeps its size. Takes more memory.
- **D** `curl-065`: linked blocks of 7 items from a shared pool; an empty queue has no block
- **E** `curl-065`: the same with blocks of 15

## Go straight to

- size: about 100 queues; use: speed counts: **A**. Gain over B 1.18-1.35x, C 1.16-1.23x, D 1.46-1.72x, E 1.47-1.70x.
  - If memory is tight: **B**. Gain over D 1.22-1.27x, E 1.18-1.30x.
- size: tens of thousands of queues; use: speed counts: **A**. Gain over B 1.23-2.7x, C 1.83-2.4x, D 1.19-1.71x, E 1.19-1.66x.
  - If memory is tight: **E** (`curl-065`). Gain over B 1.00-1.77x, D 0.97-1.07x.
- size: about 2 items wait in a queue on average; use: memory counts (fewest bytes per queue): **B**. Gain over A 12-18x, C 3.7-8.8x, D 2.3-3.1x, E 3.8-5.4x.
- size: about 20 items wait in a queue on average; use: memory counts (fewest bytes per queue): **D** (`curl-065`). Gain over A 2.6-3.1x, B 1.00-1.11x, C 2.4-3.4x, E 1.28-1.35x.
- Anything else: **E** (`curl-065`), the best over all measured cases without special needs. Gain over A 0.59-0.84x. Slower than A in "100 queues, 20 items each" (compiled for plain x86-64).

## Notes

- See the path `first-in-first-out-queue` if it is one queue, or each queue asks the allocator for its own blocks.
- A shared pool can run out although each queue is below its limit: refuse the item then, or let the pool grow.
- The queues belong to one thread. If several threads use them, the shared pool needs a lock or a part for each thread.
- A needs a test before an item goes in: with more than 64 waiting ones the oldest are overwritten without a sign.
