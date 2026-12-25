# Picture cut into tiles of limited area

Problem: Choose the size of the tiles for a picture so that one tile fits into a small memory.

Search words: tile size, transpose, cache blocking

## Versions

- **A**: the longer side of the tile is divided by 2, 3, 4 ... until the tile fits
- **B** `fftw-005`: the longer side of the tile is halved until it fits
- **C** `mesa-020`: all widths are tried, each with the tallest tile that fits; the fewest tiles win
- **D**: only the narrowest tile for each number of columns is tried, each with the tallest tile that fits; the fewest tiles win

## Go straight to

- use: each tile costs a fixed time, so their number counts (fewest tiles): **C** (`mesa-020`). Gain over A 1.08-1.10x, B 1.14-1.39x, D 1.00x.
- use: work at the edges of the tiles is done twice, so the length of the edges counts (fewest pixels): **A**. Gain over B 1.04-1.15x, C 1.10-1.44x, D 1.10-1.44x.

## Notes

- D always finds as few tiles as C and looks at fewer widths; take D if the choice is made often.
- The memory must hold at least the smallest tile that is allowed: else A and B never end, and C and D find no tile. Test this first.
- Not exactly the same result: within the choice of tiles: each layout fits and covers the picture.
