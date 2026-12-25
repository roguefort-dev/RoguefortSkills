# Counts lowered through a structure

Problem: The last use of an object ends: lower the counts of its children and free all that reach zero.

Search words: reference count, release, destructor, garbage collection

## Versions

- **A**: a function that calls itself for each child, with separate calls that read count, type and size
- **B** `sqlite-014`: one loop with a stack of its own that lowers, tests and frees in one step
- **C** `esbuild-005`: a stack of its own, but lowering, testing and freeing stay separate calls
- **D** `sqlite-014` + `duckdb-116`: the one loop, which also prefetches the children that it puts on the stack

## Go straight to

- size: about 1,000 objects: **B** (`sqlite-014`). Gain over A 2.2-3.0x, C 1.32-2.2x, D 0.98-1.04x.
- size: tens of thousands of objects or more: **D** (`sqlite-014` + `duckdb-116`). Gain over A 1.61-2.7x, B 0.98-1.32x, C 1.07-1.63x.
- Anything else: **B** (`sqlite-014`), the best over all measured cases without special needs. Gain over A 1.34-3.0x.

## Notes

- A can overflow the call stack where the objects form a long chain.
