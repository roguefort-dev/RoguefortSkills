# Columns of a matrix in shared memory

Problem: A workgroup computes the Fourier transforms of 4 or 16 neighbouring columns of a matrix, as in a pass of a long transform, and exchanges numbers through shared memory.

Search words: fft, lds, bank conflict, stockham

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the columns lie one after the other in shared memory, and neighbouring lanes work on neighbouring columns
- **B** `vkfft-020`: number i of all columns lies side by side, and neighbouring lanes work on neighbouring columns
- **C** `ggmlvk-031`: as A, with one unused slot behind each column
- **D** `ggmlvk-031`: as A, with one unused slot after every 32
- **E**: the columns lie one after the other, and neighbouring lanes work on neighbouring numbers of one column
- **F**: number i of all columns lies side by side, but neighbouring lanes work on neighbouring numbers of one column

## Go straight to

- shape: 16 columns in a group: **B** (`vkfft-020`). Gain over A 1.13x, C 1.09x, D 1.24x, E 3.6x, F 3.7x.
- shape: 4 columns in a group: **A**. Gain over B 0.98x, C 0.98x, D 0.99x, E 4.4x, F 4.4x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `rows-of-a-batch-in-shared-memory` if the group transforms rows that lie one after the other.
- See the path `columns-of-a-tile-in-shared-memory` if a tile is written by rows and read by columns.
- E and F load numbers from memory that lie a whole row of the matrix apart, which costs far more than the order in shared memory.
