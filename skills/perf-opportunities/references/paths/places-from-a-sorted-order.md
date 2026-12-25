# Places from a sorted order

Problem: The numbers of the items in sorted order are known; find for each item its place in this order.

Search words: inverse permutation, rank, scatter, argsort

## Versions

- **A**: the order is sorted a second time, with a comparison that reads through it
- **B** `highway-006`: number and place are packed into one 64-bit number, and these are sorted. Takes more memory.
- **C** `numpy-008`: one loop writes place i at rank[order[i]]
- **D** `numpy-008`: the same writes, first grouped into 256 parts by the upper bits of the target. Takes more memory.

## Go straight to

- size: any: **C** (`numpy-008`). Gain over A 16-72x, B 7.1-42x, D 1.69-7.0x.

## Notes

- See the path `answers-back-to-the-old-order` if values that were computed in sorted order must go back.
- See the path `place-of-a-coefficient-in-the-scan` if the order is a fixed scan of a small block.
- The order must hold every number from 0 to n - 1 once.
