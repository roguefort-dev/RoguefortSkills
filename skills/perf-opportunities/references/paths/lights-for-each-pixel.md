# Lights for each pixel

Problem: Add up the light that each pixel of a picture with depth gets from many lights of limited reach.

Search words: tiled, clustered, light culling, bitmask

## Versions

- **A**: every light for every pixel, one at a time
- **B**: every light for every pixel, 8 pixels at a time. Needs AVX2.
- **C** `embree-003`: tiles of 16 x 16 pixels; only lights that touch the depth interval of the tile are used. Needs AVX2.
- **D** `ispc-005`: tiles of 8 x 8 pixels; each first makes a list of the lights that touch its rectangle and its depths. Needs AVX2.
- **E** `ispc-005`: the same with tiles of 16 x 16 pixels. Needs AVX2.
- **F** `ispc-005`: the same with tiles of 64 x 64 pixels. Needs AVX2.
- **G** `filament-109`: a grid of screen tiles and depth slices with a list of lights for each cell; each pixel takes the list of its cell
- **H** `filament-004`: the same grid with a set of bits for each cell

## Go straight to

- size: any: **E** (`ispc-005`). Gain over A 38-168x, B 7.3-32x, C 3.3-8.4x, D 1.18-1.87x, F 1.65-2.3x, G 2.2-13x, H 2.2-14x.
  - On a processor without AVX2: **G** (`filament-109`). Gain over A 6.8-22x, H 0.91-1.19x.
