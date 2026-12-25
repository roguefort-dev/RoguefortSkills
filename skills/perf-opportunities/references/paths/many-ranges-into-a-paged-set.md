# Many ranges into a paged set

Problem: Add many ranges of ids, which may overlap, to a set that is stored as pages of 512 bits.

Search words: range fill, union, interval

## Versions

- **A**: every id of every range is added, each with a search for its page
- **B**: every id is added, but only those behind the end of all ranges before. Not if the ranges do not come in the order of their starts.
- **C** `dolphin-286`: for each page a mask for the first and the last word, and whole words between them
- **D** `dolphin-286`: masks and whole words, only for the ids behind the end of all ranges before. Not if the ranges do not come in the order of their starts.
- **E** `kafka-011` + `dolphin-286`: ranges that touch or overlap are joined first; then masks and whole words for each joined range. Not if the ranges do not come in the order of their starts.
- **F** `dolphin-286`: no pages: one bit for each possible id, filled with masks and whole words. Not if the ids have no small known upper bound.

## Go straight to

- shape: ranges that seldom overlap: **F** (`dolphin-286`). Gain over A 14-676x, B 14-541x, C 2.9-4.7x, D 2.6-4.9x, E 2.3-5.2x.
  - If the ids have no small known upper bound:
    - Compiled for plain x86-64: **D** (`dolphin-286`). Gain over A 2.9-213x, B 2.9-164x, C 0.86-1.49x, E 0.95-1.10x. Slower than C in "200 ranges of up to 6 ids, ns per range" (compiled for plain x86-64).
      - If the ranges do not come in the order of their starts: **C** (`dolphin-286`). Gain over A 3.3-143x.
    - Compiled with AVX-512 allowed: **E** (`kafka-011` + `dolphin-286`). Gain over A 2.8-228x, B 3.0-187x, C 0.84-1.64x, D 0.94-1.29x. Slower than C in "200 ranges of up to 6 ids, ns per range" (compiled with AVX-512).
      - If the ranges do not come in the order of their starts: **C** (`dolphin-286`). Gain over A 3.3-139x.
- shape: ranges that cover nearly the same ids again and again: **E** (`kafka-011` + `dolphin-286`). Gain over A 5071-118905x, B 106-117x, C 42-579x, D 1.99-6.7x, F 9.9-31x.
  - If the ranges do not come in the order of their starts: **F** (`dolphin-286`). Gain over A 507-3839x, C 4.0-19x.
    - If the ids have no small known upper bound: **C** (`dolphin-286`). Gain over A 121-243x.
- Anything else: **C** (`dolphin-286`), the best over all measured cases without special needs. Gain over A 3.3-243x.

## Notes

- See the path `ranges-and-rising-ids-into-a-paged-set` if single ids are added.
- The end of a range plus one must not pass the largest number: treat a range that ends there apart. The version that joins ranges starts with the first one: test for an empty list.
