# Flood fill a region

Problem: Fill the region around a start point that is connected to it by sides, not corners.

Search words: flood fill, connected component, scanline, union-find, bfs

## Versions

- **A**: a list of pixels to look at; each filled pixel puts its four neighbours on it
- **B** `libvips-010`: from a start pixel the whole run to the left and right is filled; one start pixel for each open run above and below it goes on the list
- **C** `meshopt-029`: a line is swept in both directions and merged into the lines above and below; lines that changed go on a list. Not if the new value can already stand beside pixels of the old one.
- **D** `box2d-011`: all regions of the picture are numbered by joining neighbours, then the wanted one is filled

## Go straight to

- shape: open areas with a few holes: **C** (`meshopt-029`). Gain over A 3.7-5.4x, B 1.50-2.0x, D 4.3-7.3x.
  - If the new value can already stand beside pixels of the old one: **B** (`libvips-010`). Gain over A 2.0-3.0x, D 2.9-4.1x.
- shape: noise with many small gaps: **A**. Gain over B 0.99-1.19x, C 2.5-5.1x, D 1.27-1.54x.
- shape: long narrow corridors: **B** (`libvips-010`). Gain over A 1.62-2.0x, C 17-123x, D 3.3-3.7x.
- Anything else: **B** (`libvips-010`), the best over all measured cases without special needs. Gain over A 0.84-3.0x. Slower than A in "noise, 2048 x 2048" (compiled for plain x86-64).

## Notes

- See the path `regions-of-touching-cells` if every region of the picture is wanted, not only one.
- Return at once if the start pixel already has the new value: A and B would never end.
- The picture has a wall of one pixel all around; without it each version needs tests at the edges.
- In C the same line is swept again for each turn of a corridor.
- D is meant for many questions about the same picture.
