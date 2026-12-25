# Copies of objects with shapes

Problem: Copy objects whose fields are described by a shared shape (hidden class).

Search words: spread, per-thread, clone, inline cache

## Versions

- **A**: each name looked up in the source and set in the new object, which changes its shape at each step
- **B** `duckdb-094` + `v8-066`: the shape of the last object and the shape of its copy are remembered; if it is the same, all values are copied as one block
- **C** `v8-066`: a map from each shape to the shape of its copy, then one block copy
- **D** `v8-066` + `rocksdb-089`: the shape of the copy is kept in the shape itself, then one block copy

## Go straight to

- size: any: **C** (`v8-066`). Gain over A 2.0-12x, B 0.93-11x, D 0.90-1.11x. Slower than D in "3,000 shapes of 20 to 30 fields" (compiled with AVX-512).

## Notes

- Only for shapes with plain fields: a hidden field, or one that runs code when it is read, needs the slow way each time.
- What was decided for a shape must be dropped if the shape can change.
