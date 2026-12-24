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

- few look-ups for each entry, few new entries (or a small set): **D** (`v8-147` + `croaring-029`). Faster than A 3.9-25x, B 1.6-2.6x, C 1.21-1.73x, E 0.94-1.71x, F 1.67-11x.
- few look-ups for each entry, many new entries in a large set: **C** (`v8-147`). Faster than A 3.1-3.2x, B 1.48x, D 5.5-5.6x, E 2.3x, F 1.21-1.23x.
- many look-ups for each entry and many new entries: **F** (`rocksdb-004`). Faster than A 3.4-4.8x, B 2.7-4.1x, C 2.2-5.2x, D 1.14-4.6x, E 1.25-2.5x.
- many look-ups, few new entries: **E** (`croaring-009`). Faster than A 8.7-15x, B 1.7-2.1x, C 1.29-1.74x, D 0.92-1.07x, F 3.3-5.1x.
