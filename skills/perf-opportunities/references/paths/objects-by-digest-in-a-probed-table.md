# Objects by digest in a probed table

Problem: Find an object by its 160-bit digest in a hash table with open addressing.

Search words: linear probing, content hash, git, cache line

## Versions

- **A**: a slot holds only the place of the object; each step reads the object and compares the digest
- **B** `pcsx2-288`: the same, and an object that is found changes places with the one in the first slot of the search. Not if several threads look up at the same time.
- **C** `abseil-081`: 7 bits of the digest of each slot lie in an array of their own, and 16 of them are compared at once
- **D** `rocksdb-135`: 4 bytes of the digest lie beside the place in the slot; the search stays in one line of 64 bytes before it goes on
- **E**: 8 bytes of the digest lie beside the place in the slot and are compared first. Takes more memory.
- **F** `pcsx2-288`: the same, and an object that is found changes places with the one in the first slot of the search. Not if several threads look up at the same time. Takes more memory.

## Go straight to

- hits: all objects are asked alike: **C** (`abseil-081`). Gain over A 1.10-2.8x, B 1.10-2.6x, D 1.57-2.9x, E 1.09-1.88x, F 1.10-1.77x.
- hits: most questions are for 1 object in 100: **B** (`pcsx2-288`). Gain over A 1.38-4.9x, C 0.85-2.2x, D 1.87-3.6x, E 1.26-3.5x, F 0.74-1.27x. Slower than C in "14700 objects in 16384 slots, 1% asked most" (compiled for plain x86-64), F in "14700 objects in 16384 slots, 1% asked most" (compiled for plain x86-64).
  - If several threads look up at the same time: **C** (`abseil-081`). Gain over A 1.11-2.9x, D 1.51-2.9x, E 1.02-2.1x.
- Anything else: **C** (`abseil-081`), the best over all measured cases without special needs. Gain over A 1.10-2.9x.

## Notes

- See the path `objects-by-digest-in-chains` if the table has chains.
- The digest is used as the hash. That is safe only if nobody can choose digests freely.
- B and F gain most if the objects that are asked most were put in last: those lie farthest from their first slot.
- Every version needs at least one empty slot in the table, or the search for an unknown digest never ends.
