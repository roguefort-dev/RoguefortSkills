# Pointers followed and also computed with

Problem: A loop loads two or four pointers at once, stores each one plus a fixed distance, and also reads the object behind each.

Search words: simd, movq, pextrq, extract

## Versions

- **A**: two pointers are loaded as a vector; the sum is made and stored with it, then each pointer is taken out
- **B** `dpdk-083`: the vector is loaded for the sum, and each pointer is loaded once more by itself into an ordinary register
- **C** `dpdk-083`: no vector: each pointer is loaded, added to and stored by itself
- **D**: as A with four pointers at once. Needs AVX2.

## Go straight to

- size: the objects lie in the first cache: **B** (`dpdk-083`). Gain over A 0.98-1.16x, C 1.10-1.18x, D 0.96-0.97x.
- size: the objects take some MB: **A**. Gain over B 0.98-0.99x, C 1.01x, D 0.97-0.98x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `pointers-loaded-through-a-vector` if the pointers are only followed.
- The second load in B comes from the same place, so nobody may change the list between the two.
- The versions take two or four pointers at a time; the rest of the list needs a loop of its own.
