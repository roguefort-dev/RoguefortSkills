# Ready trees joined into one

Problem: Join ready trees of boxes under one upper tree, so that queries over all of them are fast.

Search words: bvh, broadphase

## Versions

- **A**: every tree is one closed entry of the upper tree
- **B**: entries are opened in the order of the list and replaced by their children until the spare room is full
- **C** `embree-018`: only entries larger than a tenth of the whole are opened
- **D**: the largest entry is opened first, again and again, until the spare room is full
- **E**: one new tree is built over all items. Not if only the ready trees can be joined.

## Go straight to

- shape: a few huge objects among many small ones; use: queries count: **E**. Gain over A 2.2-2.8x, B 2.4-2.9x, C 1.61-1.92x, D 1.44-1.75x.
  - If only the ready trees can be joined: **D**. Gain over A 1.55-1.58x, B 1.63-1.65x, C 1.10-1.12x.
- shape: objects of similar size; use: queries count: **E**. Gain over A 1.09-4.0x, B 1.16-4.3x, C 1.08-4.1x, D 1.13-3.8x.
  - If only the ready trees can be joined: **A**. Gain over B 1.03-1.08x, C 0.98-1.05x, D 0.94-1.04x.
- use: the time to join counts: **A**. Gain over B 3.5-29x, C 1.02-29x, D 4.1-34x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `parts-with-few-items` if most parts hold only a few items.
- See the path `queries-for-some-kinds-of-items` if there is one set of items, and a query wants only some kinds.
- The time to build the new tree over all items is not measured; it grows with the number of items and not of trees.
- Not exactly the same result: within the order of the hits.
