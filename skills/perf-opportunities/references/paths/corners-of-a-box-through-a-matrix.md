# Corners of a box through a matrix

Problem: Find the rectangle on the screen that covers a box after a projection.

Search words: occlusion, aabb

## Versions

- **A**: eight products of the matrix with a corner, then the division and the least and greatest values
- **B** `bevy-067`: one product for the first corner; the others by adding the three columns times the edges
- **C** `bevy-067`: the same, with the corners as four arrays of eight numbers

## Go straight to

- size: any: **B** (`bevy-067`). Gain over A 5.6-9.1x, C 0.97-1.04x.

## Notes

- See the path `upright-box-around-a-turned-box` if there is no projection and an upright box is wanted.
- A box that reaches behind the camera has corners with a divisor of 0 or below: test for that first, in every version.
- Not exactly the same result: within rounding (the last bits of a float, more where large numbers cancel).
