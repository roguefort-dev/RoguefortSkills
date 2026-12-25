# Pixels of a square inside all planes

Problem: Find which of the 16 pixels of a 4 x 4 square lie inside all edges, as a mask of 16 bits.

Search words: coverage mask, edge function, rasterizer, movemask

## Versions

- **A**: for each pixel all edges are evaluated
- **B** `ffmpeg-088`: for each edge a plain loop over the 16 pixels, and the masks are joined
- **C** `ffmpeg-088`: for each edge all 16 pixels at once with vectors, and the masks are joined
- **D** `ffmpeg-088` + `box2d-030`: as C, and it leaves as soon as no pixel is left
- **E** `ppsspp-239`: four pixels in a vector, all edges for them, then the next four

## Go straight to

- hits: every square is crossed by an edge: **C** (`ffmpeg-088`). Gain over A 7.3-10x, B 1.32-3.0x, D 0.98-1.00x, E 2.1-3.0x.
- hits: many squares are empty: **D** (`ffmpeg-088` + `box2d-030`). Gain over A 8.0-17x, B 1.43-5.9x, C 1.08-1.96x, E 2.3-5.1x.
- Anything else: **D** (`ffmpeg-088` + `box2d-030`), the best over all measured cases without special needs. Gain over A 7.4-17x.

## Notes

- See the path `pixels-inside-a-small-triangle` if a whole triangle must be filled.
- Edge values must fit into 32 bits.
