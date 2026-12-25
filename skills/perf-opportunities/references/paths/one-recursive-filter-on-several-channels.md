# One recursive filter on several channels

Problem: Run the same second-order recursive filter (biquad) over several interleaved channels.

Search words: iir, equalizer

## Versions

- **A**: one channel after the other
- **B** `opus-070`: two channels in one loop
- **C** `ffmpeg-174`: the states of all channels lie side by side in a vector, and each step handles one sample of every channel

## Go straight to

- size: 2 channels: **C** (`ffmpeg-174`). Gain over A 1.74-2.1x, B 1.00-1.22x.
- size: 8 channels: **C** (`ffmpeg-174`). Gain over A 3.2-5.6x, B 1.98-2.8x.
- Anything else: **C** (`ffmpeg-174`), the best over all measured cases without special needs. Gain over A 1.74-5.6x.

## Notes

- See the path `second-order-recursion-on-a-signal` if there is one channel.
- See the path `many-resonators-on-one-input` if all filters get the same input and their outputs are added.
- See the path `effect-with-equal-settings-for-each-voice` if each voice has a buffer of its own.
- See the path `cascade-of-second-order-stages` if the signal goes through several such filters.
- B needs an even number of channels, or a loop of its own for the last one.
- Not exactly the same result: within rounding.
