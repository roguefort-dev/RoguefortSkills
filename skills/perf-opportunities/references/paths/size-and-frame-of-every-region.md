# Size and frame of every region

Problem: Number the regions of touching cells in a picture and find the number of cells and the frame (smallest and largest x and y) of each.

Search words: connected component, bounding box, blob, region props

## Versions

- **A**: the numbers are written first, then one pass over the picture for each region
- **B**: the numbers are written first, then one pass over the picture for all regions
- **C** `sqlite-014`: size and frame are added up in the pass that writes the final numbers
- **D** `sqlite-014` + `libvips-010`: the same with whole runs of set cells: each run is numbered, filled and added to its region at once

## Go straight to

- size: any: **D** (`sqlite-014` + `libvips-010`). Gain over A 5.1-68x, B 1.67-3.5x, C 1.38-3.5x.

## Notes

- See the path `regions-of-touching-cells` if only the numbers are wanted.
- Other sums over a region, such as the centre, can be added in the same place; for a run they need a formula for all its cells.
