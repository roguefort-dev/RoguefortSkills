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

- all lists dense: **F** (`tantivy-006`). Faster than A 8.7-15x, B 4.6-8.6x, C 1.64-3.0x, D 1.8-2.7x, E 0.98-1.27x.
- one list much shorter than the others: **D** (as described above). Faster than A 3.8-15x, B 2.4-7.8x, C 0.9-1.56x, E 2.3-152x, F 1.49-5.7x. Slower in some cases than C (most in "ids to 2^23, one in [5000, 10, 2], ns per id of the shortest list", plain x86-64).

## Notes

- For two lists alone see the path `intersect-two-sorted-lists`.
