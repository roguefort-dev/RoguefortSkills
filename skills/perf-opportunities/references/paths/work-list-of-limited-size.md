# Work list of limited size

Problem: Mark all objects of a heap that can be reached, with a list of objects whose children are still to be visited.

Search words: mark stack, depth-first, tracing, worklist

## Versions

- **A**: the list has 1,024 places; an object that finds no place is only marked, and afterwards passes over the whole heap look for such objects
- **B**: the list has a place for every object of the heap. Takes more memory.
- **C** `dotnet-206`: before each run the list grows to a place for 16 objects of the heap, or to twice the size if the last run had overflowed. Takes more memory.
- **D** `redis-025`: the list doubles when it is full. Not if no memory may be asked for while the marking runs.
- **E** `seastar-002`: the list is a chain of blocks of 1,024 places. Not if no memory may be asked for while the marking runs.

## Go straight to

- shape: references go near, anywhere, or from a few very wide objects; use: time counts: **A**. Gain over B 0.91-1.21x, C 0.91-1.20x, D 0.88-1.18x, E 0.89-1.21x. Slower than D in "20000 objects, references with a few wide ones" (compiled with AVX-512), E in "20000 objects, references with a few wide ones" (compiled with AVX-512).
- shape: a list of large blocks, each of which names the block before it after its 1,500 other references; use: time counts: **C** (`dotnet-206`). Gain over A 1.78-3.1x, B 0.99-1.03x, D 0.99-1.27x, E 0.99-1.41x.
  - If memory is tight: **D** (`redis-025`). Gain over A 1.77-2.5x, E 0.99-1.11x.
    - If no memory may be asked for while the marking runs: **A**.
- use: the memory of the list counts (fewest KB): **A**. Gain over B 20-977x, C 2.4-244x, D 4.0-256x, E 3.0-183x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Each pass over the heap reads the marks of all objects. One or two passes were enough for most heaps, but the list of large blocks needed one for each block, 11 and 40. Hostile or unlucky data can need far more.
- C grows only between runs: the first runs on such a list of blocks still overflowed.
- Keep the pass over the heap as a way out for the case that no memory can be had.
