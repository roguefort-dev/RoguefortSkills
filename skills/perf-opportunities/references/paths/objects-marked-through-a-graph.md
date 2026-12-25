# Objects marked through a graph

Problem: Starting from a few roots, mark every object that can be reached through references, as a garbage collector does.

Search words: cache miss, mark stack, garbage collection

## Versions

- **A**: the mark is a bit in the head of the object; all marks are cleared, then a stack of objects is worked off
- **B** `luajit-020`: the same, but the meaning of the bit is swapped for each round, so nothing is cleared. Not if an object that was not reached can stay alive with its old mark.
- **C**: the marks are bits in a table beside the objects; a plain stack
- **D** `duckdb-116`: bits beside the objects; what comes from the stack is prefetched and waits in a ring of eight places before it is opened
- **E** `golang-127`: bits beside the objects; objects without references have blocks of their own, and are marked but never opened. Not if it is not known, when an object gets its memory, whether it can hold references.
- **F** `golang-127` + `rocksdb-134`: the same, and an object is prefetched when it is put on the stack. Not if it is not known, when an object gets its memory, whether it can hold references.
- **G** `golang-127` + `duckdb-116`: blocks of their own for objects without references, and the ring of eight prefetched objects. Not if it is not known, when an object gets its memory, whether it can hold references.

## Go straight to

- size: a few thousand objects, which fit into the cache: **A**. Gain over B 1.04-1.05x, C 1.20-1.23x, D 1.02-1.04x, E 1.09-1.11x, F 0.98-1.01x, G 0.99-1.02x.
- size: a million objects, far more than the cache holds: **G** (`golang-127` + `duckdb-116`). Gain over A 2.3-2.5x, B 2.3-2.5x, C 3.3-3.5x, D 1.13-1.18x, E 2.3-2.6x, F 1.98-2.1x.
  - If it is not known, when an object gets its memory, whether it can hold references: **D** (`duckdb-116`). Gain over A 2.1x, B 2.1x, C 2.9-3.0x.
- Anything else: **D** (`duckdb-116`), the best over all measured cases without special needs. Gain over A 0.96-2.1x.

## Notes

- See the path `items-reached-from-roots` if the records have small numbers and one step reads little besides the list of references.
- See the path `table-rows-found-then-added` if all row numbers are known before the rows are read.
- D and G visit the objects in another order. The set of marked objects is the same.
- With B, every object that was not reached must be freed or repainted before the next round, and new objects get the present colour.
