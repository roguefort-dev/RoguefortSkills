# Triangles that leave the picture

Problem: Draw triangles that lie partly outside of the picture.

Search words: clipping, guard band, software rasterizer, scissor

## Versions

- **A**: the triangle is cut at the borders of the picture, and the rest is drawn as new triangles
- **B**: the same, and each pixel is tested against the borders again
- **C** `mesa-159`: a triangle inside a wide band around the picture is drawn whole; each pixel is tested against the borders
- **D** `mesa-159` + `melonds-018` + `duckstation-174`: the same, but the rows and the ends of each row are limited once before the loops

## Go straight to

- rate: up to about 40% of the triangles cross a border; size: about 60 pixels wide: **A**. Gain over B 0.99-1.11x, C 1.00-1.09x, D 0.97x.
- size: about 600 pixels wide or more, or 60 pixels where nearly all triangles cross a border: **D** (`mesa-159` + `melonds-018` + `duckstation-174`). Gain over A 1.12-1.45x, B 1.12-3.7x, C 1.29-6.3x.
- Anything else: **D** (`mesa-159` + `melonds-018` + `duckstation-174`), the best over all measured cases without special needs. Gain over A 1.03-1.45x.

## Notes

- C and D drew every pixel right as long as a triangle stayed inside the band. A and B round the new corners, so some pixels on the edges are wrong.
- Triangles that reach out of the band must still be cut, or the numbers overflow. The band ended 2,048 pixels from the origin here.
- Not exactly the same result: within some pixels at the edges of triangles that were cut.
