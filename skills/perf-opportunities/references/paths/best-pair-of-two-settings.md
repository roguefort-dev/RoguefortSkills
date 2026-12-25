# Best pair of two settings

Problem: Find the best pair of two settings with n values and two signs each; the total cost is a cost of each setting plus a small term that depends only on the signs.

Search words: exhaustive search, rate-distortion, codebook

## Versions

- **A**: four nested loops compute both costs for each pair
- **B**: the cost of the outer setting is computed before the inner loop
- **C** `x264-015`: the same, and the inner loop is left out if the outer cost alone reaches the best total
- **D** `ffmpeg-051`: all costs of each setting are computed once into tables, then all sums are compared
- **E** `svtav1-015`: the best value of each setting is found alone for each sign, then the four combinations of signs are compared
- **F** `svtav1-015`: the same, and a loop ends after three values in a row that are not better. Not if the cost of a setting can fall again after it has risen or stood still.

## Go straight to

- size: any: **F** (`svtav1-015`). Gain over A 24-510x, B 14-260x, C 4.9-52x, D 1.77-14x, E 1.55-4.0x.
  - If the cost of a setting can fall again after it has risen or stood still: **E** (`svtav1-015`). Gain over A 16-128x, B 8.9-65x, C 3.1-13x, D 1.14-3.5x.

## Notes

- E and F are right only if the joint term does not depend on the values themselves. If it does, take the tables (D).
- C needs costs that are never negative.
- With real numbers the parts are added in another order: two nearly equal pairs can change places.
