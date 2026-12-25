# Mark set by many threads

Problem: Several threads write the number of the present round into an entry at each hit, and mostly it stands there already.

Search words: false sharing, test before set, epoch, contention

## Versions

- **A**: the number is written at each hit
- **B** `haproxy-108`: the entry is read first and written only if it holds another number
- **C** `libuv-044`: the same, but the write is an atomic exchange, which also gives back what stood there before

## Go straight to

- threads: one: **A**. Gain over B 0.99-1.20x, C 1.05-1.27x.
- threads: several; rate: the entry mostly holds the number already: **B** (`haproxy-108`). Gain over A 2.6-18x, C 0.97-2.2x.
- threads: several; rate: the number is another one each time: **A**. Gain over B 0.98-1.02x, C 1.34-1.80x.
- Anything else: **B** (`haproxy-108`), the best over all measured cases without special needs. Gain over A 0.83-18x. Slower than A in "mark on a hit, 1 threads, 1,024 entries, new round after 20,000 hits" (compiled for plain x86-64).

## Notes

- See the path `small-records-shared-by-threads` if the largest number has to be kept.
- See the path `count-from-many-threads` if hits are counted.
- See the path `stores-of-young-objects-into-old-ones` if a store of a reference decides whether a mark is needed.
- See the path `uses-noted-by-many-readers` if the mark tells which entries of a cache were used.
- Only C tells exactly one thread that it was the first. A and B cannot tell this.
- When a new round began every 20,000 hits, the times of B and C with 8 threads differed by 10 to 80% between two runs.
