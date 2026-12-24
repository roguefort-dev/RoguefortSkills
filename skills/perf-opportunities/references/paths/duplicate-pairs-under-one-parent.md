# Duplicate pairs under one parent

Problem: Drop repeated pairs of parent and child from a list in which all children of a parent stand together; the first of each stays, in order.

## Versions

- **A**: a hash set of the library holds all pairs
- **B** `dolphin-125`: a hash set of its own holds all pairs, each packed into one 64-bit number
- **C** `harfbuzz-037`: a hash set of children only, emptied for each parent through a list of its filled places
- **D** `harfbuzz-037`: the same; for up to 12 children no set, the children kept so far are compared one by one
- **E** `meshopt-013`: an array over all children holds the number of the last parent that had this child. Not if the ids of the children are not small whole numbers with a known limit.

## Go straight to

- size: up to about 20,000 pairs; shape: lists of similar length: **E** (`meshopt-013`). Gain over A 5.1-18x, B 3.8-11x, C 1.23-3.2x, D 0.90-3.1x. Slower than D in "20000 edges, lists of 1 to 6, half repeated, ns per edge" (compiled with AVX-512).
  - If the ids of the children are not small whole numbers with a known limit: **D** (`harfbuzz-037`). Gain over A 4.4-15x, B 2.1-11x, C 0.91-2.3x.
- size: a million pairs; shape: 1 to 6 children for each parent: **D** (`harfbuzz-037`). Gain over A 7.6-15x, B 5.6-8.8x, C 1.36-1.61x, E 1.40-1.57x.
- size: a million pairs; shape: 30 children or more for each parent: **D** (`harfbuzz-037`). Gain over A 5.7-7.1x, B 3.0-3.6x, C 1.00-1.02x, E 0.99-1.36x.
- shape: one parent has nearly all pairs: **E** (`meshopt-013`). Gain over A 5.0-17x, B 2.7-6.5x, C 2.6-4.6x, D 2.5-4.0x.
  - If the ids of the children are not small whole numbers with a known limit: **D** (`harfbuzz-037`). Gain over A 1.52-4.1x, B 1.07-1.70x, C 1.01-1.18x.
- Anything else: **D** (`harfbuzz-037`), the best over all measured cases without special needs.

## Notes

- Each parent may come only once. If its children stand at several places, only the sets of whole pairs are right.
- Store the number of the parent plus one in the array, so that 0 means "never".
- The mark for an empty place must not be a possible pair: in B the pair of the two largest 32-bit numbers would be lost.
