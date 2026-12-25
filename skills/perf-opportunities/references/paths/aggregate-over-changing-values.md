# Aggregate over changing values

Problem: Give the sum or the largest of an array on demand, while single values of the array change.

Search words: dirty flag, binary tree, segment tree, fenwick, range query

## Versions

- **A**: worked out from all values at each read
- **B** `rocksdb-088`: worked out from all values at each write and kept; a read takes the kept one
- **C** `dolphin-222`: a write sets a flag; a read works it out again only if the flag is set
- **D** `rocksdb-088` + `dolphin-222`: a write corrects the kept sum by new minus old; for the largest value, a larger one replaces it, and only a write that lowers the largest itself sets a flag
- **E** `dolphin-222`: a partial result for each 64 values and a flag bit for each; a read works out the flagged blocks and joins all partial results
- **F** `rocksdb-088`: a binary tree of partial results; a write corrects the path up to the root. Takes more memory.

## Go straight to

- size: about 64 values; rate: about 100 writes for each read: **A**. Gain over B 16-29x, C 1.03-1.49x, D 0.99-1.58x, E 1.69-2.4x, F 9.3-13x.
- size: about 64 values; rate: as many reads as writes or more: **D** (`rocksdb-088` + `dolphin-222`). Gain over A 4.2-17x, B 0.83-15x, C 1.08-14x, E 1.11-16x, F 0.88-7.4x. Slower than B in "largest of 64 values, 100 reads to 1 writes" (compiled for plain x86-64), F in "largest of 64 values, 100 reads to 1 writes" (compiled for plain x86-64).
- size: thousands of values or more: **D** (`rocksdb-088` + `dolphin-222`). Gain over A 2.4-67317x, B 3.1-40195x, C 1.92-32251x, E 1.38-1833x, F 0.95-29x.
- Anything else: **D** (`rocksdb-088` + `dolphin-222`), the best over all measured cases without special needs. Gain over A 0.63-67317x. Slower than A in "largest of 64 values, 1 reads to 100 writes" (compiled with AVX-512).

## Notes

- Correcting a sum of real numbers (D) lets rounding errors grow, and one NaN or infinity never leaves it: work it out anew from time to time, or keep whole numbers.
- If most writes lower the present largest value (a queue that is emptied from the top), D works it out again at almost every read: take the tree (F).
- C, D and E may write during a read: with several reading threads they need a lock.
- Few values and many writes: keep nothing (`sqlite-089`).
- Not exactly the same result: within rounding for sums of real numbers, because D, E and F add in another order; whole numbers and the largest value are the same.
