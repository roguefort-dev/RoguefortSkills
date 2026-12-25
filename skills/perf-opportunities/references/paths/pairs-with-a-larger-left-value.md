# Pairs with a larger left value

Problem: For each row of a list "right", in the order of its values, find the first larger row of a sorted list "left"; rows without one are left out.

Search words: merge join, inequality join, galloping, asof

## Versions

- **A**: the right rows are sorted; each one walks from the start of the left list to its first match
- **B**: the right rows are sorted; each one does a binary search
- **C** `duckdb-013`: the right rows are sorted; one sweep, the place in the left list only moves on
- **D** `datafusion-005`: right rows that are not below the largest left row are dropped before the sort; the rest do a binary search
- **E** `datafusion-005` + `duckdb-013`: rows are dropped as in D, the rest are sorted and go through one sweep

## Go straight to

- hits: few right rows have a match: **D** (`datafusion-005`). Gain over A 408-2902x, B 19-28x, C 9.1-38x, E 1.05-29x.
- hits: half or more of the right rows have a match; size: both lists about equally long: **E** (`datafusion-005` + `duckdb-013`). Gain over A 11-178x, B 1.17-2.8x, C 0.93-1.59x, D 1.20-1.55x.
- hits: half or more of the right rows have a match; size: the left list about 100 times as long: **D** (`datafusion-005`). Gain over B 0.91-1.65x, C 1.17-2.0x, E 1.15-1.73x.
- Anything else: **D** (`datafusion-005`), the best over all measured cases without special needs. Gain over A 9.0-2902x.

## Notes

- See the path `rows-with-a-larger-partner` if only the rows without a partner are wanted.
- Leave out NULL and NaN on both sides first: they match nothing, and a NaN has no place in the order.
- If right rows with equal values can be told apart (by a row number), sort by value and number: an unstable sort may put them in another order in D and E than in A to C.
