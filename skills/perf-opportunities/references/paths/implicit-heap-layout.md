# Implicit heap layout

Problem: Take the smallest number from a heap in an array and put a larger one in, again and again.

Search words: sift down, priority queue, k-way merge

## Versions

- **A**: a binary heap: remove the smallest, then insert the new one, two walks through the tree
- **B**: the heap of the standard library, remove and then insert
- **C** `rocksdb-006`: the new number overwrites the smallest at the top and sinks once
- **D** `varnish-006` + `rocksdb-006`: the same, but the array is laid out so that whole subtrees fill a block of 4 KB
- **E** `varnish-006` + `rocksdb-006`: the same blocks of 4 KB, with a branch for the choice of the smaller child
- **F** `varnish-006` + `rocksdb-006`: subtrees that fill a cache line of 64 bytes
- **G** `lucene-110` + `rocksdb-006`: four children for each node; the new number overwrites the top and sinks once

## Go straight to

- size: up to about 32,000 numbers: **C** (`rocksdb-006`). Gain over A 1.00-2.9x, B 1.06-2.9x, D 1.41-2.3x, E 1.38-2.6x, F 1.30-2.2x, G 0.92-1.39x.
- size: a million numbers or more; order: the new number can land anywhere: **G** (`lucene-110` + `rocksdb-006`). Gain over A 1.29-1.55x, B 1.47-1.65x, C 1.24-1.45x, D 1.86-1.97x, E 1.27-1.57x, F 1.72-1.84x.
- size: a million numbers or more; order: 9 of 10 new numbers land near the smallest: **E** (`varnish-006` + `rocksdb-006`). Gain over A 2.7-3.0x, B 2.6-3.2x, C 1.14-1.72x, D 1.30-1.57x, F 1.19-1.37x, G 1.17-1.33x.
- Anything else: **C** (`rocksdb-006`), the best over all measured cases without special needs. Gain over A 1.00-2.9x.

## Notes

- See the path `queue-that-gives-the-smallest-first` for short queues, for items of 32 bytes, and for the way the smaller child is chosen.
- See the path `waiting-versions-by-date` if records are taken out and others put in by a key such as a date.
- Items with equal keys can leave the heap in another order in each version.
- C to G need the new item at the moment when the smallest one leaves. If items only leave, or only arrive, there is nothing to overwrite.
- The first group of four children of G can be made to start at a cache line; that was not done for these timings.
- If every new number stays near the smallest, the whole heap soon holds only numbers of that short range. A new number can then land anywhere in it, and the case for that applies.
