# Late small terms of a recursion

Problem: Add up what comes back over many levels of a recursion whose terms get smaller; stop early with a small error.

Search words: ambient occlusion, path tracing, russian roulette

## Versions

- **A**: nothing is added behind the last level
- **B** `cycles-022`: behind the last level the average of the scene stands for all that is left out
- **C** `bevy-020`: behind the first level only one branch is followed, taken by chance, and it ends by chance with a higher weight for the rest

## Go straight to

- size: any: **B** (`cycles-022`). Gain over A 9.0-297x, C 15-2540x.

## Notes

- The estimate needs an average that is close to what the left-out levels would see.
- Not exactly the same result: within the error that is asked for: the versions are compared at the time they need for the same error.
