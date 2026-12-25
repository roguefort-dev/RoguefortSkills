# Packed pixels split into planes

Problem: Split packed pixels of three channels, bytes or floats, into planes.

Search words: deinterleave, rgb, planar, soa

## Versions

- **A**: for each channel a pass over the row, one sample at a time
- **B**: the same passes, written so that the compiler can use vectors
- **C** `sqlite-014`: one pass writes all three channels, one sample at a time
- **D** `sqlite-014`: the same single pass, written so that the compiler can use vectors
- **E** `volk-035`: for bytes: 48 bytes are read, each channel is picked from the three parts by byte shuffles. Needs AVX2.
- **F** `volk-035`: for floats: 24 floats are read, each channel is blended from the three parts and put in order. Needs AVX2.

## Go straight to

- shape: bytes, rows of more than a hundred pixels:
  - Compiled for plain x86-64: **E** (`volk-035`). Gain over A 12x, B 12-13x, C 9.0x, D 9.0x.
    - On a processor without AVX2: **C** (`sqlite-014`). Gain over A 1.33-1.34x, B 1.39-1.40x, D 1.00x.
  - Compiled with AVX-512 allowed: **D** (`sqlite-014`). Gain over A 17x, B 1.63-1.67x, C 12x, E 1.26-1.27x.
- shape: bytes, rows of about 30 pixels: **E** (`volk-035`). Gain over A 1.51-2.3x, B 0.98-1.32x, C 0.97-1.62x, D 1.05-1.87x.
  - On a processor without AVX2: **C** (`sqlite-014`). Gain over A 1.55x, B 1.36x, D 1.08x.
- shape: floats, rows of more than a hundred pixels: **F** (`volk-035`). Gain over A 3.0-5.1x, B 1.20-2.1x, C 2.4-3.9x, D 0.95-2.0x.
  - On a processor without AVX2: **D** (`sqlite-014`). Gain over A 2.2-2.5x, B 1.04-1.18x, C 1.72-1.93x.
- shape: floats, rows of about 30 pixels: **D** (`sqlite-014`). Gain over A 1.92-3.0x, B 1.05-1.45x, C 1.30-2.0x, F 1.15-1.19x.
- Anything else: **D** (`sqlite-014`), the best over all measured cases without special needs. Gain over A 1.26-17x.

## Notes

- See the path `planes-to-pixels-and-back` for the way back.
- The byte shuffle of E exists since SSSE3, below AVX2.
- A and C were kept from becoming vectors on purpose. A plain loop in your program may already be B or D; look at the machine code.
