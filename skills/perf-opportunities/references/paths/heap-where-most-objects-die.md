# Heap where most objects die

Problem: Hand out memory for objects of different sizes and take back what is no longer reachable, in a heap of fixed size.

Search words: compaction, mark-sweep, fragmentation, allocator

## Versions

- **A**: dead objects go to a list of free pieces, which is searched from the front for each new object
- **B** `duckdb-079`: the free pieces are used one after the other; a pointer is raised inside the current one
- **C** `duckdb-079` + `luajit-020`: the same, and the meaning of the mark is swapped in each round, so that no mark is cleared
- **D** `croaring-018`: what lives is slid together at one end; new objects raise one pointer. Not if the address of an object must not change.
- **E** `wasmtime-013`: what lives is copied to the other half of the heap; dead objects are never touched. Not if the address of an object must not change.

## Go straight to

- rate: about 1 in 100 objects is alive at a cleaning: **E** (`wasmtime-013`). Gain over A 1.17-1.37x, B 1.09-1.14x, C 1.11-1.13x, D 1.30-1.37x.
  - If the address of an object must not change: **B** (`duckdb-079`). Gain over A 1.06-1.22x, C 0.99-1.01x.
- rate: about 10 in 100 objects are alive at a cleaning: **B** (`duckdb-079`). Gain over A 1.48-15x, C 1.01-1.05x, D 1.15-1.23x, E 0.96-0.99x.
- rate: about a third is alive at a cleaning: **B** (`duckdb-079`). Gain over A 2.0-39x, C 0.89-1.06x, D 1.06-1.17x, E 1.10-1.17x. Slower than C in "8 MB, about a third alive, per object made" (compiled for plain x86-64).
- Anything else: **B** (`duckdb-079`), the best over all measured cases without special needs. Gain over A 1.06-39x.

## Notes

- See the path `unreachable-objects-of-a-compiler` if the objects belong to one compilation and may all go at its end.
- All versions have the same memory. E can use only half of it at a time: it has to clean more often, and it is full as soon as the living need more than this half.
- B and C leave a piece behind if the next object does not fit, until the next cleaning.
- A, B and C can be out of room although enough is free, if it is free in small pieces. D and E can not.
