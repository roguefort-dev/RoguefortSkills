# Layer over a picture

Problem: Draw 8-bit pixels, already multiplied by their alpha, over the pixels of a picture.

Search words: premultiplied, blend, src over, compositing

## Versions

- **A**: for each channel a multiplication by 255 minus alpha and a division by 255 with rounding
- **B** `libvips-050`: the division done by two shifts and two additions
- **C** `mgba-021`: two channels in one word, so two multiplications for a pixel
- **D** `mgba-021` + `libvips-039`: the same; a branch for each pixel copies opaque ones and leaves out clear ones
- **E** `mgba-021` + `harfbuzz-098`: the same with one branch for four pixels
- **F**: four pixels in a vector, no test
- **G** `harfbuzz-098`: four pixels in a vector; their alphas are joined with AND and OR and tested before
- **H** `dav1d-046`: four pixels in a vector; one vector compare tells whether all are opaque or all clear
- **I** `snes9x-128`: the row is cut into runs of one kind first; each run is copied, left out or mixed with vectors
- **J** `skia-071`: two channels in one word, the division replaced by a rounded shift by 8. Not exact.
- **K** `skia-071`: four pixels in a vector, the division replaced by a rounded shift by 8. Not exact.
- **L** `skia-058` + `mgba-021`: almost clear counts as clear, almost opaque as opaque; a branch for each pixel. Not exact.
- **M** `skia-058`: the same with one test for four pixels in a vector. Not exact.

## Go straight to

- shape: all pixels opaque, or all clear: **H** (`dav1d-046`). Gain over A 2.5-8.1x, B 1.98-5.9x, C 1.06-4.1x, D 0.99-2.8x, E 1.14-2.8x, F 1.35-3.5x, G 1.14-2.7x, I 2.6-9.9x, J 0.91-3.4x, K 1.05-2.7x, L 1.14-2.4x, M 1.40-4.0x.
- shape: a drawing with long runs of both and thin soft borders:
  - Compiled for plain x86-64: **H** (`dav1d-046`). Gain over A 1.77-5.2x, B 1.28-3.8x, C 0.89-2.6x, D 1.18-2.6x, E 1.03-1.87x, F 0.69-2.0x, G 0.95-1.62x, I 2.7-6.5x, J 0.73-2.2x, K 0.55-1.62x, L 1.02-2.1x, M 1.10-2.0x. Slower than C in "a drawing, 1000000 pixels, ns per pixel" (compiled for plain x86-64), F in "a drawing, 1000000 pixels, ns per pixel" (compiled for plain x86-64), J in "a drawing, 1000000 pixels, ns per pixel" (compiled for plain x86-64), K in "a drawing, 1000000 pixels, ns per pixel" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **J** (`skia-071`). Gain over A 1.97-3.3x, B 1.44-2.8x, C 0.76-1.49x, D 0.79-1.82x, E 1.17-4.7x, F 1.16-3.5x, G 1.11-4.4x, H 0.76-4.4x, I 3.2-12x, K 0.98-2.6x, L 0.90-1.96x, M 1.38-5.2x. Slower than C in "a drawing, 30 pixels, ns per pixel" (compiled with AVX-512), D in "a drawing, 30 pixels, ns per pixel" (compiled with AVX-512), H in "a drawing, 30 pixels, ns per pixel" (compiled with AVX-512).
    - If the result must be exact: **C** (`mgba-021`). Gain over A 2.1-2.6x, B 1.79-1.89x, D 1.03-1.22x, E 1.53-3.7x, F 1.52-2.3x, G 1.46-3.4x, H 0.90-3.5x, I 4.2-9.6x. Slower than H in "a drawing, 1000 pixels, ns per pixel" (compiled with AVX-512).
- shape: soft or mixed pixels nearly everywhere:
  - Compiled for plain x86-64: **K** (`skia-071`). Gain over A 2.7-3.3x, B 2.2-2.4x, C 1.59-1.63x, D 2.5-15x, E 2.2-2.9x, F 1.26-1.29x, G 1.61-1.90x, H 1.42-1.62x, I 3.4-21x, J 1.19-1.34x, L 1.19-15x, M 1.16-2.2x.
    - If the result must be exact: **F**. Gain over A 2.1-2.6x, B 1.68-1.87x, C 1.23-1.29x, D 1.96-12x, E 1.71-2.3x, G 1.25-1.50x, H 1.11-1.28x, I 2.6-16x.
  - Compiled with AVX-512 allowed: **J** (`skia-071`). Gain over A 1.97-3.3x, B 1.43-2.8x, C 0.76-1.45x, D 0.83-1.79x, E 1.86-6.6x, F 1.17-3.5x, G 1.49-4.9x, H 1.28-3.7x, I 3.5-51x, K 0.98-2.6x, L 0.90-1.96x, M 1.36-6.0x. Slower than C in "soft everywhere, 30 pixels, ns per pixel" (compiled with AVX-512), D in "single pixels of all kinds, 30 pixels, ns per pixel" (compiled with AVX-512), L in "runs that are nearly opaque or nearly clear, 30 pixels, ns per pixel" (compiled with AVX-512).
    - If the result must be exact: **C** (`mgba-021`). Gain over A 2.1-2.6x, B 1.76-2.0x, D 1.08-1.45x, E 2.4-4.8x, F 1.51-2.5x, G 1.94-3.5x, H 1.67-2.8x, I 4.5-41x.
- Anything else: **H** (`dav1d-046`), the best over all measured cases without special needs. Gain over A 0.62-8.1x. Slower than A in "a drawing, 1000000 pixels, ns per pixel" (compiled with AVX-512).

## Notes

- See the path `pictures-mixed-as-light` if the colours must be mixed as light, through tables.
- See the path `one-colour-through-a-mask` if a single colour is blended through a mask.
- See the path `premultiply-by-alpha` if a picture is only multiplied by its own alpha.
- No colour may be larger than its alpha, or a sum overflows; the versions then differ.
- The rounded shift is off by one step of a byte at most, the counting of almost clear as clear by several. The errors of several layers add up.
