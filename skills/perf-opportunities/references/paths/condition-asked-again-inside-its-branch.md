# Condition asked again inside its branch

Problem: Simplify an expression tree in which a condition is tested again inside a branch or select that already depends on it.

Search words: constant folding, dead branch, optimizer

## Versions

- **A**: the tree as it is written
- **B** `ppsspp-128`: one pass that only folds constants
- **C** `mesa-077` + `ppsspp-128`: the pass also carries the known value of each condition into both sides of a branch
- **D** `mesa-077` + `ppsspp-128`: the same, for selects too, whose two sides are both computed

## Go straight to

- use: the time of the expression counts; shape: 3 to 12 different conditions in it: **D** (`mesa-077` + `ppsspp-128`). Gain over A 1.25-1.86x, B 1.07-1.62x, C 1.04-1.32x.
- use: the time of the expression counts; shape: about 64 different conditions, so they rarely repeat: **B** (`ppsspp-128`). Gain over A 1.16-1.19x, C 0.98-0.99x, D 0.94-0.99x.
- use: the time of the pass counts: **D** (`mesa-077` + `ppsspp-128`). Gain over A 0.96-3.0x, B 1.09-3.1x, C 0.95-1.32x.
- Anything else: **D** (`mesa-077` + `ppsspp-128`), the best over all measured cases without special needs. Gain over A 0.96-3.0x.

## Notes

- Right for whole numbers that wrap around. With real numbers, x * 0 is not 0 for NaN and infinity, and x + 0 is not x for -0: leave these two rules out.
- The value is known only as long as nothing in the branch can change the condition.
- x * 0 may become 0 only if x has no effect of its own (a call, an error).
