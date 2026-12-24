# Smoother of a control value

Problem: Smooth a control value sample by sample toward a target that changes once for a block.

## Versions

- **A**: y = y + w * (target - y)
- **B** `opus-058`: a * y + b, with b worked out once for the block
- **C** `kfr-027`: only the distance to the target is multiplied, one sample at a time
- **D** `kfr-027`: the distance, eight samples at once by a ratio
- **E** `faust-012`: one test for each block whether the value has settled

## Go straight to

- size: one smoother; rate: the target hardly ever changes: **E** (`faust-012`). Gain over A 17-57x, B 12-38x, C 6.2-19x, D 0.95-1.34x.
- size: many smoothers, or a target that changes often: **D** (`kfr-027`). Gain over A 1.37-49x, B 1.10-31x, C 1.03-16x, E 1.11-22x.
- Anything else: **D** (`kfr-027`), the best over all measured cases without special needs.

## Notes

- See the path `smoother-with-a-constant-gain` if the smoothed value is multiplied with a constant.
- See the path `voice-with-controls-that-settle` if an exponential or another costly function follows.
- C and D also have the smallest error and come to rest exactly on the target.
- A, B and E stop a little before the target, the farther away the smaller w is.
- Not exactly the same result: within a ten-thousandth of full scale for weights w of 0.001 or more; the error grows as w falls.
