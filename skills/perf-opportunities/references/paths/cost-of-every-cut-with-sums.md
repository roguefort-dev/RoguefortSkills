# Cost of every cut with sums

Problem: Find the best place to cut a row of bins in two, where the cost of a side comes from sums over its bins.

Search words: sah, gradient, decision tree

## Versions

- **A**: for each cut, both sides are added up from all their bins
- **B** `meshopt-017`: a loop from the right stores the sums of each right side, a loop from the left adds up the left side
- **C** `brotli-017`: sums from the start in an array; the right side is the total less the left side
- **D**: the total first, then one running sum; the right side is the total less that sum, nothing is stored

## Go straight to

- size: any: **B** (`meshopt-017`). Gain over A 2.3-241x, C 1.03-1.09x, D 0.96-1.06x.

## Notes

- See the path `cost-of-every-cut` if a side needs a smallest or largest value, which cannot be subtracted.
- Right for whole numbers. With real numbers the last digits differ in all versions, so another cut may win if two are nearly equal; the total less the left side (C, D) loses the most digits: take B.
