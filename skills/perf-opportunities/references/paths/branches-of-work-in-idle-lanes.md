# Branches of work in idle lanes

Problem: Some lanes hold an item with several equal branches of work, other lanes are idle; run all branches.

Search words: simt, divergence, ray

## Versions

- **A**: each lane runs all branches of its own item, one after the other
- **B** `cycles-087`: an item gives branches to idle lanes, and each lane that got one runs it on its own

## Go straight to

- hits: 9 of 10 lanes are idle (fewest rounds): **B** (`cycles-087`). Gain over A 2.0-4.0x.
- hits: half of the lanes are idle (fewest rounds): **B** (`cycles-087`). Gain over A 1.00-1.33x.
- hits: 1 lane in 10 is idle (fewest rounds): **A**. Gain over B 1.00x.

## Notes

- See the path `paths-through-stages-in-lane-groups` if the lanes of a group need different kinds of work.
- Nothing was timed: the steps are counted in a model, and every step is assumed to cost the same. Copying the state of an item to another lane is not in them.
- Not exactly the same result: within rounding, if the results of the branches are added up.
