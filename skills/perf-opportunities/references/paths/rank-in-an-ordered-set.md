# Rank in an ordered set

Problem: Keep a set of keys in order and answer how many keys are smaller than a given one, and which key has a given rank.

Search words: order statistics, skip list, b-tree

## Versions

- **A**: a tree without counts; all smaller keys are visited
- **B** `redis-005`: a binary tree; each node knows how many keys lie below it
- **C** `redis-005`: a skip list; each link knows how many keys it jumps over
- **D** `redis-005` + `redis-015`: a tree with up to 32 keys in a node; each inner node knows how many keys lie below its children
- **E**: a sorted array: binary search, and the place is the rank. Not if keys are added or removed all the time.

## Go straight to

- use: ranks, or keys by their rank: **E**. Gain over A 38-267798x, B 4.9-276x, C 5.9-266x, D 0.95-44x.
  - If keys are added or removed all the time: **D** (`redis-005` + `redis-015`). Gain over A 8.3-16346x, B 1.42-17x, C 1.45-16x.
- use: look-ups of a key: **E**. Gain over A 0.90-4.8x, B 4.1-7.4x, C 5.7-7.7x, D 0.72-3.9x. Slower than A in "lookup among 1000000" (compiled with AVX-512), D in "lookup among 1000000" (compiled with AVX-512).
  - If keys are added or removed all the time: **D** (`redis-005` + `redis-015`). Gain over A 1.18-1.36x, B 1.67-6.1x, C 1.72-7.9x.
- use: keys are added, in any order: **A**. Gain over B 2.0-2.3x, C 1.16-1.64x, D 0.90-1.39x, E 1.55-12x. A set without counts; if ranks are asked too, the time for one question among many keys is far longer than what an insertion saves.
- Anything else: **D** (`redis-005` + `redis-015`), the best over all measured cases without special needs. Gain over A 0.72-16346x. Slower than A in "insert 500 keys" (compiled for plain x86-64).

## Notes

- See the path `rank-of-an-item-you-hold` if the item is in hand already, for example from a hash table.
- See the path `nth-and-count-over-blocks` if the items lie in blocks and have no order of their own.
- See the path `order-questions-in-a-changing-list` if only the order of two items is asked.
- See the path `take-the-smallest-items` if the smallest members are taken out.
- Taking keys out was not timed; the counts on the way have to be corrected there too.
