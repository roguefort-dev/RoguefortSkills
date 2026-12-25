# Inserts into a table of two buckets

Problem: Insert keys into a hash table in which each key may lie in one of two buckets; if both are full, entries must move to their other bucket.

Search words: cuckoo, eviction, breadth-first, displacement

## Versions

- **A**: a random entry is pushed out and goes to its other bucket, where it may push out another one, without a limit
- **B**: the same with at most 500 moves
- **C** `dpdk-004`: first a search that changes nothing follows one entry from bucket to bucket until a free place is found (at most 500 buckets); then the entries are moved, the last one first
- **D** `dpdk-004`: the same, but the search looks at all entries of a bucket before it goes further, so it finds the shortest chain

## Go straight to

- size: tables up to about half full: **A**. Gain over B 0.97-1.00x, C 1.01-1.05x, D 1.00-1.01x.
- size: tables up to about 85% full: **D** (`dpdk-004`). Gain over A 1.02-1.28x, B 1.01-1.19x, C 1.09-1.36x.
- size: tables up to 95 or 98% full: **D** (`dpdk-004`). Gain over A 1.13-3.0x, B 1.13-2.8x, C 1.38-3.0x.
- use: the slowest single insert counts (fewest moves): **D** (`dpdk-004`). Gain over A 2.0-20000x, B 2.0-100x, C 2.0-100x. Counted, not timed.
- Anything else: **D** (`dpdk-004`), the best over all measured cases without special needs. Gain over A 0.99-3.0x.

## Notes

- See the path `hash-table-nearly-full` if the kind of table is still open.
- See the path `buckets-of-a-table-that-grows-in-steps` if the question is which bucket to try first, so that few entries have to move.
- Buckets of 4 or 8 entries. With buckets of 4 and 98% full some keys have no place, whatever is moved: A then needs a limit too, or it never ends. It was stopped after 100,000 moves here.
- If other threads look up at the same time: in A and B an entry is out of the table between two moves, in C and D it always stands in one of its buckets. The readers still need a way to notice a move.
- The other bucket must follow from the entry and its bucket alone, or each move has to compute the hash of the key again.
- Not exactly the same result: within the places of the entries; in B to D a key that finds no place goes to a list that look-ups must search as well.
