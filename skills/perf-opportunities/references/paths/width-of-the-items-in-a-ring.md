# Width of the items in a ring

Problem: Pass the addresses of objects from one step to the next through a ring.

Search words: spsc, pointer compression, index, fifo, handle

## Versions

- **A**: the ring holds addresses of 8 bytes
- **B** `seastar-040`: it holds the distance to the start of the region, divided by 64, in 4 bytes. Not if the objects lie in several regions, or not at multiples of 64 bytes.
- **C** `seastar-040`: it holds the number of the object in 2 bytes. Not if there are more than 65,536 objects, or they differ in size. Not if the objects lie in several regions, or not at multiples of 64 bytes.

## Go straight to

- threads: two; size: a ring of tens of thousands of items, which the first cache cannot hold: **C** (`seastar-040`). Gain over A 2.4-6.8x, B 1.19-3.0x.
  - If there are more than 65,536 objects, or they differ in size: **B** (`seastar-040`). Gain over A 1.45-2.7x.
    - If the objects lie in several regions, or not at multiples of 64 bytes: **A**.
- threads: two; size: a ring of about a thousand items; use: items are passed one by one: **A**. Gain over B 1.39-1.48x, C 0.96-1.01x.
- threads: two; size: a ring of about a thousand items; use: items are passed in groups of 8 or more:
  - Compiled for plain x86-64: **A**. Gain over B 0.93-1.46x, C 0.77-1.56x. Slower than C in "two threads, ring of 1,024, groups of 8" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B** (`seastar-040`). Gain over A 1.50-2.9x, C 0.91-0.98x.
    - If the objects lie in several regions, or not at multiples of 64 bytes: **A**.
- threads: one, which puts and takes in turn; use: items are passed one by one: **A**. Gain over B 1.24-1.50x, C 1.23-1.51x.
- threads: one, which puts and takes in turn; use: items are passed in groups of 8 or more: **B** (`seastar-040`). Gain over A 0.75-3.2x, C 0.84-1.34x. Slower than A in "one thread, ring of 1,024, groups of 64" (compiled for plain x86-64), C in "one thread, ring of 65,536, groups of 64" (compiled with AVX-512).
  - If the objects lie in several regions, or not at multiples of 64 bytes: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `short-references-to-objects` if the addresses stand in the nodes of a tree.
- Both sides here want addresses, so each item is converted twice. If a side can work with the number itself, that part falls away.
- The compiler can turn the conversion of a whole group into vector code. Items passed one by one gained only between two threads with a large ring.
- The number needs a shift, so the size of an object must be a power of two; else it needs a multiplication, and a division on the way in.
