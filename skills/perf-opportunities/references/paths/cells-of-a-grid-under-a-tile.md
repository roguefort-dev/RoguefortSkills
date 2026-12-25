# Cells of a grid under a tile

Problem: Find the cells of a regular grid that lie under a tile of a picture.

Search words: rasterizer, floor

## Versions

- **A**: every cell is compared with the tile
- **B** `libvips-004`: the first and the last row and column come from a division; a loop runs over that block only

## Go straight to

- size: any: **B** (`libvips-004`). Gain over A 6.9-67092x.

## Notes

- See the path `layers-and-cells-under-each-tile` if the parts lie anywhere, not in a grid.
- Cut the first and last row and column at the border of the grid.
