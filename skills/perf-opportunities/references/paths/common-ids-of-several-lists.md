# Common ids of several lists

Problem: Find the ids that stand in all of several sorted lists.

## Versions

- **A**: a general loop asks each list through an interface for its next id; each list searches by halving
- **B** `croaring-003`: the same loop, each list searches with doubled steps
- **C** `rocksdb-111`: a loop written for the known kind and number of lists
- **D**: lists intersected two at a time, shortest first
- **E** `tantivy-006`: a window of ids at a time as bits, combined with AND
- **F** `tantivy-006`: bits for the dense lists, a walk for the others

## Go straight to

- shape: all lists dense: **F** (`tantivy-006`). Gain over A 8.7-15x, B 4.6-8.6x, C 1.64-3.0x, D 1.79-2.7x, E 0.98-1.27x.
- shape: one list much shorter than the others: **D**. Gain over A 3.8-15x, B 2.4-7.8x, C 0.90-1.56x, E 2.3-152x, F 1.49-5.7x. Slower than C in "ids to 2^23, one in [5000, 10, 2], ns per id of the shortest list" (compiled for plain x86-64).
- Anything else: **D**, the best over all measured cases without special needs.

## Notes

- See the path `intersect-two-sorted-lists` if there are only two lists.
- See the path `groups-that-have-all-keys` if each group (table, document) can be asked for its keys.
