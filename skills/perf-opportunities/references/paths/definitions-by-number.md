# Definitions by number

Problem: Keep one record for each value of a program (kind, type, two numbers) and find it by the number of the value.

Search words: arena, struct of arrays, ssa, packed

## Versions

- **A**: 16 bytes: four fields of 32 bits
- **B** `haproxy-050`: 10 bytes without padding: kind and type share 16 bits, the numbers lie unaligned. Needs a storage order of its own. Not if kind and type can need more than 14 to 16 bits.
- **C** `haproxy-050`: 12 bytes: the numbers first, then the type in 16 and the kind in 8 bits. Needs a storage order of its own. Not if kind and type can need more than 14 to 16 bits.
- **D** `sqlite-054`: kind and type in an array of their own, the two numbers in another. Needs a storage order of its own. Not if kind and type can need more than 14 to 16 bits.

## Go straight to

- use: only the small fields of any definition are read: **D** (`sqlite-054`). Gain over A 0.95-2.6x, B 1.07-2.8x, C 1.01-2.2x.
  - If the storage order is given: **A**.
- use: several fields of a definition are read or changed: **A**. Gain over B 0.85-1.35x, C 0.80-1.26x, D 0.81-2.7x. Slower than B in "3000000 definitions, aliases followed to a number, per question" (compiled with AVX-512), C in "60000 definitions, all in order" (compiled for plain x86-64), D in "60000 definitions, all in order" (compiled with AVX-512). The versions are close together, and which one wins depends on the compiler.
- use: the list is written from its begin to its end: **A**. Gain over B 0.98-1.56x, C 1.08-1.77x, D 1.56-2.6x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- B holds a type of up to 14 bits and a kind of 2 bits; C and D hold 16 and 8 bits. Test it when a record is made.
- No version pays by its smaller size alone until the list outgrows a cache.
- Reserve the room before you fill a new list: one that grows from nothing took 2 to 10 times as long, mostly for memory.
