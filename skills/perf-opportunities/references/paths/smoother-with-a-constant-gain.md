# Smoother with a constant gain

Problem: Smooth a control value sample by sample toward a target that changes once for a block, and multiply it with a constant gain.

Search words: one-pole, ramp, fader, automation

## Versions

- **A**: y = y + w * (target - y), the gain applied to each output
- **B**: the same, the gain applied to the target
- **C** `opus-058`: a * y + b, with b worked out once for the block, the gain applied to each output
- **D** `opus-058`: a * y + b, with the gain already in b
- **E** `kfr-027`: the distance to the target, eight samples at once by a ratio, the gain applied to the target

## Go straight to

- size: any: **E** (`kfr-027`). Gain over A 1.61-61x, B 1.44-61x, C 1.22-41x, D 1.09-41x.

## Notes

- See the path `smoother-of-a-control-value` if there is no gain.
- See the path `glide-along-a-parabola` if the control follows a parabola.
- If the gain can change while the value moves, a state that holds the gain (B, D, E) must be scaled with it.
- Not exactly the same result: within a ten-thousandth of full scale for weights w of 0.001 or more; the error grows as w falls.
