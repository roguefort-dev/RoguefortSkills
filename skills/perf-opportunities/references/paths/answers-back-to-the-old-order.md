# Answers back to the old order

Problem: Values were computed in sorted order; bring them back to the order the items had before.

Search words: permutation, unsort, scatter

## Versions

- **A**: the order is sorted a second time, and the values are read through the result
- **B** `numpy-008`: one loop writes value i at out[order[i]]
- **C** `numpy-008`: the place of each item is written by one loop, then the values are read through it
- **D** `ffmpeg-191`: the place of each item is there from before, and the values are only read through it. Not if the place of each item is not known yet from an earlier use of the same order.

## Go straight to

- size: any: **B** (`numpy-008`). Gain over A 17-40x, C 1.62-2.4x, D 0.85-1.19x. Slower than D in "10000 answers back to the old order, random" (compiled for plain x86-64).

## Notes

- See the path `places-from-a-sorted-order` if the places themselves are wanted.
- The order must hold every number from 0 to n - 1 once.
- The table of G takes 4 bytes for each item for as long as it is kept.
