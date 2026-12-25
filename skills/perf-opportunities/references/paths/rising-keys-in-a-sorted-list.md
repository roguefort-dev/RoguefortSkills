# Rising keys in a sorted list

Problem: Look up many rising keys in one sorted list.

Search words: galloping, monotonic, cursor

## Versions

- **A**: a binary search over the whole list for each key
- **B** `rocksdb-002`: a binary search from the last place to the end
- **C** `questdb-012`: leaps by the average distance
- **D** `croaring-003` + `rocksdb-002`: leaps that double from the last place
- **E** `questdb-012`: first the average distance, then doubled
- **F** `tigerbeetle-016`: a walk through both lists
- **G** `croaring-044`: eight searches in step

## Go straight to

- shape: a key for about every 100 entries or fewer, spread evenly: **F** (`tigerbeetle-016`). Gain over A 1.83-4.8x, B 1.13-2.4x, C 0.97-1.63x, D 1.03-1.76x, E 0.97-1.65x, G 0.66-3.5x. Slower than G in "list of 100000, a key for every 100" (compiled with AVX-512).
- shape: keys thousands of entries apart, spread evenly: **G** (`croaring-044`). Gain over A 1.24-2.2x, B 1.21-3.1x, C 1.22-3.0x, D 1.27-3.0x, E 1.21-3.0x, F 16-67x.
- shape: keys in clusters: **D** (`croaring-003` + `rocksdb-002`). Gain over A 2.5-4.2x, B 1.28-2.0x, C 1.07-1.34x, E 0.98-1.38x, F 2.7-70x, G 1.34-2.2x.
- Anything else: **E** (`questdb-012`), the best over all measured cases without special needs. Gain over A 0.62-4.0x. Slower than A in "list of 1000000, a key for every 10000" (compiled with AVX-512).

## Notes

- See the path `many-keys-searched-in-one-sorted-list` if one key can be smaller than the key before it, even if most of them rise.
- See the path `rows-inside-time-window` if the keys are the rows of the list itself, less a span.
- See the path `window-edges-over-sorted-times` if the keys are the edges of windows at even steps.
- See the path `batch-of-keys-in-a-sorted-list` if the keys are words.
