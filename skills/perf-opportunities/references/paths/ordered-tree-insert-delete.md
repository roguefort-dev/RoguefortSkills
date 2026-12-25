# Ordered tree insert delete

Problem: Keep a changing set of numbers in order in a balanced tree: insert, delete, find.

Search words: red-black, avl, b-tree, rebalance, ordered set

## Versions

- **A** `nginx-002`: a red-black tree with links to the parent, whose empty children all point to one common node
- **B** `jemalloc-009`: an AVL tree without links to the parent; the way down is kept in a small array and is climbed until a height stays the same

## Go straight to

- use: inserting and deleting; order: random keys: **A** (`nginx-002`). Gain over B 1.11-1.34x.
- use: inserting and deleting; order: rising keys, and the smallest is deleted, as with timers; size: about 100 entries: **A** (`nginx-002`). Gain over B 0.92-0.97x.
- use: inserting and deleting; order: rising keys, and the smallest is deleted, as with timers; size: 10,000 entries or more: **B** (`jemalloc-009`). Gain over A 1.33-1.65x.
- use: finding: **A** (`nginx-002`). Gain over B 0.77-1.02x. Slower than B in "100 entries, rising keys, find" (compiled with AVX-512).
- Anything else: **A** (`nginx-002`), the best over all measured cases without special needs.

## Notes

- Two trees with the same members can have another form.
