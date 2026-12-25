# Readers open while a list changes

Problem: Several readers walk through a sorted list of blocks while entries are added and removed.

Search words: iterator invalidation, copy-on-write, cursor, snapshot

## Versions

- **A**: each step searches the last key of the reader again
- **B** `tigerbeetle-014`: the list counts its changes; a reader keeps its place and searches again only if the count is another one
- **C** `lmdb-018`: each change goes through all open readers and corrects the place of those that stand in the changed block. Not if the one who changes the list cannot reach the open readers.

## Go straight to

- size: a thousand keys; use: a hundred readers or more, and in each round at most 1 in 50 reads a key: **A**. Gain over B 1.00-1.02x, C 1.86-6.8x.
- size: a million keys; use: a hundred readers, and one of them reads one key after each change: **B** (`tigerbeetle-014`). Gain over A 1.05-1.15x, C 1.04-1.10x.
- use: up to a hundred readers that each read at least one key after a change, or a million keys and thousands of readers: **C** (`lmdb-018`). Gain over A 1.07-15x, B 1.03-6.4x.
  - If the one who changes the list cannot reach the open readers: **B** (`tigerbeetle-014`). Gain over A 0.95-14x.
- Anything else: **B** (`tigerbeetle-014`), the best over all measured cases without special needs. Gain over A 0.95-14x.

## Notes

- See the path `next-page-of-a-result` if the reader is a client that comes back later.
- See the path `addresses-that-may-change-in-an-update` if single addresses, not readers, may become wrong.
- C must know every operation that moves entries: adding, removing and splitting a block. One that is forgotten gives a wrong place and no error.
- One thread did everything. With several threads all three need a lock or a copy of the list.
- The place of a reader is right in B only as long as each change counts up, also one that empties the list.
