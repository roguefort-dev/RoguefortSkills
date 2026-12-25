# Cost of every cut

Problem: Find the best place to cut a row of bins in two, where the cost of a side comes from the box around its bins.

Search words: sweep, sah, bvh, surface area

## Versions

- **A**: for each cut, the boxes of both sides are merged from all their bins
- **B** `meshopt-017`: one loop runs from both ends and stores the costs of both sides, a second one adds them
- **C** `meshopt-017`: a loop from the right stores the cost of each right side, a loop from the left adds the left side and keeps the best
- **D** `meshopt-017`: the same two loops with the box in two vector registers

## Go straight to

- size: any: **D** (`meshopt-017`). Gain over A 3.5-898x, B 1.26-1.36x, C 1.20-1.27x.

## Notes

- See the path `cost-of-every-cut-with-sums` if the cost of a side comes from sums, which can be subtracted.
- Boxes cannot be subtracted, so a running total does not work here.
- NaN in a box gives another best cut from version to version if the comparisons are written the other way round.
