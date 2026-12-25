# Queue that gives the smallest first

Problem: Take the smallest item out of a queue and put a later one in, again and again, such as the next event and the one that follows from it.

Search words: calendar queue, event simulation, scheduler

## Versions

- **A**: a binary heap: the smallest is removed, the last item sinks from the top, then the new item is put at the end and climbs
- **B** `rayon-020`: the same; the smaller child is chosen by adding the result of a comparison, without a branch
- **C** `rayon-020`: as B, but the hole at the top sinks to the bottom without a look at the last item, which then climbs from there
- **D** `rayon-020` + `rocksdb-006`: the new item overwrites the top of the binary heap and sinks once. Not if the new item is not known at the moment when the smallest one leaves.
- **E** `lucene-110`: a heap with four children for each node
- **F** `lucene-110` + `rayon-020`: four children, the smallest is chosen without a branch
- **G** `lucene-110` + `rayon-020`: as F, but the hole at the top sinks to the bottom first, and the last item climbs from there
- **H** `lucene-110` + `rayon-020` + `rocksdb-006`: four children, and the new item overwrites the top and sinks once. Not if the new item is not known at the moment when the smallest one leaves.
- **I** `duckstation-060`: an array that is always sorted, the smallest at the end; the new item is moved to its place step by step

## Go straight to

- size: about 16 items in the queue: **I** (`duckstation-060`). Gain over A 1.42-1.96x, B 1.64-2.2x, C 1.63-2.3x, D 1.13-1.48x, E 1.73-2.1x, F 1.74-2.1x, G 1.71-2.1x, H 1.30-1.63x.
- size: 1,000 to 30,000 items in the queue: **D** (`rayon-020` + `rocksdb-006`). Gain over A 1.54-2.4x, B 1.10-1.89x, C 1.15-2.1x, E 1.69-2.7x, F 0.98-1.89x, G 0.94-1.90x, H 0.86-1.14x, I 4.4-15x. Slower than H in "32 bytes, steady queue of 30000, new items anywhere" (compiled with AVX-512).
  - If the new item is not known at the moment when the smallest one leaves: **B** (`rayon-020`). Gain over A 0.93-2.1x, C 0.99-1.22x, E 1.16-2.3x, F 0.84-1.04x, G 0.81-1.15x, I 2.4-12x. Slower than F in "32 bytes, steady queue of 30000, new items anywhere" (compiled with AVX-512), G in "32 bytes, steady queue of 30000, new items anywhere" (compiled with AVX-512).
- size: about a million items in the queue: **H** (`lucene-110` + `rayon-020` + `rocksdb-006`). Gain over A 1.05-1.67x, B 1.61-2.2x, C 2.2-2.8x, D 1.21-2.2x, E 1.00-1.88x, F 1.11-1.48x, G 1.14-1.90x.
  - If the new item is not known at the moment when the smallest one leaves: **A**. Gain over B 1.13-2.1x, C 1.39-2.6x, E 0.91-1.24x, F 0.86-1.19x, G 0.85-1.59x. Slower than F in "8 bytes, steady queue of 1000000, new items anywhere" (compiled for plain x86-64), G in "8 bytes, steady queue of 1000000, new items anywhere" (compiled for plain x86-64).
- Anything else: **F** (`lucene-110` + `rayon-020`), the best over all measured cases without special needs. Gain over A 0.78-2.1x. Slower than A in "32 bytes, steady queue of 16, new items soon" (compiled with AVX-512).

## Notes

- See the path `items-taken-smallest-first-after-filling` if all items are put in first and then taken out.
- See the path `implicit-heap-layout` if the heap is larger than the cache and its layout can be changed.
- See the path `take-the-smallest-items` if the set must also stay in order for other questions.
- See the path `queue-by-priority-then-age` if entries with equal priority must leave in the order in which they came.
- Items of 8 and of 32 bytes were measured. Larger ones should stay outside, with only the number and a place in the queue.
- If a new number is often the smallest or near it, D, H and I stop after a few steps.
- I takes a step for each item that leaves earlier than the new one, so it is slow for long queues.
- If the new item is not known, B, F and G take nearly the same time with 1,000 to 30,000 items. For items of 32 bytes in a queue of 30,000, F was ahead of B in both runs, and G was too if new items could go anywhere in the queue.
- Not exactly the same result: within the order of items with equal numbers.
