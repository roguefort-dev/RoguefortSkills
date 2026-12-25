# Triangles with a depth test

Problem: Draw triangles into a picture with a depth for each pixel, where the colour of a pixel takes work (about 15 ns here).

Search words: depth test, early z, overdraw, tile, software rasterizer

## Versions

- **A**: each pixel of the box is tested against the three edges and coloured, and only then its depth is compared
- **B** `mesa-156`: the depth is compared before the colour is computed
- **C** `mesa-156` + `flycast-032`: the same, and triangles that face away are dropped first
- **D** `mesa-156` + `flycast-032` + `ppsspp-239`: the same, and four pixels are tested at once
- **E** `mesa-156` + `flycast-032` + `bevy-017`: as C, but the first and last pixel of each row are computed from the edges
- **F** `mesa-156` + `flycast-032` + `flycast-027`: as C, but blocks of 8 x 8 pixels are tested first: wholly outside, wholly inside, or mixed
- **G** `mesa-156` + `flycast-032` + `flycast-027` + `mesa-157`: the same, and the farthest depth of each block is kept; if the triangle is nowhere nearer than that, the block is skipped
- **H** `mesa-156` + `flycast-032` + `flycast-027` + `mesa-157`: the same, but the farthest depth is taken anew from all 64 pixels after each change

## Go straight to

- size: triangles of about 200 pixels; order: front to back: **G** (`mesa-156` + `flycast-032` + `flycast-027` + `mesa-157`). Gain over A 4.2-4.3x, B 1.86-1.94x, C 1.66-1.68x, D 1.29-1.31x, E 1.11-1.13x, F 1.13-1.15x, H 1.06-1.11x.
- size: triangles of about 30 pixels, or of about 200 pixels that do not come from front to back: **E** (`mesa-156` + `flycast-032` + `bevy-017`). Gain over A 1.29-2.4x, B 1.18-1.47x, C 1.20-1.33x, D 1.01-1.29x, F 0.98-1.24x, G 1.03-1.28x, H 1.04-1.37x.
- size: triangles of about 4 pixels: **C** (`mesa-156` + `flycast-032`). Gain over A 1.10-1.14x, B 1.11-1.14x, D 1.21-1.29x, E 1.16-1.18x, F 1.41-1.55x, G 1.55-1.69x, H 1.67-1.79x.
- Anything else: **E** (`mesa-156` + `flycast-032` + `bevy-017`), the best over all measured cases without special needs. Gain over A 0.94-3.8x.

## Notes

- See the path `triangles-smaller-than-a-pixel` if most triangles cover no pixel.
- See the path `pixels-inside-a-small-triangle` if only the pixels inside a triangle are needed, without depth.
- If the colour routine may drop a pixel, compare the depth first but write it only after the routine has kept the pixel.
- In G the farthest depth of a block is lowered only by a triangle that covers the whole block and drops no pixel.
- One thread was used. With several threads on one pixel the depth must be compared again when it is written.
- The dearer the colour, the more B gains. Drawing from front to back adds to that.
- G and H compare the nearest depth of a block, lowered by a small margin for rounding, with the farthest one. Without the margin a visible pixel can be lost. The margin here fits depths between 0 and 1.
