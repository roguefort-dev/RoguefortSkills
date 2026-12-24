# Sets checked for overlap

Problem: Check that no id occurs in two of many small sets, and name the first set that shares an id with an earlier one.

## Versions

- **A**: each set is compared with each earlier set, id by id
- **B** `bevy-004`: a filter of 64 bits for all ids seen; the earlier sets are compared only if all bits of an id are set
- **C** `bevy-004`: the same with a filter of 4,096 bits
- **D** `duckdb-001`: one bit for each possible id. Not if the ids do not lie in a small known range.
- **E**: a hash set of all ids seen
- **F**: all pairs of id and set are sorted; equal ids then stand side by side

## Go straight to

- size: about 4 sets of 4 ids: **A**. Gain over B 0.95-1.75x, C 1.92-2.1x, D 3.7-4.5x, E 6.7-7.6x, F 4.2-4.6x.
- size: about 32 sets: **D** (`duckdb-001`). Gain over A 6.9-7.9x, B 7.5-8.2x, C 1.74-1.99x, E 6.7-7.8x, F 7.5-8.3x.
  - If the ids do not lie in a small known range: **C** (`bevy-004`). Gain over A 3.8-4.0x, B 4.0-4.5x, E 3.6-4.5x, F 4.1-4.4x.
- size: 256 sets or more: **D** (`duckdb-001`). Gain over A 83-1911x, B 85-1909x, C 25-1898x, E 9.6-16x, F 14-29x.
  - If the ids do not lie in a small known range: **E**. Gain over A 8.6-124x, B 8.8-124x, C 2.6-123x, F 1.44-1.91x.
- Anything else: **E**, the best over all measured cases without special needs.

## Notes

- The filter must be much larger than the number of ids: when most of its bits are set, each set is compared with all earlier ones again.
- Not exactly the same result: within an id that stands twice in the same set: E and F report it, the others do not.
