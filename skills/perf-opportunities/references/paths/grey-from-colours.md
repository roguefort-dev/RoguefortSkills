# Grey from colours

Problem: Turn pixels of three bytes into grey: 0.299 r + 0.587 g + 0.114 b, rounded to a byte.

Search words: luma, grayscale, rgb, fixed point

## Versions

- **A**: the sum in floats
- **B**: weights as whole numbers, 32-bit products in a plain loop, a shift
- **C** `jpegturbo-022`: a table with the 3 * 256 products; three loads, two additions and a shift
- **D** `ffmpeg-112`: weights with 15 bits, 16-bit numbers multiplied and added in pairs by one instruction (SSE2)
- **E** `ffmpeg-112`: the same with AVX2, sixteen pixels at a time. Needs AVX2.

## Go straight to

- size: rows of 16 pixels:
  - Compiled for plain x86-64: **D** (`ffmpeg-112`). Gain over A 1.60x, B 1.40x, C 1.14x, E 1.13x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 2.6x, C 3.6x, D 2.5x, E 2.6x.
- size: rows of 640 pixels or more: **E** (`ffmpeg-112`). Gain over A 2.4-8.7x, B 1.03-8.2x, C 2.1-6.8x, D 1.24-1.98x.
  - On a processor without AVX2: **D** (`ffmpeg-112`). Gain over A 2.6-4.4x, B 2.5-4.1x, C 1.67-2.1x.
- Anything else: **D** (`ffmpeg-112`), the best over all measured cases without special needs. Gain over A 1.04-4.4x.

## Notes

- The weights with 16 bits (B, C) and with 15 bits (D) each differ from the floats for about 2 of 1,000 colours, by one.
- In rows of 16 pixels the lanes of D take only the first 8 pixels, and E, which needs 18, hands the whole row to D.
- Not exactly the same result: within one step of the grey value.
