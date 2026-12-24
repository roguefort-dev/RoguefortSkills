# Entries between two clean ups

Problem: Keep entries in order between periodic passes that visit all of them and drop some.

## Versions

- **A**: one ordered tree, built anew at each pass
- **B**: one ordered tree, dead entries taken out
- **C** `v8-147`: survivors in a sorted array, new entries in a small tree
- **D** `v8-147` + `croaring-029`: survivors in a sorted array, new entries in a small sorted array
- **E** `croaring-009`: one sorted array, new entries put in 64 at a time
- **F** `rocksdb-004`: a hash set, sorted at each pass

## Go straight to

- use: few look-ups for each entry; rate: few new entries, or a small set: **D** (`v8-147` + `croaring-029`). Gain over A 3.9-25x, B 1.65-2.6x, C 1.21-1.28x, E 0.94-1.71x, F 1.67-11x.
- use: few look-ups for each entry; size: large set; rate: many new entries between two passes: **C** (`v8-147`). Gain over A 3.1-3.2x, B 1.48x, D 5.5-5.6x, E 2.3x, F 1.21-1.23x.
- use: many look-ups for each entry; rate: many new entries: **F** (`rocksdb-004`). Gain over A 3.4-4.8x, B 2.7-4.1x, C 2.2-5.2x, D 1.14-4.6x, E 1.25-2.5x.
- use: many look-ups for each entry; rate: few new entries: **E** (`croaring-009`). Gain over A 8.7-15x, B 1.70-2.1x, C 1.29-1.74x, D 0.92-1.07x, F 3.3-5.1x.
- Anything else: **E** (`croaring-009`), the best over all measured cases without special needs.

## Notes

- See the path `insert-a-sorted-batch-into-a-sorted-list` if a whole batch is added at once and nothing is dropped.
- F: the value that marks an empty place must not be an entry.
- Not exactly the same result: within the order between two passes: every pass meets the entries in order, but in between F has no order, and C, D and E need a merge to walk in order.
