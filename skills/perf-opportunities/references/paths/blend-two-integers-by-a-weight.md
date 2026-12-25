# Blend two integers by a weight

Problem: Work out (a * (64 - w) + b * w + 32) >> 6 for two whole numbers and a weight from 0 to 64.

Search words: lerp, interpolation, alpha

## Versions

- **A**: two products, one pair at a time
- **B** `opus-045`: one product, a + (((b - a) * w + 32) >> 6), one pair at a time
- **C**: two products in a plain loop over arrays that the compiler turns into lanes. Not if the pairs come one at a time.
- **D** `opus-045`: one product in a plain loop, 16-bit numbers. Not if the pairs come one at a time.
- **E** `opus-045` + `dav1d-015`: one product in a plain loop for bytes, all in 16 bits. Not if the pairs come one at a time.
- **F** `ffmpeg-176`: a and b are interleaved; one instruction multiplies both by their weights and adds. Needs AVX2. Not if the pairs come one at a time.

## Go straight to

- shape: 16-bit numbers; size: about 64 pairs:
  - Compiled for plain x86-64: **F** (`ffmpeg-176`). Gain over A 5.2x, B 4.8x, C 2.3x, D 2.3x.
    - On a processor without AVX2: **D** (`opus-045`). Gain over A 2.3x, B 2.1x, C 1.02x.
      - If the pairs come one at a time: **A**. Gain over B 0.92x.
  - Compiled with AVX-512 allowed: **C**. Gain over A 7.5x, B 6.5x, D 1.26x, F 1.34x.
    - If the pairs come one at a time: **B** (`opus-045`). Gain over A 1.15x.
- shape: 16-bit numbers; size: hundreds of pairs or more: **F** (`ffmpeg-176`). Gain over A 8.8-15x, B 7.2-12x, C 1.02-4.7x, D 1.01-4.5x.
  - On a processor without AVX2: **D** (`opus-045`). Gain over A 3.0-3.1x, B 2.4-2.5x, C 1.03-1.05x.
    - If the pairs come one at a time: **B** (`opus-045`). Gain over A 1.23-1.25x.
- shape: bytes; size: about 64 pairs:
  - Compiled for plain x86-64: **F** (`ffmpeg-176`). Gain over C 1.38x, E 1.21x.
    - On a processor without AVX2: **E** (`opus-045` + `dav1d-015`). Gain over C 1.14x.
  - Compiled with AVX-512 allowed: **C**. Gain over E 0.99x, F 1.34x.
- shape: bytes; size: hundreds of pairs or more: **F** (`ffmpeg-176`). Gain over C 0.97-2.5x, E 0.95-2.2x.
  - On a processor without AVX2: **C**. Gain over E 0.91-0.92x.

## Notes

- For 16-bit numbers the pair instruction takes them as signed: flip the top bit of a and b first and add it back in the rounding term.
- The shift must keep the sign in the version with one product: b - a may be negative.
