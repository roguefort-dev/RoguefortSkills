# New name among nested names

Problem: Say whether a new path may be added to a set of paths, when no path may be a folder of another one ("a/b" and "a/b/c" exclude each other).

## Versions

- **A**: the new path is compared with every existing path
- **B** `rocksdb-001`: the paths lie in a sorted list; one binary search for the path itself and one for each folder above it
- **C** `rocksdb-001`: the paths lie in a sorted list in which the slash comes before all other characters; one binary search, then only the two neighbours are looked at
- **D**: an ordered tree with the same order; only the two neighbours are looked at
- **E**: a hash table that holds all paths and all their folders; one question for the path and one for each folder above it
- **F** `dolphin-211` + `nats-008`: a tree with one level for each part of a path; the new path is followed part by part

## Go straight to

- size: about 100 paths: **C** (`rocksdb-001`). Gain over A 2.1-2.2x, B 2.9x, D 1.71-1.74x, E 1.28-1.29x, F 1.01-1.03x.
- size: 10,000 paths or more: **E**. Gain over A 363-11865x, B 5.9-48x, C 1.88-3.5x, D 3.0-10x, F 1.05-1.43x.
- Anything else: **E**, the best over all measured cases without special needs.

## Notes

- See the path `new-names-checked-in-a-batch` if thousands of new paths come at once.
- B, C and D look only at the neighbours in the list, so the slash must come before all other characters in the order. C and D also need a set in which no path excludes another one.
- E must count how many paths use a folder, or a path that is taken out leaves its folders behind.
- For B, C and D the new path was brought into the form for this order before the times start.
