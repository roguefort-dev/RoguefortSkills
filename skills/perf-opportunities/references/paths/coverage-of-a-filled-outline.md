# Coverage of a filled outline

Problem: Fill an outline with smooth edges: find for each pixel of a row how much of it the outline covers.

Search words: anti-aliasing, rasterizer, accumulation, signed area

## Versions

- **A**: each pixel goes through all pieces of edges in its row
- **B** `harfbuzz-148`: each piece adds a height and an area to its cell; a sweep over the whole row adds them up
- **C** `harfbuzz-148` + `harfbuzz-042`: the sweep goes only from the first to the last touched cell, the rest is filled
- **D** `harfbuzz-148` + `harfbuzz-042` + `harfbuzz-043`: and the part of an edge left of the image is added in one step
- **E** `harfbuzz-148` + `harfbuzz-042` + `harfbuzz-043` + `polars-056`: and the cells have 16 bits if the row has few edges
- **F** `harfbuzz-148` + `harfbuzz-043` + `polars-056` + `opus-095`: 16-bit cells, the sums in a plain loop, all other work in lanes, over the whole row
- **G** `harfbuzz-148` + `harfbuzz-042` + `harfbuzz-043` + `polars-056` + `opus-095`: the same, only between the first and last touched cell
- **H** `harfbuzz-148` + `harfbuzz-042` + `harfbuzz-043` + `polars-056` + `ffmpeg-148`: the same, and the running sums are made in lanes too

## Go straight to

- size: images about 32 pixels wide; rate: up to about 12 edges in a row: **H** (`harfbuzz-148` + `harfbuzz-042` + `harfbuzz-043` + `polars-056` + `ffmpeg-148`). Gain over A 3.0-14x, B 1.65-3.3x, C 1.22-2.2x, D 1.43-1.79x, E 1.56-1.83x, F 0.94-1.57x, G 1.01-1.29x.
- size: images of 256 pixels or wider; rate: up to about 12 edges in a row: **H** (`harfbuzz-148` + `harfbuzz-042` + `harfbuzz-043` + `polars-056` + `ffmpeg-148`). Gain over A 10-89x, B 2.7-39x, C 1.53-4.7x, D 1.63-5.0x, E 1.77-5.4x, F 1.54-17x, G 1.12-2.1x.
- rate: about 60 edges in a row: **B** (`harfbuzz-148`). Gain over A 3.3-21x, C 0.96-1.13x, D 1.05-1.20x, E 0.99-1.08x, F 0.86-1.17x, G 0.97-1.14x, H 0.96-1.05x. Slower than F in "32 pixels wide, 60 edges, ns per pixel" (compiled for plain x86-64).
- Anything else: **H** (`harfbuzz-148` + `harfbuzz-042` + `harfbuzz-043` + `polars-056` + `ffmpeg-148`), the best over all measured cases without special needs. Gain over A 3.0-89x.

## Notes

- See the path `coverage-along-a-slanted-edge` if the shape has a single straight border.
- 16-bit cells hold at most 15 edges in a row here; rows with more take the wide cells, so E to H then do the work of D.
- The arrays of cells must be zero again after each row.
- The sum is right for outlines that do not cross themselves; overlapping parts need another rule.
