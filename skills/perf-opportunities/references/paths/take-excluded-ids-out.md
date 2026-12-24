# Take excluded ids out

Problem: Copy a sorted list of ids without those of a second sorted list.

## Versions

- **A**: a search in the excluded ids for each id
- **B** `kafka-011`: one walk through both lists
- **C** `kafka-011`: one walk without branches. Not if the full list may hold an id twice.
- **D** `croaring-003`: doubled steps to each excluded id, the run between copied. Not if the full list may hold an id twice.
- **E**: a binary search for each excluded id, copy the run between. Not if the full list may hold an id twice.
- **F** `croaring-060`: blocks of 8 compared all with all. Not if the full list may hold an id twice. Needs AVX2.
- **G**: a bitset of the excluded ids

## Go straight to

- hits: about one id in 60 excluded, or more: **F** (`croaring-060`). Gain over A 9.8-46x, B 1.80-8.2x, C 3.3-7.3x, D 0.78-11x, E 1.75-39x, G 1.41-2.9x. Slower than D in "50000 ids, 781 excluded" (compiled with AVX-512).
  - If the full list may hold an id twice: **G**. Gain over A 6.1-23x, B 1.06-3.6x.
- hits: fewer ids excluded, or none: **D** (`croaring-003`). Gain over A 2.9-49x, B 4.2-24x, C 0.97-26x, E 0.98-2.4x, F 0.99-11x, G 0.98-10x.
  - If the full list may hold an id twice: **G**. Gain over A 1.10-13x, B 0.93-25x.
- Anything else: **G**, the best over all measured cases without special needs.

## Notes

- See the path `intersect-two-sorted-lists` if the ids that stand in both lists are wanted.
- C, D, E and F can keep the second copy of an excluded id.
- C, F and G write before they know whether an id stays: make room for the whole list.
- The bitset (G) spans all numbers from the first to the last excluded id: far apart, they take much memory.
