# Table ordered by level

Problem: Bring the entries of a table into the order of their level (a few levels), so that each phase finds its part at the start.

## Versions

- **A**: a general sort by level
- **B** `astcenc-074`: a pass for each level
- **C** `astcenc-074`: the entries of each level counted, then each put in its place
- **D** `filament-002`: one swap pass for each border between levels

## Go straight to

- size: any: **B** (`astcenc-074`). Gain over A 2.5-8.8x, C 0.96-2.2x, D 0.92-2.8x.

## Notes

- See the path `phases-over-nested-parts-of-a-table` if the question is how the phases find their entries.
- If only one phase needs its entries together, one pass that swaps them to the start (`embree-012`) is enough.
- Not exactly the same result: within the order inside a level: D does not keep it, the others do.
