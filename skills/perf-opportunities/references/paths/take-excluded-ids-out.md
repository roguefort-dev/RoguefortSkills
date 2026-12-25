# Take excluded ids out

Problem: Copy a sorted list of ids without those of a second sorted list.

Search words: set difference, galloping, anti-join

## Versions

- **A**: a search in the excluded ids for each id
- **B** `kafka-011`: one walk through both lists
- **C** `kafka-011`: one walk without branches. Not if the full list may hold an id twice.
- **D** `croaring-003`: doubled steps to each excluded id, the run between copied. Not if the full list may hold an id twice.
- **E**: a binary search for each excluded id, copy the run between. Not if the full list may hold an id twice.
- **F** `croaring-060`: blocks of 8 compared all with all. Not if the full list may hold an id twice. Needs AVX2.
- **G**: a bitset of the excluded ids

## Go straight to

- hits: about one id in 60 excluded, or more: **F** (`croaring-060`). Gain over A 10-47x, B 2.2-7.9x, C 3.3-7.6x, D 0.74-11x, E 1.81-39x, G 1.44-3.0x. Slower than D in "50000 ids, 781 excluded" (compiled with AVX-512).
  - If the full list may hold an id twice: **G**. Gain over A 6.0-23x, B 1.05-3.6x.
- hits: fewer ids excluded, or none: **D** (`croaring-003`). Gain over A 2.9-55x, B 4.7-24x, C 0.98-26x, E 0.99-2.4x, F 1.00-11x, G 0.98-10x.
  - If the full list may hold an id twice: **G**. Gain over A 1.09-13x, B 0.94-25x.
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 1.09-23x.

## Notes

- See the path `intersect-two-sorted-lists` if the ids that stand in both lists are wanted.
- See the path `ranges-of-one-set-without-another` if the sets are stored as ranges.
- See the path `versions-inside-rejected-ranges` if the excluded numbers are given as ranges.
- See the path `names-left-over-after-crossing-out` if the lists hold names, or they are not sorted.
- C, D, E and F can keep the second copy of an excluded id.
- C, F and G write before they know whether an id stays: make room for the whole list.
- The bitset (G) spans all numbers from the first to the last excluded id: far apart, they take much memory.
