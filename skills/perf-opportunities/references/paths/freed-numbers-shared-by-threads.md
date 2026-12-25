# Freed numbers shared by threads

Problem: Several threads take numbers of free objects from a common stock and give them back.

Search words: free list, thread-local, lock-free

## Versions

- **A**: one shared list with a lock for each number
- **B** `haproxy-062`: numbers are linked to clusters of 128; a cluster changes hands with one atomic exchange. Not if the stock is so small that a thread must get the free numbers that wait at another one.
- **C** `jemalloc-021`: each thread has a list of its own; 16 numbers at a time go to or from the shared list under its lock. Not if the stock is so small that a thread must get the free numbers that wait at another one.
- **D** `jemalloc-021`: the same with 128 numbers at a time. Not if the stock is so small that a thread must get the free numbers that wait at another one.
- **E** `jemalloc-021` + `jemalloc-048`: the same with 1,024 numbers at a time, the limit of the own list. Not if the stock is so small that a thread must get the free numbers that wait at another one.
- **F**: a linked list in an array with one atomic exchange for each number
- **G** `jemalloc-021`: the shared list holds whole blocks of 128; only the block changes hands, one stays with the thread. Not if the stock is so small that a thread must get the free numbers that wait at another one.
- **H** `golang-162` + `jemalloc-021`: the same with two blocks for each thread, whose pointers change places when one is full or empty. Not if the stock is so small that a thread must get the free numbers that wait at another one.

## Go straight to

- use: each thread takes one number and gives it back: **G** (`jemalloc-021`). Gain over A 6.4-575x, B 1.25-1.91x, C 1.00-1.62x, D 1.00-1.63x, E 0.99-1.52x, F 4.7-466x, H 1.18-1.76x.
  - If the stock is so small that a thread must get the free numbers that wait at another one: **F**. Gain over A 1.14-1.37x.
- use: numbers are taken and given back in bursts of about 1,000: **E** (`jemalloc-021` + `jemalloc-048`). Gain over A 4.9-394x, B 2.1-3.7x, C 1.40-33x, D 1.07-3.1x, F 3.6-161x, G 1.21-3.1x, H 1.39-2.6x.
  - If the stock is so small that a thread must get the free numbers that wait at another one: **F**. Gain over A 1.32-2.4x.
- use: the count of a thread swings by one or two around the size of a block: **B** (`haproxy-062`). Gain over A 4.1-282x, C 0.99-1.02x, D 1.00-1.01x, E 0.99-1.01x, F 3.1-141x, G 11-208x, H 1.05-1.34x.
  - If the stock is so small that a thread must get the free numbers that wait at another one: **F**. Gain over A 1.31-2.3x.
- use: some threads only take what others give back:
  - Compiled for plain x86-64: **D** (`jemalloc-021`). Gain over A 115x, B 1.84x, C 9.0x, E 0.94x, F 62x, G 1.67x, H 1.49x.
    - If the stock is so small that a thread must get the free numbers that wait at another one: **F**. Gain over A 1.84x.
  - Compiled with AVX-512 allowed: **E** (`jemalloc-021` + `jemalloc-048`). Gain over A 115x, B 1.84x, C 9.0x, D 1.11x, F 61x, G 1.46x, H 1.55x.
    - If the stock is so small that a thread must get the free numbers that wait at another one: **F**. Gain over A 1.89x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 1.14-2.4x.

## Notes

- See the path `slots-of-a-pool-for-all-threads` if each thread takes and returns one slot at a time and holds only a few.
- See the path `buffers-borrowed-by-several-threads` if the threads borrow buffers of several sizes.
- See the path `work-buffer-from-a-shared-table` if each job needs one buffer, only while it runs.
- See the path `spare-object-pool` if a new object can be made at any time, but that is dear.
- See the path `groups-on-a-shared-stack-of-free-nodes` if the question is how a group leaves the common stock.
- See the path `objects-kept-back-by-each-thread` if objects are taken in groups of up to 32.
- The atomic exchange in B and F needs a counter beside the head, or a number that came back in the meantime breaks the list.
- Empty the own list when a thread ends.
- H is for shared lists of whole blocks: a count that swings around the block size costs G a lock at nearly every number. The lists of C, D and E still hold a block after each exchange, so they need no second one.
- All threads ran on cores that share their last cache. Between cores that do not, handing over a number took several times as long in B, D, E, G and H.
- Not exactly the same result: within the choice of the number that is given out.
