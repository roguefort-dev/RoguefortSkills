# Sets checked for overlap

Problem: Check that no id occurs in two of many small sets, and name the first set that shares an id with an earlier one.

Search words: disjoint

## Versions

- **A**: each set is compared with each earlier set, id by id
- **B** `bevy-004`: a filter of 64 bits for all ids seen; the earlier sets are compared only if all bits of an id are set
- **C** `bevy-004`: the same with a filter of 4,096 bits
- **D** `duckdb-001`: one bit for each possible id. Not if the ids do not lie in a small known range.
- **E**: a hash set of all ids seen
- **F**: all pairs of id and set are sorted; equal ids then stand side by side

## Go straight to

- size: about 4 sets of 4 ids: **A**. Gain over B 0.97-1.74x, C 1.87-2.1x, D 3.7-4.5x, E 6.2-6.9x, F 4.2-4.8x.
- size: about 32 sets: **D** (`duckdb-001`). Gain over A 6.9-7.9x, B 7.6-8.2x, C 1.73-2.1x, E 4.5-5.0x, F 7.4-8.3x.
  - If the ids do not lie in a small known range: **C** (`bevy-004`). Gain over A 3.7-4.1x, B 3.8-4.5x, E 2.4-2.6x, F 3.9-4.4x.
- size: 256 sets or more: **D** (`duckdb-001`). Gain over A 91-1909x, B 93-1908x, C 28-1896x, E 5.3-11x, F 15-29x.
  - If the ids do not lie in a small known range: **E**. Gain over A 17-233x, B 18-233x, C 5.2-231x, F 2.7-3.6x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.14-233x. Slower than A in "4 sets, last hits" (compiled for plain x86-64).

## Notes

- The filter must be much larger than the number of ids: when most of its bits are set, each set is compared with all earlier ones again.
- The hash set was timed with a cheap hash. A hash that resists chosen keys is slower.
- Not exactly the same result: within an id that stands twice in the same set: E and F report it, the others do not.
