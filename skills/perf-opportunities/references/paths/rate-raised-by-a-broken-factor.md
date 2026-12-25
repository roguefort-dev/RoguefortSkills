# Rate raised by a broken factor

Problem: Raise the sample rate by a factor that is not a whole number, such as 44,100 to 192,000.

Search words: resampler, polyphase, sinc, interpolation, upsample

## Versions

- **A** `r8brain-011`: one doubling, then a filter for each output whose weights are worked out from stored curves, at the high rate
- **B** `r8brain-002` + `r8brain-011`: one doubling, then the filter with weights from curves at the lowest rate that is enough; doublings with short filters behind it
- **C** `kfr-056`: one doubling, then a stored filter for each phase of the ratio. Not if the two rates have no small common ratio, or the ratio changes while it runs.
- **D** `kfr-056`: a stored filter for each phase, straight from the input. Not if the two rates have no small common ratio, or the ratio changes while it runs.
- **E** `r8brain-002` + `kfr-056`: a stored filter for each phase straight from the input at the lowest rate that is enough; doublings behind it. Not if the two rates have no small common ratio, or the ratio changes while it runs.
- **F** `r8brain-002` + `kfr-056`: one doubling, a stored filter for each phase at the lowest rate that is enough; doublings behind it. Not if the two rates have no small common ratio, or the ratio changes while it runs.

## Go straight to

- rate: up by less than about 5 (none or one doubling fits behind the uneven step): **C** (`kfr-056`). Gain over A 1.61-2.8x, B 1.36-2.4x, D 1.40-3.1x, E 1.22-2.3x, F 0.98-1.06x.
  - If the two rates have no small common ratio, or the ratio changes while it runs: **B** (`r8brain-002` + `r8brain-011`). Gain over A 0.99-1.42x.
- rate: up by about 8 or more (two or more doublings fit behind it): **F** (`r8brain-002` + `kfr-056`). Gain over A 2.4-5.9x, B 1.20-2.0x, C 1.26-1.75x, D 2.9-8.3x, E 1.13-2.0x.
  - If the two rates have no small common ratio, or the ratio changes while it runs: **B** (`r8brain-002` + `r8brain-011`). Gain over A 1.63-3.9x.
- Anything else: **B** (`r8brain-002` + `r8brain-011`), the best over all measured cases without special needs. Gain over A 0.99-3.9x.

## Notes

- See the path `rate-raised-by-a-power-of-two` if the factor is 2, 4, 8 and so on.
- See the path `weights-for-any-fraction` for the way the weights for each fraction are stored.
- See the path `row-made-longer-with-mirrored-weights` if the factor is 2, 4 or 8 and each output needs only 5 inputs.
- Where no doubling fits behind the uneven step, the first two versions are the same, and so are the two with a doubling and stored filters.
- Not exactly the same result: within what the filters leave of wrong tones: at least 102 dB below the tone, a little different for each version.
