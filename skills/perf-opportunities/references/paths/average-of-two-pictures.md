# Average of two pictures

Problem: Average two pictures byte by byte, rounded up or down.

Search words: interpolation, rgb

## Versions

- **A**: one pair of bytes at a time, in a loop that the compiler leaves as it is
- **B**: a plain loop in 16 bits that the compiler turns into lanes
- **C** `ffmpeg-109`: eight bytes in a 64-bit word, with masks
- **D**: the bytes are widened to lanes of 32 bits. Needs AVX2.
- **E**: the bytes are widened to lanes of 16 bits. Needs AVX2.
- **F** `ffmpeg-157` + `ffmpeg-149`: lanes of bytes: (a or b) minus half of (a xor b), or the mirrored formula. Needs AVX2.
- **G** `ffmpeg-157`: the averaging instruction; to round down, the lowest bit of (a xor b) is subtracted. Needs AVX2.
- **H** `ffmpeg-157` + `simdjson-071`: the same, two registers in each step. Needs AVX2.

## Go straight to

- size: any: **G** (`ffmpeg-157`). Gain over A 9.8-16x, B 0.97-1.67x, C 2.4-4.3x, D 1.48-4.0x, E 1.07-1.92x, F 0.97-1.23x, H 0.95-3.2x.
  - On a processor without AVX2: **B**. Gain over A 8.1-14x, C 1.95-3.2x.

## Notes

- See the path `average-of-two-whole-numbers` if the numbers have 32 bits.
- The averaging instruction rounds up. If the old code rounds down, the correction is needed, or errors add up over several steps.
- C as measured leaves out the bytes after the last 8, and D to H read and write whole registers: treat the rest of the length apart.
