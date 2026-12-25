# Points at the same place

Problem: Give each point the number of the first point at exactly the same place.

Search words: weld, vertex dedup, hash table, mesh

## Versions

- **A**: each point is compared with all points before it
- **B**: a hash map with the point as key
- **C** `cycles-008`: the numbers are sorted by x + y + z, and points with equal sums are compared
- **D** `cycles-008` + `highway-006`: sum and number are packed into one 64-bit word, and those are sorted
- **E** `meshopt-077`: a table with open addressing that holds only numbers and compares through the list of points

## Go straight to

- size: any: **E** (`meshopt-077`). Gain over A 9.7-332x, B 2.7-27x, C 11-150x, D 1.61-105x.

## Notes

- See the path `pairs-of-points-that-lie-close` if points within a tolerance count as well.
- Many different points can share a sum (points on a whole-number grid): then the versions that sort by the sum fall far back.
- Turn -0 into +0 first and keep NaN out: B, D and E look at the bits.
