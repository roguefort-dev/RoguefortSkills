# Bit planes of eight bytes

Problem: Turn 8 bytes into 8 bit planes: byte p of the result holds bit p of all 8 bytes.

Search words: bit matrix, transpose, chunky to planar, movemask

## Versions

- **A**: two loops that move each of the 64 bits on its own
- **B** `libsodium-065`: three exchanges in the 64-bit word, each with one mask and one shift (by 7, 14 and 28)
- **C** `simdjson-067`: an instruction that collects the top bit of each byte, eight times, with a shift by one between
- **D**: a table of 256 words that spreads the bits of a byte, one look-up for each byte. Its time depends on the input: not for secrets.
- **E**: an instruction that collects the bits under a mask, once for each plane. Needs BMI2.

## Go straight to

- use: many words that do not depend on each other: **B** (`libsodium-065`). Gain over A 5.6-7.2x, C 4.7-16x, D 3.3-13x, E 3.7-13x.
- use: each word needs the result of the one before: **E**. Gain over A 3.3x, B 1.35x, C 1.75-1.85x, D 1.18-3.3x.
  - On a processor without BMI2:
    - Compiled for plain x86-64: **D**. Gain over A 2.8x, B 1.15x, C 1.49x.
      - If the input is secret: **B** (`libsodium-065`). Gain over A 2.4x, C 1.30x.
    - Compiled with AVX-512 allowed: **B** (`libsodium-065`). Gain over A 2.4x, C 1.37x, D 2.4x.
- Anything else: **B** (`libsodium-065`), the best over all measured cases without special needs. Gain over A 2.4-7.2x.

## Notes

- See the path `bit-planes-of-64-bytes` if 64 bytes or more are turned at once.
- The instruction of E is very slow on AMD processors before Zen 3.
