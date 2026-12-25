# Candidates after improvement

Problem: A cheap test of a block leaves several candidates; each gets an exact test that may improve the best result.

Search words: set bits, lower bound, sad, pruning

## Versions

- **A**: every candidate of the mask gets the exact test
- **B** `embree-004`: the mask is computed again after each improvement
- **C** `faiss-059`: the bound is compared once more right before the exact test
- **D** `jolt-004`: the candidate with the lowest bound goes first

## Go straight to

- size: few blocks; use: exact test of about 20 steps or more: **D** (`jolt-004`). Gain over A 1.38-4.2x, B 1.27-3.5x, C 1.26-2.5x.
- size: few blocks; use: cheap exact test; order: bounds in no order: **C** (`faiss-059`). Gain over A 1.04-1.18x, B 1.20-1.50x, D 1.11-1.86x.
- size: hundreds of blocks; use: costly exact test, or bounds in no order: **B** (`embree-004`). Gain over A 0.88-3.5x, C 0.82-1.64x, D 0.91-4.0x. Slower than A in "256 blocks, exact test of 20 steps, near bounds, falling, ns per block" (compiled with AVX-512), C in "256 blocks, exact test of 3 steps, near bounds, ns per block" (compiled for plain x86-64).
- use: cheap exact test; order: each candidate improves the result:
  - Compiled for plain x86-64: **A**. Gain over B 1.04-4.1x, C 0.86-1.23x, D 2.1-2.9x. Slower than C in "256 blocks, exact test of 3 steps, near bounds, falling, ns per block" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **C** (`faiss-059`). Gain over A 0.80-1.93x, B 0.96-2.7x, D 1.41-2.8x. Slower than A in "4 blocks, exact test of 3 steps, near bounds, falling, ns per block" (compiled with AVX-512).
- Anything else: **C** (`faiss-059`), the best over all measured cases without special needs. Gain over A 0.57-3.3x. Slower than A in "4 blocks, exact test of 20 steps, near bounds, falling, ns per block" (compiled with AVX-512).

## Notes

- See the path `candidates-with-lower-bounds` if the exact test is a loop over the few points of a group (nearest point).
- See the path `cheap-bound-before-exact-distance` if every shape still has to get its cheap test.
- The bounds must be true lower bounds, also after rounding, or B, C and D can miss the best.
- Not exactly the same result: within ties: the best value is the same, but D may name another candidate with that value.
