# Nested wrapper allocation

Problem: Build a chain of small objects in which each one wraps and owns the one before, then release it.

Search words: decorator, expression template, middleware, drop

## Versions

- **A**: an allocation for each object
- **B** `capnp-047`: the first object gets a block of 1 KB with room to spare; each later one takes its place from the block of the one it wraps. Takes more memory.
- **C** `speexdsp-052`: all objects lie on one scratch stack that was made at the start; release moves the top back. Not if memory is not always released in the reverse order of its use.

## Go straight to

- size: chains of one object; use: a chain is released before the next one is built: **C** (`speexdsp-052`). Gain over A 7.9-8.2x, B 8.0x.
  - If memory is not always released in the reverse order of its use: **A**. Gain over B 0.97-1.02x.
- size: chains of two objects or more; use: a chain is released before the next one is built: **C** (`speexdsp-052`). Gain over A 9.7-11x, B 1.96-3.0x.
  - If memory is not always released in the reverse order of its use: **B** (`capnp-047`). Gain over A 3.3-5.6x.
    - If memory is tight: **A**.
- size: chains of one object; use: many chains are alive at once, released in any order: **A**. Gain over B 2.1x.
- size: chains of two objects or more; use: many chains are alive at once, released in any order: **B** (`capnp-047`). Gain over A 1.64-3.6x.
  - If memory is tight: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In B a block is freed only when the outermost object that lies in it goes; an inner object cannot be taken out and kept.
- C needs a way out for a full stack; here it is an allocation as in A. Each thread needs a stack of its own.
