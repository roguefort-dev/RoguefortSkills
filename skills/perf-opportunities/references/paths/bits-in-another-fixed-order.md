# Bits in another fixed order

Problem: Send the bits of a 32-bit word to other places by a plan that is known when the program is written.

Search words: permutation, pext, bit shuffle

## Versions

- **A**: a loop over the bits: take one out, shift it to its place
- **B** `snes9x-144`: four tables of 256 words, one for each byte, joined by OR
- **C** `snes9x-144`: three tables of 2,048 words for 11, 11 and 10 bits
- **D**: a mask and a turn for each distance; bits that move equally far go together
- **E** `ispc-072`: five steps of shift, OR and mask that spread the bits by 8, 4, 2 and 1 (only for this plan)
- **F** `ppsspp-186`: the deposit instruction, once for each half (only for this plan). Needs BMI2.
- **G**: the function of the library that reverses bits (only for this plan)

## Go straight to

- shape: any plan; use: a list of words:
  - Compiled for plain x86-64: **C** (`snes9x-144`). Gain over A 2.6-3.1x, B 1.17-1.32x, D 1.57-2.2x.
  - Compiled with AVX-512 allowed: **D**. Gain over A 2.8-3.7x, B 3.1-3.4x, C 2.6x.
- shape: any plan; use: each word is needed before the next one is known: **C** (`snes9x-144`). Gain over A 3.0-4.3x, B 1.06-1.08x, D 1.89-4.0x.
- shape: two halves interleaved; use: a list of words: **E** (`ispc-072`). Gain over A 3.8-6.1x, B 1.62-7.2x, C 1.22-5.7x, D 1.76-3.8x, F 0.92-3.1x.
- shape: two halves interleaved; use: each word is needed before the next one is known: **F** (`ppsspp-186`). Gain over A 4.8-7.3x, B 1.73-1.81x, C 1.58-1.71x, D 5.2-5.5x, E 2.7x.
  - On a processor without BMI2: **C** (`snes9x-144`). Gain over A 3.0-4.3x, B 1.05-1.09x, D 3.1-3.5x, E 1.55-1.71x.
- shape: all bits in reverse: **G**. Gain over A 2.6-24x, B 0.95-29x, C 0.88-23x, D 1.00-1.12x. Slower than C in "bits reversed, a chain of 1024 words" (compiled with AVX-512).
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.76-24x. Slower than A in "any order, a chain of 1024 words" (compiled with AVX-512).

## Notes

- See the path `bits-under-a-fixed-mask` if the bits under a mask are packed together.
- See the path `bits-under-a-mask-from-outside` if the mask is known only at run time.
- See the path `reach-along-the-lines-of-a-board` if the bits are the squares of a board and a line is searched for the first piece.
- See the path `pixels-in-interleaved-order-to-rows` if the words are the places of pixels, taken row by row.
- The tables take 4 KB (B) and 20 KB (C) of the first cache; the measured program used nothing else beside them.
- For the reversal D and G are the same steps.
- The deposit instruction is slow on AMD processors before Zen 3.
