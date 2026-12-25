# Queue with holes at its end

Problem: Items are added at the end of a queue, and the oldest one that fits the asker is taken, often from the middle.

Search words: deque, compaction, tombstone, task queue, vecdeque

## Versions

- **A**: a taken item leaves a mark in the array; when the end is reached, the array doubles. Not if the queue lives long, so that the array of A would grow without end. Takes more memory.
- **B** `onetbb-011`: at the end the living items are counted and moved down if that frees at least 16 places; else the array grows
- **C** `onetbb-011`: the same, if it frees at least a quarter of the array
- **D**: a plain list; the items behind the taken one move up at once
- **E**: a list with links, its nodes in one array. Takes more memory.
- **F**: a ring (the deque of the library); the gap is closed at once from the nearer end

## Go straight to

- use: always the first item is taken; size: about 10 or about 1,000 waiting: **C** (`onetbb-011`). Gain over A 0.96-2.4x, B 1.03-11x, D 2.6-25x, E 1.03-1.22x, F 1.83-2.2x.
- use: always the first item is taken; size: about 47 waiting, close to three quarters of the smallest array: **E**. Gain over A 1.61-1.63x, B 1.42-1.56x, C 1.42-1.57x, D 3.1x, F 1.81-1.82x.
  - If memory is tight: **B** (`onetbb-011`). Gain over C 1.00x, D 2.0-2.2x, F 1.16-1.28x.
- use: always the first item is taken; size: about 20,000 waiting: **A**. Gain over B 1.85-2.6x, C 2.2-2.9x, D 288-397x, E 1.41-1.70x, F 1.26-1.73x.
  - If the queue lives long, so that the array of A would grow without end: **F**. Gain over B 1.47-1.49x, C 1.68-1.71x, D 229x, E 0.98-1.12x.
- use: items are taken from the middle; size: up to about 50 waiting: **D**. Gain over A 3.5-4.1x, B 2.5-3.6x, C 2.5-3.7x, E 1.25-1.59x, F 1.24-1.55x.
- use: items are taken from the middle; size: 1,000 waiting or more: **F**. Gain over A 2.7-3.7x, B 1.96-3.7x, C 2.7-3.7x, D 1.93-18x, E 1.98-3.0x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 0.47-3.7x. Slower than A in "about 10 items wait, always the first one is taken" (compiled with AVX-512).

## Notes

- See the path `first-in-first-out-queue` if items leave only at the ends.
- In B, C, D and F waiting items move, so nobody may keep the place of an item.
- The array of A grows with all items that were ever added, not with those that wait: only for a queue with a short life.
- As long as the array has its smallest size, here 64 places, B and C do the same. Take C: with about 1,000 waiting and always the first taken, B moves all items again and again.
- The walk to the item that fits is part of the time. In A, B and C it also passes over the marks.
- If always the first item is taken, the times of A are unsteady: in four runs they differed by up to more than twice, those of the others by less than a third. With about 20,000 waiting A was clearly the fastest in all but one measurement, where F was equal.
