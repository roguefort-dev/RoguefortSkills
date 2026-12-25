# Depth cleared beside unused bits

Problem: Clear a depth buffer that has 24 bits of depth and 8 more bits in each word.

Search words: z-buffer, stencil, non-temporal, streaming store, memset

## Versions

- **A**: each word is read, masked and written back, one at a time
- **B**: the same loop in a form that the compiler turns into vectors
- **C** `mgba-111`: whole words are written, nothing is read. Not if the 8 other bits are in use, for example as a stencil.
- **D** `pcsx2-054`: the same with streaming stores that go past the cache, and one fence at the end. Not if the 8 other bits are in use, for example as a stencil.

## Go straight to

- size: larger than the last cache (3840 x 2160); shape: a rectangle with gaps between its rows; use: not read soon after: **D** (`pcsx2-054`). Gain over A 3.5x, B 1.33-1.62x, C 1.23-1.29x.
  - If the 8 other bits are in use, for example as a stencil: **B**. Gain over A 2.1-2.6x.
- size: any; shape: whole pictures, smaller ones, or a part that is read soon after: **B**. Gain over A 1.77-14x, C 0.79-1.17x, D 1.10-19x. Slower than C in "64 x 64, whole, cleared" (compiled with AVX-512).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.77-14x.

## Notes

- Streaming stores (D) win only in the first case; in small pictures they are far slower.
- Not exactly the same result: within the 8 other bits: C and D set them to zero.
