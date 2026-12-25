# Far side of boxes with a margin

Problem: Test a ray against boxes so that rounding never makes it miss one: the far distance is made a little larger.

Search words: nan, ray tracing, aabb, slab test

## Versions

- **A**: minimum and maximum for each axis, then the far distance times the margin
- **B** `embree-030`: near and far side by the sign of the direction, then the far distance times the margin
- **C** `embree-030` + `ffmpeg-273`: the margin is multiplied into the inverse direction for the far side, once for the ray

## Go straight to

- size: any: **B** (`embree-030`). Gain over A 1.20-1.46x, C 0.96-0.99x.

## Notes

- See the path `near-far-side-of-boxes` if no margin is needed.
- Without a margin, a ray can slip through between two boxes that touch.
- All versions here test four boxes at a time, which are stored in groups of four.
- A direction of exactly 0 gives an infinite inverse, and 0 times infinity is NaN: replace such a direction by a tiny one.
- Not exactly the same result: within rounding: the margin is the same, but a hit at its very edge can differ.
