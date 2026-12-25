# New name among nested names

Problem: Say whether a new path may be added to a set of paths, when no path may be a folder of another one ("a/b" and "a/b/c" exclude each other).

Search words: trie, sorted set, conflict, git index

## Versions

- **A**: the new path is compared with every existing path
- **B** `rocksdb-001`: the paths lie in a sorted list; one binary search for the path itself and one for each folder above it
- **C** `rocksdb-001`: the paths lie in a sorted list in which the slash comes before all other characters; one binary search, then only the two neighbours are looked at
- **D**: an ordered tree with the same order; only the two neighbours are looked at
- **E**: a hash table that holds all paths and all their folders; one question for the path and one for each folder above it
- **F** `dolphin-211` + `nats-008`: a tree with one level for each part of a path; the new path is followed part by part

## Go straight to

- size: 100 to 300,000 paths: **E**. Gain over A 3.4-6470x, B 4.5-14x, C 1.56-3.4x, D 2.7-5.5x, F 0.96-1.62x.

## Notes

- See the path `new-names-checked-in-a-batch` if thousands of new paths come at once.
- B, C and D look only at the neighbours in the list, so the slash must come before all other characters in the order. C and D also need a set in which no path excludes another one.
- E must count how many paths use a folder, or a path that is taken out leaves its folders behind.
- For B, C and D the new path was brought into the form for this order before the times start.
- E and F were measured with a cheap hash. If strangers choose the names, take a hash that resists chosen keys. It costs more, and then C can be faster for about 100 paths.
