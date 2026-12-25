# Smoother of a control value

Problem: Smooth a control value sample by sample toward a target that changes once for a block.

Search words: one-pole, ramp, automation, smoothing filter

## Versions

- **A**: y = y + w * (target - y)
- **B** `opus-058`: a * y + b, with b worked out once for the block
- **C** `kfr-027`: only the distance to the target is multiplied, one sample at a time
- **D** `kfr-027`: the distance, eight samples at once by a ratio
- **E** `faust-012`: one test for each block whether the value has settled

## Go straight to

- size: one smoother; rate: the target hardly ever changes: **D** (`kfr-027`). Gain over A 13-64x, B 8.9-43x, C 4.8-21x, E 0.86-1.57x. Slower than E in "1 smoothers, blocks of 64, target jumps in one block of 1000, no gain" (compiled for plain x86-64).
- size: many smoothers, or a target that changes often: **D** (`kfr-027`). Gain over A 1.36-65x, B 1.10-43x, C 1.03-22x, E 1.09-22x.
- Anything else: **D** (`kfr-027`), the best over all measured cases without special needs. Gain over A 1.36-65x.

## Notes

- See the path `smoother-with-a-constant-gain` if the smoothed value is multiplied with a constant.
- See the path `voice-with-controls-that-settle` if an exponential or another costly function follows.
- See the path `glide-along-a-parabola` if the control follows a parabola and ends exactly at its target.
- C and D also have the smallest error and come to rest exactly on the target.
- A, B and E stop a little before the target, the farther away the smaller w is.
- Not exactly the same result: within a ten-thousandth of full scale for weights w of 0.001 or more; the error grows as w falls.
