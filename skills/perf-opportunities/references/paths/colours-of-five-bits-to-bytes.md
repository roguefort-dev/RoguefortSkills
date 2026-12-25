# Colours of five bits to bytes

Problem: Turn pixels with 5 bits for each channel into pixels with a byte for each channel.

Search words: rgb565, palette, rgb555

## Versions

- **A**: value * 255 / 31 for each channel of each pixel
- **B** `dolphin-031`: the upper bits are copied behind the value, (v << 3) | (v >> 2), channel by channel. Not if the bytes must be those of the division rounded down.
- **C** `dolphin-031`: the same with all channels in one 32-bit word. Not if the bytes must be those of the division rounded down.
- **D**: a table of 32 bytes for a channel
- **E** `mesen2-053`: a table with the finished pixel for each of the 32,768 colours

## Go straight to

- size: any: **C** (`dolphin-031`). Gain over A 1.47-1.74x, B 1.14-1.36x, D 3.5-10x, E 1.34-5.2x.
  - If the bytes must be those of the division rounded down: **A**. Gain over D 2.4-6.0x, E 0.91-3.0x.

## Notes

- See the path `pixels-through-a-palette` if the pixels are numbers in a palette.
- A quotient rounded down is not the nearest byte for 15 of the 32 values; the copied bits miss the nearest byte for 4.
- Not exactly the same result: within one step of a channel.
