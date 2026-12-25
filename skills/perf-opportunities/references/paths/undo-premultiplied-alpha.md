# Undo premultiplied alpha

Problem: Divide the three colours of each 8-bit pixel by its alpha, rounded down.

Search words: unpremultiply, reciprocal, multiply-high

## Versions

- **A**: three divisions of whole numbers for each pixel
- **B** `libvips-039`: a pixel with alpha 255 is copied and one with alpha 0 cleared; the others are divided
- **C** `dolphin-065`: a table with 255 / alpha as a float; each colour is multiplied by its entry
- **D** `jpegturbo-041`: the same table with whole numbers; multiplication and shift
- **E** `libvips-039` + `jpegturbo-041`: alpha 255 and 0 are tested for each pixel, the table is used for the others
- **F** `highway-048`: the three colours are divided as floats, without a test, in a loop that the compiler turns into vectors. Not if a pixel with alpha 0 can hold a colour other than 0.
- **G** `libvips-039` + `highway-048`: 16 pixels are tested together: all opaque are copied, all empty cleared, the others divided as floats. Not if a pixel with alpha 0 can hold a colour other than 0.

## Go straight to

- shape: mostly large opaque or empty areas (measured: opaque pictures, and shapes with soft edges): **G** (`libvips-039` + `highway-048`). Gain over A 4.1-16x, B 3.0-5.4x, C 4.0-11x, D 2.8-6.7x, E 2.9-4.8x, F 0.87-3.8x. Slower than F in "soft edges, 100 MB" (compiled with AVX-512).
  - If a pixel with alpha 0 can hold a colour other than 0:
    - Compiled for plain x86-64: **B** (`libvips-039`). Gain over A 1.33-2.9x, C 1.33-1.75x, D 0.94-1.23x, E 0.97-0.98x.
    - Compiled with AVX-512 allowed: **E** (`libvips-039` + `jpegturbo-041`). Gain over A 1.70-3.4x, B 1.15-1.17x, C 2.0-2.4x, D 1.22-1.46x.
- shape: alpha changes from pixel to pixel: **F** (`highway-048`). Gain over A 3.7-10x, B 3.7-10x, C 2.2-7.1x, D 1.57-4.3x, E 2.8-4.8x, G 1.05-1.21x.
  - If a pixel with alpha 0 can hold a colour other than 0: **D** (`jpegturbo-041`). Gain over A 2.3-2.4x, B 2.3-2.4x, C 1.41-1.64x, E 1.11-1.80x.
- Anything else: **D** (`jpegturbo-041`), the best over all measured cases without special needs. Gain over A 1.38-2.4x.

## Notes

- See the path `premultiply-by-alpha` for the other direction.
- Holds for colours that are not above their alpha, as premultiplied pixels have them. Tested for all such pairs.
- A pixel with alpha 0 becomes 0 in A to E. F leaves its colour multiplied by 255 and cut to 8 bits, which is 0 only if the colour was 0.
- The tables are made for one direction and one rounding; test every pair when you change them.
