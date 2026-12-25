# Nearest good cell on each side

Problem: Fill each bad cell of a grid with a mean of the nearest good cells to its left, right, top and bottom, weighted by nearness.

Search words: error concealment, inpainting, interpolation, distance

## Versions

- **A**: for each bad cell a search goes outward in the four directions
- **B** `ffmpeg-014`: a sweep for each direction stores the last good value and its distance for every cell; then the four answers are joined
- **C** `ffmpeg-014` + `netty-104`: the answers from below come from one sweep over the grid, those from the right from a sweep over each row just before it is written; left and top are carried along in the loop that writes the result

## Go straight to

- shape: single bad cells, up to about a third of all: **A**. Gain over B 1.62-2.6x, C 1.15-1.51x.
- shape: runs of about 60 bad cells or bad bands of rows: **C** (`ffmpeg-014` + `netty-104`). Gain over A 1.57-7.5x, B 1.24-1.65x.
- shape: nearly all cells are bad: **C** (`ffmpeg-014` + `netty-104`). Gain over A 4.8-21x, B 1.19-1.21x.
- Anything else: **C** (`ffmpeg-014` + `netty-104`), the best over all measured cases without special needs. Gain over A 0.66-21x. Slower than A in "1024 x 1024 cells, 1% single cells bad" (compiled with AVX-512).

## Notes

- See the path `last-present-entries-before-a-row` if there is one direction only, or a window that ends the search.
- See the path `distance-to-the-nearest-source` if one distance is wanted, to the nearest marked cell in any direction.
- The search of A has no small limit: if strangers send the data, a picture with hardly any good cell takes many times as long. B and C visit each cell a fixed number of times.
- Where a side has no good cell, all versions take a fixed grey value at a distance of 9,999. B and C also stop counting there, so for a larger grid choose a larger limit.
- B keeps four values and four distances for each cell, C one of each and two rows more.
