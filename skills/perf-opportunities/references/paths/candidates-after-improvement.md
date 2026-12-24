# Candidates after improvement

Problem: A cheap test of a block leaves several candidates; each gets an exact test that may improve the best result.

## Versions

- **A**: every candidate of the mask gets the exact test
- **B** `embree-004`: the mask is computed again after each improvement
- **C** `faiss-059`: the bound is compared once more right before the exact test
- **D** `jolt-004`: the candidate with the lowest bound goes first

## Go straight to

- size: few blocks; use: exact test of about 20 steps or more: **D** (`jolt-004`). Gain over A 1.39-3.9x, B 1.29-3.2x, C 1.20-2.7x.
- size: few blocks; use: cheap exact test; order: bounds in no order: **C** (`faiss-059`). Gain over A 1.10-1.23x, B 1.18-1.38x, D 1.08-1.63x.
- size: hundreds of blocks; use: costly exact test, or bounds in no order: **B** (`embree-004`). Gain over A 0.88-2.3x, C 0.86-1.24x, D 0.92-2.6x. Slower than A in "256 blocks, exact test of 20 steps, near bounds, falling, ns per block" (compiled with AVX-512), C in "256 blocks, exact test of 3 steps, near bounds, ns per block" (compiled for plain x86-64).
- use: cheap exact test; order: each candidate improves the result: **A**. Gain over B 1.01-3.8x, C 1.10-2.1x, D 1.66-2.7x.
- Anything else: **D** (`jolt-004`), the best over all measured cases without special needs.

## Notes

- See the path `candidates-with-lower-bounds` if the exact test is a loop over the few points of a group (nearest point).
- The bounds must be true lower bounds, also after rounding, or B, C and D can miss the best.
- Not exactly the same result: within ties: the best value is the same, but D may name another candidate with that value.
