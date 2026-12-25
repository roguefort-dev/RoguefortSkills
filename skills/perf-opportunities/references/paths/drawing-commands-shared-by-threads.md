# Drawing commands shared by threads

Problem: Draw a list of blended rectangles into a picture; every pixel must see them in the order of the list.

Search words: tile, bin, rasterizer, alpha blending, overdraw

## Versions

- **A**: one thread draws one rectangle after the other
- **B** `ispc-005`: one thread; each tile of 64 x 64 pixels gets a list of the rectangles that touch it, then tile after tile is drawn
- **C** `flycast-033`: each of 4 threads reads all commands and draws only its quarter of the rows. Needs several free threads.
- **D** `pcsx2-293`: the same, but a thread has every fourth group of 8 rows. Needs several free threads.
- **E** `ispc-005`: lists for tiles; each thread takes the next tile from a shared counter. Needs several free threads.
- **F** `melonds-134`: a bit for each command in coarse tiles, then in fine ones; each thread takes the next tile from a shared counter. Needs several free threads.

## Go straight to

- shape: rectangles spread evenly, or some that cover much of the picture: **C** (`flycast-033`). Gain over A 2.3-4.0x, B 3.3-5.0x, D 1.23-1.90x, E 1.84-3.0x, F 2.1-3.2x.
  - On one thread: **A**. Gain over B 1.05-1.49x.
- shape: most small rectangles in one corner: **D** (`pcsx2-293`). Gain over A 1.90-2.1x, B 2.6-2.8x, C 1.51-1.60x, E 1.16-1.21x, F 1.52-1.53x.
  - On one thread: **A**. Gain over B 1.31-1.37x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The lists and bits of the tiles are made by one thread, and that time is included.
- The four threads wait spinning between two pictures; threads that sleep need longer to start.
