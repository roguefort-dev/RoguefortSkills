# Two smallest of a few numbers

Problem: Find the smallest and the second smallest of 4 or 9 numbers, such as distances to points around a place.

Search words: sorting network, branchless, top two, worley noise

## Versions

- **A**: the numbers are sorted, and the first two are taken
- **B**: one loop keeps the best two with comparisons and branches
- **C** `libdeflate-032`: one loop keeps the best two without a branch: second = min(second, max(first, x)), then first = min(first, x)
- **D** `wgn-006`: the numbers as rows of 2 or 3: smaller and larger ones lane by lane, then a few exchanges in the last row
- **E** `wgn-006`: the same exchange, with 8 groups at once, one in each lane

## Go straight to

- size: 4 numbers; use: many groups lie one after the other in an array, and one loop goes over them: **C** (`libdeflate-032`). Gain over A 2.8-46x, B 3.6-51x, D 1.37-3.0x, E 1.27-7.2x.
- size: 9 numbers; use: many groups lie one after the other in an array, and one loop goes over them: **C** (`libdeflate-032`). Gain over A 1.45-36x, B 1.73-24x, D 0.97-1.39x, E 1.08-1.81x.
- size: 4 numbers; use: one group at a time, with other work between the groups: **D** (`wgn-006`). Gain over A 1.75-15x, B 2.1-17x, C 1.12-1.15x.
- size: 9 numbers; use: one group at a time, with other work between the groups: **D** (`wgn-006`). Gain over A 1.39-16x, B 1.62-11x, C 1.00-1.04x.
- Anything else: **C** (`libdeflate-032`), the best over all measured cases without special needs. Gain over A 1.34-46x.

## Notes

- See the path `cell-with-random-points` if only the nearest point is wanted.
- In one loop over many groups the compiler joins neighbouring groups of C into lanes. It cannot do so if other work stands between them. With 9 numbers, one group at a time, C and D are equal within a few percent.
- B, C and E begin with infinity in both places. The largest finite number would be wrong if a distance is infinite.
- Only the values are found. If the places are wanted too, each exchange must also carry them.
- Not exactly the same result: within the special values: with NaN among the numbers, or zeros of both signs, the versions can differ.
