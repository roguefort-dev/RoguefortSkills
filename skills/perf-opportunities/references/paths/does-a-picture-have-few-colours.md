# Does a picture have few colours

Problem: List the colours of a picture of 32-bit pixels if there are at most 256, else say "too many".

Search words: palette, png

## Versions

- **A**: each pixel goes into a hash set of the library, until it holds more than 256
- **B** `faiss-021`: a hash set of its own: 1,024 places in an array, the next free one after a collision, and a list of the colours
- **C** `faiss-021`: one bit for each possible colour of 24 bits; new colours go into a list, and their bits are cleared at the end. Not if the pixels use all 32 bits, as with alpha.
- **D** `highway-003` + `faiss-021`: about 512 pixels from all over the picture go into the small hash set first; only if they have few colours, all pixels follow
- **E** `libjxl-007`: a table of 65,536 places without a search for a free one: two colours at one place mean "too many". Not if a picture with few colours must never be called "too many".
- **F** `libjxl-007`: the same with eight pixels at once: places by a vector, table read with a gather, read again after a write. Not if a picture with few colours must never be called "too many". Needs AVX2.

## Go straight to

- hits: few colours, or few until near the end; size: about a million pixels: **F** (`libjxl-007`). Gain over A 7.5-8.9x, B 2.1-4.6x, C 1.39-1.74x, D 2.1-4.6x, E 1.77-2.8x.
  - If a picture with few colours must never be called "too many": **C** (`faiss-021`). Gain over A 4.7-6.3x, B 1.28-3.3x, D 1.29-3.3x.
    - If the pixels use all 32 bits, as with alpha: **B** (`faiss-021`). Gain over A 1.88-3.7x, D 0.99-1.01x.
- hits: few colours; size: about 16,000 pixels: **C** (`faiss-021`). Gain over A 4.3-5.6x, B 2.2-3.0x, D 2.4-3.4x, E 2.9-3.9x, F 2.5-3.4x.
  - If the pixels use all 32 bits, as with alpha:
    - Compiled for plain x86-64: **B** (`faiss-021`). Gain over A 1.96x, D 1.08x, E 1.75x, F 1.54x.
    - Compiled with AVX-512 allowed: **F** (`libjxl-007`). Gain over A 2.2x, B 1.18x, D 1.34x, E 1.15x.
      - If a picture with few colours must never be called "too many": **B** (`faiss-021`). Gain over A 1.90x, D 1.14x.
- hits: thousands of colours from the start, as in a photo: **B** (`faiss-021`). Gain over A 12-13x, C 1.27-1.48x, D 1.06-1.09x, E 6.9-7.3x, F 8.8-9.2x.
- Anything else: **B** (`faiss-021`), the best over all measured cases without special needs. Gain over A 1.88-13x.

## Notes

- E and F gave up on about one in five pictures with 200 colours. They never say "few" wrongly.
- B, D, E and F mark an empty place with colour 0: treat it apart if it can occur.
- C takes 2 MB for colours of 24 bits. As measured it ignores the upper 8 bits, so two colours that differ only there count as one.
