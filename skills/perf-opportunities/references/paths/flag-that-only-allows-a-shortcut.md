# Flag that only allows a shortcut

Problem: After a shape was moved or scaled, find out whether its flag "convex" can be kept; else compute it again.

Search words: invalidation, transform, skia

## Versions

- **A**: an exact test for a box or a round box
- **B**: no test, the flag is always computed again
- **C** `skia-016`: one loop over the points: every edge upright or flat; it says no too often, never yes by mistake
- **D** `folly-048`: the usual spelling (5 points, closed) is tested first, then the exact test
- **E** `sqlite-082`: the answer is kept in the shape. Not if the shape can change without a place where a stored answer is reset.

## Go straight to

- shape: plain boxes of five points: **E** (`sqlite-082`). Gain over A 18-33x, B 17-34x, C 4.5-15x, D 3.3-10x.
  - If the shape can change without a place where a stored answer is reset: **D** (`folly-048`). Gain over A 3.1-7.0x, B 3.2-7.1x, C 1.33-2.8x.
- shape: mostly boxes, many with extra points: **E** (`sqlite-082`). Gain over A 4.9-144x, B 3.9-154x, C 1.90-78x, D 4.2-146x.
  - If the shape can change without a place where a stored answer is reset: **C** (`skia-016`). Gain over A 1.73-2.7x, B 1.67-2.7x, D 1.64-2.7x.
- shape: hardly any boxes: **B**. Gain over A 0.98-2.3x, C 1.00-1.17x, D 0.99-2.3x, E 0.99-1.01x.
- Anything else: **C** (`skia-016`), the best over all measured cases without special needs. Gain over A 0.85-4.1x. Slower than A in "two boxes in one shape, 1000 shapes, ns per shape" (compiled with AVX-512).

## Notes

- The time to make the stored answer was not measured.
- Not exactly the same result: within shapes that were flattened to a line or a point: C, D and E can keep the flag of such a box, A and B take it away.
