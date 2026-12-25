# Items taken smallest first after filling

Problem: Put all items into a queue, then take them out, the smallest first; all of them, or only the first few.

Search words: heapsort, priority queue, quickselect

## Versions

- **A**: a binary heap; the items are put in one after the other
- **B** `rayon-020`: the same; the smaller child is chosen without a branch
- **C** `rayon-020`: the same, and when an item is taken the hole sinks to the bottom first
- **D** `dotnet-014` + `rayon-020`: the items are copied into the array, which is then put in order from the last parent to the top
- **E** `lucene-110`: four children for each node, one item after the other
- **F** `lucene-110` + `rayon-020`: the same, the smallest child is chosen without a branch
- **G** `lucene-110` + `rayon-020`: as F, and when an item is taken the hole sinks to the bottom first
- **H** `lucene-110` + `dotnet-014` + `rayon-020`: four children, and the array is put in order once
- **I**: the array is sorted once, and the items are taken from the front. Not if items still arrive after the first one was taken.

## Go straight to

- use: all of 1,000 or more items are taken: **I**. Gain over A 1.52-7.7x, B 1.60-6.1x, C 1.59-6.0x, D 1.31-6.1x, E 2.4-8.3x, F 1.40-4.4x, G 1.44-4.3x, H 1.21-3.7x.
  - If items still arrive after the first one was taken: **H** (`lucene-110` + `dotnet-014` + `rayon-020`). Gain over A 1.26-2.4x, B 1.14-1.73x, C 1.16-1.65x, D 0.99-1.73x, E 1.35-2.6x, F 1.08-1.18x, G 0.96-1.19x.
- use: only the first 16 of 1,000 or more are taken: **H** (`lucene-110` + `dotnet-014` + `rayon-020`). Gain over A 1.92-6.2x, B 1.98-6.2x, C 1.92-6.2x, D 1.50-2.4x, E 1.28-3.9x, F 1.27-3.8x, G 1.28-3.9x, I 4.5-10x.
- Anything else: **H** (`lucene-110` + `dotnet-014` + `rayon-020`), the best over all measured cases without special needs. Gain over A 1.26-6.2x.

## Notes

- See the path `queue-that-gives-the-smallest-first` if each item that leaves is followed by a new one.
- See the path `heap-from-an-unsorted-array` for the order in which an array is turned into a heap.
- See the path `best-n-of-many-values` if you need the first few and never the rest.
- See the path `queue-by-priority-then-age` if entries come and go all the time, and the oldest of equal ones leaves first.
- Items may still be put into a heap later; a sorted array would have to move many items for each.
- Not exactly the same result: within the order of items with equal numbers.
