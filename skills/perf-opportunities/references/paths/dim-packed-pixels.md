# Dim packed pixels

Problem: Scale an image of 5-6-5 bit pixels by a brightness.

Search words: rgb, rgb565

## Versions

- **A**: three channels are unpacked, multiplied and packed again, in a loop that the compiler vectorizes
- **B** `brotli-036`: a small table for each channel, the three entries joined with OR
- **C** `snes9x-131`: one table with the result for each of the 65,536 pixels. Takes more memory.

## Go straight to

- use: the brightness stays, so the tables are ready:
  - Compiled for plain x86-64: **C** (`snes9x-131`). Gain over A 2.3-2.4x, B 1.61-1.70x.
    - If memory is tight: **B** (`brotli-036`). Gain over A 1.38-1.43x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 3.5-4.1x, C 1.55-1.59x.
- use: a new brightness for each image of up to some ten thousand pixels:
  - Compiled for plain x86-64: **B** (`brotli-036`). Gain over A 1.32-1.42x, C 2.0-87x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.77-3.6x, C 1.20-40x.
- use: a new brightness for each image of millions of pixels:
  - Compiled for plain x86-64: **C** (`snes9x-131`). Gain over A 2.2x, B 1.65x.
    - If memory is tight: **B** (`brotli-036`). Gain over A 1.31x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 3.5x, C 1.59x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `add-packed-pixels` if two images are added.
