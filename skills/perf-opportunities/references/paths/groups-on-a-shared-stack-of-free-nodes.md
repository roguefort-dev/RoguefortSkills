# Groups on a shared stack of free nodes

Problem: Threads take groups of free nodes from one shared stock and put them back as a group.

Search words: free list, treiber, compare-and-swap, bulk, lock-free

## Versions

- **A**: a linked stack without a lock, one compare-and-swap for each node
- **B**: the same stack: a counter is lowered by the size of the group first, then the group is walked and taken with one compare-and-swap; it is linked before it goes back with one, too
- **C** `jemalloc-021`: a second stack whose entries hold 32 nodes each; what is left over uses the stack of single nodes
- **D** `jemalloc-021`: a plain array of the free nodes under a lock; a group is copied as a block. Not if a thread may be stopped for long while it holds a lock, or the stock is used in signal or interrupt code.

## Go straight to

- size: single nodes: **D** (`jemalloc-021`). Gain over A 1.08-1.37x, B 1.39-1.61x, C 1.40-1.57x.
  - If a thread may be stopped for long while it holds a lock, or the stock is used in signal or interrupt code: **A**. Gain over B 1.01-1.49x, C 1.04-1.45x.
- size: groups of 8 nodes: **D** (`jemalloc-021`). Gain over A 6.6-9.1x, B 1.44-3.5x, C 1.54-3.4x.
  - If a thread may be stopped for long while it holds a lock, or the stock is used in signal or interrupt code: **B**. Gain over A 2.6-4.9x, C 0.97-1.08x.
- size: groups of 32 to 256 nodes: **D** (`jemalloc-021`). Gain over A 22-208x, B 1.69-19x, C 1.25-4.1x.
  - If a thread may be stopped for long while it holds a lock, or the stock is used in signal or interrupt code: **C** (`jemalloc-021`). Gain over A 6.9-137x, B 0.68-7.2x. Slower than B in "8 threads on 4 cores, groups of 40" (compiled for plain x86-64).
- Anything else: **C** (`jemalloc-021`), the best over all measured cases without special needs. Gain over A 0.69-137x. Slower than A in "1 thread, groups of 1" (compiled with AVX-512).

## Notes

- See the path `freed-numbers-shared-by-threads` if each thread can keep some free nodes for itself.
- See the path `stack-shared-by-threads` if nodes are taken and put back one at a time.
- See the path `stack-with-separate-pushers-and-poppers` if some threads only put nodes in and others only take them.
- With 8 threads on 4 cores the array under the lock was still the fastest, although a thread can lose its core inside it.
- A, B and C need a count of changes beside the head, or a node that came back in the meantime breaks the list.
- In A, B and C a thread may read the link of a node that another one has just taken: the memory of the nodes must stay readable, so never give it back to the system while the stack is in use.
- C never made new groups of 32 out of single nodes here. With requests of mixed sizes it must, or a request for 32 waits for ever although enough single nodes are free.
- The threads did nothing else between two groups. The best change is often a small stock for each thread.
- Not exactly the same result: within which free nodes a group gets.
