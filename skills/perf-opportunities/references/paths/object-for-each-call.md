# Object for each call

Problem: Get memory for an object at the start of a call and give it back soon after.

Search words: free list, thread-local, escape analysis

## Versions

- **A**: the allocator of the system
- **B** `pcsx2-214`: the allocator of the system, with addresses that are multiples of 64
- **C**: the allocator of the system, with addresses that are multiples of 4,096
- **D** `haproxy-063`: what this card advises to remove: a pool of the program's own, with a lock for each size that all threads share
- **E** `seastar-044`: a list of free objects for each thread and each size, linked through the objects themselves; only an empty list leads to the slow way
- **F** `h2o-055`: the caller has the memory, for example on its stack. Not if the object can outlive the call or is too large for the stack.

## Go straight to

- use: one object at a time: **F** (`h2o-055`). Gain over A 19-24x, B 20-24x, C 20-24x, D 5.3-1354x, E 1.13-1.35x.
  - If the object can outlive the call or is too large for the stack: **E** (`seastar-044`). Gain over A 15-19x, B 15-19x, C 15-19x, D 4.0-1202x.
- use: about 1,000 objects of different sizes live at once: **E** (`seastar-044`). Gain over A 11-19x, D 2.1-127x.
- Anything else: **E** (`seastar-044`), the best over all measured cases without special needs. Gain over A 11-19x.

## Notes

- See the path `context-for-each-request` if the object owns several other objects.
- See the path `spare-object-pool` if the object is costly to make, not only to allocate.
- `haproxy-063` is the step from D back to A. With one thread D was faster than the allocator used here, with eight threads it was far slower.
- In E an object that is given back by another thread goes into the list of that thread. The memory is never given back to the system, and the list of a thread that ends is lost unless another thread takes it over.
