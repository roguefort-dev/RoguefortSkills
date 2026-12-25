# Effect with equal settings for each voice

Problem: Several voices pass through the same linear effect with the same settings and are added up.

Search words: mixer, iir, bus, superposition, reverb

## Versions

- **A**: each voice runs through its own copy of the effect with its own state; the results are added
- **B** `opus-070`: one loop works on two voices, whose states stand next to each other
- **C** `ffmpeg-174`: the states of eight voices stand side by side, and each step works on all eight
- **D** `ffmpeg-127`: the voices are added first; one effect runs over the sum. Not if the settings of the voices differ or the result of each voice is needed.

## Go straight to

- use: a short filter for each voice; size: 2 voices: **D** (`ffmpeg-127`). Gain over A 1.74-1.98x, B 1.28-1.40x, C 1.66-2.4x.
  - If the settings of the voices differ or the result of each voice is needed: **B** (`opus-070`). Gain over A 1.36-1.42x, C 1.29-1.76x.
- use: a short filter for each voice; size: 8 voices or more: **D** (`ffmpeg-127`). Gain over A 5.4-21x, B 3.9-15x, C 2.1-10x.
  - If the settings of the voices differ or the result of each voice is needed: **C** (`ffmpeg-174`). Gain over A 1.84-2.6x, B 1.28-1.93x.
- use: an effect with long delay lines; size: 2 voices: **D** (`ffmpeg-127`). Gain over A 1.91-1.98x, B 1.14-1.27x, C 2.0-3.9x.
  - If the settings of the voices differ or the result of each voice is needed: **B** (`opus-070`). Gain over A 1.56-1.68x, C 1.59-3.4x.
- use: an effect with long delay lines; size: 8 voices or more: **D** (`ffmpeg-127`). Gain over A 6.7-37x, B 4.0-23x, C 2.4-15x.
  - If the settings of the voices differ or the result of each voice is needed: **C** (`ffmpeg-174`). Gain over A 1.74-3.1x, B 1.04-1.90x.
- use: bytes for the states (fewest bytes): **D** (`ffmpeg-127`). Gain over A 2.0-64x, B 2.0-64x, C 8.0-64x.
  - If the settings of the voices differ or the result of each voice is needed: **A**. Gain over B 1.00x, C 1.00-4.0x.
- Anything else: **C** (`ffmpeg-174`), the best over all measured cases without special needs. Gain over A 0.49-3.1x. Slower than A in "small room, 2 voices" (compiled for plain x86-64).

## Notes

- See the path `many-resonators-on-one-input` if all filters read one input, each with settings of its own.
- See the path `one-recursive-filter-on-several-channels` if the channels are interleaved in one buffer.
- Adding first is right only for a linear effect. A limiter, a distortion or a gain that follows the level is not linear.
- C always keeps eight lanes, also for two voices.
- Not exactly the same result: within the rounding of 32-bit floats.
