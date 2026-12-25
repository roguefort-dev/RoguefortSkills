# First crossing on a ray

Problem: Find where a ray first goes below a height field.

Search words: ray march, displacement, parallax, terrain

## Versions

- **A**: 512 equal steps, the first one below the ground is the hit
- **B**: 2,048 equal steps
- **C** `bevy-021`: 32 steps, then the last step is halved five times. Not if the heights have parts that are thinner than a step.
- **D** `bevy-021`: 32 steps, four halvings, then a straight line between both ends. Not if the heights have parts that are thinner than a step.
- **E** `bevy-021`: 128 steps, then two halvings. Not if the heights have parts that are thinner than a step.
- **F** `meshopt-020`: 32 steps, then three guesses from the heights at both ends. Not if the heights have parts that are thinner than a step.
- **G** `meshopt-020` + `bevy-021`: 32 steps, three guesses, then two halvings. Not if the heights have parts that are thinner than a step.
- **H** `ffx-005`: a pyramid with the greatest height of each block; blocks that the ray stays above are skipped as a whole

## Go straight to

- size: any: **F** (`meshopt-020`). Gain over A 6.9-9.1x, B 24-36x, C 1.06-1.10x, D 1.03-1.08x, E 2.5-2.9x, G 1.11-1.16x, H 2.0-5.3x.
  - If the heights have parts that are thinner than a step: **H** (`ffx-005`). Gain over A 1.31-4.1x, B 4.6-14x.

## Notes

- The pyramid has to be built again when the heights change.
- The pyramid (H) divides by the two horizontal parts of the direction: a ray along an axis or straight down needs a path of its own.
- Not exactly the same result: within the error of the steps: every version is an approximation; B misses the fewest thin parts, H comes next, the versions with 32 steps miss many of them.
