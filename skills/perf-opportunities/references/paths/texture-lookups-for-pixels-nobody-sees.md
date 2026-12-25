# Texture lookups for pixels nobody sees

Problem: Shade the pixels of triangles in blocks of 2 x 2, where some pixels of a block lie outside of the triangle and each lookup in a texture costs time.

Search words: quad, helper, derivative, coverage mask, software rasterizer

## Versions

- **A**: the texture is read for all four pixels of each block
- **B** `mesa-172`: the texture is read only for the pixels that lie inside; one test for each pixel. Not if a neighbour in the block needs the looked-up value, for example for the size of the step to the next pixel.
- **C** `mesa-172` + `dolphin-173`: the same, going from set bit to set bit of the mask. Not if a neighbour in the block needs the looked-up value, for example for the size of the step to the next pixel.

## Go straight to

- size: triangles of 2 to 16 pixels: **B** (`mesa-172`). Gain over A 1.34-3.1x, C 1.05-1.70x.
  - If a neighbour in the block needs the looked-up value, for example for the size of the step to the next pixel: **A**.
- size: triangles of 64 pixels and more:
  - Compiled for plain x86-64: **A**. Gain over B 0.97-1.14x, C 1.54-2.4x.
  - Compiled with AVX-512 allowed: **B** (`mesa-172`). Gain over A 1.06-1.19x, C 1.51-1.99x.
    - If a neighbour in the block needs the looked-up value, for example for the size of the step to the next pixel: **A**.
- use: the number of lookups counts, not the time of the loop (fewest lookups): **B** (`mesa-172`). Gain over A 1.04-3.8x.
  - If a neighbour in the block needs the looked-up value, for example for the size of the step to the next pixel: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- This was a model on a processor. On a graphics chip the test itself costs nearly nothing, but it was not measured there.
