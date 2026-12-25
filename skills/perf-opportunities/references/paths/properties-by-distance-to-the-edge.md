# Properties by distance to the edge

Problem: Each cell of a grid has a record of properties that depends only on whether the cell touches the right or the bottom edge.

Search words: border, corner

## Versions

- **A**: a table with a record for each cell
- **B** `svtav1-107`: one record for all inner cells, one for each cell of the last column and one for each cell of the last row; two tests choose
- **C** `opus-097`: each different record once, and a table with a byte for each cell that holds its number. Not if there can be more than 256 different records.
- **D**: no table; the fields that are needed are worked out from the place each time

## Go straight to

- order: cells one after the other: **B** (`svtav1-107`). Gain over A 1.08-1.81x, C 1.15-1.19x, D 1.91-2.1x.
- order: cells in no order; size: up to about 2,000 cells: **A**. Gain over B 0.93-1.17x, C 1.02-1.05x, D 1.66-1.86x.
- order: cells in no order; size: 30,000 cells or more: **B** (`svtav1-107`). Gain over A 1.28-1.70x, C 0.94-1.17x, D 1.36-1.55x.
- use: the table is made again often, because the size of the grid changes: **B** (`svtav1-107`). Gain over A 8.0-441x, C 8.5-791x.
- Anything else: **B** (`svtav1-107`), the best over all measured cases without special needs. Gain over A 0.85-441x. Slower than A in "20 x 12 cells, random order: ns per cell" (compiled for plain x86-64).

## Notes

- See the path `table-for-three-kinds-of-state` if a result depends on three states.
- A needs the most memory by far. C needs the least of the tables up to about 2,000 cells, B needs the least above. D needs none.
- B is right only if all inner cells are really equal. Compare it once with the full table.
- In no order, small grids show no difference between A, B and C that is larger than between two runs.
- D worked out two fields of a record. With more fields, or dear ones, it falls further behind.
