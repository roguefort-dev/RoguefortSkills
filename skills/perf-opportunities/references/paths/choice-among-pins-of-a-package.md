# Choice among pins of a package

Problem: Among the entries of one name, choose the first one in the allowed range that also meets a slow condition, or else the first one in the range.

Search words: predicate

## Versions

- **A**: the condition is tested for all entries, they are sorted by the answer, and the first one in the range is taken
- **B** `embree-012`: entries out of the range are left out first, then the rest is tested and sorted
- **C** `duckdb-006`: one walk keeps the best entry; the condition is tested only if the range fits and the best one so far can still be beaten
- **D** `curl-014`: one walk: first the range, then the condition; it returns at the first entry that meets both
- **E**: one walk with the condition first, then the range; it returns at the first entry that meets both

## Go straight to

- size: any: **D** (`curl-014`). Gain over A 1.26-42x, B 1.11-46x, C 0.98-9.2x, E 0.98-19x.

## Notes

- See the path `pins-of-a-package` if entries are only added and looked up.
- See the path `candidates-until-one-is-accepted` if candidates are made first and have scores of many values.
- The early return is right because an entry that meets the condition cannot be beaten by a later one. With more than two ranks return only at the highest.
