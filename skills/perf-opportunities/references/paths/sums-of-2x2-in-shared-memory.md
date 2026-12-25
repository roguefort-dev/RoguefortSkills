# Sums of 2x2 in shared memory

Problem: A workgroup adds 2x2 numbers of a tile again and again until one is left, and keeps the levels in shared memory.

Search words: mip chain, pyramid, downsample, lds

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each level is stored densely
- **B** `ggmlvk-031`: each level is stored densely, with one unused item at the end of each row
- **C** `ffx-039`: each level keeps the places of the first one, so its numbers lie further apart
- **D** `ffx-039`: the same, and rows are shifted against each other

## Go straight to

- size: any: **A**. Gain over B 0.97-1.02x, C 0.97-1.04x, D 0.97-1.06x.

## Notes

- See the path `columns-of-a-tile-in-shared-memory` if a tile of one size is written by rows and read by columns.
