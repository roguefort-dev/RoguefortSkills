# Candidates after improvement

Problem: A cheap test of a block leaves several candidates; each gets an exact test that may improve the best result.

## Versions

- **A**: every candidate of the mask gets the exact test
- **B** `embree-004`: the mask is computed again after each improvement
- **C** `faiss-059`: the bound is compared once more right before the exact test
- **D** `jolt-004`: the candidate with the lowest bound goes first

## Go straight to

- exact test of about 20 steps or more, few blocks: **D** (`jolt-004`). Faster than A 1.39-3.9x, B 1.29-3.2x, C 1.21-2.7x.
- cheap exact test, or many blocks: **C** (`faiss-059`). Faster than A 1.07-2.2x, B 0.81-1.38x, D 0.93-2.5x. Slower in some cases than B (most in "256 blocks, exact test of 20 steps, far bounds, ns per block", all instructions).
- cheap exact test and candidates that improve all the time: **A** (as described above). Faster than B 1.01-3.8x, C 1.1-2.1x, D 1.66-2.7x.
