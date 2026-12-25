# Many resonators on one input

Problem: Run a bank of resonators on one input and add their outputs.

Search words: biquad, iir, modal

## Versions

- **A**: one resonator after the other over the block
- **B** `opus-058`: the sum is ordered so that the newest value comes in last
- **C** `opus-070`: two resonators in one loop
- **D** `ffmpeg-174`: states and factors of four resonators in one vector. Needs a storage order of its own.
- **E** `ffmpeg-174`: eight resonators in one vector. Needs a storage order of its own.
- **F** `ffmpeg-174`: sixteen resonators in one or more vectors. Needs a storage order of its own.
- **G** `ffmpeg-174`: three groups of eight at once, so that a group does not wait for its own result. Needs a storage order of its own.

## Go straight to

- size: about 7 resonators: **E** (`ffmpeg-174`). Gain over A 6.3-7.2x, B 4.3-5.0x, C 3.1-3.5x, D 1.55-1.80x, F 1.20-1.51x, G 1.01-1.03x.
  - If the storage order is given: **C** (`opus-070`). Gain over A 2.0x, B 1.38-1.40x.
- size: 64 resonators or more: **F** (`ffmpeg-174`). Gain over A 12x, B 7.9-8.4x, C 4.7-5.0x, D 2.5-2.6x, E 1.39-1.69x, G 1.34-1.45x.
  - If the storage order is given: **C** (`opus-070`). Gain over A 2.5x, B 1.68-1.71x.
- Anything else: **C** (`opus-070`), the best over all measured cases without special needs. Gain over A 2.0-2.5x.

## Notes

- See the path `cascade-of-second-order-stages` if each filter gets the output of the one before.
- See the path `effect-with-equal-settings-for-each-voice` if each voice has its own input and all have the same settings.
- See the path `one-recursive-filter-on-several-channels` if each channel has its own input and all share one filter.
- Fill the last vector with resonators whose factors are zero.
- States that ring out become denormal numbers and can slow all versions: set them to zero.
- Not exactly the same result: within rounding.
