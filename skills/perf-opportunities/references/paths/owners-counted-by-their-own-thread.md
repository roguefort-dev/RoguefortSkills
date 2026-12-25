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

## Go straight to

- threads: 1: **D** (`folly-134`). Gain over A 6.1-10x, B 1.71-2.2x, C 1.50-10x, E 4.3-10x, F 4.2-5.3x, G 1.48-2.2x.
  - If an object must be freed as soon as its last reference is dropped: **B** (`cpython-138`). Gain over A 3.5-4.7x, C 0.77-4.7x, E 2.4-4.6x, F 2.1-2.5x, G 0.87-1.00x. Slower than C in "1 threads, 8 objects of all threads" (compiled for plain x86-64), G in "1 threads, made, lent once and dropped" (compiled for plain x86-64).
- threads: 4; use: each thread mostly uses objects of its own: **D** (`folly-134`). Gain over A 2.8-9.5x, B 1.38-5.7x, C 2.9-9.7x, E 2.1-9.3x, F 2.1-8.3x.
  - If an object must be freed as soon as its last reference is dropped: **B** (`cpython-138`). Gain over A 1.65-2.3x, C 1.70-2.4x, E 1.42-2.3x, F 1.37-1.55x.
- threads: 4; use: all threads use the same few objects: **D** (`folly-134`). Gain over A 39-50x, B 85-114x, C 1.51-1.92x, E 41-52x, F 78-102x.
  - If an object must be freed as soon as its last reference is dropped: **C** (`varnish-117`). Gain over A 26x, B 56-59x, E 27x, F 52-53x.
    - If the shared objects do not live until the program ends: **A**. Gain over B 2.2-2.3x, E 1.04x, F 2.0x.
- Anything else: **B** (`cpython-138`), the best over all measured cases without special needs. Gain over A 0.44-4.7x. Slower than A in "4 threads, 8 objects of all threads" (compiled with AVX-512).

## Notes

- See the path `counters-of-many-objects` if the counters are statistics and no object is freed by them.
- See the path `object-shared-by-all-calls` if the object surely outlives all calls.
- The counter of the owner (`cpython-138`) needs a rule for the end: if another thread drops the last reference, nothing is freed until the owner has joined its part with the shared part.
- Not exactly the same result: within the moment an object is freed: with D it is known only at the end.
