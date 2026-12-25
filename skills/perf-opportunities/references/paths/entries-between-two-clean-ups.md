# Entries between two clean ups

Problem: Keep entries in order between periodic passes that visit all of them and drop some.

Search words: sweep, insert, append

## Versions

- **A**: one ordered tree, built anew at each pass
- **B**: one ordered tree, dead entries taken out
- **C** `v8-147`: survivors in a sorted array, new entries in a small tree
- **D** `v8-147` + `croaring-029`: survivors in a sorted array, new entries in a small sorted array
- **E** `croaring-009`: one sorted array, new entries put in 64 at a time
- **F** `rocksdb-004`: a hash set, sorted at each pass

## Go straight to

- use: few look-ups for each entry; rate: few new entries, or a small set: **D** (`v8-147` + `croaring-029`). Gain over A 4.0-24x, B 1.62-1.90x, C 1.20-1.28x, E 0.93-1.57x, F 1.67-11x.
- use: few look-ups for each entry; size: large set; rate: many new entries between two passes: **C** (`v8-147`). Gain over A 2.9x, B 1.43-1.45x, D 5.5-5.6x, E 2.3x, F 1.12-1.14x.
- use: many look-ups for each entry; rate: many new entries: **F** (`rocksdb-004`). Gain over A 3.4-5.1x, B 2.8-4.5x, C 2.3-5.6x, D 1.11-4.9x, E 1.27-2.7x.
- use: many look-ups for each entry; rate: few new entries:
  - Compiled for plain x86-64: **D** (`v8-147` + `croaring-029`). Gain over A 11-15x, B 2.1-2.2x, C 1.60-1.98x, E 1.08-1.20x, F 4.6-5.1x.
  - Compiled with AVX-512 allowed: **E** (`croaring-009`). Gain over A 9.6-15x, B 1.68-2.1x, C 1.20-1.32x, D 0.88-1.01x, F 3.8-5.0x. Slower than D in "100000 entries, 1 new for 100, 10 look-ups for each" (compiled with AVX-512).
- Anything else: **E** (`croaring-009`), the best over all measured cases without special needs. Gain over A 1.27-22x.

## Notes

- See the path `insert-a-sorted-batch-into-a-sorted-list` if a whole batch is added at once and nothing is dropped.
- F: the value that marks an empty place must not be an entry.
- Not exactly the same result: within the order between two passes: every pass meets the entries in order, but in between F has no order, and C, D and E need a merge to walk in order.
