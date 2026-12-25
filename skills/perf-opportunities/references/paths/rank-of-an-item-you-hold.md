# Rank of an item you hold

Problem: Find the rank of a member of an ordered set when its node is already in hand, for example from a hash table.

Search words: order statistics, parent pointer, skip list, climb

## Versions

- **A** `redis-005`: a skip list with counts at its links is searched again from the top by the name
- **B** `redis-005`: a skip list with counts; from the node over its tallest links to the end, and the sum is taken from the number of members
- **C** `redis-005`: a binary tree with counts is searched from the root by the name
- **D** `redis-005`: a binary tree with counts and links to the parents; from the node up to the root
- **E** `redis-005` + `redis-015`: a tree with many keys in a node and counts, searched by the name

## Go straight to

- size: any: **D** (`redis-005`). Gain over A 2.4-3.7x, B 0.98-2.6x, C 1.51-1.96x, E 2.0-2.8x.

## Notes

- See the path `rank-in-an-ordered-set` if only the key is known.
- See the path `members-between-two-names` if the members between two names are counted.
- Members were not added or removed here, and the binary tree was built perfectly balanced; a tree after many changes is deeper. Links to parents and counts have to be kept right on every change.
