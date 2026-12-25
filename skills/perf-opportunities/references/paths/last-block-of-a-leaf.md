# Last block of a leaf

Problem: Store the items of a leaf in blocks as wide as the vector registers, although the last block is seldom full.

Search words: padding, bvh

## Versions

- **A**: every block has room for 8 items; field after field at fixed distances
- **B** `embree-060`: the last block has only the length that its items need, so the distances between the fields follow from the count

## Go straight to

- size: any; use: the time counts: **A**. Gain over B 1.14-1.69x.

## Notes

- See the path `data-in-the-leaves` for copies or numbers of the corners.
- B takes a little more than half of the memory if leaves hold 1 to 8 items. It is the choice if memory counts more than time.
- In B, vector loads read past the end of a short field: leave room behind the last leaf and mask the result.
