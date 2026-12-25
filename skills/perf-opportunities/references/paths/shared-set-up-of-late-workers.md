# Shared set up of late workers

Problem: Several workers do a piece of work together that needs one set-up first, and they arrive at different times.

Search words: latch, arena

## Versions

- **A**: a barrier: all wait for the last worker, then one of them does the set-up
- **B**: one fixed worker does the set-up, the others wait for it
- **C** `h2o-097`: the first worker to arrive does the set-up
- **D** `onetbb-063`: the first to arrive begins the set-up, and those who come meanwhile take parts of it. Not if the set-up cannot be cut into parts.

## Go straight to

- size: any (fewest set-up times): **D** (`onetbb-063`). Gain over A 1.09-537x, B 1.05-1.78x, C 1.00-1.78x.
  - If the set-up cannot be cut into parts: **C** (`h2o-097`). Gain over A 1.00-427x, B 1.00-1.53x.

## Notes

- See the path `shared-resource-made-once` if the result of the set-up is kept for all later requests.
- If the work is much longer than the set-up, there is little to gain; most is gained if a worker comes late or not at all.
- Nothing was timed: the times come from a counted model with 8 workers. The cost of locks and of waking is not in it.
- A never ends if one worker does not come, and B never ends if its fixed worker does not come.
