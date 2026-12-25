# Size of each object in a heap

Problem: Walk through a heap from object to object: the size of each one is needed to find the next.

Search words: heap walk, garbage collector, class pointer, sweep

## Versions

- **A**: the object points to the table of its type, that to a description, and for an array that to the description of the element
- **B** `jemalloc-028`: the answer (the size, or the size of an element and a mark for arrays) is copied into the table of the type, to which the object points
- **C** `nginx-039`: the answer stands in the upper 16 bits of the pointer in the object. Not if the first word of an object must stay a plain pointer.
- **D** `duckdb-001`: the object holds a number for its type, and the answers stand in one dense array. Not if the first word of an object must stay a plain pointer.

## Go straight to

- size: any: **C** (`nginx-039`). Gain over A 1.54-4.6x, B 1.21-2.2x, D 1.32-1.59x.
  - If the first word of an object must stay a plain pointer: **B** (`jemalloc-028`). Gain over A 1.22-2.1x.

## Notes

- In C the answer must fit into 16 bits and an address into 48, and the pointer must be masked before each use.
- In B, C and D the answer is a copy: it must not change while objects of the type exist, or all copies must change with it.
- Measured with 12 and 5,000 types, in heaps of 800 KB and 64 MB, one object in five an array.
