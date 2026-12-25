# Curves on the right of a pixel

Problem: For each pixel, add up the directions of the curves of an outline that a ray to the right crosses, to know whether it lies inside.

Search words: winding number, glyph, bezier, shader

## Versions

- **A**: every curve is tested for every pixel
- **B** `embree-007`: the box of each curve is tested before the curve
- **C** `embree-007`: the box of each outline is tested before its curves
- **D** `ppsspp-259`: curves sorted by their lower end; a search finds the first one that can reach the pixel
- **E** `harfbuzz-144`: the picture is cut into bands, each with a list of its curves
- **F** `harfbuzz-144` + `harfbuzz-145`: the list of each band is sorted by the right end, and the loop stops at the first curve that ends left of the pixel
- **G** `harfbuzz-144` + `harfbuzz-145`: two sorted lists for each band; the ray goes to the side with fewer curves. Not if an outline can be open.

## Go straight to

- size: one outline of about 24 curves; use: lists made in advance: **G** (`harfbuzz-144` + `harfbuzz-145`). Gain over A 1.26-2.4x, B 0.99-1.59x, C 1.05-2.0x, D 1.65-3.1x, E 1.31-1.75x, F 1.14-1.26x.
  - If an outline can be open: **B** (`embree-007`). Gain over A 1.24-1.63x, C 1.04-1.31x, D 1.67-1.96x, E 1.10-1.33x, F 0.78-1.16x. Slower than F in "one outline of 24 curves, pixels line by line, ns per pixel" (compiled with AVX-512).
- size: about 200 curves or more, or many small outlines; use: lists made in advance: **G** (`harfbuzz-144` + `harfbuzz-145`). Gain over A 3.8-19x, B 2.5-11x, C 1.54-12x, D 2.6-4.6x, E 1.56-2.9x, F 1.20-1.60x.
  - If an outline can be open: **F** (`harfbuzz-144` + `harfbuzz-145`). Gain over A 3.2-14x, B 2.1-8.0x, C 1.01-9.0x, D 1.97-3.4x, E 1.27-1.82x.
- size: any; use: the lists are made for one picture of 32 x 32 pixels: **G** (`harfbuzz-144` + `harfbuzz-145`). Gain over A 1.92-6.8x.
  - If an outline can be open: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The times come from a model on the processor, not from a shader; on a graphics chip the order of the versions can differ.
- The curves must be split where they turn, so that each one only rises or only falls.
- For lists made for one picture only A and G were measured.
