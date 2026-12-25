# Neighbours of listed cells

Problem: Read the mean of a cell and its four neighbours in a large grid of floats, for each cell of a list of rows and columns.

Search words: stencil, sampling, cache miss

## Versions

- **A**: one cell at a time, five single loads
- **B**: gather instructions for 8 cells, with byte offsets of 64 bits. Needs AVX2.
- **C** `ffmpeg-149`: gather instructions with byte offsets of 32 bits. Needs AVX2.
- **D** `ffmpeg-149` + `dolphin-113`: gather instructions with item numbers of 32 bits, which the load itself multiplies by the item size. Needs AVX2.
- **E** `ffmpeg-149` + `dolphin-113` + `luajit-078`: the same, and the constant distance to each neighbour is added to the base address and not to the numbers. Needs AVX2.
- **F** `ffmpeg-149` + `dolphin-113` + `luajit-078` + `duckstation-306`: the same, but first a test whether the 8 cells follow each other; if so, five plain loads of 8 floats. Needs AVX2.
- **G** `ffmpeg-149` + `luajit-078` + `pcsx2-194` + `faiss-040`: no gather: the 8 values are loaded one by one and joined into a vector. Needs AVX2.

## Go straight to

- order: the cells of the list mostly follow each other in a row: **F** (`ffmpeg-149` + `dolphin-113` + `luajit-078` + `duckstation-306`). Gain over A 1.44-4.2x, B 2.4-7.6x, C 2.0-6.7x, D 2.0-6.6x, E 2.0-6.6x, G 1.39-7.5x.
  - On a processor without AVX2: **A**.
- order: the cells lie anywhere: **A**. Gain over B 1.25-1.62x, C 1.08-1.43x, D 1.08-1.41x, E 1.07-1.42x, F 1.10-1.44x, G 1.01-1.60x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Cells at the border of the grid have no four neighbours. Leave them out of the list, or treat them apart.
- The numbers of 32 bits are read as signed: C needs a grid below 2 GB, D to G need fewer than 2 billion cells. A and B have no such limit.
- B to G take 8 cells at a time. Treat the rest of the list as in A.
