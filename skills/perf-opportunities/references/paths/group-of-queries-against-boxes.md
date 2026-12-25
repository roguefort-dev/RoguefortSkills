# Group of queries against boxes

Problem: Find which of a group of query rectangles touch which of many rectangles; neighbouring rectangles lie near each other in the array.

Search words: tile, narrow phase, broadphase, aabb, culling

## Versions

- **A**: every query against every rectangle, four comparisons
- **B** `box2d-044`: every pair, the four comparisons in one vector compare
- **C** `embree-003`: the rectangle around all queries is tested first, the single queries only if it touches
- **D** `embree-003` + `box2d-044`: the same with one vector compare for each test
- **E** `meshopt-005` + `box2d-044`: a bound around each block of 32 rectangles, made in advance, is tested against each query; only the queries that touch it go on
- **F** `embree-003` + `meshopt-005` + `box2d-044`: the rectangle around all queries against the bound of each block, then against each rectangle, then the single queries

## Go straight to

- shape: queries close together: **F** (`embree-003` + `meshopt-005` + `box2d-044`). Gain over A 7.1-318x, B 5.0-224x, C 1.59-16x, D 1.08-13x, E 2.7-13x.
- shape: queries spread over the whole area: **E** (`meshopt-005` + `box2d-044`). Gain over A 2.4-36x, B 1.37-31x, C 2.0-37x, D 1.28-29x, F 1.05-29x.
- Anything else: **E** (`meshopt-005` + `box2d-044`), the best over all measured cases without special needs. Gain over A 2.4-36x.

## Notes

- The bounds must be made again when rectangles move.
