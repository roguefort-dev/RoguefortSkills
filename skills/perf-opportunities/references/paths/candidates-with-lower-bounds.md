# Candidates with lower bounds

Problem: Up to 8 candidates come with lower bounds, then each one gets an exact test.

## Versions

- **A**: every candidate that beat the old best is tested
- **B** `x264-001`: the bound is compared again when its turn comes
- **C** `embree-004`: the mask is computed again after a gain
- **D** `jolt-004`: the lowest bound first

## Go straight to

- compact groups, or groups of about 32 points: **D** (`jolt-004`). Faster than A 0.92-3.4x, B 0.92-2.2x, C 0.95-2.5x.
- wide groups of a few points: **A** (as described above). Faster than B 1.02-1.31x, C 1.1-1.48x, D 0.98-1.31x.
