# Regions of touching cells

Problem: Give every set cell of a picture the number of its region; cells touch at a side or a corner.

Search words: connected component, labeling, union-find, blob

## Versions

- **A**: a flood fill from each set cell that has no number yet, with a list of cells to look at
- **B** `box2d-011`: each set cell joins the groups of all its set neighbours that were passed already; a second pass writes the final numbers
- **C**: the same, but a set cell above gives its number at once, and at most one join is left for each cell
- **D** `opencv-013`: one group for each block of 2 x 2 cells; joins only between blocks
- **E** `libvips-010`: one group for each run of set cells in a row; a run joins the runs above that touch it, and the second pass fills whole runs

## Go straight to

- shape: noise, where almost half of the cells are set, in runs of one or two: **D** (`opencv-013`). Gain over A 2.4-2.7x, B 1.90-1.97x, C 1.81-1.88x, E 1.36-1.40x.
- shape: spots, strokes or lines with wide empty parts between them: **E** (`libvips-010`). Gain over A 0.80-4.5x, B 1.36-4.2x, C 1.30-3.4x, D 1.13-2.4x. Slower than A in "64 x 64, thin strokes: numbers" (compiled for plain x86-64).
- Anything else: **E** (`libvips-010`), the best over all measured cases without special needs. Gain over A 0.80-4.5x. Slower than A in "64 x 64, thin strokes: numbers" (compiled for plain x86-64).

## Notes

- See the path `flood-fill-a-region` if only the region around one start cell is wanted.
- See the path `groups-joined-by-links` if the links are no neighbours in a grid and arrive one by one.
- See the path `size-and-frame-of-every-region` if the size and the frame of each region are wanted too.
- See the path `regions-of-touching-cells-on-threads` if several threads are free.
- All versions number the regions by their first cell in reading order. If any numbers will do, the second pass needs no count of its own.
- D is right only if cells also touch at corners. An odd width or height needs a column or row of empty cells, or tests at the end.
- E as written here lets runs touch at corners: a run above counts if it ends one cell before or begins one cell behind. Leave that out if only sides count.
- With short thin strokes in pictures of up to 128 x 128 the flood fill was faster than E. With small spots it was slower in every size, and with long thin lines it was not faster in both builds.
