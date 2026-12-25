# Duplicate pairs under one parent

Problem: Drop repeated pairs of parent and child from a list in which all children of a parent stand together; the first of each stays, in order.

Search words: unique

## Versions

- **A**: a hash set of the library holds all pairs
- **B** `dolphin-125`: a hash set of its own holds all pairs, each packed into one 64-bit number
- **C** `harfbuzz-037`: a hash set of children only, emptied for each parent through a list of its filled places
- **D** `harfbuzz-037`: the same; for up to 12 children no set, the children kept so far are compared one by one
- **E** `meshopt-013`: an array over all children holds the number of the last parent that had this child. Not if the ids of the children are not small whole numbers with a known limit.

## Go straight to

- size: up to about 20,000 pairs; shape: lists of similar length: **E** (`meshopt-013`). Gain over A 3.8-10x, B 3.8-12x, C 1.30-3.0x, D 0.94-3.1x.
  - If the ids of the children are not small whole numbers with a known limit: **D** (`harfbuzz-037`). Gain over A 2.6-10x, B 1.89-11x, C 0.94-2.0x.
- size: a million pairs; shape: 1 to 6 children for each parent: **D** (`harfbuzz-037`). Gain over A 5.6-12x, B 5.5-8.7x, C 1.35-1.61x, E 1.39-1.57x.
- size: a million pairs; shape: 30 children or more for each parent: **C** (`harfbuzz-037`). Gain over A 3.8-4.4x, B 3.1-3.5x, D 0.98-1.07x, E 1.01-1.40x.
- shape: one parent has nearly all pairs: **E** (`meshopt-013`). Gain over A 3.2-9.4x, B 3.3-5.8x, C 2.8-4.2x, D 2.9-4.1x.
  - If the ids of the children are not small whole numbers with a known limit: **D** (`harfbuzz-037`). Gain over A 0.96-2.3x, B 1.01-1.49x, C 0.84-1.16x. Slower than C in "20000 edges, one list of nearly all, the rest short, ns per edge" (compiled with AVX-512).
- Anything else: **D** (`harfbuzz-037`), the best over all measured cases without special needs. Gain over A 0.96-12x.

## Notes

- Each parent may come only once. If its children stand at several places, only the sets of whole pairs are right.
- Store the number of the parent plus one in the array, so that 0 means "never".
- The mark for an empty place must not be a possible pair: in B the pair of the two largest 32-bit numbers would be lost.
