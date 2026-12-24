# Candidates with lower bounds

Problem: Up to 8 groups of points come with lower bounds from one vector test; find the nearest point, with a loop over the points of a group as the exact test.

## Versions

- **A**: every candidate that beat the old best is tested
- **B** `x264-001`: the bound is compared again when its turn comes
- **C** `embree-004`: the mask is computed again after a gain
- **D** `jolt-004`: the lowest bound first

## Go straight to

- shape: compact groups, or groups of about 32 points: **D** (`jolt-004`). Gain over A 0.92-3.4x, B 0.92-2.2x, C 0.95-2.5x.
- shape: wide groups of a few points: **A**. Gain over B 1.02-1.31x, C 1.10-1.48x, D 0.98-1.31x.
- Anything else: **D** (`jolt-004`), the best over all measured cases without special needs.

## Notes

- See the path `candidates-after-improvement` if the exact test is one chain of steps that depend on each other.
- The bounds must be true lower bounds, also after rounding, or B, C and D can miss the nearest.
- Not exactly the same result: within ties: the smallest distance is the same, but D may name another point at that distance.
