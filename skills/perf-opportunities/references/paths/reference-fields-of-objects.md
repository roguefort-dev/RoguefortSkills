# Reference fields of objects

Problem: A pass over many objects must find which fields of each object are references.

Search words: pointer bitmap, gc, tracing

## Versions

- **A**: the description of the type is looked up in a hash table for each object
- **B** `wasmtime-067`: a bitmap in the header of the object marks its references; a flag there sends objects with too many fields to the description. Needs a storage order of its own.
- **C** `duckdb-001`: types have small numbers, and an array holds the list of reference fields for each one
- **D** `duckdb-001` + `tokio-004`: the same array with a bitmap for each type, whose set bits are walked

## Go straight to

- size: any: **B** (`wasmtime-067`). Gain over A 1.20-2.5x, C 1.06-1.55x, D 1.03-1.60x.
  - If the storage order is given: **C** (`duckdb-001`). Gain over A 1.08-2.1x, D 0.87-1.16x. Slower than D in "3000 types, 2000 objects, 91% reached and marked, per object reached" (compiled with AVX-512).

## Notes

- The bitmap of B had 30 places in a header word that was free. An object with more fields goes the way of C.
- D holds types of up to 64 fields. A type with more needs the list.
- The hash of A was cheap already. A slower one makes A worse.
