# Bits under a fixed mask

Problem: Collect the bits of a 32-bit number that lie under a mask known to the program and move them together.

Search words: pext, bit extract, gather bits, morton

## Versions

- **A**: a loop over all bits
- **B** `ispc-072`: five steps of mask and shift, their masks worked out from the mask again for each number
- **C** `ispc-072`: the same steps with masks worked out at compile time; empty steps drop out
- **D** `snes9x-123`: a table with 16 entries for each half byte of the number, results joined by OR
- **E** `mesen2-052`: two folds: x or x shifted by 4, then by 8 (mask 0x0f0f0f0f only)
- **F** `luajit-122`: one multiplication and one shift (mask 0x01010101 only)
- **G** `ppsspp-186`: the instruction that extracts the bits under a mask. Needs BMI2.
- **H** `ispc-072`: the steps with constant masks for eight numbers at once. Not if there is only one number at a time. Needs AVX2.
- **I** `ppsspp-186`: a register of eight numbers is taken apart for the extract instruction and put together again. Not if there is only one number at a time. Needs AVX2. Needs BMI2.

## Go straight to

- shape: every second bit, or bits without a pattern: **H** (`ispc-072`). Gain over A 106-201x, B 60-79x, C 6.8-10x, D 12-19x, G 1.39-2.1x, I 1.03-1.33x.
  - If there is only one number at a time: **G** (`ppsspp-186`). Gain over A 66-110x, B 38-43x, C 4.1-5.8x, D 8.5-9.1x.
    - On a processor without BMI2: **C** (`ispc-072`). Gain over A 12-27x, B 6.7-10x, D 1.51-2.2x.
- shape: the lower half of each byte: **H** (`ispc-072`). Gain over A 222-234x, B 111-120x, C 9.5-9.6x, D 24-26x, E 7.9-8.4x, G 2.8-2.9x, I 1.75x.
  - If there is only one number at a time: **G** (`ppsspp-186`). Gain over A 80-81x, B 39-43x, C 3.3-3.4x, D 8.7-9.1x, E 2.9x.
    - On a processor without BMI2: **E** (`mesen2-052`). Gain over A 28x, B 13-15x, C 1.15-1.20x, D 3.0-3.1x.
- shape: the lowest bit of each byte: **H** (`ispc-072`). Gain over A 118-128x, B 101-107x, C 13-14x, D 21-24x, F 5.2-5.6x, G 2.5-2.6x, I 1.85-2.0x.
  - If there is only one number at a time: **G** (`ppsspp-186`). Gain over A 48x, B 38-43x, C 5.5x, D 8.7-9.1x, F 2.1x.
    - On a processor without BMI2: **F** (`luajit-122`). Gain over A 23x, B 18-21x, C 2.6x, D 4.1-4.3x.
- Anything else: **C** (`ispc-072`), the best over all measured cases without special needs. Gain over A 8.8-27x.

## Notes

- See the path `bits-under-a-mask-from-outside` if the mask is different for each number.
- See the path `packed-bits-spread-to-bytes` if each bit must become a byte of its own.
- See the path `bits-in-another-fixed-order` if the bits go to any places by a plan, not packed together.
- The extract instruction is very slow on AMD processors before Zen 3: take the steps with constant masks there.
- The places that D reads depend on the number: not for secrets.
