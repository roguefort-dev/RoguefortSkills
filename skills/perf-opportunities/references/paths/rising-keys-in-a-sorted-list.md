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

- shape: a key for about every 100 entries or fewer, spread evenly: **F** (`tigerbeetle-016`). Gain over A 1.71-4.7x, B 1.17-2.4x, C 0.99-1.68x, D 1.05-1.88x, E 0.98-1.82x, G 0.65-4.2x. Slower than G in "list of 100000, a key for every 100" (compiled with AVX-512).
- shape: keys thousands of entries apart, spread evenly: **G** (`croaring-044`). Gain over A 1.23-2.2x, B 1.20-3.3x, C 1.21-3.1x, D 1.26-3.2x, E 1.21-3.1x, F 17-66x.
- shape: keys in clusters: **D** (`croaring-003` + `rocksdb-002`). Gain over A 2.1-4.2x, B 1.28-1.92x, C 1.06-1.34x, E 1.01-1.38x, F 2.4-74x, G 1.34-2.2x.
- Anything else: **C** (`questdb-012`), the best over all measured cases without special needs.

## Notes

- See the path `many-keys-searched-in-one-sorted-list` if the keys come in any order.
- See the path `rows-inside-time-window` if the keys are the rows of the list itself, less a span.
- See the path `window-edges-over-sorted-times` if the keys are the edges of windows at even steps.
