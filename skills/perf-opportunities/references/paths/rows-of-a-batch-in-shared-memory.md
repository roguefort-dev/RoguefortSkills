# Rows of a batch in shared memory

Problem: A workgroup computes the Fourier transforms of 4 or 16 rows of a batch, each 256 numbers long, and the lanes exchange numbers through shared memory.

Search words: fft, lds, bank conflict, stockham

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the rows lie one after the other in shared memory, and neighbouring lanes work on neighbouring rows
- **B** `vkfft-020`: number i of all rows lies side by side, and neighbouring lanes work on neighbouring rows
- **C** `ggmlvk-031`: as A, with one unused slot behind each row
- **D** `ggmlvk-031`: as A, with one unused slot after every 32
- **E**: the rows lie one after the other, and neighbouring lanes work on neighbouring numbers of one row
- **F**: number i of all rows lies side by side, but neighbouring lanes work on neighbouring numbers of one row

## Go straight to

- size: any: **E**. Gain over A 1.29-2.1x, B 1.26-2.1x, C 1.24-2.2x, D 1.23-2.3x, F 1.54-3.1x.

## Notes

- See the path `columns-of-a-matrix-in-shared-memory` if the group transforms columns of a matrix.
- See the path `columns-of-a-tile-in-shared-memory` if a tile is written by rows and read by columns.
