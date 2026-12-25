# Best step with eight at once

Problem: Find the best of 64 steps of one parameter, with the cost of eight steps computed in one pass, one in each lane.

Search words: grid, grid search, brute force

## Versions

- **A**: all 64 steps in eight passes
- **B**: every 2nd step in four passes. Not exact. Not if the cost can have several valleys.
- **C**: every 4th step in two passes. Not if the result may not be clearly worse than the best one. Not exact. Not if the cost can have several valleys.
- **D** `soundtouch-001`: one pass over every 8th step, one over eight steps around the best. Not exact. Not if the cost can have several valleys.

## Go straight to

- shape: the cost has one valley: **D** (`soundtouch-001`). Gain over A 3.6-4.0x, B 1.83-2.0x, C 0.91-0.97x.
  - If the result must be exact: **A**.

## Notes

- See the path `best-step-of-one-parameter` if a pass computes the cost of one step.
- Not exactly the same result: within the loss: B, C and D can end beside the best step.
