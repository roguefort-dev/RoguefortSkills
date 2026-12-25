# Tiny function with better instructions

Problem: A function of a few instructions (count the bits of some words, copy some bytes) has a better version for newer processors and is used for each item of a loop.

Search words: runtime dispatch, cpuid, function pointer, inlining

## Versions

- **A** `dolphin-335`: the version is chosen when the program starts; each item is a call through the pointer
- **B**: a flag is tested for each item, then the right version is called directly
- **C**: no choice: the plain version stands in the loop, for the processors that the program is built for
- **D** `dolphin-099`: the pointer leads to a function that contains the whole loop over 32 items, with the better version inside. Not if the calls come one at a time from many places.
- **E**: the plain version in place for up to 128 bytes, the pointer for longer copies

## Go straight to

- size: the bits of a single word are counted for each item:
  - Compiled for plain x86-64: **D** (`dolphin-099`). Gain over A 6.2x, B 5.2x, C 1.87x.
    - If the calls come one at a time from many places: **C**. Gain over A 3.3x, B 2.8x.
  - Compiled with AVX-512 allowed: **C**. Gain over A 17x, B 3.6x, D 1.12x.
- size: the bits of about 4 words are counted for each item: **D** (`dolphin-099`). Gain over A 1.65-3.3x, B 0.95-1.64x, C 0.92-2.7x.
  - If the calls come one at a time from many places: **B**. Gain over A 1.01-3.5x, C 0.97-1.62x.
- size: the bits of 16 to 64 words are counted for each item: **B**. Gain over A 0.96-1.52x, C 0.96-2.9x, D 0.91-1.00x.
- size: up to 128 bytes are copied for each item: **D** (`dolphin-099`). Gain over A 1.07-1.28x, B 1.00-1.21x, C 1.07-1.76x, E 1.18-1.87x.
  - If the calls come one at a time from many places:
    - Compiled for plain x86-64: **A** (`dolphin-335`). Gain over B 1.00-1.01x, C 1.00-1.26x, E 1.10-1.29x.
    - Compiled with AVX-512 allowed: **B**. Gain over A 1.15-1.16x, C 1.10-1.57x, E 1.20-1.67x.
- size: more than 128 bytes are copied, or lengths are mixed: **A** (`dolphin-335`). Gain over B 0.99-1.01x, C 1.05-1.21x, D 0.96-1.03x, E 1.00-1.06x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.96-4.7x.

## Notes

- See the path `kernel-for-this-processor` if the question is how the choice is made and remembered.
- In the build with all instructions C already contains the better counting of bits, but its copies still move 16 bytes at a time.
- D needs the loop inside the function that is compiled for the newer processor, so that the tiny function is built into it.
- A copy moves its last bytes with a move that overlaps the one before: this is right only for 16 bytes or more, and if source and target do not overlap.
