# Positions by a broken step

Problem: Work out whole read positions that grow by a broken step, not below zero and not above a limit.

Search words: resample, nearest, clamp, fixed point, scaling

## Versions

- **A**: each position is start + count * step in floats, limited and cut to a whole number
- **B** `meshopt-058`: the step is a whole number with 16 bits behind the point; it is added each time, and a shift gives the position. Not if a position can reach 32,768 before it is limited.

## Go straight to

- size: lists of about 4,000 positions: **B** (`meshopt-058`). Gain over A 3.2-4.7x.
  - If a position can reach 32,768 before it is limited: **A**.

## Notes

- See the path `position-limited-by-a-real-number` if the offsets come from a list.
- See the path `position-of-each-output-between-inputs` if the part behind the point is needed too.
- The fixed-point step is rounded once, and the error grows with the length of the list. In the test about 3 in 100 positions were off by one after up to 4,096 steps. Start again from an exact position for each block.
- Not exactly the same result: within one position, for lists of up to about 65,000 positions.
