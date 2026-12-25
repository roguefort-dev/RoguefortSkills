# Distance to the nearest source

Problem: For every cell of a grid, find the squared distance to the nearest marked cell.

Search words: distance transform, distance field, euclidean, voronoi

## Versions

- **A**: for every cell a loop over all marked cells
- **B**: first the distance inside each column, by a sweep down and one up; then for each cell a loop over all places of its row
- **C**: the same two sweeps, then for each cell a search to both sides along its row, which stops when the way alone is as long as the best distance
- **D** `opencv-009`: the same two sweeps, then one walk along each row that keeps only the parabolas (cost of a source over the places of the row) that are lowest somewhere; the place where two of them cross comes from a division
- **E** `opencv-009`: the same, with a table of 1 / (2 * distance) for the places where they cross

## Go straight to

- rate: 1% of the cells or fewer are marked: **E** (`opencv-009`). Gain over A 1.16-4.0x, B 4.8-70x, C 1.68-92x, D 0.97-1.09x.
- rate: 10% of the cells or more are marked, in all parts of the grid: **C**. Gain over A 4.1-13x, B 1.42-8.3x, D 1.56-2.4x, E 1.39-2.2x.
- Anything else: **E** (`opencv-009`), the best over all measured cases without special needs. Gain over A 1.16-9.3x.

## Notes

- See the path `nearest-good-cell-on-each-side` if the nearest cell to the left, right, top and bottom is wanted, not the nearest of all.
- C has no small limit: if a large part of the grid has no mark, each cell there searches far. If strangers send the grid, take D or E.
- Shares between 1% and 10% were not timed. The marks lay in loose groups.
- D and E keep the distances in 32-bit floats, which hold every whole number up to 2^24. With that D is right for grids of up to 2,800 x 2,800 cells. E rounds once more in its table: where rows are longer than about 2,000 cells, single distances can come out one too large. Take D there, and 64 bits for still larger grids.
