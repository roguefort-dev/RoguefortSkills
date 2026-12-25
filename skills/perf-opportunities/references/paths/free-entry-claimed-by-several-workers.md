# Free entry claimed by several workers

Problem: Several workers take tasks from a shared table; each task must be done exactly once.

Search words: fetch-add, cursor, compare-and-swap

## Versions

- **A**: each worker begins at the first entry and tries an atomic swap on every entry until one succeeds
- **B** `mimalloc-052`: each worker begins at another place
- **C** `mimalloc-052`: an entry is read first, and the swap is tried only if it looks free
- **D** `mimalloc-052`: another place for each worker and a read before the swap
- **E** `mimalloc-052` + `rocksdb-002`: the same, and a worker goes on behind the entry that it took last
- **F** `mimalloc-052` + `rocksdb-002` + `rocksdb-162`: the same, with a cache line for each entry. Takes more memory.
- **G**: one shared counter hands out the numbers in turn. Not if some entries are taken at the start or become free again while the workers search.
- **H** `ripgrep-047`: each worker takes its own share from a counter of its own, then helps the next ones. Not if some entries are taken at the start or become free again while the workers search.

## Go straight to

- use: tasks of some 20 ns: **H** (`ripgrep-047`). Gain over A 2.9-813x, B 1.91-155x, C 2.3-93x, D 0.92-93x, E 0.91-1.50x, F 1.01-2.7x, G 0.96-5.4x.
  - If some entries are taken at the start or become free again while the workers search: **E** (`mimalloc-052` + `rocksdb-002`). Gain over A 2.8-664x, B 1.65-146x, C 2.2-88x, D 1.01-88x, F 1.00-2.2x.
- use: tasks of about 1 us: **D** (`mimalloc-052`). Gain over A 1.01-6.3x, B 1.01-1.19x, C 1.00-1.37x, E 0.80-0.99x, F 0.80-1.05x, G 0.80-1.02x, H 0.80-0.98x. Slower than E in "1 threads, 512 entries, 1000 ns a task" (compiled for plain x86-64), F in "1 threads, 512 entries, 1000 ns a task" (compiled with AVX-512), G in "1 threads, 512 entries, 1000 ns a task" (compiled for plain x86-64), H in "1 threads, 512 entries, 1000 ns a task" (compiled with AVX-512).
- Anything else: **E** (`mimalloc-052` + `rocksdb-002`), the best over all measured cases without special needs. Gain over A 1.05-664x.

## Notes

- See the path `marks-set-by-one-or-many-workers` if the worker knows the item already and only has to claim it.
- The workers were on cores of one chiplet, eight of them on two. If few workers are spread over two chiplets or processors, F and G become much slower for short tasks; H and E stay ahead.
- Not exactly the same result: within the order: another worker can get another task.
