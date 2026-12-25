# Small objects from threads

Problem: Several threads take many small objects at the same time, and all are given up together.

Search words: arena, thread-local, bump allocator, per-thread, contention

## Versions

- **A**: one pool with one lock, taken for each object
- **B**: one pool; each object moves its end by an atomic addition
- **C**: the general allocator, each object freed on its own
- **D** `tantivy-083`: an atomic addition gives each object a number, and the number tells its block and its place there. Not if an object can be larger than 64 bytes, or more than half a million can be taken.
- **E** `mold-064`: each thread takes a block of 4 KB from the pool and cuts its objects out of it
- **F** `mold-064`: the same with blocks of 64 KB

## Go straight to

- threads: one: **E** (`mold-064`). Gain over A 2.3-2.4x, B 1.69-1.73x, C 21-28x, D 2.1-2.2x, F 0.98-1.02x.
- threads: 4 or 8: **F** (`mold-064`). Gain over A 80-135x, B 26-34x, C 10-53x, D 29-34x, E 1.36-1.56x.
- Anything else: **F** (`mold-064`), the best over all measured cases without special needs. Gain over A 2.3-135x.

## Notes

- See the path `pool-that-grows-for-many-threads` for the pool that hands out the blocks.
- See the path `small-objects-from-a-block` if only one thread takes objects.
- All but C can only give up all objects together.
- In E and F an object larger than a quarter of a block goes straight to the pool. Half a block for each thread is unused at the end on average.
- The pool was one piece of memory that had been touched before. What it costs to grow is on the other page.
