# Columns of a tile in shared memory

Problem: A workgroup writes a tile to shared memory row after row and reads it column after column; the rows are a power of two long.

Search words: bank conflict, lds, groupshared

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the rows follow each other without a gap
- **B** `ggmlvk-031`: one unused item at the end of each row
- **C** `ggmlvk-031`: two unused items at the end of each row
- **D** `ggmlvk-031`: four unused items
- **E** `ggmlvk-031`: eight unused items
- **F**: one unused item after every 16 items, whatever the row length
- **G**: one unused item after every 32 items

## Go straight to

- use: the kernel goes through shared memory many times: **B** (`ggmlvk-031`). Gain over A 5.1-9.4x, C 1.23x, D 1.71-1.84x, E 2.9x, F 1.74-2.9x, G 1.24-1.77x.
- use: one trip through shared memory between a load and a store: **C** (`ggmlvk-031`). Gain over A 1.01-1.50x, B 1.00-1.01x, D 1.00-1.01x, E 1.00-1.01x, F 1.00-1.01x, G 1.00-1.01x.
- Anything else: **B** (`ggmlvk-031`), the best over all measured cases without special needs. Gain over A 0.99-9.4x.

## Notes

- See the path `sums-of-2x2-in-shared-memory` if the data shrinks from step to step.
