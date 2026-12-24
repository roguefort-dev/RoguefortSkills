# Rising keys in a sorted list

Problem: Look up many rising keys in one sorted list.

## Versions

- **A**: a binary search over the whole list for each key
- **B** `rocksdb-002`: a binary search from the last place to the end
- **C** `questdb-012`: leaps by the average distance
- **D** `croaring-003` + `rocksdb-002`: leaps that double from the last place
- **E** `questdb-012`: first the average distance, then doubled
- **F** `tigerbeetle-016`: a walk through both lists
- **G** `croaring-044`: eight searches in step

## Go straight to

- a key for every few entries: **F** (`tigerbeetle-016`). Faster than A 4.1-4.7x, B 2.1-2.4x, C 1.45-1.55x, D 1.31-1.36x, E 1.45-1.54x, G 2.0-4.2x.
- keys about 100 entries apart, spread evenly: **F** (`tigerbeetle-016`). Faster than A 3.0-3.1x, B 2.2-2.4x, C 1.6-1.68x, D 1.72-1.88x, E 1.77-1.82x, G 2.0-3.3x.
- keys in clusters: **D** (`croaring-003` + `rocksdb-002`). Faster than A 2.1-4.2x, B 1.28-1.92x, C 1.06-1.34x, E 1.01-1.38x, F 2.4-74x, G 1.34-2.2x.
- keys thousands of entries apart, spread evenly: **G** (`croaring-044`). Faster than A 1.23-2.2x, B 1.2-3.3x, C 1.21-3.1x, D 1.26-3.2x, E 1.21-3.1x, F 17-66x.

## Notes

- This page is for keys that are known to rise; for keys in any order see the path `many-keys-searched-in-one-sorted-list`.
