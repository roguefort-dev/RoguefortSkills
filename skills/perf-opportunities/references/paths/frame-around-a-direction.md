# Frame around a direction

Problem: Find two unit vectors at right angles to a unit vector and to each other.

Search words: cross product, orthonormal basis, tangent frame, reciprocal

## Versions

- **A**: cross product with a helper axis, or with another axis if both are nearly parallel, divided by its length; then a second cross product
- **B** `ffx-019`: the same, with the reciprocal root taken from the bits of the float and one Newton step. Not exact.
- **C**: the smaller of x and y is taken as zero, one root
- **D** `bevy-070`: no root; the sign of z is a factor, so that the one division never comes near zero
- **E**: no root; a fixed pair close to the pole z = -1, where the division would fail. Not exact.

## Go straight to

- size: any: **D** (`bevy-070`). Gain over A 1.03-2.5x, B 0.99-2.5x, C 1.13-2.8x, E 0.98-3.6x.

## Notes

- E loses digits close to the pole.
- In D the sign of z must be 1 or -1, also for z = 0; a sign function that gives 0 there breaks it.
- Measured with x, y and z in arrays of their own, so that the compiler can make lanes.
- Not exactly the same result: within a turn around the direction: each version gives another valid pair.
