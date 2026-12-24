# Many keys searched in one sorted list

Problem: Find the places of many keys in one sorted list.

## Versions

- **A**: a new binary search with branches for each key
- **B** `folly-044`: a binary search without branches for each key
- **C** `croaring-044`: searches in batches of 256, in step
- **D** `croaring-044` + `folly-044`: the same, with the compare kept free of branches
- **E** `croaring-044`: eight searches in step
- **F** `pebble-012`: the last place is tried first
- **G**: the last key only limits the next search on one side
- **H** `croaring-003`: doubled steps from the last place
- **I**: the keys are sorted first, then doubled steps

## Go straight to

- keys in any order, or a list larger than the caches: **D** (`croaring-044` + `folly-044`). Faster than A 1.91-8.8x, B 1.25-8.0x, C 0.99-6.6x, E 0.93-3.5x, F 2.9-23x, G 3.7-22x, H 2.4-25x, I 2.1-9.9x.
- keys in any order but close together: **D** (`croaring-044` + `folly-044`). Faster than A 1.91-4.8x, B 1.25-2.2x, C 0.99-3.7x, E 0.93-2.6x, F 2.6-4.6x, G 2.7-5.1x, H 1.82-3.7x, I 2.1-6.3x.
- rising keys close together: **H** (`croaring-003`). Faster than A 2.7-4.7x, B 1.86-4.8x, C 1.11-3.7x, D 1.12-2.8x, E 1.4-5.3x, F 0.94-1.43x, G 1.19-3.0x, I 1.11-5.0x.
- rising keys far apart: **D** (`croaring-044` + `folly-044`). Faster than A 4.4-6.1x, B 1.51-2.1x, C 1.01-4.1x, E 0.92-2.8x, F 2.5-4.7x, G 2.6-4.9x, H 1.95-4.2x, I 2.1-5.2x.

## Notes

- If the keys always rise, use the path `rising-keys-in-a-sorted-list`: it also has the walk through both lists, the fastest for a key every few entries.
