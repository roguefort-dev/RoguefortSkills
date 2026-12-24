# Take excluded ids out

Problem: Copy a sorted list of ids without those of a second sorted list.

## Versions

- **A**: a search in the excluded ids for each id
- **B** `kafka-011`: one walk through both lists
- **C** `kafka-011`: one walk without branches
- **D** `croaring-003`: jump to each excluded id, copy the run between
- **E**: a binary search for each excluded id, copy the run between
- **F** `croaring-060`: blocks of 8 compared all with all. Needs AVX2.
- **G**: a bitset of the excluded ids

## Go straight to

- hits: about one id in 60 excluded, or more: **F** (`croaring-060`). Gain over A 9.8-46x, B 1.80-8.2x, C 3.3-7.3x, D 0.78-11x, E 1.75-39x, G 1.41-2.9x. Slower than D in "50000 ids, 781 excluded" (compiled with AVX-512).
  - On a processor without AVX2: **G**. Gain over A 6.1-22x, B 1.06-3.4x, C 2.1-2.6x, D 0.48-4.4x, E 1.08-20x. Slower than D in "50000 ids, 781 excluded" (compiled for plain x86-64).
- hits: fewer ids excluded, or none: **D** (`croaring-003`). Gain over A 2.9-49x, B 4.2-24x, C 0.97-26x, E 0.98-2.4x, F 0.99-11x, G 0.98-10x.
- Anything else: **D** (`croaring-003`), the best over all measured cases without special needs.

## Notes

- See the path `intersect-two-sorted-lists` if the ids that stand in both lists are wanted.
