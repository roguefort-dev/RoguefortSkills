# Range of keys in one mask

Problem: Set the bits of a whole range of keys in a 64-bit mask that is indexed by the key modulo 64.

Search words: bloom, small set, wrap

## Versions

- **A**: a loop sets one bit for each key
- **B**: the same loop, but the mask is full at once from 64 keys on
- **C** `harfbuzz-102`: the bit of the last key minus the bit of the first key, with a correction for a range that wraps around; a branch for 64 keys or more
- **D** `dolphin-286`: a run of ones as long as the range, rotated to the first key; a branch for 64 keys or more
- **E**: a run of ones, its length limited to 64 with a minimum, rotated to the first key; no branch
- **F** `dolphin-286`: a mask from the first key up and one down from the last key, joined with "and", or with "or" if the range wraps around

## Go straight to

- size: up to 60 keys in a range; use: one mask: **D** (`dolphin-286`). Gain over A 1.60-30x, B 1.92-30x, C 1.35-1.46x, E 1.14-1.23x, F 1.63-1.81x.
- size: up to 60 keys in a range; use: a summary of three masks for other bits of the key:
  - Compiled for plain x86-64: **D** (`dolphin-286`). Gain over A 1.20-13x, B 1.48-13x, C 1.55x, E 1.14x, F 1.73x.
  - Compiled with AVX-512 allowed: **E**. Gain over A 2.8-22x, B 3.6-23x, C 2.8x, D 2.1x, F 3.7x.
- size: about one range in ten has 64 keys or more: **E**. Gain over A 34-85x, B 12-24x, C 1.73-3.7x, D 1.22-3.0x, F 1.87-4.4x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 1.06-85x.

## Notes

- The first key must not lie behind the last one. The loops never end if the last key is the largest number of its type.
