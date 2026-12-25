# Gains that are mostly neutral

Problem: Multiply blocks of samples by a gain that is fixed, one for a block or one for each sample.

Search words: smoothing, mixer, ramp

## Versions

- **A**: the kind of the gain is tested for each sample
- **B**: the kind is tested once, with a loop for each kind
- **C** `dolphin-034`: each channel keeps a pointer to the function for its kind
- **D** `ppsspp-086`: the kind is tested once, and a gain of 0 fills the block with zeros, a gain of 1 copies it or does nothing. Not if samples can be NaN or infinite.

## Go straight to

- size: blocks of about 64 samples: **B**. Gain over A 4.0-6.5x, C 1.10-1.34x, D 0.85-1.20x. Slower than D in "95% neutral, blocks of 64, in place (with a copy that fills the buffer)" (compiled for plain x86-64).
- size: blocks of about 1,000 samples; rate: hardly any gain is 0 or 1: **C** (`dolphin-034`). Gain over A 4.0-6.2x, B 0.99-1.05x, D 0.99-1.01x.
- size: blocks of about 1,000 samples; rate: more than half of the gains are 0 or 1: **D** (`ppsspp-086`). Gain over A 4.7-7.0x, B 1.06-1.34x, C 1.07-1.33x.
  - If samples can be NaN or infinite: **C** (`dolphin-034`). Gain over A 4.0-6.2x, B 0.99-1.05x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 3.9-6.5x.

## Notes

- See the path `filter-before-a-gain-of-zero` if the samples are computed first and only then multiplied.
- In C the pointer must be set again when the kind of the gain changes.
- Not exactly the same result: within the sign of zero.
