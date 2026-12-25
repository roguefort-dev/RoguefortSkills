# Bits each number needs

Problem: Find for each 32-bit number of an array how many bits it needs (0 for 0).

Search words: bit width, leading zeros, clz, log2

## Versions

- **A**: a loop that shifts to the right until nothing is left
- **B** `jpegturbo-033`: two tests find the highest byte that is not 0, a table of 256 entries the bits in it
- **C** `jpegturbo-033`: the instruction that counts leading zeros, one number at a time
- **D**: the same instruction in a plain loop that the compiler may turn into lanes
- **E** `ffmpeg-128`: the number is turned into a 64-bit float and its exponent is read, one number at a time
- **F** `ffmpeg-128`: eight numbers are turned into 32-bit floats and their exponents are read. Needs AVX2.
- **G** `highway-024`: two shuffles as tables for the half bytes, joined by a maximum over the four bytes. Needs AVX2.

## Go straight to

- size: arrays of some thousand numbers or more:
  - Compiled for plain x86-64: **F** (`ffmpeg-128`). Gain over A 56-106x, B 29-30x, C 5.2-5.4x, D 7.5-7.8x, E 6.5-6.7x, G 1.51-1.56x.
    - On a processor without AVX2: **C** (`jpegturbo-033`). Gain over A 10-20x, B 5.4-5.5x, D 1.42-1.44x, E 1.23-1.24x.
  - Compiled with AVX-512 allowed: **D**. Gain over A 168-295x, B 6.9-12x, C 8.3-15x, E 10-18x, F 1.75-3.1x, G 2.3-4.2x.
- size: a few dozen numbers at a time:
  - Compiled for plain x86-64: **C** (`jpegturbo-033`). Gain over A 8.6x, B 3.1x, D 1.10x, E 1.09x, F 1.15x, G 1.16x.
  - Compiled with AVX-512 allowed: **D**. Gain over A 36x, B 2.7x, C 3.0x, E 3.7x, F 1.10x, G 1.09x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 7.2-295x.

## Notes

- See the path `bits-each-small-number-needs` if the numbers are below 4,096 and stand in 16 bits.
- A 32-bit float rounds numbers above 2^24, which can give one bit too many: shift large numbers to the right first and add the shift afterwards, or use a 64-bit float.
- The time of A and the places that B reads depend on the numbers: not for secrets.
- In some languages the instruction that counts leading zeros has no defined result for 0: treat 0 apart there.
