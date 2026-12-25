# Upright edges of a clip

Problem: Fill a mask from upright edges: in each row, every pixel is set for which the directions of the edges to its left do not add up to zero.

Search words: winding, nonzero, scanline, polygon fill, rasterizer

## Versions

- **A**: for each row all edges are looked at; those that cross it are sorted by their place
- **B** `skia-003`: edges past the right end of the mask are dropped first; then as A
- **C** `skia-002`: edges that follow each other in the list and touch are joined, those that cancel each other are dropped; then as A
- **D** `skia-002` + `skia-003`: both, then as A
- **E** `kafka-011`: the edges are sorted by their top; a list of those that cross the present row is kept in the order of their places
- **F** `kafka-011` + `skia-002` + `skia-003`: edges are dropped and joined first; then as E
- **G** `x264-021`: each edge adds its direction to one number in each of its rows; then every row is summed up from left to right
- **H** `x264-021` + `skia-002` + `skia-003`: edges are dropped and joined first; then as G

## Go straight to

- size: 300 edges in a mask of 64 x 64: **G** (`x264-021`). Gain over A 14-22x, B 6.1-20x, C 2.2-22x, D 1.55-20x, E 8.1-9.7x, F 1.05-8.9x, H 0.84-1.08x. Slower than H in "boxes side by side, 300 edges, 64 x 64, ns per row" (compiled with AVX-512).
- size: 20 edges in 64 x 64, or 300 in 800 x 400; shape: many edges touch or cancel each other (clipped curves, boxes side by side): **F** (`kafka-011` + `skia-002` + `skia-003`). Gain over A 2.5-13x, B 1.62-13x, C 1.06-2.6x, D 0.89-1.99x, E 1.55-4.7x, G 1.48-9.4x, H 1.50-8.9x. Slower than D in "boxes side by side, 20 edges, 64 x 64, ns per row" (compiled with AVX-512).
- size: 20 edges in 64 x 64, or 300 in 800 x 400; shape: edges with nothing in common: **G** (`x264-021`). Gain over A 4.8-4.9x, B 4.2-4.5x, C 4.7-4.9x, D 4.1-4.5x, E 1.82-3.5x, F 1.76-3.0x, H 1.00-1.01x.
- Anything else: **G** (`x264-021`), the best over all measured cases without special needs. Gain over A 1.12-22x.

## Notes

- See the path `coverage-along-a-slanted-edge` if the edges are slanted and their borders are smoothed.
- See the path `rows-of-a-filled-outline` if the edges are slanted, and spans are wanted.
- For upright edges only: a slanted edge has another place in each row.
- Joining finds only edges that stand next to each other in the list, as clipping and boxes make them.
- Edges to the left of the mask count for every pixel of their rows and must not be dropped.
- G and H need one number of 32 bits for each pixel of the mask, cleared for each mask.
