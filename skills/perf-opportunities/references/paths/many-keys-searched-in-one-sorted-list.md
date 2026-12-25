# Many keys searched in one sorted list

Problem: Find the places of many keys in one sorted list.

Search words: interleave, galloping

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

- order: rising keys, close together or in a small list: **H** (`croaring-003`). Gain over A 2.6-4.4x, B 1.85-4.8x, C 1.10-3.6x, D 1.11-2.8x, E 1.39-5.5x, F 1.03-1.45x, G 1.20-3.1x, I 1.10-5.0x.
- order: keys in any order, or rising keys far apart: **D** (`croaring-044` + `folly-044`). Gain over A 1.91-8.9x, B 1.25-8.0x, C 0.99-6.6x, E 0.92-3.7x, F 2.5-23x, G 2.6-22x, H 1.83-24x, I 2.1-9.5x.
- Anything else: **D** (`croaring-044` + `folly-044`), the best over all measured cases without special needs. Gain over A 1.24-8.9x.

## Notes

- See the path `rising-keys-in-a-sorted-list` if no key is ever smaller than the key before it: only there the walk through both lists is compared.
- See the path `both-ends-of-a-range` if each query asks for both ends of a range.
