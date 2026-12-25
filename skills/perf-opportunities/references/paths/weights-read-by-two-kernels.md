# Weights read by two kernels

Problem: A matrix on the device is multiplied by a single vector in one kernel and by a batch of vectors in another, and each of them wants the matrix in an order of its own.

Search words: matrix-vector, inference, blocked layout, fully connected

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the matrix lies in rows; a workgroup works on one row, and its lanes add their parts
- **B** `ncnnvk-017`: the matrix lies in blocks of 4 x 4 for both kernels; a workgroup works on four rows, and its lanes add their parts. Needs a storage order of its own.
- **C**: the matrix lies in rows; each lane works on a row by itself
- **D**: the matrix lies in rows; each lane works on four rows
- **E**: the matrix lies in blocks of 4 x 4; each lane works on four rows. Needs a storage order of its own.

## Go straight to

- size: any: **B** (`ncnnvk-017`). Gain over A 1.07-1.57x, C 15-35x, D 12-23x, E 8.0-12x.
  - If the storage order is given: **A**. Gain over C 9.4-29x, D 9.8-22x.

## Notes

- See the path `multiply-large-matrices` if a processor does it.
- See the path `matrix-by-one-vector` if a processor multiplies by a single vector.
- The same order won for the single vector and for the batch, so one copy of the matrix is enough and a second one only takes memory.
- C, D and E are slow because the rows of neighbouring lanes start a power of two apart, and they compete for a few places in the caches.
- The test used whole numbers, for which every order of adding gives the same sum. With other floats the last digits may differ.
