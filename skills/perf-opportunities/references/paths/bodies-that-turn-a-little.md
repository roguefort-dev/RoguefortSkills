# Bodies that turn a little

Problem: Move many bodies on by a small turn in each step and turn their corners.

Search words: sine, tangent, sincos, rotation matrix

## Versions

- **A**: each body keeps its angle; cosine and sine come from the library in every step
- **B**: the same with a polynomial for cosine and sine that the compiler can run in lanes
- **C** `box2d-037`: each body keeps cosine and sine; the turn times (-s, c) is added, then the pair is brought back to length one. Not if bodies can turn by much more than 1/60 radian in a step, or the angle must stay exact.
- **D** `opus-072`: each body keeps cosine and sine; the pair is turned by the cosine and sine of the small step, both from short series

## Go straight to

- size: any: **C** (`box2d-037`). Gain over A 4.4-14x, B 1.19-1.47x, D 1.04-1.19x.
  - If bodies can turn by much more than 1/60 radian in a step, or the angle must stay exact: **D** (`opus-072`). Gain over A 3.7-13x, B 1.14-1.24x.

## Notes

- See the path `sine-and-cosine-of-every-angle` if the angles are not the last ones plus a small step.
- With turns of up to 1/3 radian in a step C was off by several radians after 1,000 steps.
- C and D do not know the angle; take it from the pair by an arc tangent where it is shown.
- The short series of D were tested for turns of up to 1/3 radian in a step. For much larger ones take the cosine and sine of the library.
- Not exactly the same result: within 0.00012 radians after 1,000 steps for A, B and D; C lags behind, 0.0015 radians after 1,000 steps with turns of up to 1/60 radian in a step.
