# Owners counted by their own thread

Problem: Take and drop references to objects that several threads may use.

Search words: biased reference counting, refcount, shared_ptr

## Versions

- **A**: one atomic counter in the object
- **B** `cpython-138`: two counters: a plain one for the thread that made the object, an atomic one for all others
- **C** `varnish-117`: objects that live for ever carry a mark and are not counted. Not if the shared objects do not live until the program ends.
- **D** `folly-134`: each thread adds and subtracts in its own list of numbers; the sum is made when all have stopped. Not if an object must be freed as soon as its last reference is dropped.
- **E** `abseil-112`: the count is read before a drop; if it is one, the atomic subtraction is left out
- **F** `netty-122`: two counters: the owner takes with a plain store, every drop is atomic
- **G**: a plain number. Not if other threads take references as well.
- **H**: a plain number that is read before a drop; if it is one, nothing is written back. Not if other threads take references as well.

## Go straight to

- use: objects are made and dropped, and no second reference is taken: **E** (`abseil-112`). Gain over A 3.5-3.9x, B 1.60-1.74x, C 3.5-3.9x, D 1.25-1.33x, F 3.5-3.8x, G 1.30x, H 1.09-1.12x.
- threads: 1; use: further references are taken and dropped: **D** (`folly-134`). Gain over A 7.9-10x, B 1.90-2.2x, C 1.50-10x, E 5.4-9.9x, F 4.1-5.4x, G 1.59-2.2x, H 1.58-2.5x.
  - If an object must be freed as soon as its last reference is dropped: **G**. Gain over A 4.6-5.0x, B 1.00-1.33x, C 0.78-4.9x, E 3.4-4.9x, F 2.2-3.4x, H 1.00-1.15x. Slower than C in "1 threads, 8 objects of all threads" (compiled for plain x86-64).
    - If other threads take references as well: **B** (`cpython-138`). Gain over A 3.7-4.7x, C 0.77-4.7x, E 2.6-4.6x, F 2.1-2.5x. Slower than C in "1 threads, 8 objects of all threads" (compiled for plain x86-64).
- threads: 4; use: each thread mostly takes references to objects of its own: **D** (`folly-134`). Gain over A 7.3-17x, B 2.1-8.8x, C 7.3-17x, E 5.1-17x, F 4.7-12x.
  - If an object must be freed as soon as its last reference is dropped: **B** (`cpython-138`). Gain over A 1.87-4.3x, C 1.88-4.3x, E 1.91-4.2x, F 1.38-2.4x.
- threads: 4; use: all threads use the same few objects: **D** (`folly-134`). Gain over A 88-98x, B 238-271x, C 1.51-1.70x, E 93-104x, F 275-292x.
  - If an object must be freed as soon as its last reference is dropped: **C** (`varnish-117`). Gain over A 58x, B 158-159x, E 61-62x, F 171-182x.
    - If the shared objects do not live until the program ends: **A**. Gain over B 2.7-2.8x, E 1.05-1.06x, F 3.0-3.1x.
- Anything else: **B** (`cpython-138`), the best over all measured cases without special needs. Gain over A 0.36-4.7x. Slower than A in "4 threads, 8 objects of all threads" (compiled with AVX-512).

## Notes

- See the path `counters-of-many-objects` if the counters are statistics and no object is freed by them.
- See the path `object-shared-by-all-calls` if the object surely outlives all calls.
- The counter of the owner (`cpython-138`) needs a rule for the end: if another thread drops the last reference, nothing is freed until the owner has joined its part with the shared part.
- E is wrong if a weak reference can bring the object back while its count is one. Its read needs acquire order, so that the writes of former owners are seen.
- In E and H a dead object keeps the count one, since nothing is written back. For objects that are never lent this store is a good part of the work, so E can run faster than the plain number of G.
- Not exactly the same result: within the moment an object is freed: with D it is known only at the end, with B perhaps only when the owner looks again.
