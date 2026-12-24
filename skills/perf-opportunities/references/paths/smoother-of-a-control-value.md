# Smoother of a control value

Problem: Smooth a control value sample by sample toward a target that changes once for a block.

## Versions

- **A**: y = y + w * (target - y)
- **B** `opus-058`: a * y + b, with b worked out once for the block
- **C** `kfr-027`: only the distance to the target is multiplied, one sample at a time
- **D** `kfr-027`: the distance, eight samples at once by a ratio
- **E** `faust-012`: one test for each block whether the value has settled
- **F**: (with a gain) the gain applied to each output
- **G**: (with a gain) the gain applied to the target
- **H** `opus-058`: (with a gain) as B, gain on the output
- **I** `opus-058`: (with a gain) as B, gain on the target
- **J** `kfr-027`: (with a gain) as D, gain on the target

## Go straight to

- no gain: **D** (`kfr-027`). Faster than A 1.37-52x, B 1.1-35x, C 1.03-17x, E 0.74-22x. Slower in some cases than E (most in "1 smoothers, blocks of 64, target jumps in one block of 1000, no gain", plain x86-64). One smoother that nearly always rests: test it once for a block as well (`faust-012`).
- with a gain: **J** (`kfr-027`). Faster than F 1.61-61x, G 1.47-61x, H 1.21-42x, I 1.12-41x.

## Notes

- D and J also have the smallest error and come to rest exactly on the target.
- If an exponential or another costly function follows, see the path `voice-with-controls-that-settle`.
