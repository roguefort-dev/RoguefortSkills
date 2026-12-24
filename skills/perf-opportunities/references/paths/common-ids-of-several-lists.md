# Common ids of several lists

Problem: Find the ids that stand in all of several sorted lists.

## Versions

- **A**: a general loop asks each list through an interface for its next id; each list searches by halving
- **B** `croaring-003`: the same loop, each list searches with doubled steps
- **C** `rocksdb-111` + `croaring-003`: a loop written for the known kind and number of lists, doubled steps
- **D** `croaring-003`: lists intersected two at a time, shortest first, with doubled steps
- **E** `tantivy-006`: a window of ids at a time as bits, combined with AND
- **F** `tantivy-006`: windows of bits until few ids are left, then those are looked up one by one in the other lists

## Go straight to

- shape: all lists dense: **F** (`tantivy-006`). Gain over A 8.7-15x, B 4.6-8.6x, C 1.64-3.0x, D 1.79-2.7x, E 0.98-1.27x.
- shape: one list much shorter than the others: **D** (`croaring-003`). Gain over A 3.8-15x, B 2.4-7.8x, C 0.90-1.56x, E 2.3-152x, F 1.49-5.7x. Slower than C in "ids to 2^23, one in [5000, 10, 2], ns per id of the shortest list" (compiled for plain x86-64).
- Anything else: **D** (`croaring-003`), the best over all measured cases without special needs.

## Notes

- See the path `intersect-two-sorted-lists` if there are only two lists.
- See the path `groups-that-have-all-keys` if each group (table, document) can be asked for its keys.
- Each list must hold an id only once: D keeps repeats, the others drop them.
- The largest 32-bit number marks the end of a list: it cannot be an id.
