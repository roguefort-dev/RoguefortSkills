# Unpack short blocks of values

Problem: Unpack a short run of values of 1 to 8 bits that lies in a block of 16 bytes.

Search words: bit unpack, multiply, bit packing, pext

## Versions

- **A**: bit by bit
- **B**: one or two bytes are read for each value, the second only if it is needed
- **C** `astcenc-097`: a word of 8 bytes is read for each value; near the end it is moved back into the block and the shift corrected
- **D** `libdeflate-030`: one loop while a word can be read inside the block, a second one for the rest
- **E** `libdeflate-077`: the block is copied into a larger buffer with zeros behind it, then a word is read for each value
- **F**: the block is one number of 128 bits that is shifted on
- **G** `highway-063`: as F, with a copy of the code for each width, called through a table
- **H** `highway-063`: a bit deposit spreads 8 values at a time, with a copy of the code for each width. Needs BMI2.
- **I**: the same bit deposit with the width in a variable. Needs BMI2.
- **J** `ffmpeg-175`: one shuffle brings the two bytes of each value into its lane, then a multiplication and a shift. Not if the processor has no byte shuffle (SSSE3).

## Go straight to

- size: any; shape: the same width in all blocks: **H** (`highway-063`). Gain over A 8.7-26x, B 4.1-10x, C 3.2-12x, D 3.2-8.3x, E 3.0-8.4x, F 3.9-12x, G 0.87-3.6x, I 0.94-1.68x, J 1.60-2.7x. Slower than G in "width 8, up to 16 values: ns per block" (compiled for plain x86-64).
  - On a processor without BMI2:
    - Compiled for plain x86-64: **J** (`ffmpeg-175`). Gain over A 5.1-16x, B 2.7-4.5x, C 2.8-4.7x, D 2.2-3.3x, E 2.0-3.3x, F 2.7-4.8x, G 0.54-2.2x. Slower than G in "width 8, up to 16 values: ns per block" (compiled for plain x86-64).
      - If the processor has no byte shuffle (SSSE3): **G** (`highway-063`). Gain over A 3.0-29x, B 1.58-5.4x, C 1.62-5.9x, D 1.29-4.1x, E 1.21-4.2x, F 1.61-6.1x.
    - Compiled with AVX-512 allowed: **G** (`highway-063`). Gain over A 6.8-25x, B 2.0-7.0x, C 1.13-5.0x, D 1.34-5.7x, E 1.33-5.9x, F 1.73-8.8x, J 0.59-2.1x. Slower than J in "width 5, up to 25 values: ns per block" (compiled with AVX-512).
- size: any; shape: the width changes from block to block: **I**. Gain over A 16-19x, B 4.2-6.9x, C 3.6-6.4x, D 3.6-4.7x, E 3.4-4.6x, F 4.4-6.1x, G 2.8-3.9x, H 1.56-2.4x, J 1.52-1.80x.
  - On a processor without BMI2: **J** (`ffmpeg-175`). Gain over A 10-11x, B 2.3-4.6x, C 2.0-4.2x, D 2.0-3.0x, E 1.87-3.0x, F 2.5-4.0x, G 1.65-2.4x.
    - If the processor has no byte shuffle (SSSE3): **G** (`highway-063`). Gain over A 4.2-6.7x, B 1.10-2.3x, C 0.98-2.0x, D 0.93-1.64x, E 0.86-1.43x, F 1.13-2.1x. Slower than E in "any width, up to 16 values: ns per block" (compiled for plain x86-64).
- Anything else: **G** (`highway-063`), the best over all measured cases without special needs. Gain over A 3.0-29x.

## Notes

- See the path `numbers-of-ten-or-twelve-bits` if the values form one long run or have more than 8 bits.
- See the path `packed-numbers-of-one-width` if the numbers have more than 8 bits or the run is longer than 16 bytes.
- G to J write 8 values at a time: the output needs room for 7 more.
- On AMD processors before Zen 3 the bit deposit is slow: use J there.
