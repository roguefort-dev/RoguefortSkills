# Unreachable objects of a compiler

Problem: Hold many small linked objects of a program that is being compiled, and get rid of those that nothing reaches any more.

Search words: arena, bump allocator, garbage collection, dead code, ir

## Versions

- **A**: each object is allocated alone and hung into a list of its owner; the clean-up marks what is reached and frees the rest of the list
- **B** `mesa-106`: slabs of 32 KB for each size; the clean-up marks what is reached, and unmarked slots go back to the free list
- **C** `wasmtime-013`: a pointer is raised in blocks; the clean-up copies the living objects to new blocks and gives back the old ones. Not if someone outside keeps addresses of objects that cannot be changed.
- **D** `duckdb-079`: a pointer is raised in blocks; nothing is freed before the end, and there is no clean-up. Takes more memory.

## Go straight to

- size: 2,000 to 100,000 objects of 32 to 96 bytes: **D** (`duckdb-079`). Gain over A 3.7-13x, B 1.80-5.9x, C 1.87-8.0x.
  - If memory is tight: **B** (`mesa-106`). Gain over A 2.0-2.9x, C 1.04-1.41x.
- size: 100,000 objects; use: the memory counts more than the time (fewest bytes): **B** (`mesa-106`). Gain over A 1.54-1.63x, C 1.42-1.92x, D 2.6-7.7x.
- size: 2,000 objects; use: the memory counts more than the time (fewest bytes): **A**. Gain over B 1.12-1.32x, C 1.32-1.49x, D 1.12-1.32x.

## Notes

- See the path `heap-where-most-objects-die` if the memory has a fixed size.
- See the path `small-objects-from-a-block` if nothing is freed before the end.
- D took about 48 bytes for each object that was ever made, however few of them live; at 100,000 objects this was up to 7.7 times the memory of B.
- B, C and A need to find every reference. One that is forgotten leads to an object that is gone.
- Objects that own something outside (files, other memory) must be closed by hand in C and D.
- The blocks of B, C and D are kept by the program from one run to the next, as a compiler does it for many functions.
- The memory of A was counted without what the allocator adds to each block. B takes at least one slab of 32 KB for each size of object.
