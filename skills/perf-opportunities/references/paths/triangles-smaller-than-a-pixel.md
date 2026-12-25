# Triangles smaller than a pixel

Problem: Draw many small triangles, most of which cover no pixel centre or cannot be seen.

Search words: software rasterizer, backface, culling, meshlet

## Versions

- **A**: every triangle is set up with its edges and slopes; the walk over its box finds nothing to draw
- **B** `flycast-032`: a triangle whose area is not positive is dropped before the setup
- **C** `mesa-158`: the box is rounded to pixel centres first; if none is left in one direction, the triangle is dropped
- **D** `duckstation-174` + `ares-142`: the box is cut by the clip rectangle once; if nothing is left, the triangle is dropped
- **E** `flycast-032` + `mesa-158` + `duckstation-174`: all three tests before the setup
- **F** `flycast-032` + `mesa-158` + `duckstation-174`: all three tests for eight triangles at once; the numbers of the rest go into a list. Needs AVX2.

## Go straight to

- size: triangles of about half a pixel or less: **F** (`flycast-032` + `mesa-158` + `duckstation-174`). Gain over A 22x, B 17x, C 3.7x, D 20-21x, E 5.0-5.3x.
  - On a processor without AVX2: **C** (`mesa-158`). Gain over A 6.0x, B 4.6x, D 5.7x, E 1.44x.
- size: triangles of about 1.5 to 6 pixels: **F** (`flycast-032` + `mesa-158` + `duckstation-174`). Gain over A 1.91-3.4x, B 1.43-2.7x, C 1.41-1.68x, D 1.84-3.3x, E 1.06-1.38x.
  - On a processor without AVX2: **E** (`flycast-032` + `mesa-158` + `duckstation-174`). Gain over A 1.79-2.4x, B 1.34-1.87x, C 1.21-1.33x, D 1.73-2.4x.
- size: triangles of about 40 pixels: **E** (`flycast-032` + `mesa-158` + `duckstation-174`). Gain over A 1.45-1.48x, B 1.11-1.15x, C 1.35-1.38x, D 1.40-1.43x, F 0.99-1.00x.
- Anything else: **E** (`flycast-032` + `mesa-158` + `duckstation-174`), the best over all measured cases without special needs. Gain over A 1.45-4.3x.

## Notes

- See the path `pixels-inside-a-small-triangle` for the walk over the pixels of a small triangle.
- See the path `triangles-with-a-depth-test` if the triangles are larger and hide each other.
- A third of the triangles faced away and a tenth lay outside of the clip rectangle. With other shares B and D gain more or less.
- B, E and F are right only if triangles that face away are not to be drawn.
- Round the box to centres by the same rule as the walk, or pixels on a shared edge are lost or drawn twice.
- F computes the area with 32-bit floats and drops a triangle only if it is clearly not positive. Test triangles wider than about 180 pixels with whole numbers, and those left over behind the last eight one by one.
