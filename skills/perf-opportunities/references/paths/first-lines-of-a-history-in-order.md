# First lines of a history in order

Problem: Print the newest versions of a history that pass a filter, children always before their parents, up to a limit.

## Versions

- **A**: children of all versions are counted, all versions are put in order, then the filter and the limit are applied
- **B** `kafka-023`: children of all versions are counted; the filter is applied during the walk, which stops at the limit
- **C** `kafka-023` + `meshopt-013`: the same; the counts lie in one kept array and carry the number of the question, so nothing is cleared
- **D** `git-068` + `git-020`: children are counted only down to the level of the version that comes next. Not if the versions have no stored level number.
- **E** `git-068` + `git-020` + `meshopt-013`: the same with the kept array of numbered counts. Not if the versions have no stored level number.

## Go straight to

- use: only the first lines are wanted: **E** (`git-068` + `git-020` + `meshopt-013`). Gain over A 66-1399x, B 37-768x, C 12-285x, D 1.63-1.91x.
  - If the versions have no stored level number: **C** (`kafka-023` + `meshopt-013`). Gain over A 4.9-6.1x, B 2.7-3.3x.
- use: all lines are wanted: **C** (`kafka-023` + `meshopt-013`). Gain over A 1.69-1.97x, B 1.79-1.98x, D 1.87-2.1x, E 1.07-1.19x.
- Anything else: **C** (`kafka-023` + `meshopt-013`), the best over all measured cases without special needs.

## Notes

- The level of a version is one more than the largest level of its parents.
- The kept array has a place for each version. Clear it when the number of the question wraps around.
- B to E test the limit after a line was added: answer a limit of 0 before the walk.
