# Widest signed number of a block

Problem: Find how many bits the widest of a block of signed 32-bit numbers needs, sign included.

Search words: bit width, leading zeros, reduction, block floating point

## Versions

- **A**: the smallest and the largest number are kept with two branches for each value
- **B**: the same with min and max instead of the branches
- **C** `ffmpeg-113`: each negative number is inverted by its sign bit, all are joined with OR, and the leading zeros of the result are counted
- **D** `velox-026`: an OR of the positive and an AND of the negative numbers
- **E**: the largest of the numbers that were inverted by their sign
- **F**: the bits of each number are counted, and the largest count is kept
- **G** `ffmpeg-149` + `ffmpeg-113`: the numbers are kept in 16 bits; the OR of the numbers inverted by their sign bit. Not if the numbers do not fit into 16 bits.
- **H** `ffmpeg-149`: the numbers are kept in 16 bits; min and max. Not if the numbers do not fit into 16 bits.

## Go straight to

- size: 16 numbers in a block: **G** (`ffmpeg-149` + `ffmpeg-113`). Gain over A 16x, B 1.40-2.5x, C 1.30x, D 1.50-2.1x, E 1.20-1.90x, F 1.40-6.3x, H 1.40-1.50x.
  - If the numbers do not fit into 16 bits: **C** (`ffmpeg-113`). Gain over A 12x, B 1.08-1.92x, D 1.15-1.61x, E 0.92-1.46x, F 1.08-4.9x.
- size: about 100 numbers in a block: **G** (`ffmpeg-149` + `ffmpeg-113`). Gain over A 15-30x, B 1.68-3.8x, C 1.29-1.70x, D 2.5-3.2x, E 1.54-3.5x, F 2.2-18x, H 0.96-1.42x.
  - If the numbers do not fit into 16 bits: **C** (`ffmpeg-113`). Gain over A 9.1-23x, B 1.30-2.2x, D 1.88-1.94x, E 1.19-2.0x, F 1.70-10x.
- size: thousands of numbers in a block: **H** (`ffmpeg-149`). Gain over A 16-185x, B 2.0-6.8x, C 1.96-2.9x, D 1.93-5.8x, E 1.93-7.0x, F 2.0-37x, G 1.00-1.45x.
  - If the numbers do not fit into 16 bits: **C** (`ffmpeg-113`). Gain over A 7.8-86x, B 1.00-2.3x, D 0.99-1.98x, E 0.99-2.4x, F 1.03-13x.
- Anything else: **C** (`ffmpeg-113`), the best over all measured cases without special needs. Gain over A 7.8-86x.

## Notes

- See the path `width-of-packed-numbers` if the numbers have no sign and a common part can be taken off.
- See the path `width-that-fits-most-values` if a few large numbers may be stored apart.
- The branches of the plain form were kept on purpose. A compiler may turn them into min and max by itself; then you have B.
