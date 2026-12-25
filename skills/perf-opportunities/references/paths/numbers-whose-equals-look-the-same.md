# Numbers whose equals look the same

Problem: Sort a list of plain numbers, where nobody can tell two equal ones apart.

Search words: unstable sort, quicksort, pattern-defeating, duplicates

## Versions

- **A**: a list of row numbers is sorted, stable, by the numbers they point to, and the numbers are then fetched in this order
- **B**: a stable sort of the numbers
- **C** `mold-013`: the unstable sort of the library
- **D**: a partitioning written by hand, without a guard against bad inputs

## Go straight to

- size: any: **C** (`mold-013`). Gain over A 1.46-2.2x, B 1.05-1.52x, D 1.10-5.5x.

## Notes

- See the path `page-out-of-a-sorted-list` if only a part of the sorted list is shown, or rows hang on the numbers.
- See the path `quicksort-with-the-first-item-as-pivot` if the list is sorted by a quicksort of your own.
- Floats need care: 0 and -0 are equal but look different, and "not a number" has no place in the order.
- The partitioning written by hand can take quadratic time.
