# Copy of a whole hash table

Problem: Copy a whole open-addressing hash table.

Search words: clone, memcpy, rehash

## Versions

- **A**: every entry is inserted into an empty table that grows on the way
- **B** `clickhouse-002`: the new table gets its final size first, then every entry is inserted
- **C** `hashbrown-020`: final size first, then an insert without a test for equal keys, room or deleted marks
- **D** `hashbrown-006`: the control bytes and all slots are copied as memory. Not if an entry has to be copied by its own code.
- **E** `hashbrown-006`: the control bytes are copied as memory, filled slots one by one to the same places
- **F** `hashbrown-052` + `hashbrown-006`: both are copied as memory into an old copy that is no longer needed. Not if there is no old copy of the same size to write into. Not if an entry has to be copied by its own code.

## Go straight to

- size: up to about 1,000 entries: **F** (`hashbrown-052` + `hashbrown-006`). Gain over A 9.4-64x, B 4.4-30x, C 2.9-24x, D 1.08-5.1x, E 1.02-5.3x.
  - If there is no old copy of the same size to write into:
    - Compiled for plain x86-64: **D** (`hashbrown-006`). Gain over A 2.9-43x, B 1.33-22x, C 0.90-16x, E 0.82-1.86x. Slower than E in "800 entries of 64 bytes, as many deleted before" (compiled for plain x86-64).
      - If an entry has to be copied by its own code: **E** (`hashbrown-006`). Gain over A 3.5-23x, B 1.62-12x, C 1.09-8.7x.
    - Compiled with AVX-512 allowed: **E** (`hashbrown-006`). Gain over A 3.5-29x, B 1.48-13x, C 0.98-11x, D 0.64-1.12x. Slower than D in "800 entries of 16 bytes" (compiled with AVX-512).
- size: 50,000 entries or more: **F** (`hashbrown-052` + `hashbrown-006`). Gain over A 13-94x, B 5.4-34x, C 4.8-27x, D 3.7-9.0x, E 3.2-8.9x.
  - If there is no old copy of the same size to write into: **E** (`hashbrown-006`). Gain over A 3.3-24x, B 1.45-4.2x, C 1.25-3.4x, D 0.92-2.3x.
- Anything else: **E** (`hashbrown-006`), the best over all measured cases without special needs. Gain over A 3.3-29x.

## Notes

- A copy of the memory also takes over the marks of deleted entries.
