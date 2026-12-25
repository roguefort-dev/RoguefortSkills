# Large records in three sort orders

Problem: Find the best place to cut a set of records in two, trying the order of each of three keys.

Search words: sah, kd-tree

## Versions

- **A**: the whole records are sorted by each key, and once more by the best one
- **B**: only the numbers of the records are sorted for each key, then the records are sorted once by the best one
- **C** `entt-003`: the numbers are sorted, and at the end each record moves once, along the cycles of the best order
- **D** `highway-006`: key and number are packed into one integer and sorted, then the records are sorted once
- **E** `highway-006` + `entt-003`: packed integers are sorted, and at the end each record moves once
- **F** `box2d-002`: keys are counted in 16 bins, only the borders of the bins are tried, and the records are parted once. Not exact.

## Go straight to

- size: any: **F** (`box2d-002`). Gain over A 3.5-12x, B 3.8-10x, C 3.2-7.6x, D 2.2-6.2x, E 1.41-3.2x.
  - If the result must be exact: **E** (`highway-006` + `entt-003`). Gain over A 2.2-5.7x, B 2.5-4.2x, C 2.0-2.5x, D 1.36-2.8x.

## Notes

- See the path `sort-wide-records-in-place` if there is only one key to sort by.
- Not exactly the same result: within the choice of the cut: F tries only the borders of 16 bins, its cut costs slightly more, and it leaves both sides unsorted.
