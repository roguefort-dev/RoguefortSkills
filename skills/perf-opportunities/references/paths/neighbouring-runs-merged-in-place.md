# Neighbouring runs merged in place

Problem: Merge two sorted runs that lie next to each other in one array, so that the whole array is sorted and equal items keep their order.

Search words: inplace merge, merge sort, galloping, rotate

## Versions

- **A**: the left run is copied out and merged from the front, with a branch on each comparison
- **B** `rayon-034`: the shorter run is copied out and merged from its own side; the comparison moves the places without a branch
- **C** `rayon-034` + `numpy-007`: first two binary searches cut off the items that are already in their place, then the same
- **D** `lmdb-004`: the right run is copied out and the array is filled from the back; a smallest possible key in the place in front of the left run ends the loop. Not if there is no free place in front of the left run, or the keys have no smallest value that can mark its end.
- **E** `golang-023`: no copy: the two runs are split by a binary search, the middle parts change places by a rotation, and both halves are merged in the same way
- **F** `golang-023` + `rayon-034`: the same, but parts of up to 64 items are merged through a small fixed buffer
- **G**: each item of the right run is put into its place by a binary search and a shift

## Go straight to

- size: 16 items or more in each run, both of about the same length, small items; order: random: **B** (`rayon-034`). Gain over A 1.48-1.74x, C 1.00-1.17x, D 1.42-1.71x, E 3.4-6.2x, F 1.01-2.0x, G 3.6-21x.
- size: 1,000 items or more in each run, small items; shape: few different keys: **D** (`lmdb-004`). Gain over A 1.44-1.49x, B 2.8x, C 2.8-2.9x, E 4.6-4.8x, F 3.8-3.9x, G 50-52x.
  - If there is no free place in front of the left run, or the keys have no smallest value that can mark its end: **A**. Gain over B 1.85-1.95x, C 1.87-2.0x, E 3.1-3.3x, F 2.5-2.7x, G 34-36x.
- size: 1,000 items or more in each run, small items; order: only the ends of the runs overlap: **C** (`rayon-034` + `numpy-007`). Gain over A 2.6x, B 3.4-3.6x, D 1.60-1.61x, E 1.99-2.0x, F 1.16-1.18x.
- size: one run of about 20 items, the other one very long: **E** (`golang-023`). Gain over A 2.3-2.8x, B 4.6-5.7x, C 4.8-5.7x, D 1.09-2.4x, F 4.6-5.7x, G 3.0x.
- size: a run of about 1,000 items behind a run of a million: **D** (`lmdb-004`). Gain over A 1.98-2.1x, B 3.6-3.8x, C 3.5-3.8x, E 2.3-2.5x, F 4.8x, G 84-89x.
  - If there is no free place in front of the left run, or the keys have no smallest value that can mark its end: **A**. Gain over B 1.80-1.82x, C 1.78-1.81x, E 1.10-1.24x, F 2.3-2.4x, G 42-43x.
- size: 1,000 items or more in each run, items of 32 bytes: **A**. Gain over B 1.08-1.11x, C 1.08-1.12x, D 0.95-0.99x, E 3.1-3.4x, F 1.53-2.0x, G 26-27x.
- use: no extra memory allowed (fewest bytes): **E** (`golang-023`).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The copy is needed only during the merge. It is as large as the run that is copied out.
- Test for an empty run first.
