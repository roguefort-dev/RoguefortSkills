# One colour through a mask

Problem: Blend one premultiplied colour into a row of premultiplied 8-bit pixels through a mask with 8 bits for each pixel.

Search words: alpha blending, coverage, src over, glyph

## Versions

- **A**: each channel is multiplied, divided by 255 as a floating-point number and rounded
- **B** `libvips-050`: the same with whole numbers: add and shift in place of the division
- **C** `mgba-021`: two channels in one word, so one multiplication serves both
- **D** `harfbuzz-098` + `mgba-021`: a branch leaves out empty pixels and stores the colour for full ones; the others as in C
- **E** `dav1d-046` + `harfbuzz-098` + `mgba-021`: four mask values are loaded as one word; all empty or all full is handled at once
- **F** `cmsisdsp-041` + `harfbuzz-098` + `mgba-021`: the end of each run of equal mask values is searched, then the run is handled at once
- **G**: four pixels in a vector, every pixel is blended
- **H** `harfbuzz-098` + `dav1d-046`: four pixels in a vector, after a test whether all four are empty or full

## Go straight to

- shape: letters, soft edges or noise, where partly covered pixels are frequent or the mask changes every few pixels:
  - Compiled for plain x86-64: **G**. Gain over A 12-13x, B 2.5-2.7x, C 1.28-1.31x, D 2.9-5.7x, E 4.0-4.5x, F 4.0-7.3x, H 1.03-1.09x.
  - Compiled with AVX-512 allowed: **C** (`mgba-021`). Gain over A 19-26x, B 1.78-1.88x, D 0.91-1.08x, E 4.9-7.3x, F 6.9-17x, G 1.96-2.6x, H 1.86-2.7x.
- shape: long runs of empty or full pixels: **H** (`harfbuzz-098` + `dav1d-046`). Gain over A 16-79x, B 1.31-16x, C 0.70-8.0x, D 0.74-3.7x, E 0.82-3.6x, F 0.97-2.6x, G 1.63-6.2x. Slower than C in "large shapes, half transparent, 2000 pixels, ns per pixel" (compiled with AVX-512), D in "large shapes, half transparent, 2000 pixels, ns per pixel" (compiled with AVX-512), E in "empty, half transparent, 40 pixels, ns per pixel" (compiled with AVX-512).
- Anything else: **H** (`harfbuzz-098` + `dav1d-046`), the best over all measured cases without special needs. Gain over A 9.3-79x.

## Notes

- See the path `layer-over-a-picture` if each pixel has a colour and an alpha of its own.
- See the path `premultiply-by-alpha` if a picture is only multiplied by its own alpha.
- With AVX-512 allowed the compiler turns the plain loops of C and D into wide vectors, while G and H were written for four pixels.
- C to F need premultiplied colours: with others a sum can pass 255 and run into the next channel.
- Full pixels can be stored without a blend only if the colour itself is opaque.
